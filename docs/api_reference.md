# ARES API Reference

[TODO: Auto-generate from docstrings]

## MCP Server API

### parse_ckl(filepath: str)

Parse CKL or CKLB file to normalized findings.

**Parameters**:
- `filepath` (str): Absolute path to CKL/CKLB file

**Returns**:
- JSON object with:
  - `success` (bool): Whether parsing succeeded
  - `findings` (list): List of Finding objects
  - `count` (int): Number of findings parsed
  - `error` (str, optional): Error message if failed

**Example**:
```json
{
  "success": true,
  "findings": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "title": "RHEL 8 must prevent direct root login",
      "status": "Open",
      "finding_details": "PermitRootLogin is set to yes",
      "comments": null,
      "tool_source": "PreSTIGe",
      "raw_data": {}
    }
  ],
  "count": 360
}
```

### parse_csv(filepath: str)

Parse CSV file to normalized findings.

**Parameters**:
- `filepath` (str): Absolute path to CSV file

**Returns**: Same format as `parse_ckl()`

## CLI Executor API

The CLI Executor provides SSH command execution against target systems for STIG validation.
It consists of three layers: `SSHConfig` (configuration), `FabricClient` (SSH transport),
and `CommandExecutor` (orchestration with validation and retry).

---

### SSHConfig

Configuration dataclass for SSH connections.

**Creation**:
```python
from cli_executor import SSHConfig

# From environment variables
config = SSHConfig.from_env()

# Direct instantiation
config = SSHConfig(
    host="10.0.2.15",
    port=22,
    user="stig-checker",
    password="secret",
    timeout=30
)

# Validate before use
config.validate()  # raises ValueError if invalid
```

**Environment Variables**:
| Variable | Default | Description |
|----------|---------|-------------|
| `ARES_SSH_HOST` | `10.0.2.15` | Target hostname/IP |
| `ARES_SSH_PORT` | `22` | SSH port |
| `ARES_SSH_USER` | `rdidomizio` | SSH username |
| `ARES_SSH_PASSWORD` | None | SSH password |
| `ARES_SSH_KEY_PATH` | None | Path to SSH private key |
| `ARES_SSH_TIMEOUT` | `30` | Connection timeout (seconds) |

---

### FabricClient

Low-level SSH client wrapper using Fabric. Handles connection management and raw command execution.

**Initialization**:
```python
from cli_executor import FabricClient, SSHConfig

# From config object
config = SSHConfig.from_env()
client = FabricClient.from_config(config)

# Direct
client = FabricClient(
    host="10.0.2.15",
    user="rdidomizio",
    password="secret",
    port=22,
    timeout=30
)
```

**Usage (context manager recommended)**:
```python
with FabricClient.from_config(config) as client:
    result = client.execute_command(
        "grep -i PermitRootLogin /etc/ssh/sshd_config",
        rule_id="V-230221"
    )
    print(result["output"])
```

**Manual connect/disconnect**:
```python
client = FabricClient.from_config(config)
client.connect()
result = client.execute_command("echo hello")
client.disconnect()
```

#### FabricClient.execute_command()

Execute a command on the target system via SSH.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `command` | str | required | Command to execute |
| `use_sudo` | bool | `False` | Run with sudo |
| `rule_id` | str | `None` | STIG Rule ID for audit trail |

**Returns**: `Dict`
| Key | Type | Description |
|-----|------|-------------|
| `output` | str | Command stdout (truncated at 10KB) |
| `exit_code` | int | 0=success, non-zero=command error, -1=SSH failure |
| `error` | str or None | stderr content or exception message |
| `duration_ms` | float | Execution time in milliseconds |

**Example**:
```python
result = client.execute_command(
    "systemctl is-enabled auditd",
    use_sudo=False,
    rule_id="V-230223"
)
# result = {"output": "enabled\n", "exit_code": 0, "error": None, "duration_ms": 45.2}
```

---

### CommandExecutor

