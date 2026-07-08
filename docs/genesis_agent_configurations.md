# Genesis Agent Configurations - ARES Project

**Last Updated:** 2026-07-08  
**Status:** Production Configuration (approved)

This document provides the complete configuration specifications for all Genesis agents in the ARES workflow.

---

## Configuration Summary

| Agent | Model | Reasoning | Temp | Top P | RAG | Connectors |
|-------|-------|-----------|------|-------|-----|------------|
| **Parser** | Ultra-550b | Low | 0.2 | 0.1 | None | parse_ckl, parse_csv |
| **Gap Coverage** | Ultra-550b | High | 0.3 | 0.2 | Tool Mode | execute_command (local) |
| **Determination** | Ultra-550b | High | 0.3 | 0.2 | Tool Mode | execute_command (local) |
| **Reporting** | Ultra-550b | High | 0.6 | 0.5 | None | generate_ckl |

---

## 1. Parser Agent

**Agent ID:** `d708cb3a-b2a9-49ae-a147-ebe8ad7af173`  
**Organization:** ARES - AI Intern Challenge

### Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| **Name** | Parser Agent | |
| **Description** | Normalizes STIG scan outputs from multiple tools into standardized JSON format for reconciliation. | |
| **Model** | `nemotron-3-ultra-550b-a55b` | Large context window handles 366 findings batch processing |
| **Reasoning Effort** | `low` | Simple tool calling, no chain-of-thought needed |
| **Temperature** | `0.2` | Deterministic parsing |
| **Top P** | `0.1` | High determinism for accurate tool selection |
| **AI Barrier** | ✅ ON | Required for intern challenge submission |
| **Moderation** | Enabled (default policy) | Standard LM-AI-P safeguards |
| **Instructions** | Default + Custom | Extends LM default instructions |

### Connectors (MCP Tools)

1. **parse_ckl** - Parse CKL/CKLB files to normalized format
2. **parse_csv** - Parse CSV files to normalized format

**Deployment:** MCP Server on PCell OpenShift (pending Panel group access)  
**Testing:** Local MCP server until deployment

### Knowledge

- **RAG:** None
- **Memory Bank:** None
- **Reason:** Parsing is deterministic, doesn't need STIG documentation

### Input/Output

**Input:** File paths to CKL/CSV scans from Streamlit upload  
**Output:**
```json
{
  "metadata": {
    "tool1_name": "PreSTIGe",
    "tool2_name": "evaluate-STIG",
    "stig_title": "RHEL 8 STIG",
    "total_rules": 366
  },
  "tool1_findings": [...],
  "tool2_findings": [...]
}
```

---

## 2. Gap Coverage Agent

**Agent ID:** `3a8fd913-7645-47a9-81bd-3fe2098674a4`  
**Organization:** ARES - AI Intern Challenge

### Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| **Name** | Gap Coverage Agent | |
| **Description** | Validates STIG findings not reviewed by scanners via autonomous CLI validation using RAG-retrieved Check Text and SSH command execution. | |
| **Model** | `nemotron-3-ultra-550b-a55b` | Complex reasoning for command extraction + CLI output interpretation |
| **Reasoning Effort** | `high` | Needs chain-of-thought for Check Text → command extraction |
| **Temperature** | `0.3` | Balanced: flexible for varied commands, deterministic for safety |
| **Top P** | `0.2` | Mostly deterministic with slight flexibility |
| **AI Barrier** | ✅ ON | Required |
| **Moderation** | Enabled (default policy) | Standard safeguards |
| **Instructions** | Default + Custom | Ultra-detailed custom instructions replace Memory Bank |

### Connectors (MCP Tools)

1. **execute_command** - Execute STIG validation commands via SSH

**Deployment:** Local tool calling until Panel access  
**Testing:** Python wrapper intercepts tool calls, executes via FabricClient

### Knowledge

#### RAG Configuration
- **Mode:** **Tool Mode** ✅
- **Vector Store:** RHEL 8 STIG V2R7 (converted to Markdown, 743 KB, 366 rules)
- **Purpose:** Agent queries RAG to retrieve comprehensive rule metadata for validation
- **Query Pattern:** Agent extracts vuln_id/rule_id from gap, queries: "What is the Check Text for V-230225?"

