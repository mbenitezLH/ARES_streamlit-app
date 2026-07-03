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

[TODO: Document FabricClient methods]

### execute_command(command: str, rule_id: str, use_sudo: bool)

Execute command on target system via SSH.

**Parameters**:
- `command` (str): Command to execute
- `rule_id` (str): STIG Rule ID (for audit logging)
- `use_sudo` (bool): Whether to use sudo

**Returns**:
- Dict with:
  - `output` (str): Command stdout
  - `exit_code` (int): Exit code
  - `error` (str): Error message if any
  - `duration_ms` (float): Execution time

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