High-level orchestrator that adds command validation and retry logic on top of FabricClient.
This is the primary entry point for Genesis agents.

**Initialization**:
```python
from cli_executor import CommandExecutor, FabricClient, SSHConfig

config = SSHConfig.from_env()
client = FabricClient.from_config(config)
client.connect()

executor = CommandExecutor(client, strict_mode=False)
```

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `client` | FabricClient | required | Connected SSH client |
| `strict_mode` | bool | `False` | If True, only whitelisted commands allowed |

#### CommandExecutor.execute_validation_command()

Execute a STIG validation command with safety checks and automatic retry on connection failures.

**Parameters**:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `command` | str | required | Command to execute |
| `rule_id` | str | required | STIG Rule ID for audit trail |
| `use_sudo` | bool | `False` | Run with sudo |
| `max_retries` | int | `3` | Retries on connection failure only |

**Returns**: `Dict` (same shape as `FabricClient.execute_command()`)

**Special exit codes**:
| Code | Meaning |
|------|---------|
| `0` | Command succeeded |
| `1+` | Command ran but returned non-zero (valid for STIG checks) |
| `-1` | SSH/connection failure (retried up to max_retries) |
| `-2` | Command rejected by safety validator |

**Example**:
```python
# Safe command — executes normally
result = executor.execute_validation_command(
    "grep ENCRYPT_METHOD /etc/login.defs",
    rule_id="V-230231"
)
# result = {"output": "ENCRYPT_METHOD SHA512\n", "exit_code": 0, ...}

# Dangerous command — blocked before execution
result = executor.execute_validation_command(
    "rm -rf /tmp/test",
    rule_id="TEST"
)
# result = {"output": "", "exit_code": -2, "error": "Command rejected by safety validator: ...", ...}

# With sudo for STIG checks that require it
result = executor.execute_validation_command(
    "auditctl -l",
    rule_id="V-230386",
    use_sudo=True
)
```

#### CommandExecutor.check_connection()

Verify SSH connection is alive.

**Returns**: `bool` — True if connected and responsive.

```python
if not executor.check_connection():
    client.connect()  # reconnect
```

---

### CommandValidator

Validates commands against a blacklist (and optionally whitelist) before execution.

**Modes**:
- `strict_mode=False` (default): Blocks known dangerous commands only. Recommended for ARES since OS-level read-only permissions are the primary defense.
- `strict_mode=True`: Only allows explicitly whitelisted commands.

**Blocked patterns** (blacklist):
- Destructive: `rm`, `dd`, `mkfs`, `fdisk`
- System: `shutdown`, `reboot`, `halt`, `poweroff`
- User management: `useradd`, `userdel`, `passwd`
- Permissions: `chmod`, `chown`, `chgrp`
- Services (write): `systemctl start/stop/restart/enable/disable/mask`
- Package management: `yum install/remove`, `dnf install/remove`, `rpm -i/-e`
- File modification: `mv`, `cp`, `touch`, `tee`, `sed -i`
- Process killing: `kill`, `killall`, `pkill`
- Output redirection: `>`, `>>` (blocked unconditionally)

**Allowed patterns** (safe commands commonly used in STIG checks):
- Read commands: `grep`, `cat`, `head`, `tail`, `less`, `find`, `ls`, `stat`
- System info: `systemctl status/is-enabled/is-active`, `ps`, `df`, `who`, `uname`
- Network: `netstat`, `ss`, `ip`
- Security: `auditctl -l`, `sestatus`, `getenforce`, `rpm -q/-qa/-V`
- Text processing (read-only): `awk`, `cut`, `sort`, `uniq`, `wc`, `tr`

**Usage**:
```python
from security.command_validator import CommandValidator

validator = CommandValidator(strict_mode=False)

validator.validate_command("grep test /etc/hosts")      # True
validator.validate_command("rm -rf /")                  # False
validator.validate_command("echo bad > /etc/passwd")    # False
validator.validate_command("ps aux | grep sshd")        # True (pipes allowed for read-only chaining)
```

