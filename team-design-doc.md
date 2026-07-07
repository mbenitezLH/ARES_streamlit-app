# ARES: Automated Reconciliation and Evidence for STIGs
## Multi-Tool STIG Validation Orchestrator - Team Design Document

**Project Start**: July 2, 2026 (End of Day)  
**Project Due**: July 16, 2026 (End of Day)  
**Total Time**: 14 calendar days (10 working days - Roman may work on this outside of work hours)
**Status**: Active Development - RHEL 8 Focus  
**Urgency**: CRITICAL - Aggressive timeline requires AI-assisted rapid development

---

## Table of Contents
1. [Problem Statement](#problem)
2. [Solution Concept](#solution)
3. [Core Features & Priorities](#features)
4. [Architecture Options](#architecture)
5. [Technology Stack](#tech-stack)
6. [Competition Strategy](#competition)
7. [Timeline & Milestones](#timeline)
8. [Security & Risk Management](#security)
9. [Open Questions for Team Discussion](#questions)

---

<a name="problem"></a>
## 1. Problem Statement

### The Issue
During STIG compliance validation on NGG systems, I used two automated scanners (PreSTIGe and evaluate-STIG) and found:
- **72 disagreements between the two tools** (11.5% of all checks)
- **46 combined "Not Reviewed" gaps** (checks neither tool automated)
- **3-4 hours manual reconciliation per system** (SSHing in, running commands, comparing outputs)
- Both tools had **CAT I false negatives** (critical security issues missed)

### Why This Matters
- Programs at LM can have hundreds to thousands of systems to validate
- Manual reconciliation requires full team of cyber engineers working daily
- Neither tool exports POA&M comments (manual drafting required)
- Multiple STIG tools are required (government mandate + defense-in-depth), but they conflict
- **628 total STIG rules analyzed** (262 Windows 11 + 366 RHEL 8) - PreSTIGe 98.4% coverage, evaluate-STIG 94.3%
- **Each disagreement requires manual CLI validation**

### Cyber Engineer Impact
**Per System:**
- Manual reconciliation: 3-4+ hours per system
- With agent: <30 minutes per system
- **Time savings: 2.5-3.5+ hours per system**

**Program Scale (e.g., NGG with 50+ systems):**
- Current: 150-200+ hours reconciliation per cycle (4-5 weeks of full-time work)
- With ARES: 25-50 hours (includes human review)
- **Saves 100-150+ hours per validation cycle**
- **Equivalent to 2.5-4 full-time cyber engineers** freed up for other tasks
- **Annual cost savings: $142K-217K+** (assumes 2-3 validation cycles/year)
- *Note: Exact NGG system count pending for final presentation metrics*

---

<a name="solution"></a>
## 2. Solution Concept

### What We're Building
**ARES (Automated Reconciliation and Evidence for STIGs)**: An AI agent system that reconciles outputs from multiple STIG scanners via autonomous CLI validation.

Not another scanner - it's a **meta-validator** that sits above all scanners.

### How It Works (High-Level)
1. **Ingest** outputs from multiple STIG tools (CSV, CKL, XML formats)
2. **Parser Agent** (Genesis) - Normalize both tool outputs to common Finding schema via MCP server
3. **Gap Identifier** (Python script) - Deterministic logic identifies findings reviewed by only one tool
4. **Gap Coverage Agent** (Genesis) - Validate identified gaps via CLI validation (fills gaps with actual verdicts)
5. **Comparison Agent** (Genesis) - Compare ALL outputs: Tool 1 + Tool 2 + Gap Coverage results → categorize agreements, disagreements
6. **Determination Agent** (Genesis) - For ALL disagreements (regardless of severity), SSH to RHEL8-STIG-Lab and run validation commands to determine ground truth
7. **Spot Check Agent** (**OPTIONAL**) (Genesis) - Triple-check CAT I or unclear findings before human review (least important, consider skipping if time is tight)
8. **Reporting Agent** (Genesis) - Generate reconciled findings with evidence and confidence scores
9. **Manual Review Queue** (Streamlit UI) - Flag any findings where confidence < 100% for human review
10. **Draft** POA&M comments for Open findings (stretch goal)

**Key Logic**: If all tools + agent agree on a CAT I finding, no manual review needed. If ANY disagreement or uncertainty exists (especially CAT I), flag for human validation.

### Key Innovation
**CLI access for autonomous validation** - Agent doesn't just compare reports, it runs actual validation commands on the target system to determine ground truth. No other AI STIG solution does this.

### Design Principles
**1. Tool-Agnostic and Modular Architecture**
- Works with ANY STIG scanner output (not hardcoded to specific tools)
- Parsers are plug-and-play modules (easy to add new tools)
- Currently focused on PreSTIGe + evaluate-STIG (we have data/experience)
- Designed to support OpenSCAP, SCAP Workbench, SCC, or any future tool
- Each parser implements a common interface (Rule ID, Status, Severity, Finding Details)
- Adding a new tool = write one new parser module, zero changes to core logic

**2. Security-First with Human Oversight**
- Read-only access controls (OS-level permissions, limited user accounts)
- Clear prompting (agents instructed to CHECK ONLY, never fix)
- Audit logging (every command execution logged with timestamp, system, rule)
- Confidence scoring (agent flags uncertainty for human review)
- Human-in-the-loop for low confidence findings (<100% certainty)
- Optional command blacklist (block destructive commands if read-only controls aren't sufficient)

---

<a name="features"></a>
## 3. Core Features & Priorities

### Phase 1: Core Project (Must-Have) - RHEL 8 Integration
**Multi-Tool Orchestrator + Gap Completion**
- **Target OS**: RHEL 8 (366 STIG rules, 72 known disagreements from validation data)
- **Tools**: PreSTIGe and evaluate-STIG (full integration, tool-agnostic design)
- Parse outputs (CKL, CKLB, CSV formats)
- Detect disagreements automatically (rule-by-rule comparison)
- Prioritize by severity (CAT I > CAT II > CAT III)
- SSH into target VM (RHEL8-STIG-Lab) via Fabric
- Run read-only validation commands with security controls
- Interpret output with Genesis LLM agents
- Generate reconciled findings report
- Fill "Not Reviewed" gaps where possible

**Demo Scope**: Single RHEL8-STIG-Lab VM (366 STIG rules) accessed via SSH (VirtualBox on Roman's computer). Using existing scan outputs from both PreSTIGe and evaluate-STIG (both tools can generate CKL, CKLB, and CSV formats).

**Windows 11 Support**: Architecture designed for Windows 11 (262 STIG rules), shown in presentation as future add-on to demonstrate tool-agnostic/modular design. NOT implementing for competition due to tight timeline.

**Success Metric**: Reduce 3-4 hour manual process to <30 minutes with high accuracy

### Phase 2: Main Stretch Goal
**POA&M Comment Drafting**
- For each Open finding, generate contextual POA&M comment
- Explain why it's a finding
- Propose remediation steps
- Format for STIG Viewer or EMASS export

### Phase 3: Bonus/Future Features (Presentation Material)
These are **not** implementation priorities for the 17-day timeline, but good to mention as future roadmap:

- **Pattern Learning**: Track tool accuracy over time, learn policy-only vs technical checks, build confidence models
- **STIG Explainer Chatbot**: Answer questions about rules, explain Check Text in plain language, suggest remediation
- **STIG Version Migration Detector**: Flag changes between STIG releases, generate migration impact reports
- **Fleet-Level Intelligence**: Aggregate findings across 50+ systems, identify systemic issues, prioritize remediation
- **STIG-to-SPA Risk Mapper**: Map STIG findings to System Protection Analysis (SPA) risk items (CTTrans-specific)
- **OpenSCAP Integration**: Add OpenSCAP ARF XML parser as third data source for triangulation (if 2 of 3 tools agree, high confidence)

**Evaluation Criteria**: Assess during development if any bonus features are quick wins (e.g., OpenSCAP parser might be easy if we have modular design)

---

## 3.5. Detailed Agent & Component Specifications

**Note**: These are technical specifications for each component. See Section 7 (Timeline) for initial task assignments. Team picks up work collaboratively based on dependencies.

---

### Agent Specifications

#### 1. Parser Agent (Genesis - Priority 2B) ✅ MCP Server Complete
**Purpose**: Read scan outputs via MCP server, normalize to common Finding schema

**Input Source**: User uploads via Streamlit UI
- Tool 1 scan file (CKL, CKLB, or CSV format - e.g., PreSTIGe output: `prestige-scan.ckl`)
- Tool 2 scan file (CKL, CKLB, or CSV format - e.g., evaluate-STIG output: `evaluate-stig-scan.csv`)

**How It Ingests Data**:
- Streamlit UI sends file paths to Genesis Parser Agent
- Parser Agent calls MCP tools: `parse_ckl(filepath)` or `parse_csv(filepath)`
- MCP server returns normalized JSON array of Finding objects

**What it does**:
1. Calls MCP tool: `parse_ckl()` or `parse_csv()` based on file format → gets list of findings from tool 1
2. Calls MCP tool: `parse_ckl()` or `parse_csv()` based on file format → gets list of findings from tool 2
3. Normalizes to common schema:
   ```json
   {
     "rule_id": "V-230221",
     "severity": "CAT I",
     "status": "Open" | "NotAFinding" | "Not_Reviewed",
     "finding_details": "text from tool",
     "tool_source": "PreSTIGe" | "evaluate-STIG"
   }
   ```
4. Returns: Combined list of all findings from both tools

**Outputs**:
- JSON array of normalized findings (pass to next agent)
- Count: 366 total RHEL 8 rules, some have findings from both tools, some only one

**Testing**:
- Use actual RHEL 8 scan files from both tools (either CKL, CKLB, or CSV format)
- Verify: All 366 rule IDs extracted correctly
- Verify: No duplicate rule IDs, correct severity mapping, status values normalized

**Output Format**: JSON array of Finding objects (see `mcp_server/example_parser_output.json`)
```json
{
  "tool1_findings": [{"vuln_id": "V-230221", "status": "Open", ...}],
  "tool2_findings": [{"vuln_id": "V-230221", "status": "NotAFinding", ...}]
}
```

**Where Output Goes**:
- Saved to Streamlit session state: `st.session_state.parsed_findings`
- Displayed in Streamlit UI: "Parser Agent complete: 294 findings from Tool 1, 320 findings from Tool 2"
- Passed to Gap Coverage Agent (next step)

**Genesis Agent Setup**:
- System prompt: "You are a parser agent. Call MCP tools to read scan files. Normalize to JSON schema. Never invent data."
- MCP tools registered: `parse_ckl`, `parse_csv` (both work with any STIG tool output)
- Output format: Structured JSON

#### 2. Gap Identifier (Python Script - Priority 2B) ✅ Complete
**Purpose**: Deterministic identification of findings reviewed by only one tool

**Location**: `genesis_integration/gap_identifier.py`

**Input Source**: Parser Agent output (from `st.session_state.parsed_findings`)

**What It Receives**:
```python
{
  "tool1_findings": [{"vuln_id": "V-230221", ...}, ...],
  "tool2_findings": [{"vuln_id": "V-230221", ...}, ...]
}
```

**How It Works** (Pure Python logic, no LLM):
1. Extract set of vuln_ids from Tool 1 findings
2. Extract set of vuln_ids from Tool 2 findings
3. Identify gaps:
   - `tool1_only = tool1_ids - tool2_ids` (findings Tool 1 reviewed, Tool 2 didn't)
   - `tool2_only = tool2_ids - tool1_ids` (findings Tool 2 reviewed, Tool 1 didn't)
   - Also check for "Not_Reviewed" status in common findings
4. Return list of gap findings with metadata

**Output Format**: List of identified gaps
```json
[
  {
    "vuln_id": "V-230225",
    "rule_id": "SV-230225r627750_rule",
    "reviewed_by": "tool1_only",
    "tool1_finding": {...},
    "requires_validation": true,
    "reason": "Tool 2 did not review this check"
  },
  {
    "vuln_id": "V-230226",
    "rule_id": "SV-230226r627750_rule",
    "reviewed_by": "tool2_only",
    "tool2_finding": {...},
    "requires_validation": true,
    "reason": "Tool 1 did not review this check"
  }
]
```

**Where Output Goes**:
- Saved to `st.session_state.identified_gaps`
- Displayed in Streamlit: "Gap Identifier: 46 gaps identified (22 from Tool 1 only, 24 from Tool 2 only)"
- Passed to Gap Coverage Agent (next step)

**Why a separate script?**
- **Clean separation**: Deterministic logic (set comparison) vs LLM reasoning (CLI validation)
- **Easy to test**: No LLM unpredictability, just pure Python
- **Fast execution**: Runs instantly, no API calls
- **Gap Coverage Agent stays focused**: Only does CLI validation (its core purpose)

---

#### 3. Gap Coverage Agent (Genesis - Priority 4) ✅ CLI Executor Complete
**Purpose**: Validate identified gaps via CLI validation - fill gaps with actual verdicts

**Input Source**: Gap Identifier output (from `st.session_state.identified_gaps`)

**What It Receives**: List of gaps identified by gap_identifier.py
```json
[
  {
    "vuln_id": "V-230225",
    "rule_id": "SV-230225r627750_rule",
    "reviewed_by": "tool1_only",
    "requires_validation": true
  }
]
```

**How It Ingests Data**:
- Streamlit passes identified gaps to Genesis Gap Coverage Agent
- Agent processes each gap one at a time

**What It Does**:
1. For each gap finding:
   - Query Genesis RAG: "What is Check Text for rule V-230225?"
   - Extract validation command from Check Text (e.g., `grep PermitRootLogin /etc/ssh/sshd_config`)
2. Call Python CLI wrapper: `execute_command(cmd, system="rhel8-stig-lab")`
3. Interpret command output to determine status: Open, NotAFinding, or Not_Applicable
4. Assign confidence score based on output clarity (clear output = high confidence)

**Output Format**: JSON array of newly-reviewed findings
```json
[
  {
    "vuln_id": "V-230225",
    "status": "NotAFinding",
    "finding_details": "Command output: PermitRootLogin no",
    "confidence_score": 95,
    "validation_source": "gap_coverage_agent"
  }
]
```

**Where Output Goes**:
- Merged into `st.session_state.all_findings` (combined with tool1 + tool2 findings)
- Displayed in Streamlit: "Gap Coverage complete: 46 gaps filled, 43 high confidence, 3 flagged for review"
- Passed to Comparison Agent (next step)

**Testing**:
- Start with 5-10 known gaps
- Verify: Correct command extraction from Check Text
- Verify: SSH execution works, results interpreted correctly
- Compare against manual ground truth

**Genesis Agent Setup**:
- System prompt: "Extract validation command from STIG Check Text. Call Python function to execute. Interpret results. Be conservative - flag uncertainty."
- RAG queries: "Find Check Text for V-230225"
- Function calling: `execute_command(cmd, use_sudo)`
- Confidence threshold: <80% → flag for human review

---

#### 4. Comparison Agent (Genesis - Priority 5)
**Purpose**: Compare findings from Tool 1 + Tool 2 + Gap Coverage results → categorize agreements and disagreements

**Input Source**: 
- Parser Agent output: `st.session_state.parsed_findings`
- Gap Coverage Agent output: `st.session_state.gap_coverage_results`

**What It Receives**: All findings from all sources (366 total rules)
- Tool 1 findings (e.g., 294 reviewed by PreSTIGe)
- Tool 2 findings (e.g., 320 reviewed by evaluate-STIG)
- Gap Coverage findings (e.g., 46 newly validated)

**How It Ingests Data**:
- Streamlit merges all findings: `all_findings = merge_findings(tool1, tool2, gap_coverage)`
- Genesis Comparison Agent receives combined dataset grouped by `rule_id`

**What It Does**:
1. Group all findings by `rule_id` (366 total RHEL 8 rules)
2. For each rule, compare statuses:
   - **Agreement**: Tool 1 says "Open", Tool 2 says "Open" → Both agree, no action needed
   - **Agreement**: Tool 1 says "NotAFinding", Tool 2 says "NotAFinding" → Both agree, no action needed
   - **Disagreement**: Tool 1 says "Open", Tool 2 says "NotAFinding" → FLAG for Determination Agent
   - **Disagreement**: Any mismatch in status → FLAG for Determination Agent
3. Include Gap Coverage results as trusted verdicts (already CLI-validated)
4. Prioritize disagreements by severity: CAT I > CAT II > CAT III

**Output Format**: Categorized findings
```json
{
  "agreements": [
    {"vuln_id": "V-230222", "status": "NotAFinding", "confidence": "high", "source": "both_tools_agree"}
  ],
  "disagreements": [
    {"vuln_id": "V-230221", "tool1_status": "Open", "tool2_status": "NotAFinding", "severity": "high"}
  ],
  "summary": {"total": 366, "agreements": 294, "disagreements": 72, "gap_coverage_filled": 46}
}
```

**Where Output Goes**:
- Disagreements → Saved to `st.session_state.disagreement_queue` → Passed to Determination Agent
- Agreements → Saved to `st.session_state.final_findings` (no further validation needed)
- Displayed in Streamlit: "Comparison complete: 294 agreements, 72 disagreements require determination"

**Testing**:
- Use validation data to confirm 72 known disagreements are detected
- Verify correct prioritization (CAT I first)
- Check: No false disagreements (e.g., "Open" vs "open" should match via normalization)

**Genesis Agent Setup**:
- System prompt: "Compare tool findings from all sources. Flag disagreements. Prioritize by severity. Output JSON."
- Logic: Exact status string matching (case-insensitive)

---

#### 5. Determination Agent (Genesis - Priority 6)
**Purpose**: Resolve **ALL** disagreements (regardless of severity: CAT I, II, III) by running CLI validation to determine ground truth

**Input Source**: Comparison Agent output (`st.session_state.disagreement_queue`)

**What It Receives**: Disagreements only (~72 findings)
```json
[
  {
    "vuln_id": "V-230221",
    "rule_id": "SV-230221r627750_rule",
    "tool1_status": "Open",
    "tool2_status": "NotAFinding",
    "severity": "high"
  }
]
```

**How It Ingests Data**:
- Streamlit passes disagreement queue to Genesis Determination Agent
- Agent processes each disagreement one at a time
- Has access to Genesis RAG (STIG XML knowledge base)

**What it does**:
1. For each disagreement:
   - Query RAG: "What is the Check Text for rule V-230221?"
   - Understand requirement: "PermitRootLogin must be set to no"
2. Extract validation command (same logic as Gap Coverage)
3. Call Python wrapper to execute via Fabric SSH
4. Interpret output to determine ground truth:
   - If output clearly shows "Open" → ARES verdict: "Open"
   - If output clearly shows "NotAFinding" → ARES verdict: "NotAFinding"
   - If unclear → Flag for human review with explanation
5. Compare ARES verdict to tool verdicts:
   - "PreSTIGe was correct, evaluate-STIG was false negative"
   - "evaluate-STIG was correct, PreSTIGe was false positive"

**What It Does**:
1. Query Genesis RAG: "What is Check Text for rule V-230221?"
2. Extract validation command (same logic as Gap Coverage Agent)
3. Call Python CLI wrapper: `execute_command(cmd, system="rhel8-stig-lab")`
4. Interpret output to determine ground truth
5. Assign confidence score

**Output Format**: Resolved disagreements with ARES verdict
```json
[
  {
    "vuln_id": "V-230221",
    "tool1_status": "Open",
    "tool2_status": "NotAFinding",
    "ares_verdict": "NotAFinding",
    "evidence": "Command output: yum check-update returned 0 packages",
    "confidence_score": 95,
    "command_executed": "yum check-update",
    "validation_source": "determination_agent"
  }
]
```

**Where Output Goes**:
- High confidence (≥90%) → Saved to `st.session_state.final_findings` (auto-resolved)
- Low confidence (<90%) → Saved to `st.session_state.review_queue` (human review required)
- Displayed in Streamlit: "Determination complete: 68 auto-resolved, 4 flagged for human review"
- Passed to Reporting Agent (next step)

**Testing**:
- Use 10-20 known disagreements with manual ground truth
- Verify: ARES matches manual validation results
- Target: >90% accuracy vs manual

**Genesis Agent Setup**:
- System prompt: "Resolve disagreement via CLI validation. Query RAG for requirement. Extract command. Execute. Determine ground truth. Compare to tool verdicts."
- RAG queries: Check Text lookup
- Function calling: `execute_command(cmd, use_sudo)`

---

#### 6. Spot Check Agent (Genesis - Priority 7 - **OPTIONAL**)
**Purpose**: Triple-check CAT I findings or unclear findings that need further investigation before human review

**Note**: This is the **least important agent**. Consider skipping if timeline is tight. Determination Agent already handles all disagreements.

**Inputs**:
- All CAT I findings from Comparison Agent (both agreements and disagreements)
- Access to Genesis RAG

**What it does**:
1. Filter for severity == "CAT I"
2. For each CAT I finding (regardless of tool agreement):
   - Query RAG for Check Text
   - Extract validation command
   - Execute via CLI
   - Verify finding is correct
3. If tools said "NotAFinding" but CLI shows "Open" → Critical false negative, high priority flag
4. If tools said "Open" and CLI confirms → Good, no change

**Outputs**:
- Spot check results: "Validated 48 CAT I findings, 2 false negatives detected"
- Flagged critical issues for immediate attention

**Testing**:
- Focus on CAT I findings from validation data
- Verify: No critical false negatives missed

**Genesis Agent Setup**:
- System prompt: "Validate all CAT I findings via CLI. Triple-check critical security issues. Flag any false negatives immediately."
- Simpler than Determination (no disagreement resolution, just validation)

---

#### 7. Reporting Agent (Genesis - Priority 8)
**Purpose**: Generate final reconciled output and summary metrics

**Input Source**: All agent outputs combined in Streamlit
- Agreements from Comparison Agent: `st.session_state.final_findings` (auto-accepted)
- Gap Coverage results: `st.session_state.gap_coverage_results` (newly reviewed findings)
- Determination results: `st.session_state.final_findings` (resolved disagreements)
- Human review queue: `st.session_state.review_queue` (low-confidence findings)

**What It Receives**: Complete dataset of all 366 RHEL 8 rules
```json
{
  "agreements": 294,
  "gap_coverage": 46,
  "determination_resolved": 68,
  "human_review_required": 4,
  "total": 366
}
```

**How It Ingests Data**:
- Streamlit merges all results into unified dataset
- Genesis Reporting Agent receives: `{"all_findings": [...], "metadata": {...}}`

**What it does**:
1. Combine all findings into final reconciled list:
   - Disagreements → use ARES verdict (from Determination Agent)
   - Agreements → keep tool status (both tools matched)
   - Gaps → use Gap Coverage status (newly validated)
   - Low confidence → include in human review queue with flagging
2. Generate summary metrics:
   - Total findings: 366 rules
   - Disagreements resolved: 72
   - Gap coverage: 46 newly reviewed
   - Human review required: 4 low-confidence items
   - Time saved: "Completed in 18 minutes (manual: 3-4 hours)"
3. Generate export files:
   - Reconciled CKL (for STIG Viewer import)
   - CSV report (for spreadsheet analysis)
   - JSON (for API/automation)

**Output Format**: Final reconciled findings + exports
```json
{
  "reconciled_findings": [{"vuln_id": "V-230221", "final_status": "Open", "source": "ares_determination", ...}],
  "summary": {"total": 366, "high_confidence": 362, "review_required": 4},
  "exports": {
    "ckl_path": "output/reconciled_findings.ckl",
    "csv_path": "output/reconciled_findings.csv"
  }
}
```

**Where Output Goes**:
- Displayed in Streamlit: Final dashboard with metrics, charts, and export buttons
- CKL file saved: User can download and open in STIG Viewer
- CSV file saved: User can import to spreadsheet for further analysis
- Human review queue: Displays 4 flagged items with "Review" button for each

**Testing**:
- Verify: All 366 rules accounted for
- Verify: Export formats are valid (CKL opens in STIG Viewer)

**Genesis Agent Setup**:
- System prompt: "Compile final results. Generate metrics. Export in multiple formats."

---

### Python Component Specifications

#### 7. MCP Server (Python - Priority 1)
**Purpose**: Parse CKL/CKLB/CSV scan outputs

**What to build**:
```python
# mcp_server/stig_parsers.py
from mcp.server import Server
import xml.etree.ElementTree as ET
import csv

server = Server("stig-parser-mcp")

@server.tool()
def parse_ckl(filepath: str) -> list[dict]:
    """Parse CKL/CKLB file (from any STIG tool), return list of findings"""
    # Parse XML, extract:
    # - Rule ID (STIG_DATA with VULN_ATTRIBUTE="Rule_ID")
    # - Status (STATUS element)
    # - Severity (STIG_DATA with VULN_ATTRIBUTE="Severity")
    # - Finding Details (FINDING_DETAILS element)
    findings = []
    tree = ET.parse(filepath)
    # ... XML parsing logic
    return findings

@server.tool()
def parse_csv(filepath: str) -> list[dict]:
    """Parse CSV file (from any STIG tool), return list of findings"""
    findings = []
    with open(filepath) as f:
        reader = csv.DictReader(f)
        for row in reader:
            findings.append({
                "rule_id": row["Rule_ID"],
                "status": row["Status"],
                "severity": row["Severity"],
                "finding_details": row.get("Details", "")
            })
    return findings
```

**Testing**:
- Use actual RHEL 8 scan files
- Verify: All fields extracted correctly
- Register with Genesis, test tool calling

#### 8. Streamlit UI (Python - Priority 9)
**Purpose**: Full workflow orchestration and visualization

**What to build**:
- Main dashboard with 6-step workflow visualization
- Live command execution window
- Disagreement queue table
- Human review interface
- Results dashboard with export buttons

**Key Streamlit patterns**:
```python
import streamlit as st

# Workflow status
with st.status("Running Parser Agent...") as status:
    findings = call_parser_agent()
    status.update(label="Parser complete!", state="complete")

# Live CLI execution
st.code(f"$ ssh stig-checker@rhel8 '{command}'", language="bash")
st.text(stdout)

# Disagreement table
st.dataframe(disagreements)

# Human review
if finding["confidence"] < 80:
    decision = st.radio("Approve ARES verdict?", ["Yes", "No", "Override"])
```

---

<a name="architecture"></a>
## 4. Architecture

### Competition Requirement
Per LM AI Intern Challenge rules: All agents must be built in Genesis. We satisfy this with a hybrid approach:
- **Genesis agents**: All LLM reasoning (parsing, analysis, command extraction, interpretation, reporting)
- **Python wrapper**: CLI execution, security controls, workflow orchestration
- **Custom UI**: Streamlit visualization

This is approved by competition organizers.

### Team Decision: Option A (Genesis-First) with Modular Python Structure
**Development Order**: Build Genesis agents first, then Python wrapper
**Genesis agents (built in GUI):**
1. **Parser Agent** - Normalize tool outputs (CSV/CKL/XML) to common schema
2. **Gap Coverage Agent** - Review "Not Reviewed" items, extract validation commands, execute via Python wrapper
3. **Comparison Agent** - Compare all tool outputs + Gap Agent results, identify disagreements
4. **Determination Agent** - For ALL disagreements (any severity), extract commands, validate via CLI, determine ground truth
5. **Spot Check Agent** (**OPTIONAL**) - Triple-check CAT I or unclear findings (least important, skip if time is tight)
6. **Reporting Agent** - Generate reconciled findings, confidence scores, flag items for manual review

**Python wrapper (modular structure):**
- Genesis API client (call agents in sequence)
- Fabric SSH execution library (RHEL 8 connections with read-only user accounts)
- Audit logging (track all command executions)
- Streamlit UI (workflow visualization)

### Optional: Modular Python Directory Structure
If time permits, organize Python code with this structure to demonstrate tool-agnostic design:
```
ares/
├── genesis_integration/
│   └── api_client.py          # Genesis API wrapper
├── parsers/                   # Tool-agnostic parser modules
│   ├── base_parser.py         # Abstract interface
│   ├── ckl_parser.py          # CKL/CKLB XML (any tool)
│   ├── csv_parser.py          # CSV format (any tool)
│   └── openscap_parser.py     # OpenSCAP ARF XML (future add-on)
├── cli_executor/
│   ├── fabric_client.py       # Fabric SSH wrapper (RHEL 8)
│   ├── winrm_client.py        # WinRM wrapper (Windows 11 - future)
│   └── executor.py            # Command execution handler
├── security/
│   ├── audit_logger.py        # Audit trail (all command logs)
│   └── access_control.py      # Optional: command blacklist if needed
└── ui/                        # Streamlit UI
```

This structure shows Windows 11 and OpenSCAP support is designed-in for future expansion.

---

<a name="tech-stack"></a>
## 5. Technology Stack

### Locked In
- **Platform**: Genesis (competition requirement)
  - Genesis agents built in GUI
  - Genesis LLM models (SOTA models - AI Barrier exemption pending approval)
  - Genesis Vector DB for STIG content
- **Backend Language**: Python 3.10+
- **Parsing**: Standard Python libraries (xml.etree, csv, pandas)

### CLI Execution Library (Team Decision)
**Chosen**: **Fabric** for SSH (RHEL 8)

**Why Fabric:**
- Built-in `sudo()` support (essential for many STIG checks like `sudo systemctl status`, `sudo auditctl -l`)
- Simpler API with unified response objects (`result.stdout`, `result.stderr`, `result.exited`, `result.failed`)
- Better for AI agents - less boilerplate code, cleaner error handling
- Built on Paramiko but higher-level

**Future**: pywinrm for Windows 11 support (if implemented)

### Frontend: Streamlit UI (Core Feature - Replaces Navigator)
**Status**: **APPROVED** to replace Navigator with custom Streamlit UI

**Why This is Critical**:
- Navigator is single-agent chatbot interface (not suitable for multi-agent workflow)
- ARES requires **full workflow orchestration** across 6 agents working in sequence
- Streamlit provides seamless end-to-end experience (not just agent chat)
- This is a **core feature**, not optional - required for demo

**What Streamlit UI Will Do**:
1. **Workflow Orchestration Dashboard**
   - Shows all 6 agents (Parser → Gap Coverage → Comparison → Determination → Spot Check → Reporting)
   - Real-time status: "Parser Agent: Processing..." → "Parser Agent: Complete (366 findings extracted)"
   - Progress bars for each agent phase
   
2. **Live CLI Execution Display**
   - Shows SSH commands being executed: `ssh stig-checker@rhel8-stig-lab "sudo systemctl status sshd"`
   - Real-time stdout/stderr output in terminal-style view
   - Exit codes and timestamps
   - This is the "wow" moment for demo
   
3. **Disagreement Queue**
   - Table showing 72 disagreements: Rule ID, PreSTIGe Status, evaluate-STIG Status, Severity
   - Click a row → See determination in progress → Watch CLI validation → See final verdict
   
4. **Human Review Queue**
   - Findings flagged by agents (confidence <80%)
   - "Agent isn't sure about V-230221, needs human review"
   - Human can approve/override agent decision
   
5. **Results Dashboard**
   - Final reconciled findings table
   - Accuracy metrics: "Validated 72 disagreements, 68 matched manual ground truth (94.4%)"
   - Time saved: "Completed in 18 minutes (manual would take 3-4 hours)"
   - Export options: Download reconciled CKL, CSV, POA&M draft

**Why Streamlit (Not React/Flask)**:
- Python-native (team has Python skills, no JS required)
- Fast prototyping (17-day timeline)
- Built-in components: st.progress(), st.status(), st.dataframe(), st.code()
- Perfect for agent workflows: st.chat_message(), st.spinner()
- Can call Genesis agents via API while showing real-time updates

**Streamlit Development** (Priority 9):
- Not just a UI - it's the **orchestration layer** that calls agents in sequence
- Replaces need for complex workflow engine
- Makes multi-agent system accessible to non-technical users

### Data Handling Strategy (Uses Both Genesis Core Features)

**Competition Requirement**: Expected to use Genesis RAG and/or MCP tools

**Our Approach**: Use **BOTH** - each for what it does best

#### Genesis RAG: STIG XML Knowledge Base
**What it handles**: RHEL 8 STIG XML (U_RHEL_8_STIG_V2R2_Manual-xccdf.xml)
**Why RAG is perfect for this**:
- STIG XML contains unstructured text: Check Text, Fix Text, Discussion, descriptions
- Agents need semantic understanding: "What does this rule actually require?"
- RAG excels at: "Find me the Check Text for rule V-230221" or "What are all the SSH-related CAT I requirements?"
- Static content (doesn't change during demo)

**How it's used**:
- Upload STIG XML to Genesis vector DB during setup (Priority 12 - can be done in parallel)
- Gap Coverage Agent queries RAG: "For rule V-230221 that shows 'Not Reviewed', what commands should I run?"
- Determination Agent queries RAG: "What is the requirement for this disagreement?"
- Spot Check Agent queries RAG: "What are all CAT I rules?"

#### MCP Server: Scan Output Parsing
**What it handles**: CKL/CKLB/CSV files from ANY STIG scanner (PreSTIGe, evaluate-STIG, OpenSCAP, etc.)
**Why MCP is perfect for this**:
- CKL/CKLB/CSV are structured tabular data with fixed schemas
- RAG doesn't work well for: "Parse this table and extract Rule_ID=V-230221, Status=Open, Finding_Details=..."
- Need precise extraction: Rule IDs, statuses (Open/NotAFinding/Not_Reviewed), Finding Details, Severity
- Dynamic data (changes per system being scanned)

**How it's used**:
- Build custom MCP server with format-based tools:
  - `parse_ckl(filepath)` → returns list of findings (works for any tool's CKL/CKLB output)
  - `parse_csv(filepath)` → returns list of findings (works for any tool's CSV output)
  - `get_finding_by_rule_id(rule_id, tool_source)` → returns specific finding
- Parser Agent calls MCP tools: "Read scan file, extract all findings" (tool-agnostic)
- Comparison Agent calls MCP tools: "Get finding for V-230221 from both tool sources"

#### Why Not RAG for CKL/CKLB/CSV?
- RAG uses semantic embeddings (good for "find similar text")
- Scan outputs need exact structured extraction: "Status field for Rule V-230221 = 'Open'"
- RAG might hallucinate or miss fields; MCP guarantees precision
- CKL/CKLB XML structure is deeply nested (STIG > Rule > Vuln > Status), MCP handles this cleanly

#### Why Not MCP for STIG XML?
- STIG XML Check Text is paragraphs of instructions, not structured data
- Agents need to understand intent: "This rule wants me to check if PermitRootLogin is set to no"
- RAG semantic search is perfect for this use case
- MCP would require complex text parsing logic; RAG does it natively

#### Implementation Details

**Genesis RAG Setup** (Priority 12 - can be done in parallel) ✓:
- **Ownership**: Whoever is available when any agent needs RAG access
- Steps:
  1. Download RHEL 8 STIG XML from DISA STIGs
  2. Upload to Genesis vector DB (check model's file type support - if XML not supported, convert to TXT/PDF)
  3. Test queries: "Find Check Text for V-230221", verify accurate retrieval
  4. Document query patterns for each agent

**MCP Server Development** (Priority 1 - Critical path):
1. Create Python MCP server using `mcp` library
2. Implement tools:
   - `parse_prestige_ckl`: Read CKLB, return JSON list of findings
   - `parse_evaluatestig_csv`: Read CSV, return JSON list of findings
   - `get_finding`: Query specific rule ID from parsed data
3. Genesis agents register MCP server and call tools
4. Test with actual RHEL 8 scan files

**File Conversions** (if needed):
- If Genesis RAG doesn't accept XML: Convert STIG XML → Markdown/TXT with sections preserved
- CKL/CKLB stay as-is (MCP parses them directly)
- CSV stays as-is (MCP parses directly)

**Model Considerations**:
- Check which Genesis LLM models support XML in RAG (likely all do)
- Ensure MCP tool calling is supported by chosen model
- Test early (Day 1-2) to avoid surprises

---

<a name="competition"></a>
## 6. Competition Strategy

### Judging Criteria (from requirements)
1. **Value Proposition** (40%): Does it solve a real problem? Business impact?
2. **Technical Maturity** (30%): Does it work? Is it production-ready?
3. **Creativity & Ingenuity** (30%): Is it novel? Differentiated?

### Our Strengths
- **Value Proposition**: Real problem with documented evidence (72 disagreements, 3-4+ hours manual work), measurable ROI ($142K-217K+/year for NGG's 50+ systems), scales to entire DoD (millions saved annually)
- **Technical Maturity**: Proven approach (validated manually first), competition-compliant architecture (Genesis + Python wrapper approved), concrete demo with real RHEL 8 validation data
- **Creativity & Ingenuity**: CLI access is the differentiator (no other AI STIG tool autonomously validates), tool-agnostic meta-validator (augments government tools, doesn't replace), evidence-based validation

### How to Win
1. **Pre-recorded demo is critical** ✓ - Show SSH execution to real VM in polished video (the "wow" moment without live demo risk)
2. **Tell the authentic story** - "I spent 3-4 hours doing this manually on RHEL8-STIG-Lab. Here's the real data. Now watch the agent do it in minutes."
3. **Emphasize government alignment** - Works WITH OpenSCAP/SCAP tools, doesn't compete
4. **Show security rigor** - Read-only access controls, audit logging, human-in-the-loop
5. **Quantify business impact** - Show scaling table (10-500 systems = 0.5-41 engineers freed up), await exact NGG system count from manager

### Demo Script (10 minutes)
**Minutes 0-2**: Problem setup (RHEL 8 validation data from RHEL8-STIG-Lab VM, 72 disagreements highlighted)  
**Minutes 2-4**: ARES solution architecture (Genesis agents + MCP + Fabric SSH + Streamlit)  
**Minutes 4-9**: Pre-recorded demo execution (ARES validates disagreements via SSH to VirtualBox VM on Roman's computer, show real-time CLI execution, 72 disagreements resolved + 46 gaps filled)  
**Minutes 9-10**: Results (time savings, accuracy, Windows 11/OpenSCAP as future add-ons to demonstrate modularity, scaling potential for NGG program)

---

<a name="timeline"></a>
## 7. Timeline & Milestones

### Timeline Overview
**14 calendar days total** (July 2 EOD → July 16 EOD)  
**10 working days** (weekdays only for most team members)
- **Phase 1 (July 3-5)**: Critical path - MCP server, CLI executor, Parser agent
- **Phase 2 (July 8-10)**: Core agents + integration
- **Phase 3 (July 11-12)**: UI + end-to-end testing
- **Phase 4 (July 15-16)**: Demo polish + submission

**Development Approach**: Collaborative, dependency-driven task pickup. Team members assist each other as needed rather than strict role assignments.

### Initial Task Assignments (Starting July 2 EOD)

**Roman**: MCP Server(s)
- `mcp_server/parsers/ckl_parser.py` - Parse PreSTIGe CKLB/CKL XML
- `mcp_server/parsers/csv_parser.py` - Parse evaluate-STIG CSV
- `mcp_server/server.py` - MCP server with tool registration
- **Critical**: Matthew's Parser Agent depends on this

**Matthew**: Parser Agent (Genesis)
- Build in Genesis GUI
- Calls MCP tools to parse scan outputs
- Normalizes to unified JSON schema
- **Blocked by**: Roman's MCP server

**Miguel**: CLI Executor (Fabric SSH)
- `cli_executor/fabric_client.py` - SSH wrapper with error handling
- `security/audit_logger.py` - Command audit logging
- Test with rhel8-stig-lab
- **Critical**: Determination Agent depends on this

### Priority-Ordered Task List

See ARES-PROJECT-CONTEXT.md Section 2 for complete priority roadmap. Key points:

**Critical Path** (Days 1-5):
1. MCP Server → enables Parser Agent
2. CLI Executor → enables Determination Agent
3. Parser Agent → first Genesis agent

**High Priority** (Days 6-8):
4. Comparison Agent
5. Determination Agent
6. Genesis Integration Client

**Medium Priority** (Days 9-11):
7. Gap Coverage Agent
8. Spot Check Agent (**OPTIONAL** - skip if time is tight)
9. Reporting Agent
10. Streamlit UI (MVP)

**Optional** (Days 12-14):
11. Human Review Interface
12. Advanced Security
13. Genesis RAG Setup (parallel work)
14. Testing Suite (continuous)

**Next Developer Available**: After completing initial task, pick up next priority item from list. Team collaborates and helps each other as needed.

### Demo Preparation (Days 15-16)

**Day 15: Record Demo Video** ✓ (All team)
- **PRE-RECORDED VIDEO** (decided - no live SSH risk during presentation)
- Record 5-7 minute demo showing:
  1. Streamlit UI walkthrough
  2. Upload existing scan files (PreSTIGe CKLB + evaluate-STIG CSV from RHEL8-STIG-Lab)
  3. Agent workflow execution in real-time
  4. SSH commands executing on VirtualBox VM
  5. Results dashboard: 72 disagreements resolved, 46 gaps filled
  6. Export reconciled CKL file
- Record multiple takes, select best one
- Backup: Screenshots in case video playback fails
- Prepare slide deck (5-7 slides):
  - Problem: 72 disagreements, 3-4 hours manual work
  - Solution: ARES architecture (Genesis + MCP + Fabric SSH + Streamlit)
  - Demo: **[PLAY PRE-RECORDED VIDEO]**
  - Results: Metrics (accuracy, time, cost savings)
  - Future: Windows 11, OpenSCAP, POA&M drafting

**Presentation Roles** (TBD closer to submission):
- Video narrator (voice-over or live narration during playback)
- Architecture explainer
- Q&A responder

**Day 16: Final Polish** (All team)
- Edit/polish demo video
- Presentation refinement: Smooth transitions, clear explanations
- Judge Q&A prep: Anticipate questions (security, accuracy, scalability, Genesis integration)
- Update NGG system count in presentation (awaiting from manager)
- Documentation: README, architecture diagram, agent prompt examples
- Cleanup: Remove debug code, add comments, organize repo

**Day 17: Submission** (July 16)
- Submit Genesis agents to "2026 AI Intern Challenge" Organization
- Submit presentation materials + demo video
- Submit GitLab repo: "ARES - AI Intern Challenge" project
- Final team debrief: What went well? What would we do differently?

### Stretch Goals (If Ahead of Schedule)
- POA&M comment drafting (if time permits after Priority 1-9 complete)
- Add POA&M drafting to presentation as future capability

### Future Add-Ons (Presentation Material Only)
- Windows 11 validation via pywinrm (architecture designed-in)
- OpenSCAP integration (third tool triangulation)
- All Phase 3 bonus features (pattern learning, STIG explainer, fleet intelligence, etc.)

---

<a name="security"></a>
## 8. Security & Risk Management

### Security Concerns
**Concern 1: Agent Attempts to Fix (Not Just Check)**
- Risk: Agent tries to remediate findings instead of just reporting them
- Mitigation: Clear prompting ("CHECK ONLY, never fix"), read-only user account, audit logging

**Concern 2: Destructive Commands**
- Risk: Agent accidentally runs rm, del, format, or other destructive operation
- Mitigation: Read-only user account (no write permissions), prompt engineering, optional command blacklist

**Concern 3: Credential Exposure**
- Risk: SSH/WinRM credentials leaked in logs, code, or UI
- Mitigation: Environment variables, encrypted config, audit logs redact credentials

**Concern 4: Unauthorized Privilege Escalation**
- Risk: Agent gains unnecessary root/admin access
- Mitigation: Connect with limited user account, sudo only when STIG check explicitly requires it (e.g., `sudo systemctl status`), no sudo for write operations

**Concern 5: LLM Hallucination**
- Risk: Genesis agent extracts wrong command from STIG Check Text
- Mitigation: Read-only account limits damage, confidence scoring, human review queue for uncertainty

**Concern 6: Network Access**
- Risk: Agent SSHs to wrong system or unauthorized network
- Mitigation: Restrict to lab VMs only (RHEL8-STIG-Lab, Win11-STIG-Lab), no production access

### Protection Mechanisms
**Primary Approach: Read-Only Access + Clear Prompting**

**Layer 1: OS-Level Read-Only Controls (Primary Defense)**
- **Linux**: Connect with non-privileged user account (e.g., `stig-checker` user)
  - No write permissions to system files
  - Read-only access to `/etc`, `/var/log`, etc.
  - Sudo allowed ONLY for read-only commands when STIG requires it (e.g., `sudo systemctl status`)
  - Example: `useradd -m -s /bin/bash stig-checker` (no wheel/sudo group for writes)
- **Windows**: Connect with limited user account
  - Read-only access to registry, file system
  - No Administrator privileges unless specifically required for a check

**Layer 2: Prompt Engineering (Agent Behavior)**
- Genesis agents explicitly instructed:
  - "Your role is to CHECK and REPORT only"
  - "NEVER attempt to fix, remediate, or modify system configuration"
  - "Extract ONLY validation commands from STIG Check Text"
  - "If a finding is Open, report it. Do not attempt to close it."
- System prompt enforces read-only mindset

**Layer 3: Audit Trail**
- Log every command execution attempt
- Timestamp, system, rule ID, command, stdout/stderr, exit code
- Immutable append-only log for security review
- Helps identify if agent ever attempts write operations

**Optional Layer 4: Command Blacklist (If Needed)**
If read-only access controls prove insufficient, add a simple blacklist:
```python
# Blacklist destructive patterns (backup safety)
BLACKLIST = [
    # Destructive file operations
    'rm ', 'del ', 'format', 'dd ', 'mkfs', 'fdisk',
    # Output redirection (could overwrite files)
    '>', '>>', 
    # Windows write commands
    'Set-', 'New-', 'Remove-', 'Write-', 'Clear-',
    # Linux write/modify commands
    'chmod', 'chown', 'systemctl enable', 'systemctl start',
    'systemctl stop', 'systemctl restart', 'systemctl mask',
    # Package management
    'apt install', 'yum install', 'dnf install', 'rpm -i',
    # User/permission changes
    'useradd', 'userdel', 'passwd', 'usermod',
]

# If command contains ANY blacklisted pattern, REJECT it
```

**Why Blacklist Instead of Whitelist:**
- **Blacklist**: Simple to maintain - just block known destructive commands (~20-30 patterns)
- **Whitelist**: Impractical - would need patterns for every STIG check across every system (628+ checks × multiple OSes = hundreds of patterns)
- STIG validation commands vary widely (systemctl, grep, cat, auditctl, sshd -T, etc.)
- Every new STIG version or OS would require whitelist updates
- Blacklist scales: same destructive commands regardless of STIG content
- OS-level read-only permissions are primary defense anyway (blacklist is just backup)

**Why This Approach:**
- OS-level permissions are the strongest defense (primary)
- Prompt engineering guides agent behavior (secondary)
- Blacklist available as simple fallback if needed (tertiary)

### How We'll Explain Security to Judges
**Narrative:**
> "We're not giving the AI free rein on systems. The agent connects with a read-only user account that has no write permissions to system files. It's explicitly instructed to CHECK ONLY, never fix. Think of it like a junior analyst who's only allowed to look and report—they can't accidentally break anything because they don't have permission. Every command is logged for audit. We also flag any findings where the AI isn't 100% confident for human review. This is human-augmentation for validation, not automated remediation."

**Demo Moment:**
- Show agent SSH connection with limited user account (explain read-only permissions)
- Show agent executing safe validation command (systemctl status, cat /etc/ssh/sshd_config) → Success
- Show audit log capturing every command
- Show low-confidence finding → Flagged for human review
- Optional: If time, show that agent can't write files (demonstrates read-only enforcement)

---

<a name="questions"></a>
## 9. Team Decisions & Remaining Open Questions

### Decisions Made ✓
- **Target OS**: RHEL 8 (full implementation)
- **Windows 11**: Architecture designed-in, shown in presentation as future add-on
- **Tools**: PreSTIGe + evaluate-STIG (full integration)
- **CLI Library**: Fabric (built-in sudo, cleaner API)
- **Frontend**: Streamlit (replaces Navigator, core feature)
- **Data Strategy**: Genesis RAG (STIG XML) + MCP Server (scan outputs)
- **Security**: Read-only accounts + prompting (blacklist if needed)
- **Architecture**: Option A with modular Python structure
- **POA&M Drafting**: Stretch goal (add to presentation if not implemented)
- **OpenSCAP**: Presentation material only (demonstrate modularity)
- **All Phase 3 Features**: Presentation material only (show growth potential)

### Initial Task Assignments ✓ (Starting July 2, 2026 EOD)

**Collaborative Development Model**: Team members pick up next priority tasks as they complete current work. Initial assignments below, then flexible based on dependencies.

**Roman**: MCP Server implementation (Priority 1)
- `mcp_server/parsers/ckl_parser.py` - Parse PreSTIGe CKLB/CKL XML
- `mcp_server/parsers/csv_parser.py` - Parse evaluate-STIG CSV  
- `mcp_server/server.py` - MCP server with tool registration
- **Critical**: Matthew's Parser Agent depends on this completing first

**Matthew**: Parser Agent in Genesis GUI (Priority 2B)
- Build Genesis agent that calls MCP tools
- Normalize scan outputs to unified JSON schema
- **Blocked by**: Roman's MCP server must be operational first

**Miguel**: CLI Executor with Fabric SSH (Priority 2A)
- `cli_executor/fabric_client.py` - SSH wrapper with error handling
- `security/audit_logger.py` - Command audit logging
- Test SSH connection to rhel8-stig-lab
- **Critical**: Determination Agent depends on this completing

**After Initial Tasks**: See ARES-PROJECT-CONTEXT.md Section 2 for complete priority-ordered roadmap. Next developers available pick up:
- Priority 3: Comparison Agent
- Priority 4: Determination Agent  
- Priority 5: Genesis Integration Client
- Priority 6-8: Gap Coverage, Spot Check, Reporting Agents
- Priority 9: Streamlit UI (MVP)

**Why Collaborative Approach**: Many components depend on each other. Strict role assignments create bottlenecks. Flexible task pickup keeps everyone productive and enables pair programming on complex items.

### Decisions Made (Previously Open Questions)

**Scope** ✓:
1. **Demo scope**: Single RHEL8-STIG-Lab VM accessed via SSH (VirtualBox on Roman's computer)
   - Use existing PreSTIGe CKLB and evaluate-STIG CSV outputs already collected
2. **Determination Agent**: Handles ALL disagreements regardless of severity (not just CAT I)
3. **Spot Check Agent**: **OPTIONAL/LOW PRIORITY** - Least important agent
   - If implemented: Triple-check CAT I findings OR findings that need further investigation before human review
   - Consider skipping if time is tight

**Development** ✓:
4. **Testing approach**: Write tests as we build - have AI generate tests, team verifies they work
5. **Repository**: LM internal GitLab - "ARES - AI Intern Challenge" project
6. **AI assistance**: Team uses mix of different AI tools (Windsurf, Copilot, Claude, etc.)
7. **Genesis RAG setup**: Whoever is available handles STIG XML upload when any agent needs RAG access

**Competition Prep**:
8. **Demo format**: **PRE-RECORDED VIDEO** (no live SSH demo risk)
9. **Presentation roles**: TBD closer to submission date
10. **NGG system count**: Still awaiting from manager for final ROI metrics in presentation

---

## Next Steps (Starting July 2, 2026 EOD)

### ⚠️ IMMEDIATE ACTIONS (Tonight/Tomorrow Morning)

1. **Set up GitLab repository** ✓ - LM internal GitLab: "ARES - AI Intern Challenge" project. Use Windsurf AI with detailed prompt from ARES-PROJECT-CONTEXT.md
2. **Roman: Start MCP server** - Begin `mcp_server/parsers/ckl_parser.py` implementation  
3. **Miguel: Start CLI executor** - Begin `cli_executor/fabric_client.py` and test SSH to RHEL8-STIG-Lab VM (VirtualBox on Roman's computer)
4. **Matthew: Prepare for Parser Agent** - Review Genesis platform, wait for Roman's MCP server
5. **Create `stig-checker` user** - Run setup script on RHEL8-STIG-Lab for read-only SSH access (if not already configured)

### Week 1 Priorities (July 3-5)

**Focus**: Get critical path working (MCP server, CLI executor, Parser agent)
- Daily async updates in team chat
- Help each other with blockers immediately
- Test each component as it's built (don't wait for integration)
- Upload RHEL 8 STIG XML to Genesis RAG (can be done in parallel)

### Communication Strategy

- **Repository**: LM internal GitLab - "ARES - AI Intern Challenge" project ✓
- **Chat**: Use existing team channel for quick questions
- **Status updates**: End-of-day async updates on progress/blockers
- **Pair programming**: Use screen share when stuck on complex issues
- **Testing**: Write tests as we build - use AI to generate tests, team verifies they work ✓

---

## Appendix: Supporting Data

### Phase 8 Validation Results (Real Data - Training Context)
**Note**: This data is from Roman's evaluate-STIG/PreSTIGe training work. For the competition, **ARES will demo on RHEL 8 only** using existing scan outputs.

- **Systems analyzed during training**: Windows 11 + RHEL 8 VMs
- **Total STIG rules**: 628 (262 Win11 + 366 RHEL8)
- **PreSTIGe coverage**: 98.4% (256 Win11 + 360 RHEL8)
- **evaluate-STIG coverage**: 94.3% (247 Win11 + 345 RHEL8)
- **Disagreements found**: 72 between just TWO tools
- **Manual effort per system**: 3-4 hours to reconcile

**Competition Demo Target**: RHEL8-STIG-Lab VM (366 rules, 72 known disagreements, 46 gaps) accessed via SSH from VirtualBox on Roman's computer

### Tool Comparison (Context)
| Tool | Type | Coverage | Pros | Cons |
|------|------|----------|------|------|
| **PreSTIGe** | LM Enterprise | 98.4% | Best coverage, LM-approved | Not SCAP-validated, no POA&M export |
| **evaluate-STIG** | Community CLI | 94.3% | Open-source, good RHEL support | Gaps, false negatives, not gov-approved |
| **OpenSCAP** | NIST SCAP Standard | ~85-95% | Government-mandated, SCAP-validated | Rigid OVAL logic, gaps, no POA&M narratives |
| **Manual Validation** | Human Analyst | 100% | Ground truth | Doesn't scale, 20-30 hrs/system |
| **ARES** | AI Meta-Validator | 100% (goal) | Autonomous CLI validation, tool-agnostic, augments existing tools | New/unproven, requires trust-building |

### Business Impact Estimate
**Per System**: Manual work (8-14 hrs) vs Agent (<30 min) = **$760-1,330 saved per system**

**Scaling by System Count**:
| Systems | Manual Hours | ARES Hours | Time Saved | Cost Savings | Engineers Freed |
|---------|--------------|------------|------------|--------------|------------------|
| 10 | 80-140 | 5-10 | 75-130 | $28K-49K | 0.5-0.8 FTE |
| 50+ (NGG)* | 400-700+ | 25-50 | 375-650+ | $142K-217K+ | 2.3-4.1 FTE |
| 100 | 800-1,400 | 50-100 | 750-1,300 | $285K-494K | 4.7-8.1 FTE |
| 500 | 4,000-7,000 | 250-500 | 3,750-6,500 | $1.4M-2.5M | 23-41 FTE |

*Exact NGG system count pending for final presentation metrics

**DoD-wide potential**: Hundreds of programs × thousands of systems = millions saved annually, dozens to hundreds of cyber engineers freed up for higher-value work

---

## Contact & Collaboration

**Project**: ARES (Automated Reconciliation and Evidence for STIGs)  
**Team**: Roman Di Domizio, Matthew, Miguel  
**Last Updated**: July 2, 2026 (End of Day)  
**Status**: Active Development - Day 1 (14 days remaining)  
**Competition**: LM AI Intern Challenge 2026  
**Submission Deadline**: July 16, 2026 (End of Day)

**Related Documents**:
- `ARES-PROJECT-CONTEXT.md` - Complete implementation guide (2,500+ lines)
- This document (`team-design-doc.md`) - High-level design and strategy

**Project Repository**: ARES - AI Intern Challenge (LM internal GitLab)
**Communication**: Teams chat (existing channel)
