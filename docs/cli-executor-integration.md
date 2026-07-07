# CLI Executor: Pipeline Role & Integration Guide

## Where the CLI Executor Fits

The CLI Executor is **Priority 2A** on the critical path. It is the bridge between AI reasoning (Genesis agents) and physical system validation (SSH to rhel8-stig-lab). Without it, the Genesis agents can only compare reports — they can't determine ground truth.

Three Genesis agents depend on it:

1. **Determination Agent** — resolves all 72 disagreements by running validation commands
2. **Gap Coverage Agent** — fills 46 "Not Reviewed" gaps by executing Check Text commands
3. **Spot Check Agent** (optional) — triple-checks CAT I findings

### Pipeline Flow

```
[PreSTIGe CKL/CKLB]  [evaluate-STIG CSV]
        |                      |
        v                      v
┌──────────────────────────────────────┐
|  MCP Server (Roman)                  |  <-- parses structured scan files
|  parse_ckl() / parse_csv()           |
└──────────────────┬───────────────────┘
                   v
┌──────────────────────────────────────┐
|  Parser Agent (Genesis)              |  <-- normalizes to common schema
|  Calls MCP tools, outputs JSON       |
└──────────────────┬───────────────────┘
                   v
┌──────────────────────────────────────┐
|  Comparison Agent (Genesis)          |  <-- finds 72 disagreements
|  Groups by rule_id, flags conflicts  |
└───────────┬──────────────────────────┘
            |
            v
┌──────────────────────────────────────┐      ┌─────────────────────────┐
|  Determination Agent (Genesis)       |-----→|  *** CLI EXECUTOR ***   |
|  Resolves ALL 72 disagreements       |←-----|                         |
└──────────────────────────────────────┘      |  SSH -> rhel8-stig-lab  |
                                              |  Runs validation cmds   |
┌──────────────────────────────────────┐      |  Returns stdout/exit    |
|  Gap Coverage Agent (Genesis)        |-----→|  Blocks dangerous cmds  |
|  Fills 46 "Not Reviewed" gaps        |←-----|  Logs every execution   |
└──────────────────────────────────────┘      |                         |
                                              |  SINGLE ENTRY POINT     |
┌──────────────────────────────────────┐      |  for all agents needing |
|  Spot Check Agent (optional)         |-----→|  CLI access to the VM   |
|  Triple-checks CAT I findings        |←-----|                         |
└──────────────────────────────────────┘      └─────────────────────────┘
            |
            v
┌──────────────────────────────────────┐
|  Reporting Agent (Genesis)           |  <-- final reconciled findings
|  Generates metrics, exports CKL/CSV  |
└──────────────────────────────────────┘
```

### Why It Matters

- It's what makes ARES a "meta-validator" rather than just a report differ.
- It's the **security boundary** — the only code that touches the live system, so it enforces safety (blacklist, audit trail, read-only).
- It handles reliability (retry on connection failures) so agents don't have to.

---

## The Interface Contract

All three agents use the **same function call interface**:

```
┌─────────────────────────┐          ┌─────────────────────────────┐
|  Genesis Agent          |          |  CLI Executor (our code)    |
|  (LLM reasoning)        |          |                             |
|                         |  CALL    |                             |
|  "I need to check if   |─────────>|  execute_validation_command |
|   PermitRootLogin=no"   |          |                             |
|                         |  RETURN  |                             |
|  "Output says 'yes',   |<─────────|  {output, exit_code, error, |
|   so this is Open"      |          |   duration_ms}              |
└─────────────────────────┘          └─────────────────────────────┘
```

### Input (what the agent sends)

```python
execute_validation_command(
    command: str,      # "grep -i PermitRootLogin /etc/ssh/sshd_config"
    rule_id: str,      # "V-230221"
    use_sudo: bool,    # False (or True for auditctl, systemctl, etc.)
)
```

The agent extracts the `command` from STIG Check Text via RAG. For example:
- RAG returns: *"Verify the SSH daemon is configured to NOT allow root login... Run: `grep -i PermitRootLogin /etc/ssh/sshd_config`"*
- Agent extracts: `grep -i PermitRootLogin /etc/ssh/sshd_config`

