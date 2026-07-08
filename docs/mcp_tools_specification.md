# MCP Tools Specification - ARES Project

**Last Updated:** 2026-07-08  
**MCP Server Version:** 1.0.2 (deployed), 1.1.0 (planned with CLI tools)

This document specifies all Model Context Protocol (MCP) tools used by Genesis agents in the ARES workflow.

---

## Overview

The ARES MCP Server exposes tools for:
1. **Parsing** - Normalize STIG scan outputs
2. **CLI Execution** - Run validation commands via SSH
3. **CKL Generation** - Create reconciled STIG checklist files

**Deployment:**
- **Current:** PCell OpenShift (pending Panel group access)
- **Testing:** Local server on `http://localhost:8000`
- **Image:** `registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.0.2`

---

## Tool 1: parse_ckl

**Purpose:** Parse CKL XML files to normalized Finding format

**Used By:** Parser Agent

**Format Support:** CKL (XML checklist) ONLY. CKLB (binary CKL) is NOT supported in MVP - would require separate binary parser as future enhancement.

### Signature

```python
@server.tool()
async def parse_ckl(filepath: str) -> dict:
    """
    Parse CKL XML file to normalized findings format.
    
    Supported formats: .ckl (XML) from any STIG tool
    NOT supported: .cklb (binary) - future enhancement
    
    Args:
        filepath: Absolute path to CKL XML file
        
    Returns:
        {
            "success": bool,
            "findings": List[Finding],
            "metadata": dict,
            "count": int,
            "error": str (optional)
        }
    """
```

### Input

```json
{
  "filepath": "/absolute/path/to/rhel8-prestige-auto.ckl"
}
```

### Output (Success)

```json
{
  "success": true,
  "count": 366,
  "metadata": {
    "tool_name": "PreSTIGe",
    "stig_title": "RHEL 8 STIG",
    "version": "V2R7",
    "scan_date": "2026-07-08"
  },
  "findings": [
    {
      "vuln_id": "V-230221",
      "rule_id": "SV-230221r627750_rule",
      "severity": "CAT II",
      "status": "Open",
      "finding_details": "PermitRootLogin is set to yes",
      "comments": "",
      "stig_title": "RHEL 8 must disable root login via SSH"
    }
  ]
}
```

### Output (Failure)

```json
{
  "success": false,
  "count": 0,
  "error": "Failed to parse CKL: Invalid XML structure at line 45"
}
```

### Implementation

**File:** `mcp_server/server.py`  
**Parser:** `mcp_server/parsers/ckl_parser.py`

---

## Tool 2: parse_csv

**Purpose:** Parse CSV files to normalized Finding format

**Used By:** Parser Agent

### Signature

```python
@server.tool()
async def parse_csv(filepath: str) -> dict:
    """
    Parse CSV file to normalized findings format.
    
    Args:
        filepath: Absolute path to CSV file
        
    Returns:
        Same structure as parse_ckl
    """
```

### Input

```json
{
  "filepath": "/absolute/path/to/rhel8-evaluatestig-results.csv"
}
```

### Output

Same structure as `parse_ckl` - normalized Finding format

### CSV Format Support

**evaluate-STIG format:**
```csv
Vuln_ID,Rule_ID,Severity,Status,Finding_Details,Comments
V-230221,SV-230221r627750_rule,medium,Open,"PermitRootLogin yes",""
```

**SCC format:**
```csv
Group_ID,Rule_ID,Result,Severity
V-230221,SV-230221r627750_rule,fail,medium
```

### Implementation

**File:** `mcp_server/server.py`  
**Parser:** `mcp_server/parsers/csv_parser.py`

---

## Tool 3: execute_command

**Purpose:** Execute STIG validation commands via SSH on target system

**Used By:** Gap Coverage Agent, Determination Agent

**Status:** ⚠️ **To Be Added** (v1.1.0)

### Signature

```python
@server.tool()
async def execute_command(
    command: str,
    rule_id: str,
    use_sudo: bool = False
) -> dict:
    """
    Execute STIG validation command on target system via SSH.
    
    Args:
        command: Shell command to execute
        rule_id: STIG Rule ID for audit logging
        use_sudo: Whether to run with sudo privileges
        
    Returns:
        {
            "output": str,
            "exit_code": int,
            "error": str,
            "duration_ms": float
        }
    """
```

### Input

```json
{
  "command": "grep PermitRootLogin /etc/ssh/sshd_config",
  "rule_id": "V-230221",
  "use_sudo": false
}
```

### Output (Success)

