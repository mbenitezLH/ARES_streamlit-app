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

**MVP Architecture: 4 Genesis Agents + 2 Python Scripts**

1. **Ingest** outputs from multiple STIG tools (CKL or CSV formats - NO CKLB in MVP)
2. **Parser Agent** (Genesis) - Normalize both tool outputs to common Finding schema via MCP tools (parse_ckl, parse_csv)
3. **Gap Identifier** (Python script) - Deterministic logic identifies ALL Not_Reviewed findings (one tool OR both tools)
4. **Gap Coverage Agent** (Genesis) - Validate ALL Not_Reviewed findings via Tool RAG + CLI validation
5. **Comparison** (Python script) - Compare all sources (Tool1 + Tool2 + Gap Coverage) → categorize agreements and disagreements
6. **Determination Agent** (Genesis) - Resolve ALL disagreements via Tool RAG + CLI validation (Tool1 vs Tool2, Tool1 vs Gap Coverage, Tool2 vs Gap Coverage, 3-way conflicts)
7. **Reporting Agent** (Genesis) - Generate comprehensive reports: reconciled CKL, metrics, POA&M comments, recommendations, root cause analysis
8. **Manual Review Queue** (Streamlit UI) - Flag findings where confidence < 80% for human review

**Post-MVP (Future):**
- **Spot Check Agent** (Genesis) - Triple-check CAT I findings for extra validation
- **Fixing Agent** (Genesis) - Generate remediation scripts
- Additional enhancement agents (see Phase 3 below)

**Key Logic**: If all tools + agent agree on a CAT I finding, no manual review needed. If ANY disagreement or uncertainty exists (especially CAT I), flag for human validation.

### Key Innovations

**1. CLI Access for Autonomous Validation**
- Agents don't just compare reports - they SSH to target systems and run actual validation commands
- Determine ground truth by executing STIG Check Text commands
- No other AI STIG solution has this capability

**2. Multi-Command Verification Strategy**
- Agents run additional verification commands when confidence < 80%
- Example: grep → cat (if ambiguous) → stat (for permissions)
- Goal: Achieve 80%+ confidence before flagging for human review
- Only escalate to humans after exhausting verification options

**3. Tool RAG Mode**
- Gap Coverage and Determination agents query Genesis RAG for STIG Check Text
- Agents control when to query (by vuln_id) rather than passive RAG
- Ensures agents always reference official STIG validation procedures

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
- Parse outputs (CKL and CSV formats - NO CKLB in MVP)
- Detect disagreements automatically (rule-by-rule comparison)
- Prioritize by severity (CAT I > CAT II > CAT III)
- SSH into target VM (RHEL8-STIG-Lab) via Fabric
- Run read-only validation commands with security controls
- Interpret output with Genesis LLM agents
- Generate reconciled findings report
- Fill "Not Reviewed" gaps where possible