### Output (what we return to the agent)

```json
{
    "output": "PermitRootLogin yes\n",
    "exit_code": 0,
    "error": null,
    "duration_ms": 45.2
}
```

### Special Exit Codes

| Code | Meaning | Agent Should... |
|------|---------|-----------------|
| `0` | Command succeeded | Interpret output against STIG requirement |
| `1+` | Command ran but returned non-zero (valid for STIG checks, e.g., `grep` not found = 1) | Interpret based on context |
| `-1` | SSH/connection failure (retried internally up to max_retries) | Report error, flag for human review |
| `-2` | Command rejected by safety validator (never executed) | Report that command was blocked |

---

## Per-Agent Sequence

### 1. Determination Agent (resolves 72 disagreements)

```
For EACH disagreement in the queue (prioritized CAT I -> II -> III):

  1. Agent queries RAG:
     "What is the Check Text for rule V-230221?"
     RAG returns: "Verify PermitRootLogin is set to no..."

  2. Agent extracts command:
     command = "grep -i PermitRootLogin /etc/ssh/sshd_config"
     use_sudo = False

  3. Agent calls CLI Executor:
     INPUT:  command="grep -i PermitRootLogin /etc/ssh/sshd_config"
             rule_id="V-230221"
             use_sudo=False

     OUTPUT: {"output": "PermitRootLogin yes\n",
              "exit_code": 0, "error": null, "duration_ms": 45.2}

  4. Agent interprets result:
     "Output shows 'PermitRootLogin yes' -> requirement says 'no'"
     ARES verdict: "Open"
     PreSTIGe said: "Open" (correct)
     evaluate-STIG said: "NotAFinding" (false negative)
     Confidence: 95%

  5. Agent outputs final determination:
     {
       "rule_id": "V-230221",
       "ares_verdict": "Open",
       "prestige_verdict": "Open",
       "evaluatestig_verdict": "NotAFinding",
       "ares_agrees_with": "PreSTIGe",
       "finding_details": "Verified: PermitRootLogin is set to yes",
       "command_executed": "grep -i PermitRootLogin /etc/ssh/sshd_config",
       "confidence": 95
     }
```

### 2. Gap Coverage Agent (fills 46 "Not Reviewed" gaps)

Same flow, but the trigger is a "Not_Reviewed" finding instead of a disagreement:

```
For EACH "Not_Reviewed" finding:

  Agent queries RAG -> extracts command -> calls CLI Executor -> interprets

  INPUT to CLI Executor (same interface):
    command = "grep ENCRYPT_METHOD /etc/login.defs"
    rule_id = "V-230231"
    use_sudo = False

  OUTPUT from CLI Executor:
    {"output": "ENCRYPT_METHOD SHA512\n", "exit_code": 0, ...}

  Agent's final output:
  {
    "rule_id": "V-230231",
    "status": "NotAFinding",              <-- was "Not_Reviewed", now resolved
    "finding_details": "ENCRYPT_METHOD is SHA512 (meets requirement)",
    "command_executed": "grep ENCRYPT_METHOD /etc/login.defs",
    "confidence": 90
  }
```

### 3. Spot Check Agent (optional — triple-checks CAT I)

Same interface, but only processes CAT I findings:

```
  INPUT to CLI Executor:
    command = "auditctl -l"
    rule_id = "V-230386"
    use_sudo = True              <-- note: sudo required for audit commands

  OUTPUT from CLI Executor:
    {"output": "-w /etc/shadow -p wa...\n", "exit_code": 0, ...}

  Agent confirms: "Audit rules are in place -> NotAFinding (verified)"
```

---

## How the Call Actually Happens (Genesis -> Python)

There are **two concrete integration paths** for connecting Genesis agents to the CLI Executor. You'll likely use both depending on whether MCP networking is feasible for the demo.

---

### Path 1: MCP Server (agent calls the tool directly during reasoning)