**Available Fields per Rule (from RAG):**
- **Group ID (Vuln ID):** V-230221 - Primary identifier for querying
- **Rule ID:** SV-230221r1017040_rule - Alternate identifier
- **STIG ID:** RHEL-08-010000 - Human-readable rule reference
- **Severity:** CAT I/II/III - Impact classification
- **Classification:** Unclassified - Security classification
- **Rule Title:** Brief description of requirement
- **Discussion:** **CRITICAL** - Detailed vulnerability explanation, context, rationale
- **Check Text:** **CRITICAL** - Validation commands to execute
- **Fix Text:** **WARNING** - Remediation commands (NEVER execute these)
- **CCI:** Control Correlation Identifiers

**How to Use Metadata for Deeper Reasoning:**
- **Discussion:** Use to understand WHY the rule exists, what it protects against
- **Rule Title + Discussion:** Context for interpreting ambiguous CLI output
- **Severity:** Higher severity (CAT I) may require >90% confidence before marking as Pass
- **Fix Text:** Reference ONLY for understanding expected system state (NEVER execute)
- **If confidence <80%:** Use Discussion to craft additional validation commands beyond Check Text

**Why Tool Mode:**
- Agent crafts precise queries for specific rules
- Full control over query accuracy
- Not dependent on auto-search interpreting JSON

#### Memory Bank
- **None** - Custom instructions provide all command patterns and validation logic

### Validation Workflow

```
For each gap:
1. Extract vuln_id or rule_id from input JSON
2. Query RAG: "What is the Check Text for V-230225?"
   → Receives: Check Text, Discussion, Rule Title, Severity, Fix Text, etc.
3. Read Discussion to understand rule context and expected system state
4. Extract validation command from Check Text
5. Execute command via execute_command tool
6. Interpret output:
   - If confidence ≥80% → assign status (Pass/Fail/Not_Applicable)
   - If confidence <80%:
     a. Re-read Discussion for additional context
     b. Review Fix Text (NEVER execute) to understand expected config
     c. Craft additional validation commands based on Discussion
     d. Execute additional commands via execute_command
     e. Re-evaluate confidence
   - If still <80% → flag for human review (low confidence)
7. Return validated finding with:
   - Status (Pass/Fail/Not_Applicable/Not_Reviewed)
   - Confidence score (0-100)
   - Evidence (command outputs)
   - Commands executed
```

**CRITICAL RULES:**
- **NEVER execute commands from Fix Text** - Fix Text is for remediation only
- Use Discussion field for deeper reasoning and context
- If confidence <80%, run additional commands to increase certainty
- Higher severity (CAT I) may require >90% confidence

### Input/Output

**Input:**
```json
{
  "gaps": [
    {
      "vuln_id": "V-230225",
      "rule_id": "SV-230225r627750_rule",
      "reviewed_by": "tool1_only",
      "requires_validation": true
    }
  ]
}
```

**Output:**
```json
{
  "validated_findings": [
    {
      "vuln_id": "V-230225",
      "ares_verdict": "NotAFinding",
      "confidence": 95,
      "evidence": {
        "command_executed": "grep PermitRootLogin /etc/ssh/sshd_config",
        "output": "PermitRootLogin no",
        "exit_code": 0,
        "interpretation": "PermitRootLogin is correctly set to 'no'"
      },
      "requires_human_review": false
    }
  ]
}
```

---

## 3. Determination Agent

**Agent ID:** `c2d181ff-c591-4233-98d4-4228e213572b`  
**Organization:** ARES - AI Intern Challenge

### Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| **Name** | Determination Agent | |
| **Description** | Resolves disagreements between STIG scanners via autonomous CLI validation using RAG-retrieved Check Text to determine ground truth. | |
| **Model** | `nemotron-3-ultra-550b-a55b` | Same complexity as Gap Coverage - resolves contradictions |
| **Reasoning Effort** | `high` | Needs high reasoning for conflict resolution |
| **Temperature** | `0.3` | Balanced interpretation |
| **Top P** | `0.2` | Mostly deterministic |
| **AI Barrier** | ✅ ON | Required |
| **Moderation** | Enabled (default policy) | Standard safeguards |
| **Instructions** | Default + Custom | Ultra-detailed custom instructions |

### Connectors (MCP Tools)

1. **execute_command** - Execute STIG validation commands via SSH

**Deployment:** Local tool calling until Panel access

### Knowledge

#### RAG Configuration
- **Mode:** **Tool Mode** ✅
- **Vector Store:** RHEL 8 STIG V2R7 (743 KB, 366 rules - same as Gap Coverage)
- **Purpose:** Retrieve comprehensive rule metadata for disagreement resolution
- **Query Pattern:** Extract vuln_id from disagreement, query RAG

**Available Fields per Rule (from RAG):**
- **Group ID, Rule ID, STIG ID:** Identifiers
- **Severity:** CAT I/II/III - Higher severity requires higher confidence
- **Rule Title:** Brief description
- **Discussion:** **CRITICAL** - Context for understanding rule intent and expected state
- **Check Text:** **CRITICAL** - Validation commands to determine ground truth
- **Fix Text:** **WARNING** - Remediation commands (NEVER execute these)
- **CCI:** Control Correlation Identifiers

**How to Use Metadata for Disagreement Resolution:**
- **Discussion:** Understand rule context to interpret which scanner was correct
- **Check Text:** Execute commands to determine actual system state
- **Fix Text:** Reference ONLY for understanding expected state (NEVER execute)
- **If confidence <80%:** Use Discussion to craft additional validation commands

#### Memory Bank
- **None** - Custom instructions sufficient

### Validation Workflow

```
For each disagreement:
1. Extract vuln_id from disagreement data (Tool1 says Pass, Tool2 says Fail)
2. Query RAG: "What is the Check Text for V-230221?"
   → Receives: Check Text, Discussion, Rule Title, Severity, Fix Text, etc.
3. Read Discussion to understand rule intent and expected system state
4. Extract validation command from Check Text
5. Execute command via execute_command tool
6. Interpret output:
   - If confidence ≥80% → determine verdict (Tool1 correct / Tool2 correct / Both wrong)
   - If confidence <80%:
     a. Re-read Discussion for additional context
     b. Review Fix Text (NEVER execute) to understand expected config
     c. Craft additional validation commands based on Discussion
     d. Execute additional commands via execute_command
     e. Re-evaluate confidence
   - If still <80% → flag for human review
7. Return verdict with:
   - Determination (Tool1_Correct / Tool2_Correct / Both_Wrong / Unable_To_Determine)
   - Confidence score (0-100)
   - Evidence (command outputs)
   - Explanation referencing Discussion/Check Text
```

**CRITICAL RULES:**
- **NEVER execute commands from Fix Text** - Fix Text is for remediation only
- Use Discussion field for deeper reasoning and context
- If confidence <80%, run additional commands to increase certainty
- Higher severity (CAT I) requires >90% confidence for final determination

### Input/Output

**Input:**
```json
{
  "disagreements": [
    {
      "vuln_id": "V-230221",
      "tool1_status": "Open",
      "tool2_status": "NotAFinding",
      "tool1_details": "...",
      "tool2_details": "..."
    }
  ]
}
```

**Output:**
```json
{
  "resolved_findings": [
    {
      "vuln_id": "V-230221",
      "ares_verdict": "NotAFinding",
      "correct_tool": "tool2",
      "confidence": 90,
      "evidence": {...},
      "analysis": "CLI validation confirms Tool2 verdict"
    }
  ]
}
```

---

## 4. Reporting Agent

**Agent ID:** `a21577c5-ce9c-4957-b385-3643b6797a27`  
**Organization:** ARES - AI Intern Challenge

### Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| **Name** | Reporting Agent | |
| **Description** | Generates comprehensive reconciliation reports including CKL files, metrics, recommendations, POA&M comments, root cause analysis, and human review queues. | |
| **Model** | `nemotron-3-ultra-550b-a55b` | Advanced analysis (recommendations, POA&M, root cause) |
| **Reasoning Effort** | `high` | Needs reasoning for recommendations and analysis |
| **Temperature** | `0.6` | Higher creativity for human-readable summaries |
| **Top P** | `0.5` | More diversity for natural language |
| **AI Barrier** | ✅ ON | Required |
| **Moderation** | Enabled (default policy) | Standard safeguards |
| **Instructions** | Default + Custom | Advanced reporting features |
| **Structured Outputs** | JSON schema for metrics | Ensures valid format |

### Connectors (MCP Tools)

1. **generate_ckl** - Generate complete CKL XML file from reconciled findings

**Note:** Agent does NOT format CKL XML directly - calls MCP tool for this

### Knowledge

- **RAG:** None
- **Memory Bank:** None
- **Reason:** Works with reconciled data, doesn't need STIG docs

### Reporting Features

1. ✅ **Full Summary** - Metrics, statistics, reconciliation outcomes
2. ✅ **Recommendations** - Remediation guidance for open findings
3. ✅ **POA&M Comments** - Plan of Action & Milestones generation
4. ✅ **Root Cause Analysis** - Why disagreements occurred
5. ✅ **Human Review Queue** - Low-confidence findings flagged
6. ✅ **Visualizations** - Data for Streamlit charts
7. ✅ **CKL File Generation** - Via generate_ckl tool

### Input/Output

**Input:** All reconciled findings from entire workflow

**Output:**
```json
{
  "ckl_file": "data/output/reconciled_20260708_143000.ckl",
  "metrics": {
    "total_findings": 366,
    "agreements": 294,
    "disagreements_resolved": 72,
    "gaps_validated": 46,
    "high_confidence": 340,
    "requires_review": 26,
    "open_findings": 28,
    "cat_i_open": 3
  },
  "recommendations": [...],
  "poam_comments": {...},
  "root_cause_analysis": {...},
  "human_review_queue": [...],
  "visualization_data": {...}
}
```

---

## Configuration Best Practices

### Model Selection

- **Ultra-550b:** Complex reasoning, large context windows
- **Super-120b:** Simpler tasks (not used in ARES after config review)

### Reasoning Effort

- **Low:** Simple tool calling, deterministic tasks
- **Medium:** Moderate reasoning (not used in ARES)
- **High:** Complex interpretation, chain-of-thought, conflict resolution

### Temperature & Top P

- **Low Temp (0.1-0.3):** Deterministic, factual tasks
- **Medium Temp (0.4-0.6):** Balanced, some creativity
- **High Temp (0.7-2.0):** Creative writing (not used in ARES)

### RAG Modes

- **Classic Mode:** Auto-searches every message (not used in ARES)
- **Tool Mode:** Agent decides when to query (✅ Used for Gap Coverage & Determination)

### Memory Bank vs Custom Instructions

- **ARES Decision:** No Memory Banks - ultra-detailed custom instructions provide all patterns
- **Reason:** Instructions are more maintainable and version-controlled

---

## Testing Configuration

### Local Testing (Pre-Panel)

All agents tested via Genesis Agent Gateway API:
- **Endpoint:** `https://api.ai.us.lmco.com/api/v1/agents/{agentId}/chat/completions`
- **Auth:** Bearer token in `.env`
- **Tool Calling:** Local Python wrappers intercept tool calls

### Production Deployment (Post-Panel)

- MCP Server deployed to PCell OpenShift
- Agents configured with MCP connector URLs
- Full end-to-end Genesis tool calling

---

## Configuration Updates

**Update Log:**
- 2026-07-08: Initial approved configuration
- All agents: Ultra-550b selected for consistency and capacity
- RAG: Tool Mode selected for Gap Coverage & Determination
- Memory Banks: Removed in favor of detailed instructions
- Spot Check Agent: Removed from MVP scope

**Version Control:**
All configuration changes tracked in Git with agent-specific commits.