```json
{
  "output": "PermitRootLogin no\n",
  "exit_code": 0,
  "error": "",
  "duration_ms": 23.5
}
```

### Output (Command Not Found)

```json
{
  "output": "",
  "exit_code": 127,
  "error": "bash: nonexistentcmd: command not found",
  "duration_ms": 12.1
}
```

### Output (Connection Failure)

```json
{
  "output": "",
  "exit_code": -1,
  "error": "SSH connection failed: timeout after 30s",
  "duration_ms": 30000
}
```

### Output (Command Rejected)

```json
{
  "output": "",
  "exit_code": -2,
  "error": "Command rejected by safety validator: rm -rf /",
  "duration_ms": 0
}
```

### Security

**Command Validation:**
- Python-level validator checks command before execution
- Blacklist of dangerous commands (rm, chmod, systemctl start/stop, etc.)
- Exit code -2 indicates command was blocked

**SSH User:**
- User: `ares-validator` (restricted read-only user)
- Sudo: Limited to read-only commands via sudoers configuration
- Audit logging: All commands logged with timestamps

**Filesystem Protection:**
- Read-only home directory
- No write access to /etc, /usr, /boot

### Implementation

**File:** `mcp_server/server.py` (to be added)  
**Executor:** `cli_executor/executor.py` (existing)  
**SSH Client:** `cli_executor/fabric_client.py` (existing)  
**Validator:** `security/command_validator.py` (existing)

**Integration:**
```python
@server.tool()
async def execute_command(command: str, rule_id: str, use_sudo: bool = False) -> dict:
    from cli_executor import FabricClient, CommandExecutor, SSHConfig
    
    # Load SSH config from environment
    ssh_config = SSHConfig(
        host=os.getenv("STIG_TARGET_HOST"),
        user=os.getenv("STIG_TARGET_USER"),
        password=os.getenv("STIG_TARGET_PASSWORD")
    )
    
    # Execute command
    with FabricClient(ssh_config) as client:
        executor = CommandExecutor(client)
        result = executor.execute_validation_command(
            command=command,
            rule_id=rule_id,
            use_sudo=use_sudo
        )
    
    return result
```

---

## Tool 4: generate_ckl

**Purpose:** Generate complete CKL XML file from reconciled findings

**Used By:** Reporting Agent

**Status:** ⚠️ **To Be Added** (v1.1.0)

### Signature

```python
@server.tool()
async def generate_ckl(
    findings: list,
    metadata: dict
) -> dict:
    """
    Generate complete CKL file from reconciled findings.
    
    Args:
        findings: List of reconciled findings with final status
        metadata: STIG metadata (title, version, release info)
        
    Returns:
        {
            "success": bool,
            "ckl_content": str,
            "filepath": str,
            "finding_count": int
        }
    """
```

### Input

```json
{
  "findings": [
    {
      "vuln_id": "V-230221",
      "rule_id": "SV-230221r627750_rule",
      "severity": "CAT II",
      "status": "NotAFinding",
      "finding_details": "ARES CLI validation: PermitRootLogin no",
      "comments": "Reconciled via autonomous validation",
      "ares_confidence": 95,
      "validation_source": "determination_agent"
    }
  ],
  "metadata": {
    "stig_title": "RHEL 8 STIG",
    "version": "V2R7",
    "release": "Release 7",
    "hostname": "rhel8-stig-lab",
    "reconciliation_date": "2026-07-08"
  }
}
```

### Output (Success)

```json
{
  "success": true,
  "ckl_content": "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<CHECKLIST>...",
  "filepath": "data/output/reconciled_20260708_143522.ckl",
  "finding_count": 366
}
```

### CKL Format

**STIG Viewer Compatible XML:**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<CHECKLIST>
  <ASSET>
    <ROLE>None</ROLE>
    <ASSET_TYPE>Computing</ASSET_TYPE>
    <HOST_NAME>rhel8-stig-lab</HOST_NAME>
    <MARKING>CUI</MARKING>
  </ASSET>
  <STIGS>
    <iSTIG>
      <STIG_INFO>
        <SID_NAME>RHEL_8_STIG</SID_NAME>
        <SID_DATA>V2R7</SID_DATA>
      </STIG_INFO>
      <VULN>
        <STIG_DATA>
          <VULN_ATTRIBUTE>Vuln_Num</VULN_ATTRIBUTE>
          <ATTRIBUTE_DATA>V-230221</ATTRIBUTE_DATA>
        </STIG_DATA>
        <STATUS>NotAFinding</STATUS>
        <FINDING_DETAILS>ARES CLI validation: PermitRootLogin no</FINDING_DETAILS>
        <COMMENTS>Reconciled via autonomous validation (confidence: 95%)</COMMENTS>
      </VULN>
    </iSTIG>
  </STIGS>