This is the same mechanism Roman's parser uses (`mcp_server/server.py`). An MCP server is a **stdio-based process** that Genesis spawns and communicates with via stdin/stdout. The agent sees registered tools and can call them mid-reasoning.

For the CLI Executor, you'd add an `execute_command` tool to the MCP server:

```python
# In an MCP server (e.g., mcp_server/server.py or a separate executor server)
@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="execute_command",
            description="Execute a read-only STIG validation command on rhel8-stig-lab via SSH",
            inputSchema={
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The validation command to run (read-only, will be safety-checked)"
                    },
                    "rule_id": {
                        "type": "string",
                        "description": "STIG Rule ID for audit trail (e.g., V-230221)"
                    },
                    "use_sudo": {
                        "type": "boolean",
                        "description": "Whether to run with sudo (only for commands requiring it)",
                        "default": False
                    }
                },
                "required": ["command", "rule_id"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "execute_command":
        result = executor.execute_validation_command(
            command=arguments["command"],
            rule_id=arguments["rule_id"],
            use_sudo=arguments.get("use_sudo", False),
        )
        return [types.TextContent(type="text", text=json.dumps(result))]
```

**How Genesis connects to it:**
1. Publish the MCP server via `aif.toolregistry` CLI
2. In the Genesis agent edit page, attach it under "Connectors" -> MCP
3. When the agent runs, Genesis spawns the MCP server process, communicates via stdin/stdout
4. The agent sees `execute_command` as an available tool and can call it autonomously