**Demo Scope**: Single RHEL8-STIG-Lab VM (366 STIG rules) accessed via SSH (VirtualBox on Roman's computer). Using existing scan outputs from both PreSTIGe and evaluate-STIG (CKL and CSV formats only - CKLB is future enhancement).

**Windows 11 Support**: Architecture designed for Windows 11 (262 STIG rules), shown in presentation as future add-on to demonstrate tool-agnostic/modular design. NOT implementing for competition due to tight timeline.

**Success Metric**: Reduce 3-4 hour manual process to <30 minutes with high accuracy

### Phase 2: Main Stretch Goal
**POA&M Comment Drafting**
- For each Open finding, generate contextual POA&M comment
- Explain why it's a finding
- Propose remediation steps
- Format for STIG Viewer or EMASS export

### Phase 3: Bonus/Future Features (Post-MVP Roadmap)

These are **not** implementation priorities for the MVP deadline, but demonstrate growth potential and modularity:

**Format & Tool Support:**
- **CKLB Parser**: Binary CKL format support (would need separate parser from CKL XML)
- **OpenSCAP Integration**: Add OpenSCAP ARF XML parser as third data source for triangulation (if 2 of 3 tools agree, high confidence)
- **Nessus Parser**: .nessus XML format support
- **Custom JSON Parsers**: Support for custom scanner outputs
- **Windows STIG Support**: Extend to Windows systems (architecture already designed for this)
- **Other OS/Software Support**: Extend beyond RHEL 8 and Windows to other platforms

**Additional Agent Capabilities:**
- **Spot Check Agent**: Triple-validates CAT I findings before final output
- **Fixing Agent**: Generates remediation scripts for Open findings
- **Compliance Tracking Agent**: Tracks findings over time, identifies trends
- **Pattern Learning**: Track tool accuracy over time, learn policy-only vs technical checks, build confidence models
- **STIG Explainer Chatbot**: Answer questions about rules, explain Check Text in plain language, suggest remediation
- **STIG Version Migration Detector**: Flag changes between STIG releases, generate migration impact reports

**Fleet & Enterprise Features:**
- **Fleet-Level Intelligence**: Aggregate findings across 50+ systems, identify systemic issues, prioritize remediation
- **STIG-to-SPA Risk Mapper**: Map STIG findings to System Protection Analysis (SPA) risk items (CTTrans-specific)
- **Multi-System Parallel Processing**: Validate multiple systems concurrently
- **Distributed CLI Execution**: Scale to hundreds of systems
- **Automated Scheduling**: Periodic STIG validation runs
- **Fleet Intelligence**: Learn from previous validations across systems

**Evaluation Criteria**: Assess during development if any features are quick wins (e.g., OpenSCAP parser might be easy with modular design)

---

## 3.5. Detailed Agent & Component Specifications

**Note**: These are technical specifications for each component. See Section 7 (Timeline) for initial task assignments. Team picks up work collaboratively based on dependencies.

---

### Agent Specifications

#### 1. Parser Agent (Genesis - Priority 3) ✅ Prompt and MCP Complete
**Purpose**: Read scan outputs via MCP server, normalize to common Finding schema

**Input Source**: User uploads via Streamlit UI
- Tool 1 scan file (CKL or CSV format ONLY - e.g., PreSTIGe output: `prestige-scan.ckl`)
- Tool 2 scan file (CKL or CSV format ONLY - e.g., evaluate-STIG output: `evaluate-stig-scan.csv`)
- **NO CKLB support in MVP** - CKLB is a future enhancement requiring separate parser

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

**MCP Tools Used:**
- `parse_ckl(filepath)` - CKL XML format ONLY (NOT CKLB)
- `parse_csv(filepath)` - CSV format

**Tool Selection Logic:**
- Check file extension (.ckl → parse_ckl, .csv → parse_csv)
- Return error if unsupported format (.cklb, .json, etc.)

**Testing**:
- Use actual RHEL 8 scan files from both tools (CKL or CSV format)
- Verify: All 366 rule IDs extracted correctly
- Verify: No duplicate rule IDs, correct severity mapping, status values normalized
- Verify: CKLB files are rejected with clear error message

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
- System prompt: Located in `genesis_agents/parser_agent_prompt.txt`
- MCP tools registered: `parse_ckl` (CKL XML only), `parse_csv` (CSV)
- Output format: Structured JSON with tool1_findings and tool2_findings arrays
- Agent Design: Simple tool-calling, low reasoning (fast, deterministic)

**Key Design Decisions:**
- Format-based, not tool-specific: Works with ANY tool that outputs CKL or CSV
- NO CKLB support: Would require separate binary parser, deferred to future
- Keep tool findings separate: Don't merge or compare in this agent

#### 2. Gap Identifier (Python Script - Priority 2B) ✅ Complete

**ARCHITECTURE DECISION:** This is a Python script, NOT a Genesis agent. Pure deterministic logic for speed and testability.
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
3. Identify ALL Not_Reviewed cases:
   - Tool 1 reviewed, Tool 2 did NOT review (tool2_only gaps)
   - Tool 2 reviewed, Tool 1 did NOT review (tool1_only gaps)
   - BOTH tools have "Not_Reviewed" status (neither_tool gaps)
   - ONE tool has "Not_Reviewed" status, other has verdict (partial gaps)
4. Return list of ALL gap findings with metadata

**CRITICAL CLARIFICATION:** Gaps include ANY finding with "Not_Reviewed" status, not just where both tools missed it.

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

#### 3. Gap Coverage Agent (Genesis - Priority 4) ✅ Prompt Complete
**Purpose**: Validate ALL Not_Reviewed findings via Tool RAG + CLI validation

**ARCHITECTURE DECISION:** Validates ALL "Not_Reviewed" status findings, including:
- Findings where only Tool 1 didn't review (Tool 2 has a verdict)
- Findings where only Tool 2 didn't review (Tool 1 has a verdict)
- Findings where BOTH tools didn't review (neither has a verdict)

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

**RAG Metadata Available per Rule** (743 KB Markdown, 366 rules):
- **Group ID (Vuln ID):** V-230221 (primary identifier)
- **Rule ID:** SV-230221r1017040_rule
- **STIG ID:** RHEL-08-010000
- **Severity:** CAT I/II/III (higher severity = higher confidence required)
- **Rule Title:** Brief description
- **Discussion:** **CRITICAL** - Detailed context, rationale, what the rule protects against
- **Check Text:** **CRITICAL** - Validation commands to execute
- **Fix Text:** **WARNING** - Remediation commands (NEVER execute, reference only for expected state)
- **CCI:** Control Correlation Identifiers

**What It Does** (Tool RAG Mode + Multi-Command Verification):
1. For each gap finding:
   - Query Genesis RAG with vuln_id: "What is the Check Text for V-230225?"
   - **Receives:** Check Text + Discussion + Rule Title + Severity + Fix Text + all metadata
   - Read **Discussion** to understand rule context and expected system state
   - Extract validation command from **Check Text**
2. Execute command via **execute_command MCP tool** (wraps cli_executor Python module):
   - MCP tool: `execute_command(cmd, rule_id, use_sudo=False)`
   - Returns: `{output, exit_code, error, duration_ms}`
3. Interpret output to determine preliminary verdict
4. **If confidence < 80%:** Use metadata for deeper reasoning
   - Re-read **Discussion** for additional context
   - Review **Fix Text** (NEVER execute) to understand expected configuration
   - Craft additional validation commands based on Discussion insights
   - Execute additional commands: grep → cat (if ambiguous) → stat (for permissions)
   - Synthesize evidence from multiple commands
   - Re-evaluate confidence
5. Only flag for human review if STILL uncertain after multiple attempts
6. Assign final confidence score (CAT I findings may require >90%)

**CRITICAL RULES:**
- **NEVER execute commands from Fix Text** - Fix Text is for remediation only, not validation
- Use **Discussion** field for deeper reasoning when confidence <80%
- Higher **Severity** (CAT I) may require >90% confidence before assigning Pass/Fail

**Multi-Command Strategy Examples:**
- Config check: grep → cat | grep -v "^#" → cat (full file)
- Permission check: ls -l → stat → getfacl
- Service check: systemctl status → systemctl is-active → ps aux | grep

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
- System prompt: Located in `genesis_agents/gap_coverage_agent_prompt.txt`
- RAG mode: **Tool RAG** (agent-controlled queries, not passive RAG)
- Query format: Agent queries by vuln_id (e.g., "V-230225 Check Text")
- Function calling: `execute_command(command, rule_id, use_sudo)`
- Multi-command verification: Run additional commands when confidence < 80%
- Confidence threshold: <80% → try more commands, only flag if still uncertain

**Key Design Decisions:**
- Tool RAG mode gives agent control over when to query
- Multi-command strategy reduces false flags to humans
- Agents MUST exhaust verification before escalating

---

#### 4. Comparison (Python Script - Priority 5) ✅ Skeleton Complete

**ARCHITECTURE DECISION:** This is a Python script, NOT a Genesis agent. Pure deterministic logic for speed and testability.

**Purpose**: Compare findings from Tool 1 + Tool 2 + Gap Coverage results → categorize agreements and disagreements

**Location**: `genesis_integration/comparison_script.py`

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

**What It Does** (Pure Python, no LLM):
1. Merge all findings by `rule_id`: Tool1 + Tool2 + Gap Coverage
2. For each rule (366 total RHEL 8 rules), identify status:
   - **Agreement**: All sources have same status → Agreement
   - **Disagreement - 2-way**: Tool1 ≠ Tool2 → FLAG for Determination
   - **Disagreement - 2-way**: Tool1 ≠ Gap Coverage → FLAG for Determination
   - **Disagreement - 2-way**: Tool2 ≠ Gap Coverage → FLAG for Determination
   - **Disagreement - 3-way**: Tool1 ≠ Tool2 ≠ Gap Coverage → FLAG for Determination
3. Normalize status values (case-insensitive comparison)
4. Prioritize disagreements by severity: CAT I > CAT II > CAT III

**CRITICAL:** Comparison identifies ALL types of conflicts, not just Tool1 vs Tool2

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

**Why a Python script?**
- **Deterministic logic**: Set comparison and status matching is not an LLM task
- **Fast**: Runs instantly, no API calls
- **Testable**: Easy to unit test with known inputs/outputs
- **Reliable**: No LLM unpredictability

---

#### 5. Determination Agent (Genesis - Priority 6) ✅ Prompt Complete
**Purpose**: Resolve **ALL** disagreements via Tool RAG + CLI validation to determine ground truth

**ARCHITECTURE DECISION:** Compares ALL sources including:
- Tool1 vs Tool2 disagreements
- Tool1 vs Gap Coverage disagreements
- Tool2 vs Gap Coverage disagreements  
- Three-way conflicts (Tool1 vs Tool2 vs Gap Coverage all different)

**This is the FINAL ground truth determination** - no further validation after this agent.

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
- Has access to Genesis RAG (STIG XML knowledge base - 743 KB Markdown, 366 rules)

**RAG Metadata Available per Rule** (same as Gap Coverage Agent):
- **Group ID (Vuln ID), Rule ID, STIG ID:** Identifiers
- **Severity:** CAT I/II/III (higher severity = higher confidence required)
- **Rule Title:** Brief description
- **Discussion:** **CRITICAL** - Detailed context, rationale, rule intent, expected system state
- **Check Text:** **CRITICAL** - Validation commands to determine ground truth
- **Fix Text:** **WARNING** - Remediation commands (NEVER execute, reference only for expected state)
- **CCI:** Control Correlation Identifiers

**What It Does** (Tool RAG Mode + Multi-Command Verification):
1. For each disagreement:
   - Query Genesis RAG by vuln_id: "What is the Check Text for V-230221?"
   - **Receives:** Check Text + Discussion + Rule Title + Severity + Fix Text + all metadata
   - Read **Discussion** to understand rule context and which scanner might be correct
   - Extract validation command from **Check Text**
2. Execute command via **execute_command MCP tool** (wraps cli_executor Python module):
   - MCP tool: `execute_command(cmd, rule_id, use_sudo=False)`
   - Returns: `{output, exit_code, error, duration_ms}`
3. Interpret output to determine preliminary ARES verdict
4. **If confidence < 80%:** Use metadata for deeper reasoning
   - Re-read **Discussion** for additional context on rule intent
   - Review **Fix Text** (NEVER execute) to understand expected configuration
   - Craft additional validation commands based on Discussion insights
   - Execute additional commands: grep → cat (broader context) → sshd -T (effective config)
   - Synthesize evidence from multiple commands to achieve certainty
   - Re-evaluate confidence
5. Determine final ARES verdict: "Open" or "NotAFinding"
6. **Compare ARES verdict to ALL sources:**
   - Tool1 correct? Tool2 correct? Gap Coverage correct?
   - Identify error types: false positive (said Open when NotAFinding), false negative (said NotAFinding when Open)
7. Only flag for human review if STILL uncertain after exhaustive verification (CAT I may require >90% confidence)

**CRITICAL RULES:**
- **NEVER execute commands from Fix Text** - Fix Text is for remediation only, not validation
- Use **Discussion** field for deeper reasoning when confidence <80%
- Higher **Severity** (CAT I) may require >90% confidence before final determination

**Multi-Command Strategy Examples:**
- SSH config disagreement: grep → cat | grep -E "(Permit|Allow)" → sshd -T | grep
- Permission disagreement: ls -l → stat -c "%a %U:%G" → getfacl
- Service disagreement: systemctl status → systemctl is-enabled → firewall-cmd --state

**Output Format**: Resolved disagreements with ARES verdict and source analysis
```json
[
  {
    "vuln_id": "V-230221",
    "tool1_status": "Open",
    "tool2_status": "NotAFinding",
    "gap_coverage_status": null,
    "ares_verdict": "Open",
    "evidence": "Executed 3 commands: grep, cat, sshd -T. All confirm PermitRootLogin yes.",
    "confidence_score": 95,
    "tool1_correct": true,
    "tool2_correct": false,
    "tool2_error_type": "false_negative",
    "commands_executed": ["grep PermitRootLogin /etc/ssh/sshd_config", "sshd -T | grep PermitRootLogin"],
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

#### 6. Spot Check Agent (Genesis - **FUTURE FEATURE** - NOT IN MVP)
**Purpose**: Triple-check CAT I findings or unclear findings that need further investigation before human review

**Note**: This is **NOT** in MVP scope. Determination Agent already handles all disagreements. Spot Check is a future enhancement to add extra validation layer for critical findings.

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

#### 7. Reporting Agent (Genesis - Priority 8) ✅ Prompt Complete
**Purpose**: Generate comprehensive reconciliation reports including CKL, metrics, POA&M comments, recommendations, root cause analysis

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
1. Compile final findings list:
   - Agreements → Keep tool status (both agreed)
   - Gap Coverage → Use ARES verdict (validated via CLI)
   - Determination → Use ARES verdict (resolved disagreements)
2. Calculate comprehensive metrics:
   - Total findings, status breakdown (Open, NotAFinding, etc.)
   - Confidence distribution (High ≥80%, Medium 60-79%, Low <60%)
   - Tool accuracy (% correct for each tool)
3. Generate human review queue:
   - Flag ALL findings with confidence < 80%
   - Flag ALL CAT I Open findings
   - Sort by priority (Critical > High > Medium)
4. Generate recommendations for remediation:
   - Extract from STIG Fix Text
   - Actionable steps to close each Open finding
   - Estimate effort (Low/Medium/High)
5. Generate POA&M comments:
   - Professional compliance-oriented language
   - Weakness description, risk, remediation plan, milestones
   - Ready for EMASS or STIG Viewer export
6. Root cause analysis:
   - Which types of checks caused most disagreements?
   - Tool accuracy comparison
   - Common failure modes
   - Insights for improving future scans
7. Generate reconciled CKL file:
   - Call **generate_ckl MCP tool** (wraps CKL generator Python module)
   - MCP tool: `generate_ckl(findings, metadata)`
   - Returns: `{success, ckl_content, filepath, finding_count}`
   - STIG Viewer compatible XML
   - Include ARES evidence in comments
8. Prepare visualization data:
   - Charts for Streamlit dashboard
   - Status breakdown, severity breakdown, tool comparison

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
- System prompt: Located in `genesis_agents/reporting_agent_prompt.txt`
- MCP tools: `generate_ckl(findings, metadata)` - v1.1.0, to be added once Panel access granted
- Fallback: Agent formats CKL XML directly if MCP tool not available
- Output: Comprehensive report package with CKL file, metrics, recommendations, POA&M, root cause analysis

**Key Design Decisions:**
- POA&M comments are stretch goal but built into agent capability
- Root cause analysis helps identify systemic tool issues
- Recommendations make findings actionable for remediation teams

---

### Python Component Specifications

#### 8. MCP Server (Python - Priority 1) ✅ DEPLOYED v1.3.0
**Purpose**: Parse CKL and CSV scan outputs with file-based architecture (NO CKLB in MVP)

**Location**: `mcp_server/`
**Deployment**: PCell OpenShift (Knative Service)
**Status**: Operational - Genesis auto-discovery working
**URL**: https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com

**What it provides**:
```python
# mcp_server/server.py
from mcp.server import Server

server = Server("ares-mcp-server")

@server.tool()
def parse_ckl(filepath: str) -> dict:
    """Parse CKL XML file (from any STIG tool)
    
    Supported: PreSTIGe .ckl, evaluate-STIG .ckl, SCC .ckl, STIG Viewer .ckl
    NOT supported: CKLB (binary format - future enhancement)
    """
    # Parse CKL XML, extract findings
    return {"success": True, "findings": [...], "count": 366}

@server.tool()
def parse_csv(filepath: str) -> dict:
    """Parse CSV file (from any STIG tool)"""
    # Parse CSV, extract findings
    return {"success": True, "findings": [...], "count": 320}

@server.tool()
def execute_command(command: str, rule_id: str, use_sudo: bool = False) -> dict:
    """Execute command on target system via CLI executor"""
    # Call CLI executor, return output
    return {"output": "...", "exit_code": 0, "error": null}

@server.tool()
def generate_ckl(findings: list, metadata: dict) -> dict:
    """Generate STIG Viewer-compatible CKL XML file"""
    # Generate CKL XML from reconciled findings
    return {"success": True, "filepath": "...", "finding_count": 366}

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

**Roman**: MCP Server ✅ COMPLETE
- `mcp_server/parsers/ckl_parser.py` - Parse CKL XML (NOT CKLB)
- `mcp_server/parsers/csv_parser.py` - Parse evaluate-STIG CSV
- `mcp_server/server.py` - MCP server with parse_ckl, parse_csv tools
- Container built and in GitLab registry
- ⚠️ Waiting on Panel access for PCell deployment

**Matthew & Miguel**: CLI Executor ✅ COMPLETE → Streamlit UI 🚧 IN PROGRESS
- `cli_executor/fabric_client.py` - SSH wrapper with comprehensive error handling
- `security/audit_logger.py` - Command audit logging with timestamps
- `cli_executor/executor.py` - Main execution interface
- 1,126 passing unit tests
- Tested with rhel8-stig-lab VM
- **Now working on:** Streamlit UI for workflow orchestration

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
8. Reporting Agent
9. Streamlit UI (MVP) - 🚧 IN PROGRESS
10. **Note:** Spot Check Agent moved to POST-MVP (future enhancement)

**Optional** (Days 12-14):
11. Human Review Interface
12. Advanced Security
13. Genesis RAG Setup (parallel work)
14. Testing Suite (continuous)

**Next Developer Available**: After completing initial task, pick up next priority item from list. Team collaborates and helps each other as needed.

### Demo Preparation (Days 15-16)

**Day 15: Record Demo Video** (All team)
- **PRE-RECORDED VIDEO** (decided - no live SSH risk during presentation)
- Record 5-7 minute demo showing:
  1. Streamlit UI walkthrough
  2. Upload existing scan files (PreSTIGe CKL + evaluate-STIG CSV from RHEL8-STIG-Lab)
  3. Agent workflow execution in real-time
  4. SSH commands executing on VirtualBox VM
  5. Results dashboard: 72 disagreements resolved, 46 gaps filled
  6. Export reconciled CKL file
- Record multiple takes, select best one
- Backup: Screenshots in case video playback fails
- Prepare slide deck (5-7 slides):
  - Problem: 72 disagreements, 3-4 hours manual work
  - Solution: ARES architecture (4 Genesis agents + 2 Python scripts + MCP + CLI + Streamlit)
  - Demo: **[PLAY PRE-RECORDED VIDEO]**
  - Results: Metrics (accuracy, time, cost savings)
  - Future: CKLB parser, Windows STIG, OpenSCAP integration, Spot Check agent, Fixing agent, Fleet intelligence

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
   - Use existing PreSTIGe CKL and evaluate-STIG CSV outputs (NO CKLB - future enhancement)
2. **File Format Support (MVP)**: CKL and CSV ONLY
   - CKLB requires separate binary parser → Deferred to post-MVP
3. **Agent Count (MVP)**: 4 Genesis Agents + 2 Python Scripts
   - Genesis: Parser, Gap Coverage, Determination, Reporting
   - Python: Gap Identifier, Comparison
4. **Gap Coverage Scope**: Validates ALL "Not_Reviewed" findings
   - Includes: Tool1 only, Tool2 only, OR both tools "Not_Reviewed"
   - NOT just gaps where both tools missed (common misconception)
5. **Determination Scope**: Resolves ALL disagreements
   - Tool1 vs Tool2 disagreements
   - Tool1 vs Gap Coverage disagreements
   - Tool2 vs Gap Coverage disagreements
   - Three-way conflicts (all three sources different)
6. **Multi-Command Verification**: Agents run additional commands when confidence < 80%
   - Example: grep → cat → stat (for permissions)
   - Goal: Achieve 80%+ confidence before flagging for human review
7. **Tool RAG Mode**: Gap Coverage and Determination agents
   - Agent-controlled queries (not passive RAG)
   - Query by vuln_id for STIG Check Text
8. **Spot Check Agent**: **OUT OF MVP SCOPE** - Future enhancement
   - Determination already handles all disagreements
   - Spot Check adds redundant validation layer

**Development** ✓:
9. **Testing approach**: Write tests as we build - have AI generate tests, team verifies they work
10. **Repository**: LM internal GitLab - "ARES - AI Intern Challenge" project
11. **AI assistance**: Team uses mix of different AI tools (Windsurf, Copilot, Claude, etc.)
12. **Genesis RAG setup**: Whoever is available handles STIG XML upload when any agent needs RAG access
13. **Agent Prompts**: Ultra-detailed custom instructions (no Memory Banks)
    - Clean formatting (no ===== separators)
    - Step-by-step process instructions
    - Comprehensive examples and edge cases
14. **Comparison as Python Script**: Deterministic logic, not Genesis agent
15. **Gap Identifier as Python Script**: Deterministic set operations, not Genesis agent

**Competition Prep**:
8. **Demo format**: **PRE-RECORDED VIDEO** (no live SSH demo risk)
9. **Presentation roles**: TBD closer to submission date
10. **NGG system count**: Still awaiting from manager for final ROI metrics in presentation

---

## Next Steps - Current Status (July 8, 2026 - Day 6)

### ✅ COMPLETED (Days 1-6)

1. **GitLab repository set up** - LM internal GitLab: "ARES - AI Intern Challenge" project ✓
2. **MCP Server built** - parse_ckl, parse_csv tools complete, container in GitLab registry ✓
3. **CLI Executor complete** - Matthew & Miguel: Fabric SSH client, 1,126 passing tests ✓
4. **Gap Identifier script complete** - Deterministic gap detection logic ✓
5. **All agent prompts finalized** - Parser, Gap Coverage, Determination, Reporting (ultra-detailed) ✓
6. **Comparison script skeleton** - Structure with TODOs for implementation ✓
7. **Documentation complete** - Architecture, MCP tools spec, agent configurations ✓

### ✅ RESOLVED: MCP Server Successfully Deployed (July 9, 2026)

**Resolution:** Panel group access granted July 8, MCP server v1.2.0 deployed July 9, v1.3.0 deployed July 13

**What's now operational:**
- ✅ MCP server v1.3.0 deployed to PCell OpenShift (Knative Service) - Revision 00013
- ✅ File-based architecture: Tools write files + return metadata only (avoids LLM truncation)
- ✅ Dual endpoints: /mcp (Genesis agents) + /api (Streamlit file downloads + uploads)
- ✅ Genesis auto-discovery confirmed working (logs show `ListToolsRequest` processing)
- ✅ Parser tools accessible: `parse_ckl`, `parse_csv`
- ✅ REST API endpoints:
  - POST /api/upload - Upload CKL/CSV files from Streamlit to /tmp/data/input/
  - GET /api/files/{filename} - Download parsed JSON files
  - GET /api/health - Health check
- ✅ Service URL: https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com
- ✅ Complete workflow tested: Upload (2MB CKL) → Parse (366 findings) → Download → Gap Identifier validated
- ✅ FastMCP architecture with `.http_app()` method (proper ASGI app)

**Current MCP Tool Status:**

**Parser Agent:** ✅ READY
- Tools: `parse_ckl`, `parse_csv` (v1.3.0 - DEPLOYED and operational)
- Architecture: File-based - writes to /data/output/, returns metadata only
- Status: Genesis connector catalog shows both tools
- Purpose: Normalize CKL XML and CSV scan files to common Finding schema

**Gap Coverage Agent:** ⏳ PLANNED for v2.0.0 (this week)
- Tool: `execute_command` (to be added)
- Purpose: Execute STIG validation commands via SSH (wraps cli_executor Python module)
- Current: Using Python function calling until MCP tool added

**Determination Agent:** ⏳ PLANNED for v2.0.0 (this week)
- Tool: `execute_command` (to be added)
- Purpose: Execute STIG validation commands via SSH (wraps cli_executor Python module)
- Current: Using Python function calling until MCP tool added

**Reporting Agent:** ⏳ PLANNED for v2.0.0 (this week)
- Tool: `generate_ckl` (to be added)
- Purpose: Generate STIG Viewer-compatible CKL XML from reconciled findings
- Current: Agent formats CKL XML directly (viable approach)

**Next Steps:**
1. Test parser tools with Genesis agents
2. Add `execute_command` and `generate_ckl` tools to MCP server (v2.0.0)
3. Upload RHEL 8 STIG XML to Genesis RAG
4. Create Genesis agents in Genesis UI
5. End-to-end integration testing

### 🚧 IN PROGRESS (Days 6-8)

**Matthew & Miguel:** Streamlit UI (Priority 9)
- Workflow orchestration dashboard
- Tab structure: Upload → Progress → Results
- File upload handlers for CKL and CSV
- Progress indicators for each agent
- Results visualization with metrics
- Human review queue interface
- Export buttons for reconciled CKL

**Roman:** Preparing for MCP deployment + Genesis RAG
- Monitor Panel access approval status
- Convert RHEL 8 STIG XML to Markdown for Genesis RAG upload (script ready: `scripts/convert_stig_to_markdown.py`)
- Plan Genesis agent creation in Genesis UI once Panel access granted
- Document integration testing procedures

### ⏳ UPCOMING (Days 7-10)

**Priority order:**
1. **Genesis RAG Upload** - Convert and upload RHEL 8 STIG XML → Markdown to Genesis vector DB
2. **Genesis Agent Creation** - Create 4 agents in Genesis UI with finalized prompts
3. **MCP Server v1.1.0** - Add execute_command and generate_ckl tools (once Panel access granted)
4. **Comparison Script Implementation** - Fill in TODOs from skeleton
5. **Streamlit Integration** - Wire up Genesis agent API calls
6. **Integration Testing** - End-to-end workflow with live CLI execution
7. **Demo Video Recording** - Pre-recorded demo showing full workflow

### Week 2 Critical Path (July 9-16)

**Days 7-8** (July 9-10):
- ✅ Get Panel access (unblock MCP deployment)
- Deploy MCP server to PCell OpenShift
- Upload STIG XML to Genesis RAG
- Create 4 Genesis agents in Genesis UI
- Complete Streamlit UI

**Days 9-10** (July 11-12):
- Add execute_command and generate_ckl to MCP server
- Integration testing with live agents + CLI
- Fix bugs, refine agent behavior
- Complete Comparison script implementation

**Days 11-12** (July 15-16):
- Record demo video (pre-recorded, no live SSH risk)
- Prepare presentation slides
- Final testing and polish
- Submit to competition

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
**Last Updated**: July 15, 2026 (6:45 PM)  
**Status**: Active Development - Day 13 (1 day remaining)  
**Competition**: LM AI Intern Challenge 2026  
**Submission Deadline**: July 16, 2026 (End of Day)

**Current Progress:**
- ✅ **Parser Agent + Gap Identifier: COMPLETE AND WORKING IN PRODUCTION!**
  - ✅ MCP server v1.3.0 deployed to PCell OpenShift
  - ✅ Genesis Parser Agent calling parse_ckl and parse_csv reliably
  - ✅ All file type combinations supported (CKL+CKL, CSV+CSV, CKL+CSV, CSV+CKL)
  - ✅ Dynamic timeouts (180s for CKL, 120s for CSV)
  - ✅ Explicit tool calling reduces 400 errors
  - ✅ Streamlit UI with comprehensive logging
  - ✅ LLM responses displayed in logs
  - ✅ Download links for parsed files
  - ✅ Gap Identifier integrated and showing detailed analysis
  - ✅ Standardized restart method (restart.ps1) for testing
  - ✅ CLI executor complete (1,126 passing tests)
  - ✅ All agent prompts finalized
- ⏳ **Next**: Gap Coverage Agent, Comparison Script, Determination Agent, Reporting Agent
- ⏳ Remaining: Genesis RAG upload, execute_command/generate_ckl tools (v2.0.0), integration testing, demo recording

**Related Documents**:
- `ARES-PROJECT-CONTEXT.md` - Complete implementation guide (2,500+ lines)
- This document (`team-design-doc.md`) - High-level design and strategy

**Project Repository**: ARES - AI Intern Challenge (LM internal GitLab)
**Communication**: Teams chat (existing channel)