</CHECKLIST>
```

### Implementation

**File:** `mcp_server/server.py` (to be added)  
**Generator:** `mcp_server/parsers/ckl_generator.py` (to be created)

**Note:** Agent does NOT format CKL XML directly - always calls this tool

---

## MCP Server Deployment

### Current Deployment (v1.0.2)

**Status:** Awaiting Panel group access for OpenShift deployment

**Components:**
- ✅ `parse_ckl` tool
- ✅ `parse_csv` tool
- ❌ `execute_command` tool (pending)
- ❌ `generate_ckl` tool (pending)

### Planned Deployment (v1.1.0)

**Changes:**
1. Add `execute_command` tool with CLI executor integration
2. Add `generate_ckl` tool with CKL generation
3. Update Dockerfile to include cli_executor and security modules
4. Add environment variables for SSH configuration

**Dockerfile Updates:**
```dockerfile
# Add CLI executor dependencies
COPY cli_executor/ /app/cli_executor/
COPY security/ /app/security/

# Install SSH dependencies
RUN pip install fabric paramiko
```

**Knative Service Updates:**
```yaml
env:
  - name: STIG_TARGET_HOST
    value: "10.0.2.15"
  - name: STIG_TARGET_USER
    value: "ares-validator"
  - name: STIG_TARGET_PASSWORD
    valueFrom:
      secretKeyRef:
        name: ares-ssh-credentials
        key: password
```

### Local Testing

**Start local MCP server:**
```bash
cd mcp_server
python server.py
# Server runs on http://localhost:8000
```

**Test with Genesis agents:**
- Update agent MCP connector URL to `http://localhost:8000`
- Note: Genesis may not reach localhost due to network isolation

**Alternative:** Local tool calling via Python wrapper (current testing approach)

---

## Agent Tool Usage

| Agent | parse_ckl | parse_csv | execute_command | generate_ckl |
|-------|-----------|-----------|-----------------|--------------|
| Parser | ✅ | ✅ | ❌ | ❌ |
| Gap Coverage | ❌ | ❌ | ✅ | ❌ |
| Determination | ❌ | ❌ | ✅ | ❌ |
| Reporting | ❌ | ❌ | ❌ | ✅ |

---

## Error Handling

### Tool-Level Errors

All tools return `success: false` with error message on failure:
```json
{
  "success": false,
  "error": "Detailed error message"
}
```

### Agent Handling

Agents instructed to:
1. Check `success` field before processing results
2. Include error context in output
3. Flag findings as requiring human review on tool failures
4. Log errors for debugging

### Retry Logic

**execute_command only:**
- Retry on connection failures (exit_code -1)
- Max 2 retries with exponential backoff
- DO NOT retry on command rejection (exit_code -2)

---

## Security Considerations

### Command Execution

- ✅ Python-level command validation
- ✅ SSH user with restricted sudo
- ✅ Read-only filesystem permissions
- ✅ Comprehensive audit logging
- ✅ Timeout enforcement (30s default)

### Credentials

- ✅ SSH credentials stored in Kubernetes secrets
- ✅ Never logged or exposed in responses
- ✅ `.env` file not tracked by git

### Data Sensitivity

- ⚠️ Command outputs may contain sensitive config data
- ⚠️ CKL files may contain LMPI-level information
- ✅ MCP server deployed within LM network perimeter
- ✅ No external network access

---

## Testing

### Unit Tests

**Location:** `tests/test_mcp_tools.py`

Test each tool in isolation with mock data.

### Integration Tests

**Location:** `tests/test_agent_mcp_integration.py`

Test agents calling tools via local MCP server.

### End-to-End Tests

Test full workflow: Parser → Gap Coverage → Determination → Reporting

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-06-15 | Initial MCP server with parse_ckl, parse_csv |
| 1.0.1 | 2026-06-20 | Bug fixes for CKLB parsing |
| 1.0.2 | 2026-07-01 | CSV parser improvements |
| 1.1.0 | TBD | Add execute_command and generate_ckl tools |

---

## References

- MCP Server Implementation: `mcp_server/server.py`
- CLI Executor: `cli_executor/executor.py`
- Genesis MCP Documentation: AI Factory internal docs
- STIG CKL Format Specification: DISA STIG documentation