**Network constraint**: The MCP server runs as a local process that Genesis spawns. Since our CLI Executor needs SSH access to `rhel8-stig-lab` (10.0.2.15 on Roman's VirtualBox), the MCP server process must run on a machine with network access to that VM. If Genesis is cloud-hosted and the VM is local, you'd need a tunnel or to run the MCP server on Roman's machine with Genesis connecting remotely.

**Pros**: Cleanest UX — agent reasons and executes in a single turn, no manual mediation.
**Cons**: Network routing must work; harder to debug.

---

### Path 2: Streamlit Orchestrator (Python mediates between agent and executor)

This is the architecture in `genesis_integration/workflow_orchestrator.py`. The Streamlit app runs locally (on Roman's machine), calls Genesis agents via API, and calls the CLI Executor directly in Python.

```
┌─────────────────────────────────────────────────────────────────┐
|  Streamlit UI (runs on Roman's machine)                         |
|                                                                 |
|  orchestrator.run_full_workflow()                                |
|       |                                                         |
|       |-- calls Genesis API -> Parser Agent -> returns findings |
|       |-- calls Genesis API -> Comparison Agent -> returns diffs|
|       |-- FOR EACH disagreement:                                |
|       |       |-- calls Genesis API -> Determination Agent      |
|       |       |       Agent returns: "run this command"         |
|       |       |-- calls CLI Executor LOCALLY                    |
|       |       |       executor.execute_validation_command(...)   |
|       |       |-- feeds result BACK to agent (or next call)     |
|       |       |-- agent interprets -> returns verdict           |
|       |-- calls Genesis API -> Reporting Agent                  |
|                                                                 |
└─────────────────────────────────────────────────────────────────┘
```

In this model:
- **Streamlit is the orchestrator** — it calls Genesis agents via API and the CLI Executor directly
- The CLI Executor is **not** exposed as an MCP tool
- The orchestrator mediates: asks the agent "what command should I run?", runs it locally, feeds the output back

**Practical pseudocode:**

```python
# How the Determination Agent loop works in orchestrator mode
for disagreement in disagreements:
    # Step 1: Ask agent what command to run (first Genesis API call)
    agent_response = genesis_client.start_agent("determination_agent", {
        "rule_id": disagreement["rule_id"],
        "check_text": rag_lookup(disagreement["rule_id"]),
        "prestige_status": disagreement["prestige_status"],
        "evaluatestig_status": disagreement["evaluatestig_status"],
    })
    command_request = agent_response["command_to_execute"]

    # Step 2: Execute locally via CLI Executor (no network issues)
    cli_result = executor.execute_validation_command(
        command=command_request["command"],
        rule_id=disagreement["rule_id"],
        use_sudo=command_request.get("use_sudo", False),
    )

    # Step 3: Feed result back to agent for interpretation (second Genesis API call)
    verdict = genesis_client.start_agent("determination_agent", {
        "rule_id": disagreement["rule_id"],
        "command_output": cli_result["output"],
        "exit_code": cli_result["exit_code"],
        "requirement": rag_lookup(disagreement["rule_id"]),
    })

    # Step 4: Store verdict
    results.append(verdict)
```

**Pros**: No network tunneling needed — Streamlit + CLI Executor both on Roman's machine. Full control over the loop. Easier to debug and demo.
**Cons**: Two API calls per disagreement instead of one agent turn. More orchestration code.

---

### Path Comparison

| | MCP Server (Path 1) | Streamlit Orchestrator (Path 2) |
|:---|:---|:---|
| **Who calls CLI Executor?** | MCP tool handler (inside Genesis agent turn) | Streamlit Python code (between agent calls) |
| **Agent experience** | Agent calls `execute_command` tool directly | Agent outputs "please run X", orchestrator runs it, feeds back |
| **Network requirement** | MCP process must reach rhel8-stig-lab | Only Streamlit machine needs SSH access |
| **Complexity** | Lower code, higher infra setup | More code, simpler infra |
| **Demo reliability** | Depends on Genesis->MCP->SSH chain | Fully local, predictable |
| **Best for** | Production, clean architecture | Demo day, guaranteed to work |

---

### Recommended Approach for Demo

Use **both**:

| Component | Mechanism | Why |
|:---|:---|:---|
| **Parser Agent** -> MCP parse tools | MCP Server (Roman's) | Parser just parses files — no network constraint, pure data transformation |
| **Determination/Gap/Spot Check** -> CLI Executor | **Streamlit orchestrator** | Needs SSH to VM, keep it local for reliability |

If MCP networking gets sorted before demo day, you can migrate the CLI Executor to an MCP tool for a cleaner architecture. The `CommandExecutor` code is the same either way — only the caller changes.

---

### What Still Needs to Be Built (Priority 5: Genesis Integration Client)

The bridge code in `genesis_integration/` is currently placeholder. To complete integration:

1. **Genesis API authentication** — get API key/endpoint for calling agents programmatically
2. **Agent input/output schemas** — define exactly what JSON each agent expects and returns
3. **Orchestrator loop** — implement the for-each-disagreement loop shown above
4. **Error handling** — what happens if the agent returns an invalid command? If the API times out?
5. **Streamlit hooks** — wire the orchestrator into the UI with progress updates

---

## Summary Table

| Agent | Trigger | # of Calls | What it Sends | What it Does with Output |
|:---|:---|:---|:---|:---|
| **Determination** | Each of ~72 disagreements | ~72 | Command from Check Text + rule_id | Determines ground truth, picks which tool was right |
| **Gap Coverage** | Each of ~46 "Not_Reviewed" | ~46 | Command from Check Text + rule_id | Assigns Open/NotAFinding status to previously unreviewed rules |
| **Spot Check** | All CAT I findings | ~48 | Command from Check Text + rule_id | Confirms no false negatives on critical findings |

All three use the identical `execute_validation_command(command, rule_id, use_sudo)` -> `{output, exit_code, error, duration_ms}` contract. The CLI Executor doesn't care which agent is calling — it just validates, executes, logs, and returns.

---

## Security Layers (enforced by CLI Executor)

1. **Command Validator** — blocks destructive commands (rm, dd, chmod, etc.) and output redirection (>, >>)
2. **Audit Logger** — every execution logged with timestamp, target_ip, rule_id, command, output, exit_code
3. **Output Truncation** — caps at 10KB to prevent memory issues from large outputs
4. **Retry Logic** — exponential backoff (1s, 2s, 4s) only on connection failures (exit_code -1), never on valid results
5. **Non-zero exit codes preserved** — STIG checks legitimately use exit codes (grep returns 1 = not found), these are NOT errors