---

### Audit Logging

Every command execution (success or failure) is automatically logged to an append-only JSONL file at `data/logs/audit_YYYYMMDD_HHMMSS.jsonl`.

**Log entry format**:
```json
{
  "timestamp": "2026-07-06T14:30:22.123Z",
  "target_system": "rhel8-stig-lab",
  "target_ip": "10.0.2.15",
  "rule_id": "V-230221",
  "agent": "CLI_Executor",
  "command": "grep -i PermitRootLogin /etc/ssh/sshd_config",
  "use_sudo": false,
  "output": "PermitRootLogin yes\n",
  "exit_code": 0,
  "duration_ms": 45.2,
  "error": null
}
```

A new log file is created per session (each `AuditLogger()` instantiation). Log files are never modified after creation.

---

### Complete Usage Example

```python
from cli_executor import SSHConfig, FabricClient, CommandExecutor

# Load config from environment
config = SSHConfig.from_env()
config.validate()

# Connect and execute STIG validation commands
with FabricClient.from_config(config) as client:
    executor = CommandExecutor(client, strict_mode=False)

    # Validate a STIG rule
    result = executor.execute_validation_command(
        "grep -i PermitRootLogin /etc/ssh/sshd_config",
        rule_id="V-230221"
    )

    if result["exit_code"] == 0:
        if "PermitRootLogin yes" in result["output"]:
            print("FINDING: Root login is permitted (Open)")
        else:
            print("COMPLIANT: Root login is disabled (NotAFinding)")
    elif result["exit_code"] == -2:
        print(f"BLOCKED: {result['error']}")
    else:
        print(f"ERROR: {result['error']}")
```

---

### Testing

```bash
# Run unit tests (no SSH needed)
pytest tests/test_cli_executor.py -m "not integration" -v

# Run integration tests (requires SSH access + ARES_SSH_PASSWORD env var)
export ARES_SSH_PASSWORD=yourpassword
pytest tests/test_cli_executor.py -m integration -v

# Quick manual smoke test
python -m cli_executor.test
```

## Genesis Integration API

[TODO: Document GenesisAgentClient methods]

### start_agent(agent_name: str, input_data: dict)

Start Genesis agent execution.

**Parameters**:
- `agent_name` (str): Name of agent to start
- `input_data` (dict): Input data for agent

**Returns**:
- `execution_id` (str): Agent execution ID

### get_agent_output(execution_id: str)

Retrieve agent execution output.

**Parameters**:
- `execution_id` (str): Agent execution ID

**Returns**:
- Agent output data (format varies by agent)

## Data Models

### Finding

Normalized STIG finding schema.

**Fields**:
- `rule_id` (str): STIG Rule ID (e.g., "V-230221")
- `severity` (Literal["CAT I", "CAT II", "CAT III"]): Finding severity
- `title` (str): Short description
- `status` (Literal["Open", "NotAFinding", "Not_Reviewed"]): Finding status
- `finding_details` (str, optional): Evidence/explanation
- `comments` (str, optional): Additional comments
- `tool_source` (str): Which tool generated this
- `raw_data` (dict, optional): Original data for debugging

**Example**:
```python
from mcp_server.schemas.finding_schema import Finding

finding = Finding(
    rule_id="V-230221",
    severity="CAT I",
    title="RHEL 8 must prevent direct root login",
    status="Open",
    finding_details="PermitRootLogin is set to yes",
    comments=None,
    tool_source="PreSTIGe",
    raw_data={}
)
```

## Error Handling

All APIs follow consistent error patterns:

**Success Response**:
```json
{
  "success": true,
  "data": {...}
}
```

**Error Response**:
```json
{
  "success": false,
  "error": "Error message",
  "details": "Additional context"
}
```

## Rate Limits

[TODO: Document if applicable]

## Authentication

[TODO: Document Genesis API authentication]
