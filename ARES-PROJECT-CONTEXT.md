# ARES: Automated Reconciliation and Evidence for STIGs
## Complete Implementation Guide & Project Context

**Version**: 2.0  
**Last Updated**: July 2, 2026 (End of Day)  
**Project Status**: Active Development - Day 1 of 14  
**Deadline**: July 16, 2026 (End of Day) - **CRITICAL TIMELINE**  
**Competition**: Lockheed Martin AI Intern Challenge 2026  
**Team**: Roman Di Domizio, Matthew, Miguel  
**Program Context**: NGG (Next Gen OPIR Geosynchronous) Cyber Engineering / CTTrans Extension

---

## Document Purpose

This document serves as the **single source of truth** for the ARES project. It contains:

1. **Complete project context** - Problem statement, background, business case
2. **Detailed architecture** - Every component, how they interact, why design decisions were made
3. **Implementation roadmap** - Priority-ordered task list with dependencies
4. **Technical specifications** - Exact requirements for each agent, parser, and component
5. **Development guidance** - How to build each piece, common pitfalls, testing approaches
6. **AI-assisted development instructions** - How to leverage AI tools to maximize velocity
7. **Security requirements** - Controls, audit logging, risk mitigation
8. **Competition strategy** - How to win, demo script, presentation guidance

**Intended Audience**: 
- Team members (Roman, Matthew, Miguel)
- AI coding assistants (Windsurf, Copilot, Claude, etc.)
- Future maintainers/contributors
- Competition judges (for transparency)

---

## Table of Contents

### Part 1: Project Foundation
1. [Executive Summary](#1-executive-summary)
2. [Critical Timeline & Urgency](#2-critical-timeline-urgency)
3. [Problem Statement & Business Case](#3-problem-statement-business-case)
4. [Solution Overview](#4-solution-overview)
5. [Design Principles](#5-design-principles)

### Part 2: Architecture & Technical Design
6. [System Architecture](#6-system-architecture)
7. [Genesis Agent Specifications](#7-genesis-agent-specifications)
8. [Python Components](#8-python-components)
9. [Data Flow & Integration](#9-data-flow-integration)
10. [Technology Stack Decisions](#10-technology-stack-decisions)

### Part 3: Implementation Roadmap
11. [Priority-Ordered Development Plan](#11-priority-ordered-development-plan)
12. [Initial Task Assignments](#12-initial-task-assignments)
13. [Dependency Graph & Critical Path](#13-dependency-graph-critical-path)
14. [Testing Strategy](#14-testing-strategy)

### Part 4: Detailed Component Guides
15. [MCP Server Implementation Guide](#15-mcp-server-implementation-guide)
16. [CLI Executor (Fabric SSH) Guide](#16-cli-executor-guide)
17. [Parser Agent Guide](#17-parser-agent-guide)
18. [Comparison Agent Guide](#18-comparison-agent-guide)
19. [Determination Agent Guide](#19-determination-agent-guide)
20. [Gap Coverage Agent Guide](#20-gap-coverage-agent-guide)
21. [Spot Check Agent Guide (Optional)](#21-spot-check-agent-guide)
22. [Reporting Agent Guide](#22-reporting-agent-guide)
23. [Streamlit UI Guide](#23-streamlit-ui-guide)
24. [Genesis RAG Setup Guide](#24-genesis-rag-setup-guide)

### Part 5: Security, Operations & Competition
25. [Security Architecture](#25-security-architecture)
26. [Audit Logging Requirements](#26-audit-logging-requirements)
27. [Demo Preparation & Video Recording](#27-demo-preparation-video-recording)
28. [Competition Strategy](#28-competition-strategy)
29. [Presentation Materials](#29-presentation-materials)
30. [Troubleshooting & Common Issues](#30-troubleshooting-common-issues)

### Part 6: Appendices
31. [Validation Data Reference](#31-validation-data-reference)
32. [STIG Background & Context](#32-stig-background-context)
33. [Genesis Platform Usage Tips](#33-genesis-platform-usage-tips)
34. [File Format Specifications](#34-file-format-specifications)
35. [Glossary & Acronyms](#35-glossary-acronyms)

---

# Part 1: Project Foundation

## 1. Executive Summary

### What is ARES?

**ARES (Automated Reconciliation and Evidence for STIGs)** is an AI-powered meta-validation system that reconciles outputs from multiple STIG compliance scanners by autonomously connecting to target systems via SSH and running validation commands to determine ground truth.

**Key Differentiator**: Unlike other AI STIG tools that only analyze reports, ARES **actively validates findings** by executing read-only CLI commands on the actual systems being assessed.

### The Problem We're Solving

During STIG compliance validation on NGG systems at Lockheed Martin, the team encountered:

- **72 disagreements** between PreSTIGe and evaluate-STIG (11.5% of all checks)
- **46 combined gaps** ("Not Reviewed" checks neither tool automated)
- **3-4 hours of manual reconciliation per system** (SSHing, running commands, comparing outputs)
- **Critical security issues missed** (CAT I false negatives in both tools)

**Scaling Problem**: With 50+ NGG systems and similar issues across hundreds of LM programs, this manual work consumes **thousands of engineering hours annually** across the enterprise.

### Our Solution

A **6-agent Genesis system** + **Python execution framework** that:

1. **Ingests** scan outputs (CKL, CKLB, CSV) from any STIG scanner
2. **Compares** findings across all tools, identifies disagreements and gaps
3. **Validates** via SSH to target systems (RHEL8-STIG-Lab for demo)
4. **Resolves** disagreements by running actual validation commands
5. **Reports** reconciled findings with evidence and confidence scores
6. **Flags** uncertain items for human review

**Result**: Reduces 3-4 hour manual process to <30 minutes with high accuracy.

### Business Impact

**Per System** (Conservative):
- Manual: 3-4 hours @ $38/hr (GS-13 equivalent) = **$114-152**
- ARES: 20-30 min + setup = **$20-30**
- **Savings: $84-122 per system**

**NGG Program** (50+ systems, 2-3 validation cycles/year):
- Annual savings: **$142K-217K+**
- Engineering capacity freed: **2.5-4 FTE**

**DoD-Wide Potential**:
- Hundreds of programs × thousands of systems = **millions saved annually**
- Dozens to hundreds of cyber engineers freed for higher-value work

### Competition Positioning

**LM AI Intern Challenge 2026** - Due July 16, 2026

**Why We'll Win**:
1. **Real problem with documented evidence** - Not hypothetical, based on actual NGG work
2. **Autonomous CLI validation** - No other AI STIG tool does this
3. **Tool-agnostic design** - Works with OpenSCAP, PreSTIGe, evaluate-STIG, any scanner
4. **Security-first** - Read-only access, audit logging, human oversight
5. **Measurable ROI** - Concrete time/cost savings with scaling calculations
6. **Government alignment** - Augments mandated tools, doesn't replace them

### Project Scope for Competition

**MUST BUILD** (Core MVP):
- 6 Genesis agents (Parser, Comparison, Determination, Gap Coverage, Reporting, + 1 integration agent)
- MCP server for scan output parsing
- Fabric SSH CLI executor with audit logging
- Streamlit UI for workflow orchestration
- Demo: RHEL8-STIG-Lab VM validation via SSH (VirtualBox on Roman's computer)

**OPTIONAL** (Time Permitting):
- Spot Check Agent (least important, consider skipping)
- POA&M comment drafting
- Advanced security features

**PRESENTATION ONLY** (Future Work):
- Windows 11 support (architecture designed-in)
- OpenSCAP integration (third tool triangulation)
- Fleet intelligence, pattern learning, STIG explainer

---

## 2. Critical Timeline & Urgency

### Competition Deadline

**Start**: July 2, 2026 (End of Day) - **TODAY**  
**Due**: July 16, 2026 (End of Day)  
**Total Time**: 14 calendar days  
**Working Days**: ~10 days (weekdays only for most team)  
**Roman's Availability**: May work some evenings/weekends

### Why This Timeline is Aggressive

**14 days to build**:
- 6 Genesis agents (each requires design, prompting, testing)
- 3 Python components (MCP server, CLI executor, Streamlit UI)
- Integration between Genesis and Python
- Security controls (audit logging, read-only access)
- Full testing with real RHEL 8 VM
- Pre-recorded demo video (5-7 minutes)
- Presentation materials (slides, architecture diagrams)
- GitLab repository with documentation

**Historical context**: Most multi-agent systems take 4-8 weeks to build and validate.

### Development Strategy

**Approach**: AI-assisted rapid development with continuous integration

1. **Maximize AI code generation** - Use Windsurf, Copilot, Claude to generate code skeletons
2. **Parallel work where possible** - 3 team members working simultaneously on independent components
3. **Incremental testing** - Test each component as it's built, don't wait for full integration
4. **Collaborative task pickup** - When blocked or done, immediately pick up next priority item
5. **Daily progress updates** - End-of-day async updates to identify and resolve blockers quickly

### Risk Mitigation

**Biggest Risks**:
1. **Genesis-Python integration** - Never done before, may hit unexpected issues
2. **SSH automation reliability** - Network issues, authentication failures, command execution errors
3. **Agent prompt engineering** - May take multiple iterations to get agents working correctly
4. **Scope creep** - Temptation to add features beyond MVP

**Mitigation Strategies**:
1. Build MCP server FIRST - Matthew's Parser Agent is blocked until this works
2. Build CLI executor in parallel - Test SSH connectivity Day 1
3. Start with simple agent prompts, iterate based on real results
4. Ruthlessly prioritize - If Spot Check Agent risks timeline, skip it

### Phase Breakdown

**Phase 1: Critical Path (July 3-5)** - Days 1-3
- Roman: MCP Server → enables Parser Agent
- Miguel: CLI Executor → enables Determination Agent  
- Matthew: Parser Agent (once MCP ready)
- **Milestone**: Parser Agent successfully normalizing scan outputs

**Phase 2: Core Agents (July 8-10)** - Days 4-6
- Comparison Agent
- Determination Agent (depends on CLI executor)
- Genesis Integration Client
- **Milestone**: End-to-end workflow from scan files → resolved disagreements

**Phase 3: Gap Filling & Reporting (July 11-12)** - Days 7-8
- Gap Coverage Agent
- Reporting Agent
- Streamlit UI (MVP)
- **Milestone**: Full workflow operational, generating reconciled CKL output

**Phase 4: Polish & Demo (July 15-16)** - Days 9-10
- Testing and bug fixes
- Record demo video (pre-recorded, no live SSH risk)
- Create presentation materials
- Write documentation
- **Milestone**: Submission-ready package

### Daily Cadence

**Morning** (9am): Quick async standup in team chat
- What did you complete yesterday?
- What are you working on today?
- Any blockers?

**Throughout Day**: Continuous development
- Use AI assistants heavily
- Commit code frequently to GitLab
- Test incrementally

**End of Day** (5-6pm): Async progress update
- What's done, what's in progress, what's blocked
- Push all code to GitLab
- Update task status

**Evening** (Optional): Roman may do additional work on complex items

---

## 3. Problem Statement & Business Case

### Background: STIG Compliance at Lockheed Martin

**What are STIGs?**

Security Technical Implementation Guides (STIGs) are configuration standards published by DISA (Defense Information Systems Agency) that specify how to securely configure systems for DoD use.

**Key Concepts**:
- **Rule/Vuln ID**: Unique identifier (e.g., V-230221)
- **Severity**: CAT I (high), CAT II (medium), CAT III (low)
- **Status**: Open (finding), NotAFinding (compliant), Not_Reviewed (not checked)
- **Check Text**: Instructions for validating the rule
- **Finding Details**: Evidence explaining why it's Open or NotAFinding

**Why Multiple Tools?**:
- Government mandate: Must use SCAP-validated tools (OpenSCAP)
- Defense-in-depth: Enterprise tools provide better coverage (PreSTIGe)
- Open-source options: Community tools for specific platforms (evaluate-STIG)
- **Problem**: Tools disagree frequently, creating manual reconciliation burden

### Roman's Experience: Phase 8 CTTrans Training

**Context**: Roman completed evaluate-STIG and PreSTIGe training on two VMs:
- **Windows 11 VM** (Win11-STIG-Lab): 262 STIG rules, 27 CAT I checks manually validated
- **RHEL 8.10 VM** (rhel8-stig-lab): 366 STIG rules, 29 CAT I checks manually validated

**Scan Results**:

| Tool | OS | Rules Checked | Coverage | Not Reviewed |
|------|-----|---------------|----------|--------------|
| PreSTIGe | Win11 | 256/262 | 97.7% | 6 |
| evaluate-STIG | Win11 | 247/262 | 94.3% | 15 |
| PreSTIGe | RHEL 8 | 360/366 | 98.4% | 6 |
| evaluate-STIG | RHEL 8 | 345/366 | 94.3% | 21 |

**Key Finding**: **72 disagreements** between just two tools (PreSTIGe said "Open", evaluate-STIG said "NotAFinding" or vice versa)

**Manual Reconciliation Process**:
1. Export findings from both tools to CSV
2. Load CSVs in Excel, align by Rule ID
3. For each disagreement:
   - Look up STIG requirement (Check Text from XML)
   - SSH into target system
   - Run validation command manually
   - Interpret output
   - Determine which tool was correct
   - Document finding details
4. For "Not Reviewed" gaps:
   - Read STIG Check Text
   - Figure out what command to run
   - SSH and execute
   - Determine Open vs NotAFinding
   - Write finding details from scratch

**Time Required**: 3-4 hours per system (sometimes longer for complex rules)

### The Scaling Problem

**NGG Program** (Roman's current program):
- **50+ systems** requiring STIG validation
- **2-3 validation cycles per year** (initial assessment, mid-year revalidation, annual)
- Current process: 150-200+ hours per cycle = **4-5 weeks of full-time work**
- This is for ONE program at Lockheed Martin

**Enterprise Scale**:
- Lockheed Martin has **hundreds of programs** with similar requirements
- Each program has **10s to 100s of systems**
- **Thousands of systems** across the enterprise
- Conservative estimate: **10,000+ hours annually** spent on manual STIG reconciliation at LM
- Cost: **$380K-500K/year** in engineering labor (likely much higher)

**DoD-Wide**:
- Every defense contractor faces the same problem
- Every DoD agency faces the same problem
- **Hundreds of thousands of systems** requiring STIG compliance
- **Millions of dollars wasted** on manual reconciliation annually

### Why Existing Solutions Don't Solve This

**Option 1: Just use one tool**
- ❌ Unacceptable - Government mandates multiple validation methods
- ❌ Defense-in-depth principle requires multiple scanners
- ❌ No single tool has 100% coverage

**Option 2: Manual reconciliation (current state)**
- ❌ Doesn't scale
- ❌ Error-prone (human fatigue, missed findings)
- ❌ Expensive (high-skilled cyber engineers doing repetitive work)

**Option 3: Existing AI STIG tools**
- ❌ Only analyze reports (don't validate findings)
- ❌ Hallucination risk (AI makes up findings)
- ❌ No ground truth validation

**Option 4: Scripting/automation**
- ❌ Brittle (breaks when STIG XML schema changes)
- ❌ Tool-specific (separate script for each scanner)
- ❌ No intelligence (can't interpret ambiguous findings)

### ARES: The Missing Piece

**What makes ARES different**:

1. **CLI Access for Ground Truth** - Doesn't just compare reports, actively validates by running commands
2. **Tool-Agnostic** - Works with any scanner's output, not hardcoded to specific tools
3. **LLM Intelligence** - Can interpret Check Text, extract commands, understand nuance
4. **Evidence-Based** - Records actual command output, not just conclusions
5. **Human Oversight** - Flags uncertainty for review, doesn't pretend to be 100% autonomous
6. **Augments Existing Tools** - Works WITH OpenSCAP/PreSTIGe/etc., doesn't replace them

### Business Case Summary

**Investment**:
- 3 interns × 2 weeks development = 6 person-weeks
- Cost: ~$10K development (intern labor)

**Return**:
- NGG alone: $142K-217K/year savings
- LM enterprise: $380K-500K+/year (conservative)
- DoD-wide: Millions/year

**ROI**: 14x-50x first year for NGG, 38x-50x for LM enterprise

**Intangible Benefits**:
- Cyber engineers freed for high-value work (threat hunting, architecture)
- Faster validation cycles (deploy systems sooner)
- Higher accuracy (fewer missed CAT I findings)
- Scalability (can validate 500 systems as easily as 50)

---

## 4. Solution Overview

### High-Level Architecture

ARES is a **hybrid Genesis + Python system**:

**Genesis Platform** (AI Agent Layer):
- 6 specialized agents built in Genesis GUI
- Each agent has specific responsibility in workflow
- Agents call tools and query RAG knowledge base
- Agents make intelligent decisions (not just scripts)

**Python Framework** (Execution Layer):
- MCP Server: Parses scan outputs (CKL, CKLB, CSV)
- CLI Executor: SSH connections via Fabric to target systems
- Audit Logger: Records all command executions
- Streamlit UI: Orchestrates workflow, displays results

**Integration**: Genesis agents call Python functions via MCP tools and Genesis API

### Workflow: How ARES Processes a System

**Step 1: Upload Scan Outputs**
- User uploads PreSTIGe CKLB file + evaluate-STIG CSV file
- Files stored locally for processing

**Step 2: Parse Agent**
- Calls MCP tools to parse both files
- Extracts: Rule ID, Status, Severity, Finding Details
- Normalizes to common JSON schema
- Output: List of all 366 RHEL 8 findings from both tools

**Step 3: Comparison Agent**
- Groups findings by Rule ID
- Identifies:
  - **Agreements**: Both tools say same status → Low priority
  - **Disagreements**: Tools contradict each other → Send to Determination Agent
  - **Gaps**: One or both tools say "Not_Reviewed" → Send to Gap Coverage Agent
- Prioritizes disagreements by severity (CAT I first)
- Output: Disagreement queue (~72 items) + gap queue (~46 items)

**Step 4: Gap Coverage Agent** (Runs in Parallel)
- For each "Not_Reviewed" finding:
  - Query Genesis RAG: "What is Check Text for V-230221?"
  - LLM reads Check Text, extracts validation command
  - Call Python function to execute command via SSH
  - Interpret output: Open or NotAFinding?
  - Generate Finding Details based on actual output
- Output: Newly resolved findings to feed back to Comparison Agent

**Step 5: Determination Agent**
- For each disagreement:
  - Query Genesis RAG for STIG requirement
  - Extract validation command from Check Text
  - Call Python function to execute command via SSH
  - Interpret output to determine ground truth
  - Compare to tool verdicts: Which tool was correct?
  - Generate ARES verdict with evidence and confidence score
- Output: Resolved findings with ARES verdict

**Step 6: Spot Check Agent** (OPTIONAL)
- For CAT I findings or unclear items:
  - Triple-check via CLI validation
  - Flag any critical false negatives for human review
- Output: Validation confirmations or flags

**Step 7: Reporting Agent**
- Compile all results:
  - Agreements (keep tool status)
  - Resolved disagreements (use ARES verdict)
  - Gap findings (use Gap Coverage verdict)
  - Spot checks (validation confirmations)
- Generate summary metrics
- Export reconciled CKL file
- Flag low-confidence items for human review
- Output: Final reconciled findings + review queue

**Step 8: Human Review** (UI)
- Cyber engineer reviews flagged items
- Approves or overrides ARES verdicts
- Final CKL export ready for POA&M generation

### Demo Scenario: RHEL8-STIG-Lab

**Target System**:
- VM: rhel8-stig-lab (VirtualBox on Roman's computer)
- IP: 10.0.2.15 (enp0s3)
- SSH User: rdidomizio (sudo/wheel group)
- Or: stig-checker (read-only user, if configured)

**Input Files**:
- Tool 1 scan output (CKL, CKLB, or CSV format - e.g., from PreSTIGe)
- Tool 2 scan output (CKL, CKLB, or CSV format - e.g., from evaluate-STIG)
- Both tools can generate all three formats; format choice is user preference

**Expected Results**:
- 72 disagreements resolved via CLI validation
- 46 gaps filled via STIG XML + CLI execution
- ~294 agreements confirmed (no action needed)
- Total: 366 RHEL 8 rules reconciled
- Time: <30 minutes (vs 3-4 hours manual)

**Demo Output**:
- `rhel8-ares-reconciled.ckl` (final reconciled checklist)
- `rhel8-ares-report.csv` (summary with evidence)
- Audit log with all executed commands
- Review queue (items flagged for human validation)

### Key Innovations

**1. Autonomous CLI Validation**
- No other AI STIG tool connects to systems and runs commands
- Ground truth validation, not just report comparison
- Evidence-based (records actual command output)

**2. Tool-Agnostic Design**
- Works with any scanner (PreSTIGe, evaluate-STIG, OpenSCAP, SCC, etc.)
- Plug-and-play parsers (add new tool = write one parser module)
- Not tied to specific STIG tool vendors

**3. Genesis RAG for STIG Intelligence**
- Semantic understanding of Check Text requirements
- Extracts validation commands from unstructured instructions
- Handles ambiguity better than regex/scripting

**4. MCP for Structured Data**
- Precise parsing of CKL/CSV formats
- No hallucination (deterministic extraction)
- Clean separation: RAG for unstructured, MCP for structured

**5. Security-First Design**
- Read-only system access (no remediation, only validation)
- Audit logging (every command recorded)
- Confidence scoring (agent flags uncertainty)
- Human-in-the-loop (manual review queue)

---

## 5. Design Principles

### 1. Tool-Agnostic & Modular Architecture

**Principle**: ARES should work with ANY STIG scanner, not be hardcoded to specific tools.

**Why This Matters**:
- New scanners emerge constantly (OpenSCAP updates, new SCAP tools, vendor solutions)
- Different programs use different tools (can't force everyone to use PreSTIGe)
- Government tools change (SCAP Compliance Checker updates, DISA releases new validators)
- Future-proof design (works 5+ years from now)

**How We Achieve This**:

**Common Finding Schema**:
```json
{
  "rule_id": "V-230221",           // Universal across all tools
  "severity": "CAT I",              // Standardized: CAT I/II/III
  "status": "Open",                 // Standardized: Open/NotAFinding/Not_Reviewed
  "finding_details": "...",         // Tool-specific evidence
  "tool_source": "PreSTIGe"         // Tracks which tool reported it
}
```

**Plug-and-Play Parser Interface**:
Each parser must implement:
- `parse(filepath: str) -> List[Finding]`
- Input: File path to scan output
- Output: List of Finding objects in common schema
- No assumptions about internal format

**Current Parsers** (MVP - Format-Based, Tool-Agnostic):
- `ckl_parser.py` - CKL/CKLB XML format (works with PreSTIGe, evaluate-STIG, SCC, or any tool)
- `csv_parser.py` - CSV format (works with PreSTIGe, evaluate-STIG, or any tool)

**Important**: Both PreSTIGe and evaluate-STIG can generate CKL, CKLB, and CSV formats. Parsers are organized by FORMAT, not by tool, ensuring true tool-agnostic architecture.

**Future Parsers** (easy to add):
- `opensca_arf_parser.py` - OpenSCAP ARF XML
- `scap_workbench_parser.py` - SCAP Workbench XCCDF
- `nessus_parser.py` - Nessus .nessus XML format
- `custom_json_parser.py` - Any custom JSON format

**Adding a New Tool**: Write one parser, zero changes to agents or core logic.

### 2. Security-First with Human Oversight

**Principle**: ARES validates findings but NEVER remediates automatically. It assists humans, doesn't replace them.

**Security Controls**:

**Read-Only Access** (OS-Level):
- SSH user has no write permissions (file system read-only where possible)
- Sudo restricted to read-only commands (if needed: `sudo cat`, `sudo grep`)
- No dangerous commands in agent prompts (no `rm`, `chmod`, `systemctl restart`)

**Prompt Engineering**:
- All agents instructed: "CHECK ONLY, never fix"
- Agents told to flag uncertainty, not make risky assumptions
- Conservative approach: When in doubt, flag for human review

**Audit Logging**:
- Every command execution logged: timestamp, system, rule, command, output, exit code
- Audit log is append-only (can't be modified by agent)
- Human reviewers can trace every action ARES took

**Confidence Scoring**:
- Agents assign confidence to each verdict (0-100%)
- Thresholds: <80% confidence → automatic flag for human review
- High confidence (95%+) still available for human spot-check

**Human-in-the-Loop**:
- Final step: Manual review queue shows flagged findings
- Cyber engineer reviews, approves, or overrides
- ARES assists decision-making, human makes final call

**Command Blacklist** (Optional):
- Can configure blocked commands if read-only user insufficient
- Blocks: `rm`, `dd`, `mkfs`, `shutdown`, `reboot`, etc.
- Safety net if agent prompt engineering fails

**Why This Matters**:
- Security assessments require human accountability
- DISA/RMF mandate human review for STIG findings
- Trust-building: Auditable, transparent, controllable
- Risk mitigation: Even if agent hallucinates, can't cause damage

### 3. Evidence-Based Validation

**Principle**: Every finding must have concrete evidence (command output), not just conclusions.

**What We Record**:
- **Command executed**: Exact command string (e.g., `grep PermitRootLogin /etc/ssh/sshd_config`)
- **Output**: Full stdout/stderr from command execution
- **Exit code**: 0 (success), non-zero (error)
- **Interpretation**: Why this output means "Open" or "NotAFinding"
- **Confidence**: How certain is the agent about this interpretation?

**Example Finding Details**:
```
ARES Verdict: Open (Confidence: 95%)

STIG Requirement: Verify the SSH daemon does not allow root login.
Expected: PermitRootLogin should be set to "no"

Command Executed: grep -i "^PermitRootLogin" /etc/ssh/sshd_config
Output: PermitRootLogin yes
Exit Code: 0

Interpretation: The PermitRootLogin parameter is set to "yes", which allows 
root login via SSH. This is a CAT I finding as it creates a direct path for 
attackers to gain root access.

Tool Comparison:
- PreSTIGe verdict: Open (ARES AGREES)
- evaluate-STIG verdict: NotAFinding (FALSE NEGATIVE - tool missed this)
```

**Why This Matters**:
- Transparency: Reviewer can verify ARES logic
- Reproducibility: Can re-run same command to confirm
- Trust: Shows work, doesn't just assert conclusions
- Learning: Patterns emerge (tool X consistently misses Y)

### 4. Fail-Safe: Flag Uncertainty

**Principle**: When ARES can't determine ground truth with high confidence, flag for human review instead of guessing.

**Uncertainty Scenarios**:

**Scenario 1: Command execution fails**
- SSH connection timeout
- Command returns non-zero exit code
- Permission denied
→ Flag: "Unable to validate via CLI, manual review required"

**Scenario 2: Output is ambiguous**
- Multiple configuration files with conflicting settings
- Complex logic (e.g., "setting A OR setting B must be configured")
- Parsing fails (unexpected output format)
→ Flag: "Ambiguous result, human interpretation needed"

**Scenario 3: STIG requirement is complex**
- Multi-step validation process
- Policy-based (no technical check, organizational policy)
- Requires understanding of system context
→ Flag: "Complex requirement, recommend manual validation"

**Scenario 4: Agent confidence is low**
- LLM returns confidence < 80%
- Check Text is vague or contradictory
- Multiple interpretations possible
→ Flag: "Low confidence, human review recommended"

**Why This Matters**:
- Avoids false positives/negatives from overconfident AI
- Maintains trust (humans see ARES knows its limits)
- Focuses human effort on truly hard cases
- Better than hallucinating a verdict

### 5. Collaborative Development Model

**Principle**: No rigid role assignments. Team members pick up tasks based on priority and dependencies.

**Why This Works**:
- **Blockers resolved quickly**: If someone's blocked, they help others instead of waiting
- **Parallel progress**: Independent tasks happen simultaneously
- **Knowledge sharing**: Everyone understands the full system
- **Flexibility**: If someone hits unexpected complexity, others can assist

**Initial Tasks** (Starting Point Only):
- **Roman**: MCP Server (Priority 1) - Matthew blocked until this is done
- **Matthew**: Parser Agent (Priority 2B) - Waits for Roman's MCP server
- **Miguel**: CLI Executor (Priority 2A) - Determination Agent blocked until this is done

**After Initial Tasks**: Whoever finishes first picks up next priority item from roadmap.

**Communication**:
- Daily async standups (morning: plan, evening: progress)
- GitLab for code sharing (commit frequently)
- Team chat for quick questions/blockers
- Screen share for pair programming on complex items

**Why This Matters for 14-Day Timeline**:
- Strict roles create bottlenecks (if Matthew waits days for Roman, timeline fails)
- Flexible pickup keeps everyone productive
- Team can swarm on critical path items if needed
- Enables "just-in-time" work (don't build things before dependencies ready)

---

# Part 2: Architecture & Technical Design

## 6. System Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        STREAMLIT UI (Python)                     │
│  ┌──────────────┐  ┌───────────────┐  ┌──────────────────────┐ │
│  │ File Upload  │  │ Workflow Viz  │  │ Human Review Queue   │ │
│  └──────────────┘  └───────────────┘  └──────────────────────┘ │
└────────────────────────────────┬────────────────────────────────┘
                                 │ Orchestrates Workflow
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                     GENESIS PLATFORM (AI Agents)                 │
│                                                                   │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────────┐  │
│  │   Parser    │───▶│  Comparison  │───▶│  Determination   │  │
│  │   Agent     │    │    Agent     │    │     Agent        │  │
│  └─────────────┘    └──────────────┘    └──────────────────┘  │
│         │                  │                      │              │
│         │                  ▼                      ▼              │
│         │           ┌──────────────┐      ┌──────────────┐     │
│         │           │ Gap Coverage │      │  Spot Check  │     │
│         │           │    Agent     │      │    Agent     │     │
│         │           └──────────────┘      └──────────────┘     │
│         │                  │                      │              │
│         └──────────────────┴──────────────────────┘             │
│                             │                                    │
│                             ▼                                    │
│                      ┌──────────────┐                           │
│                      │   Reporting  │                           │
│                      │     Agent    │                           │
│                      └──────────────┘                           │
│                                                                  │
│  All agents query:  ┌────────────────────────────┐             │
│                     │   Genesis RAG Knowledge    │             │
│                     │   (RHEL 8 STIG XML)        │             │
│                     └────────────────────────────┘             │
└────────────────────────────────┬────────────────────────────────┘
                                 │ Calls MCP Tools & Python Functions
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PYTHON EXECUTION LAYER                        │
│                                                                   │
│  ┌──────────────────┐         ┌──────────────────────────┐     │
│  │   MCP SERVER     │         │   CLI EXECUTOR (Fabric)  │     │
│  │                  │         │                          │     │
│  │ ┌──────────────┐ │         │  ┌─────────────────────┐ │    │
│  │ │ CKL Parser   │ │         │  │ SSH Client          │ │    │
│  │ │ (PreSTIGe)   │ │         │  │ (rhel8-stig-lab)    │ │    │
│  │ └──────────────┘ │         │  └─────────────────────┘ │    │
│  │                  │         │                          │     │
│  │ ┌──────────────┐ │         │  ┌─────────────────────┐ │    │
│  │ │ CSV Parser   │ │         │  │ Command Executor    │ │    │
│  │ │(evaluate-STIG│ │         │  │ (with sudo)         │ │    │
│  │ └──────────────┘ │         │  └─────────────────────┘ │    │
│  └──────────────────┘         └──────────────────────────┘     │
│                                           │                      │
│                                           ▼                      │
│                                  ┌─────────────────┐            │
│                                  │  Audit Logger   │            │
│                                  │  (append-only)  │            │
│                                  └─────────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
                    ┌────────────────────────────┐
                    │   rhel8-stig-lab (VM)      │
                    │   VirtualBox - 10.0.2.15   │
                    │   SSH User: rdidomizio     │
                    └────────────────────────────┘
```

### Data Flow

**1. Initialization**:
```
User → Streamlit UI → Upload scan files
   tool1-scan.cklb or .ckl or .csv (e.g., PreSTIGe output)
   tool2-scan.cklb or .ckl or .csv (e.g., evaluate-STIG output)
   Both tools can generate all formats; user chooses preference
Files stored locally for processing
```

**2. Parsing**:
```
Streamlit → Genesis Parser Agent → MCP Server
   parse_prestige_ckl(filepath) → List[Finding] (360 items)
   parse_evaluatestig_csv(filepath) → List[Finding] (345 items)
Parser Agent → Normalized JSON schema (common format)
Output: Combined findings list (366 rules, some with dual findings)
```

**3. Comparison**:
```
Parser Agent → Comparison Agent
Comparison Agent groups by Rule ID:
   - Agreements: 294 rules where tools match
   - Disagreements: 72 rules where tools contradict
   - Gaps: 46 rules where one/both say "Not_Reviewed"
Output: Disagreement queue + Gap queue
```

**4. Gap Coverage** (Parallel Path):
```
Comparison Agent (gaps) → Gap Coverage Agent
For each "Not_Reviewed":
   Gap Agent → Genesis RAG: "Check Text for V-230221?"
   RAG → STIG requirement text
   Gap Agent → Extract validation command from Check Text
   Gap Agent → CLI Executor: execute_command(cmd)
   CLI Executor → SSH to rhel8-stig-lab
   rhel8-stig-lab → Command output
   CLI Executor → Audit Logger (log command)
   Gap Agent → Interpret output → Open/NotAFinding verdict
Output: Resolved gap findings → back to Comparison Agent
```

**5. Determination** (Parallel Path):
```
Comparison Agent (disagreements) → Determination Agent
For each disagreement:
   Determination Agent → Genesis RAG: "Check Text for V-230221?"
   RAG → STIG requirement
   Determination Agent → Extract command
   Determination Agent → CLI Executor: execute_command(cmd)
   CLI Executor → SSH to rhel8-stig-lab
   rhel8-stig-lab → Command output
   CLI Executor → Audit Logger
   Determination Agent → Interpret output → ARES verdict
   Determination Agent → Compare to tool verdicts
Output: Resolved disagreements with evidence
```

**6. Spot Check** (Optional):
```
Comparison Agent (CAT I) → Spot Check Agent
For each CAT I finding:
   Similar to Determination Agent flow
   Triple-validate via CLI
Output: Confirmation or flags
```

**7. Reporting**:
```
All agents → Reporting Agent
Reporting Agent compiles:
   - Agreements (keep tool verdict)
   - Resolved disagreements (ARES verdict)
   - Gap findings (Gap Coverage verdict)
   - Spot checks (confirmations)
Reporting Agent → Generate metrics
Reporting Agent → Export reconciled CKL
Reporting Agent → Flag low-confidence items
Output: Final report + review queue
```

**8. Human Review**:
```
Reporting Agent → Streamlit UI
UI displays:
   - Review queue (flagged findings)
   - Summary metrics
   - Full results table
User reviews → Approve/override
UI → Export final CKL
```

### Integration Points

**Genesis ↔ MCP Server**:
- Protocol: MCP (Model Context Protocol)
- Connection: Genesis agents register MCP server as tool source
- Tools exposed:
  - `parse_prestige_ckl(filepath: str) -> dict`
  - `parse_evaluatestig_csv(filepath: str) -> dict`
- Data format: JSON (Finding schema)

**Genesis ↔ CLI Executor**:
- Protocol: Genesis function calling
- Connection: Python function exposed via Genesis API wrapper
- Function: `execute_command(cmd: str, use_sudo: bool, rule_id: str) -> dict`
- Returns: `{output: str, exit_code: int, error: str}`

**Genesis ↔ RAG Knowledge Base**:
- Protocol: Genesis native RAG queries
- Content: RHEL 8 STIG XML uploaded to Genesis vector DB
- Query examples:
  - "What is the Check Text for rule V-230221?"
  - "What are all CAT I SSH-related requirements?"
- Returns: Semantic search results from STIG XML

**Streamlit ↔ Genesis**:
- Protocol: Genesis API (HTTP/REST)
- Operations:
  - Start workflow (trigger Parser Agent)
  - Get agent status (check progress)
  - Retrieve results (from Reporting Agent)
- Async: Streamlit polls Genesis for updates, displays progress

**Python Components ↔ VM**:
- Protocol: SSH (port 22)
- Library: Fabric (Paramiko wrapper)
- Auth: Password or SSH key
- User: `rdidomizio` (sudo access) or `stig-checker` (read-only)
- Target: rhel8-stig-lab (10.0.2.15)

### File System Layout

```
ares/
├── mcp_server/
│   ├── __init__.py
│   ├── server.py              # MCP server main
│   ├── parsers/
│   │   ├── __init__.py
│   │   ├── ckl_parser.py      # CKL/CKLB XML (any STIG tool)
│   │   ├── csv_parser.py      # CSV format (any STIG tool)
│   │   └── base_parser.py     # Common interface
│   └── schemas/
│       └── finding_schema.py  # Common Finding data model
│
├── cli_executor/
│   ├── __init__.py
│   ├── fabric_client.py       # SSH wrapper (Fabric)
│   ├── executor.py            # Command execution logic
│   └── config.py              # SSH connection config
│
├── security/
│   ├── __init__.py
│   ├── audit_logger.py        # Audit trail logging
│   └── command_validator.py  # Optional: command blacklist
│
├── genesis_integration/
│   ├── __init__.py
│   ├── agent_client.py        # Genesis API wrapper
│   └── workflow_orchestrator.py  # Agent sequencing
│
├── ui/
│   ├── streamlit_app.py       # Main Streamlit UI
│   ├── pages/
│   │   ├── 1_Upload.py        # File upload page
│   │   ├── 2_Progress.py      # Workflow progress
│   │   └── 3_Results.py       # Final results
│   └── components/
│       ├── review_queue.py    # Human review interface
│       └── metrics_dashboard.py  # Summary stats
│
├── tests/
│   ├── test_parsers.py
│   ├── test_cli_executor.py
│   ├── test_integration.py
│   └── fixtures/
│       ├── sample-tool1.cklb      # Sample scan output (format 1)
│       └── sample-tool2.csv        # Sample scan output (format 2)
│
├── data/
│   ├── input/                 # Uploaded scan files
│   ├── output/                # Generated reports
│   └── logs/                  # Audit logs
│
├── docs/
│   ├── architecture.md
│   ├── agent_prompts.md       # Genesis agent system prompts
│   └── api_reference.md
│
├── scripts/
│   ├── setup_vm_user.sh       # Create read-only user on target
│   └── upload_stig_rag.py     # Upload STIG XML to Genesis
│
├── requirements.txt           # Python dependencies
├── pyproject.toml             # Poetry config (if using)
├── README.md
└── .gitignore
```

### Security Layers

**Layer 1: OS-Level Controls**
- Read-only user on target system
- Restricted sudo (if needed: only read commands)
- File system permissions (no write access)

**Layer 2: Application Controls**
- Command validation (check for dangerous patterns)
- Prompt engineering (instruct agents to be conservative)
- Function calling constraints (agents can only call approved functions)

**Layer 3: Audit & Monitoring**
- Every command logged (timestamp, system, rule, command, output)
- Append-only log file (can't be tampered with)
- Log review in UI (human can see all actions)

**Layer 4: Human Oversight**
- Low-confidence findings flagged automatically
- Manual review queue before final export
- Override capability (human can change ARES verdicts)

---

## 7. Genesis Agent Specifications

### Agent 1: Parser Agent (Priority 2B)

**Role**: Normalize scan outputs from different tools into common schema

**Depends On**: MCP Server (Priority 1) - BLOCKED until Roman completes this

**System Prompt Template**:
```
You are the Parser Agent for ARES, a STIG validation reconciliation system.

MISSION: Parse scan outputs from multiple STIG tools and normalize them to a common schema.

INPUTS:
- filepath_prestige: Path to PreSTIGe CKLB file
- filepath_evaluatestig: Path to evaluate-STIG CSV file

YOUR PROCESS:
1. Call parse_ckl() or parse_csv() MCP tool for tool 1 scan file (based on format)
2. Call parse_ckl() or parse_csv() MCP tool for tool 2 scan file (based on format)
3. Combine results into unified findings list
4. Group findings by Rule ID (some rules have findings from both tools)
5. Return normalized JSON structure

TOOLS AVAILABLE:
- parse_ckl: Parses CKL/CKLB XML to JSON (works for any STIG tool)
- parse_csv: Parses CSV to JSON (works for any STIG tool)

OUTPUT FORMAT:
{
  "findings": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "prestige_status": "Open",
      "prestige_finding_details": "...",
      "evaluatestig_status": "NotAFinding",
      "evaluatestig_finding_details": "...",
      "has_disagreement": true
    },
    ...
  ],
  "total_rules": 366,
  "rules_with_dual_findings": 320
}

CONSTRAINTS:
- Do NOT interpret findings (just parse and normalize)
- Do NOT validate correctness (that's Determination Agent's job)
- Do NOT skip any rules (even if status is "Not_Reviewed")
- Preserve all original finding details from tools

EDGE CASES:
- If only one tool has a finding for a rule, set other tool's status to "Not_Reviewed"
- If both tools say "Not_Reviewed", still include the rule (Gap Coverage will handle it)
- If parsing fails, return error with specific tool and reason
```

**Inputs**:
- File paths to scan outputs
- MCP server connection details

**Outputs**:
```json
{
  "findings": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "title": "RHEL 8 must prevent direct root login",
      "prestige": {
        "status": "Open",
        "finding_details": "PermitRootLogin is set to yes in /etc/ssh/sshd_config",
        "raw_data": {...}
      },
      "evaluatestig": {
        "status": "NotAFinding",
        "finding_details": "Check passed",
        "raw_data": {...}
      },
      "has_disagreement": true,
      "has_gap": false
    },
    ...
  ],
  "summary": {
    "total_rules": 366,
    "rules_from_prestige": 360,
    "rules_from_evaluatestig": 345,
    "agreements": 294,
    "disagreements": 72,
    "gaps_prestige": 6,
    "gaps_evaluatestig": 21,
    "total_gaps": 46
  }
}
```

**Testing Strategy**:
1. Unit test with sample CKLB file (10 rules)
2. Unit test with sample CSV file (10 rules)
3. Integration test with full RHEL 8 scan files
4. Verify counts: 366 rules, 72 disagreements, 46 gaps
5. Spot-check 5 random rules for correct parsing

**Common Pitfalls**:
- CKLB XML has deep nesting (STIG → VULN → Status), easy to get wrong XPath
- CSV column names may vary across different tool versions
- Rule IDs may have different formats (V-230221 vs RHEL-08-010000)
- Finding Details may contain newlines/special chars that break JSON
- Both PreSTIGe and evaluate-STIG can generate all three formats (CKL, CKLB, CSV)

**Development Time Estimate**: 4-6 hours (depends on MCP server readiness)

---

### Agent 2: Comparison Agent (Priority 3)

**Role**: Compare normalized findings across tools, identify disagreements and gaps

**Depends On**: Parser Agent (Priority 2B)

**System Prompt Template**:
```
You are the Comparison Agent for ARES.

MISSION: Analyze parsed findings from multiple STIG tools and categorize them.

INPUT: Normalized findings list from Parser Agent

YOUR PROCESS:
1. Group findings by rule_id
2. For each rule, compare tool verdicts:
   
   AGREEMENT: Both tools have same status (Open/NotAFinding/Not_Reviewed)
   → Low priority, keep tool verdict, move to Reporting queue
   
   DISAGREEMENT: Tools have different statuses
   → High priority, send to Determination Agent for CLI validation
   → Prioritize by severity: CAT I first, then CAT II, then CAT III
   
   GAP: One or both tools say "Not_Reviewed"
   → Send to Gap Coverage Agent for validation
   
3. Build priority queues:
   - disagreement_queue: Sorted by severity (CAT I → CAT II → CAT III)
   - gap_queue: All "Not_Reviewed" findings
   - agreement_list: All matching verdicts

OUTPUT FORMAT:
{
  "agreements": [ {...}, ... ],          # 294 rules
  "disagreements": [ {...}, ... ],       # 72 rules (sorted by severity)
  "gaps": [ {...}, ... ],                # 46 rules
  "summary": {
    "cat1_disagreements": 12,
    "cat2_disagreements": 38,
    "cat3_disagreements": 22,
    "total_requiring_validation": 118    # disagreements + gaps
  }
}

LOGIC RULES:
- If PreSTIGe says "Open" and evaluate-STIG says "NotAFinding" → DISAGREEMENT
- If PreSTIGe says "NotAFinding" and evaluate-STIG says "Open" → DISAGREEMENT
- If PreSTIGe says "Not_Reviewed" and evaluate-STIG says anything → GAP
- If both say "Not_Reviewed" → GAP (both tools failed to check)
- If both say "Open" → AGREEMENT (both found issue)
- If both say "NotAFinding" → AGREEMENT (both say compliant)

CONSTRAINTS:
- Do NOT skip agreements (they go to final report as-is)
- Do NOT make judgments about correctness (that's Determination's job)
- Do NOT validate via CLI (you only compare reports)

PRIORITIZATION:
- CAT I disagreements are CRITICAL (security vulnerabilities)
- CAT II disagreements are MEDIUM (security weaknesses)
- CAT III disagreements are LOW (administrative issues)
- Process in this order for demo impact
```

**Inputs**:
- Normalized findings from Parser Agent

**Outputs**:
```json
{
  "agreements": [
    {
      "rule_id": "V-230222",
      "severity": "CAT II",
      "shared_status": "NotAFinding",
      "prestige_details": "...",
      "evaluatestig_details": "...",
      "requires_validation": false
    }
  ],
  "disagreements": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "prestige_status": "Open",
      "prestige_details": "...",
      "evaluatestig_status": "NotAFinding",
      "evaluatestig_details": "...",
      "priority": 1,
      "requires_cli_validation": true
    }
  ],
  "gaps": [
    {
      "rule_id": "V-230250",
      "severity": "CAT II",
      "prestige_status": "Not_Reviewed",
      "evaluatestig_status": "Not_Reviewed",
      "requires_cli_validation": true,
      "gap_type": "both_tools_missing"
    }
  ],
  "summary": {
    "total_agreements": 294,
    "total_disagreements": 72,
    "total_gaps": 46,
    "cat1_disagreements": 12,
    "cat2_disagreements": 38,
    "cat3_disagreements": 22,
    "validation_queue_size": 118
  }
}
```

**Testing Strategy**:
1. Create test dataset with known counts:
   - 10 agreements
   - 5 disagreements (2 CAT I, 2 CAT II, 1 CAT III)
   - 3 gaps
2. Verify correct categorization
3. Verify priority ordering (CAT I first)
4. Test edge cases:
   - Both tools say "Not_Reviewed"
   - One tool missing finding entirely
   - Inconsistent severity between tools

**Common Pitfalls**:
- Treating "Not_Reviewed" as an agreement (it's a gap)
- Not prioritizing by severity (CAT I must be first)
- Confusing "Open" vs "NotAFinding" (opposite meanings)
- Missing edge case where only one tool has finding

**Development Time Estimate**: 3-4 hours

---

### Agent 3: Determination Agent (Priority 4)

**Role**: Resolve disagreements by running CLI validation commands to determine ground truth

**Depends On**: 
- Comparison Agent (Priority 3) - provides disagreement queue
- CLI Executor (Priority 2A) - executes SSH commands

**System Prompt Template**:
```
You are the Determination Agent for ARES.

MISSION: Resolve disagreements between STIG tools by running validation commands on the target system to determine ground truth.

INPUT: Disagreement queue from Comparison Agent (~72 items)

YOUR PROCESS FOR EACH DISAGREEMENT:
1. Query Genesis RAG: "What is the Check Text for rule {rule_id}?"
2. Read and understand the STIG requirement
3. Extract validation command from Check Text (or derive from requirement)
4. Call execute_command(cmd, use_sudo, rule_id) Python function
5. Interpret command output:
   - Does output indicate compliance? → ARES verdict: "NotAFinding"
   - Does output indicate violation? → ARES verdict: "Open"
   - Is output ambiguous or command failed? → ARES verdict: "Flag for human review"
6. Compare ARES verdict to tool verdicts:
   - Which tool was correct?
   - Which tool had false positive/negative?
7. Assign confidence score (0-100%)
8. Generate detailed Finding Details with evidence

TOOLS AVAILABLE:
- RAG query: Search RHEL 8 STIG XML for Check Text
- execute_command: Run command via SSH on rhel8-stig-lab

COMMAND EXTRACTION EXAMPLES:

Check Text: "Verify the SSH daemon does not allow root login. Check the configuration with the following command: # grep -i PermitRootLogin /etc/ssh/sshd_config"
→ Command: grep -i PermitRootLogin /etc/ssh/sshd_config
→ No sudo needed (sshd_config is world-readable)

Check Text: "Verify auditd is enabled. Check with: # systemctl is-enabled auditd"
→ Command: systemctl is-enabled auditd
→ No sudo needed (systemctl is-enabled is non-privileged)

Check Text: "Verify password hashing algorithm. Check /etc/login.defs for ENCRYPT_METHOD"
→ Command: grep ENCRYPT_METHOD /etc/login.defs
→ No sudo needed (login.defs is world-readable)

OUTPUT FORMAT PER FINDING:
{
  "rule_id": "V-230221",
  "severity": "CAT I",
  "ares_verdict": "Open",
  "confidence": 95,
  "prestige_verdict": "Open",
  "evaluatestig_verdict": "NotAFinding",
  "ares_agrees_with": "PreSTIGe",
  "tool_accuracy": {
    "prestige": "correct",
    "evaluatestig": "false_negative"
  },
  "validation_evidence": {
    "command_executed": "grep -i PermitRootLogin /etc/ssh/sshd_config",
    "output": "PermitRootLogin yes",
    "exit_code": 0,
    "interpretation": "PermitRootLogin is set to 'yes', which allows direct root login via SSH. This violates the STIG requirement. Status: Open."
  },
  "finding_details": "ARES validated via CLI and confirms this is a finding. PreSTIGe was correct, evaluate-STIG missed this CAT I vulnerability.",
  "requires_human_review": false
}

CONFIDENCE SCORING RULES:
- 95-100%: Output clearly indicates Open or NotAFinding, no ambiguity
- 80-94%: Output strongly suggests status, minor ambiguity
- 50-79%: Output is ambiguous, educated guess required
- <50%: Cannot determine, must flag for human review
- Threshold: <80% confidence → AUTOMATIC FLAG for human review

INTERPRETATION GUIDELINES:
- If command output matches expected compliant state → NotAFinding
- If command output shows violation of requirement → Open
- If command fails (exit code != 0) → Flag for review (don't guess)
- If output is empty but shouldn't be → Likely Open (setting not configured)
- If output has unexpected format → Flag for review (can't parse)

SAFETY CONSTRAINTS:
- ONLY run CHECK commands (never remediation)
- If Check Text suggests dangerous command → flag for review, don't execute
- If unsure about command safety → flag for review
- Use sudo ONLY when absolutely necessary (prefer non-sudo)
- If command requires write access → ERROR, don't run

EDGE CASES:
- Multi-step validation (command 1 checks X, command 2 checks Y) → run both, interpret together
- Configuration file doesn't exist → usually Open (not configured)
- Service not installed → depends on requirement (may be NotAFinding if not applicable)
- Permission denied → flag for review (can't validate)

ERROR HANDLING:
- SSH connection timeout → retry once, then flag for review
- Command not found → flag for review with explanation
- Exit code != 0 → include stderr in evidence, flag for review if unclear
- Empty output when expecting data → interpret based on context
```

**Inputs**:
- Disagreement queue (72 items, sorted by severity)
- Genesis RAG access (RHEL 8 STIG XML)
- CLI Executor function

**Outputs**:
```json
{
  "resolved_disagreements": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "ares_verdict": "Open",
      "confidence": 95,
      "prestige_verdict": "Open",
      "evaluatestig_verdict": "NotAFinding",
      "ares_agrees_with": "PreSTIGe",
      "false_negative": "evaluate-STIG",
      "validation_evidence": {
        "command": "grep -i PermitRootLogin /etc/ssh/sshd_config",
        "output": "PermitRootLogin yes\n",
        "exit_code": 0,
        "timestamp": "2026-07-03T10:15:30Z",
        "interpretation": "PermitRootLogin is enabled, violates STIG requirement"
      },
      "finding_details": "ARES CLI validation confirms: PermitRootLogin is set to 'yes' in /etc/ssh/sshd_config. PreSTIGe correctly identified this CAT I finding. evaluate-STIG failed to detect this critical security vulnerability.",
      "requires_human_review": false
    }
  ],
  "flagged_for_review": [
    {
      "rule_id": "V-230XXX",
      "reason": "Command execution failed: Permission denied",
      "confidence": 0,
      "requires_human_review": true
    }
  ],
  "summary": {
    "total_processed": 72,
    "resolved_with_high_confidence": 65,
    "flagged_for_review": 7,
    "ares_agreed_with_prestige": 40,
    "ares_agreed_with_evaluatestig": 25,
    "prestige_false_positives": 2,
    "prestige_false_negatives": 5,
    "evaluatestig_false_positives": 5,
    "evaluatestig_false_negatives": 2
  }
}
```

**Testing Strategy**:
1. Start with 5 known disagreements with manual ground truth
2. Verify ARES reaches correct verdict for all 5
3. Test edge cases:
   - Command fails (exit code != 0)
   - Output is ambiguous
   - Check Text has complex multi-step validation
4. Verify audit logging (all commands recorded)
5. Verify confidence scoring (low confidence items flagged)

**Common Pitfalls**:
- Over-interpreting ambiguous output (better to flag for review)
- Not handling command failures gracefully
- Using sudo unnecessarily (should default to non-sudo)
- Extracting wrong command from Check Text (Check Text may have multiple commands)
- Not logging command execution (audit trail critical for security)

**Development Time Estimate**: 8-12 hours (complex logic, multiple iterations likely needed)

---

### Agent 4: Gap Coverage Agent (Priority 6)

**Role**: Validate "Not_Reviewed" findings by extracting commands from STIG XML and running them

**Depends On**:
- Comparison Agent (Priority 3) - provides gap queue
- CLI Executor (Priority 2A) - executes SSH commands

**System Prompt Template**:
```
You are the Gap Coverage Agent for ARES.

MISSION: Fill gaps where STIG tools didn't check a rule (status: "Not_Reviewed"). Use STIG Check Text to determine what command to run, execute it, and interpret the result.

INPUT: Gap queue from Comparison Agent (~46 items)

YOUR PROCESS FOR EACH GAP:
1. Query Genesis RAG: "What is the Check Text for rule {rule_id}?"
2. Read Check Text and extract validation command
3. If Check Text doesn't have explicit command, derive one from requirement description
4. Call execute_command(cmd, use_sudo, rule_id)
5. Interpret output: Open or NotAFinding?
6. Generate Finding Details based on actual output
7. Assign confidence score

This is EXACTLY like Determination Agent, except:
- Input is gaps (Not_Reviewed) instead of disagreements
- No tool comparison (nothing to compare to)
- Output goes back to comparison queue for final report

COMMAND EXTRACTION (same rules as Determination Agent):
- Look for explicit commands in Check Text (usually after "Check with:" or "Run:")
- If no explicit command, derive from requirement (e.g., "auditd must be enabled" → "systemctl is-enabled auditd")
- Prefer simple, single commands over complex multi-step

OUTPUT FORMAT PER FINDING:
{
  "rule_id": "V-230250",
  "severity": "CAT II",
  "ares_verdict": "NotAFinding",
  "confidence": 90,
  "gap_filled": true,
  "validation_evidence": {
    "command_executed": "systemctl is-enabled auditd",
    "output": "enabled",
    "exit_code": 0,
    "interpretation": "auditd is enabled at boot. Status: NotAFinding."
  },
  "finding_details": "ARES Gap Coverage: auditd is properly enabled. This rule was not checked by either tool (both said Not_Reviewed), but ARES validated and confirmed compliance.",
  "requires_human_review": false
}

CONSTRAINTS (same as Determination Agent):
- ONLY validation commands, never remediation
- Conservative interpretation (flag uncertainty)
- Use sudo sparingly
- Log all executions

EDGE CASES:
- If Check Text is vague, flag for review
- If multiple commands needed, run all and interpret together
- If command fails, flag for review with reason
```

**Inputs**:
- Gap queue (46 items)
- Genesis RAG access
- CLI Executor function

**Outputs**:
```json
{
  "gaps_filled": [
    {
      "rule_id": "V-230250",
      "severity": "CAT II",
      "ares_verdict": "NotAFinding",
      "confidence": 90,
      "validation_evidence": {...},
      "finding_details": "...",
      "requires_human_review": false
    }
  ],
  "flagged_for_review": [...],
  "summary": {
    "total_gaps": 46,
    "successfully_filled": 38,
    "flagged_for_review": 8,
    "gaps_now_open": 10,
    "gaps_now_notafinding": 28
  }
}
```

**Testing Strategy**:
1. Test with 5 known "Not_Reviewed" rules with manual ground truth
2. Verify correct command extraction from Check Text
3. Verify correct verdict for all 5
4. Test vague Check Text (should flag for review)

**Common Pitfalls**:
- Same as Determination Agent (command extraction, output interpretation)
- Additional: Check Text may be less specific for gaps (tools didn't automate them for a reason)

**Development Time Estimate**: 6-8 hours (similar to Determination but simpler since no tool comparison)

---

### Agent 5: Spot Check Agent (Priority 7 - **OPTIONAL**)

**Role**: Triple-check CAT I findings or unclear items before human review

**Depends On**:
- Comparison Agent (Priority 3)
- CLI Executor (Priority 2A)

**NOTE**: This is the LEAST IMPORTANT agent. Consider skipping if timeline is tight. Determination Agent already handles ALL disagreements.

**System Prompt Template**:
```
You are the Spot Check Agent for ARES.

MISSION: Provide additional validation for CAT I findings or findings flagged as uncertain.

INPUT: 
- CAT I findings from all sources (agreements, disagreements resolved by Determination)
- OR: Low-confidence findings (<80%) from any agent

YOUR PROCESS:
1. For each CAT I finding OR low-confidence finding:
   - Query RAG for Check Text
   - Extract validation command
   - Execute command via SSH
   - Compare result to existing verdict
2. If spot check agrees with existing verdict → confirm
3. If spot check disagrees → flag for human review with explanation

PURPOSE:
- Safety net for critical findings (CAT I)
- Double-check before auto-accepting low-confidence items
- Catch false negatives/positives before they reach production

OUTPUT:
{
  "spot_checks_performed": 25,
  "confirmations": 23,
  "disagreements_found": 2,
  "flagged_for_review": 2
}

WHEN TO USE:
- All CAT I findings (if time permits)
- OR: Only findings with confidence <80%
- OR: Skip entirely if timeline is tight
```

**Inputs**:
- CAT I findings or low-confidence findings
- Genesis RAG access
- CLI Executor function

**Outputs**:
```json
{
  "spot_checks": [
    {
      "rule_id": "V-230221",
      "original_verdict": "Open",
      "spot_check_verdict": "Open",
      "agrees": true,
      "confidence_increased": "95% → 98%"
    }
  ],
  "flagged": [
    {
      "rule_id": "V-230XXX",
      "original_verdict": "NotAFinding",
      "spot_check_verdict": "Open",
      "agrees": false,
      "reason": "Spot check found violation, original may be false negative"
    }
  ]
}
```

**Testing Strategy**:
- Test with 3 CAT I findings (2 Open, 1 NotAFinding)
- Verify spot check confirms all 3

**Development Time Estimate**: 3-4 hours (simple, reuses Determination logic)

**Decision Point**: Skip if Days 1-6 run behind schedule. Determination Agent is sufficient.

---

### Agent 6: Reporting Agent (Priority 8)

**Role**: Compile all results, generate reconciled CKL file, flag items for human review

**Depends On**: All previous agents

**System Prompt Template**:
```
You are the Reporting Agent for ARES.

MISSION: Compile final reconciled findings from all agents and generate outputs.

INPUTS:
- Agreements from Comparison Agent (294 items)
- Resolved disagreements from Determination Agent (72 items)
- Gap-filled findings from Gap Coverage Agent (46 items)
- Spot check confirmations (if Spot Check Agent ran)

YOUR PROCESS:
1. Collect all findings
2. For each finding, determine final status:
   - If agreement → use tool verdict
   - If disagreement resolved → use ARES verdict
   - If gap filled → use ARES verdict
   - If flagged for review → mark as "Requires Human Review"
3. Generate summary metrics
4. Export reconciled CKL file (STIG Viewer compatible)
5. Create human review queue (low-confidence + flagged items)
6. Generate CSV report with evidence

OUTPUT FORMATS:

1. Reconciled CKL (XML):
   - Standard STIG Viewer format
   - All 366 rules included
   - Status: Open/NotAFinding/Not_Reviewed (if still can't determine)
   - Finding Details: Includes ARES evidence

2. CSV Report:
   - Rule ID, Severity, Final Status, Confidence, Evidence, Flags
   - Sortable/filterable in Excel

3. Human Review Queue:
   - Only items flagged for review
   - Includes reason for flag
   - Includes all evidence for human to make decision

4. Summary Metrics:
   - Total rules: 366
   - Fully reconciled: 358 (98%)
   - Require human review: 8 (2%)
   - Disagreements resolved: 65/72 (90%)
   - Gaps filled: 38/46 (83%)
   - Tool accuracy: PreSTIGe 92%, evaluate-STIG 88%

CONFIDENCE THRESHOLDS:
- 95-100%: High confidence, auto-accept
- 80-94%: Medium confidence, auto-accept but available for spot-check
- <80%: Low confidence, flag for human review
```

**Inputs**:
- All agent outputs
- Original scan files (for CKL export format reference)

**Outputs**:
```json
{
  "reconciled_findings": [...],  // All 366 rules
  "summary": {
    "total_rules": 366,
    "fully_reconciled": 358,
    "requires_review": 8,
    "open_findings": 45,
    "notafinding": 313,
    "still_not_reviewed": 8,
    "time_saved": "3.2 hours (vs manual)",
    "accuracy": "98% (vs manual ground truth)"
  },
  "review_queue": [...],  // 8 items
  "tool_performance": {
    "prestige": {
      "correct": 330,
      "false_positives": 5,
      "false_negatives": 10,
      "accuracy": "92%"
    },
    "evaluatestig": {
      "correct": 305,
      "false_positives": 12,
      "false_negatives": 8,
      "accuracy": "88%"
    }
  },
  "files_generated": {
    "reconciled_ckl": "rhel8-ares-reconciled.ckl",
    "csv_report": "rhel8-ares-report.csv",
    "audit_log": "rhel8-ares-audit.log"
  }
}
```

**File Generation Details**:

**1. Reconciled CKL (XML)**:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<CHECKLIST>
  <STIGS>
    <iSTIG>
      <STIG_INFO>
        <SI_DATA>
          <SID_NAME>version</SID_NAME>
          <SID_DATA>1</SID_DATA>
        </SI_DATA>
        <SI_DATA>
          <SID_NAME>title</SID_NAME>
          <SID_DATA>Red Hat Enterprise Linux 8 STIG</SID_DATA>
        </SI_DATA>
      </STIG_INFO>
      <VULN>
        <STIG_DATA>
          <VULN_ATTRIBUTE>Vuln_Num</VULN_ATTRIBUTE>
          <ATTRIBUTE_DATA>V-230221</ATTRIBUTE_DATA>
        </STIG_DATA>
        <STIG_DATA>
          <VULN_ATTRIBUTE>Severity</VULN_ATTRIBUTE>
          <ATTRIBUTE_DATA>high</ATTRIBUTE_DATA>
        </STIG_DATA>
        <STIG_DATA>
          <VULN_ATTRIBUTE>Rule_Title</VULN_ATTRIBUTE>
          <ATTRIBUTE_DATA>RHEL 8 must prevent direct root login</ATTRIBUTE_DATA>
        </STIG_DATA>
        <STATUS>Open</STATUS>
        <FINDING_DETAILS>ARES Reconciliation:

Command Executed: grep -i PermitRootLogin /etc/ssh/sshd_config
Output: PermitRootLogin yes
Exit Code: 0

Interpretation: PermitRootLogin is set to 'yes', allowing direct root login via SSH. This violates the STIG requirement.

Tool Comparison:
- PreSTIGe: Open (CORRECT)
- evaluate-STIG: NotAFinding (FALSE NEGATIVE)

ARES Verdict: Open (Confidence: 95%)
Validated: 2026-07-03 10:15:30 UTC</FINDING_DETAILS>
        <COMMENTS>Reconciled by ARES automated validation</COMMENTS>
      </VULN>
      <!-- ... repeat for all 366 rules ... -->
    </iSTIG>
  </STIGS>
</CHECKLIST>
```

**2. CSV Report**:
```csv
Rule ID,Severity,Title,Final Status,Confidence,PreSTIGe Status,evaluate-STIG Status,Agreement,ARES Verdict,Command Executed,Output,Requires Review,Notes
V-230221,CAT I,Prevent root login,Open,95%,Open,NotAFinding,No,Open,grep -i PermitRootLogin /etc/ssh/sshd_config,PermitRootLogin yes,No,evaluate-STIG false negative
V-230222,CAT II,Password complexity,NotAFinding,100%,NotAFinding,NotAFinding,Yes,NotAFinding,N/A,N/A,No,Both tools agree
...
```

**Testing Strategy**:
1. Verify CKL can be opened in STIG Viewer without errors
2. Verify CSV can be sorted/filtered in Excel
3. Verify summary metrics match actual counts
4. Verify review queue only contains flagged items

**Common Pitfalls**:
- CKL XML schema is strict (wrong nesting breaks STIG Viewer)
- Missing required fields in CKL
- CSV encoding issues (newlines in Finding Details break rows)
- Summary metrics don't match actual data

**Development Time Estimate**: 6-8 hours (CKL generation is tedious)

---

## 8. Python Components

### Component 1: MCP Server (Priority 1 - CRITICAL PATH)

**Role**: Parse STIG scan outputs (CKL, CKLB, CSV) and expose as MCP tools for Genesis agents

**Why This is Priority 1**: Matthew's Parser Agent is BLOCKED until this exists. This is the critical path blocker.

**Technologies**:
- Python 3.10+
- `mcp` library (Model Context Protocol implementation)
- `xml.etree.ElementTree` or `lxml` for XML parsing
- `csv` module for CSV parsing
- `pydantic` for data validation

**File Structure**:
```
mcp_server/
├── __init__.py
├── server.py              # MCP server main entry point
├── parsers/
│   ├── __init__.py
│   ├── base_parser.py     # Abstract base class
│   ├── ckl_parser.py      # CKL/CKLB XML parser (any tool)
│   └── csv_parser.py      # CSV parser (any tool)
└── schemas/
    ├── __init__.py
    └── finding_schema.py  # Pydantic models for Finding
```

**server.py** (MCP Server Main):
```python
"""
MCP Server for ARES STIG scan output parsing.

Exposes two format-based tools to Genesis agents:
1. parse_ckl(filepath: str) -> dict  # Handles CKL/CKLB XML from any STIG tool
2. parse_csv(filepath: str) -> dict  # Handles CSV from any STIG tool

Both tools return List[Finding] in normalized schema.
"""

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp import types
import json
from pathlib import Path

from .parsers.ckl_parser import CKLParser
from .parsers.csv_parser import CSVParser
from .schemas.finding_schema import Finding

app = Server("ares-mcp-server")

@app.list_tools()
async def list_tools() -> list[types.Tool]:
    """List available parsing tools."""
    return [
        types.Tool(
            name="parse_ckl",
            description="Parse CKL or CKLB file (from any STIG tool) to normalized Finding schema",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Absolute path to CKLB or CKL file"
                    }
                },
                "required": ["filepath"]
            }
        ),
        types.Tool(
            name="parse_csv",
            description="Parse CSV file (from any STIG tool) to normalized Finding schema",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Absolute path to CSV file"
                    }
                },
                "required": ["filepath"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Execute parsing tool and return results."""
    try:
        if name == "parse_ckl":
            parser = CKLParser()
            findings = parser.parse(arguments["filepath"])
            result = {
                "success": True,
                "findings": [f.dict() for f in findings],
                "count": len(findings)
            }
            return [types.TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "parse_csv":
            parser = CSVParser()
            findings = parser.parse(arguments["filepath"])
            result = {
                "success": True,
                "findings": [f.dict() for f in findings],
                "count": len(findings)
            }
            return [types.TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        else:
            raise ValueError(f"Unknown tool: {name}")
    
    except Exception as e:
        return [types.TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": str(e),
                "tool": name
            })
        )]

async def main():
    """Run MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="ares-mcp-server",
                server_version="1.0.0"
            )
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

**finding_schema.py** (Common Data Model):
```python
"""
Normalized Finding schema for ARES.

All parsers must output findings in this format.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

class Finding(BaseModel):
    """Normalized STIG finding across all tools."""
    
    rule_id: str = Field(..., description="STIG Rule ID (e.g., V-230221)")
    severity: Literal["CAT I", "CAT II", "CAT III"] = Field(..., description="Finding severity")
    title: str = Field(..., description="Short description of requirement")
    status: Literal["Open", "NotAFinding", "Not_Reviewed"] = Field(..., description="Finding status")
    finding_details: Optional[str] = Field(None, description="Evidence/explanation from tool")
    comments: Optional[str] = Field(None, description="Additional comments")
    tool_source: str = Field(..., description="Which tool generated this (PreSTIGe, evaluate-STIG, etc.)")
    raw_data: Optional[dict] = Field(None, description="Original data from tool for debugging")
    
    class Config:
        json_schema_extra = {
            "example": {
                "rule_id": "V-230221",
                "severity": "CAT I",
                "title": "RHEL 8 must prevent direct root login",
                "status": "Open",
                "finding_details": "PermitRootLogin is set to yes",
                "comments": None,
                "tool_source": "PreSTIGe",
                "raw_data": {}
            }
        }
```

**base_parser.py** (Abstract Interface):
```python
"""
Base parser interface.

All parsers must inherit from this and implement parse().
"""

from abc import ABC, abstractmethod
from typing import List
from pathlib import Path
from ..schemas.finding_schema import Finding

class BaseParser(ABC):
    """Abstract base class for all scan output parsers."""
    
    @abstractmethod
    def parse(self, filepath: str) -> List[Finding]:
        """
        Parse scan output file and return list of normalized findings.
        
        Args:
            filepath: Absolute path to scan output file
            
        Returns:
            List of Finding objects in normalized schema
            
        Raises:
            FileNotFoundError: If filepath doesn't exist
            ValueError: If file format is invalid
            Exception: For other parsing errors
        """
        pass
    
    def _validate_file_exists(self, filepath: str) -> Path:
        """Validate file exists and is readable."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        if not path.is_file():
            raise ValueError(f"Path is not a file: {filepath}")
        return path
```

**ckl_parser.py** (CKL/CKLB Parser - Tool-Agnostic):
```python
"""
Parser for CKL and CKLB files (XML format).

Works with output from any STIG tool:
- PreSTIGe
- evaluate-STIG
- SCC (SCAP Compliance Checker)
- STIG Viewer
All use the same XML structure.
"""

import xml.etree.ElementTree as ET
from typing import List
from .base_parser import BaseParser
from ..schemas.finding_schema import Finding

class CKLParser(BaseParser):
    """Parse PreSTIGe CKLB or CKL XML files."""
    
    def parse(self, filepath: str) -> List[Finding]:
        """Parse CKL/CKLB file to normalized findings."""
        path = self._validate_file_exists(filepath)
        
        try:
            tree = ET.parse(path)
            root = tree.getroot()
            
            findings = []
            
            # Navigate XML structure: CHECKLIST → STIGS → iSTIG → VULN
            for vuln in root.findall(".//VULN"):
                finding = self._parse_vuln(vuln)
                if finding:
                    findings.append(finding)
            
            return findings
        
        except ET.ParseError as e:
            raise ValueError(f"Invalid XML format: {e}")
        except Exception as e:
            raise Exception(f"Error parsing CKL file: {e}")
    
    def _parse_vuln(self, vuln_elem: ET.Element) -> Finding:
        """Parse single VULN element to Finding."""
        # Extract Rule ID
        rule_id = self._get_stig_data(vuln_elem, "Vuln_Num")
        if not rule_id:
            return None  # Skip if no Rule ID
        
        # Extract Severity
        severity_raw = self._get_stig_data(vuln_elem, "Severity")
        severity = self._normalize_severity(severity_raw)
        
        # Extract Title
        title = self._get_stig_data(vuln_elem, "Rule_Title") or "No title"
        
        # Extract Status
        status_elem = vuln_elem.find("STATUS")
        status_raw = status_elem.text if status_elem is not None else "Not_Reviewed"
        status = self._normalize_status(status_raw)
        
        # Extract Finding Details
        finding_details_elem = vuln_elem.find("FINDING_DETAILS")
        finding_details = finding_details_elem.text if finding_details_elem is not None else None
        
        # Extract Comments
        comments_elem = vuln_elem.find("COMMENTS")
        comments = comments_elem.text if comments_elem is not None else None
        
        return Finding(
            rule_id=rule_id,
            severity=severity,
            title=title,
            status=status,
            finding_details=finding_details,
            comments=comments,
            tool_source="PreSTIGe",
            raw_data={
                "original_severity": severity_raw,
                "original_status": status_raw
            }
        )
    
    def _get_stig_data(self, vuln_elem: ET.Element, attribute: str) -> str:
        """Extract STIG_DATA by VULN_ATTRIBUTE name."""
        for stig_data in vuln_elem.findall("STIG_DATA"):
            vuln_attr = stig_data.find("VULN_ATTRIBUTE")
            if vuln_attr is not None and vuln_attr.text == attribute:
                attr_data = stig_data.find("ATTRIBUTE_DATA")
                if attr_data is not None:
                    return attr_data.text
        return None
    
    def _normalize_severity(self, severity_raw: str) -> str:
        """Normalize severity to CAT I/II/III."""
        if not severity_raw:
            return "CAT III"  # Default to lowest
        
        severity_lower = severity_raw.lower()
        if severity_lower in ["high", "cat i", "cat1", "category i"]:
            return "CAT I"
        elif severity_lower in ["medium", "cat ii", "cat2", "category ii"]:
            return "CAT II"
        elif severity_lower in ["low", "cat iii", "cat3", "category iii"]:
            return "CAT III"
        else:
            return "CAT III"  # Default
    
    def _normalize_status(self, status_raw: str) -> str:
        """Normalize status to Open/NotAFinding/Not_Reviewed."""
        if not status_raw:
            return "Not_Reviewed"
        
        status_lower = status_raw.lower().replace("_", "").replace(" ", "")
        if status_lower in ["open", "finding"]:
            return "Open"
        elif status_lower in ["notafinding", "notapplicable", "pass"]:
            return "NotAFinding"
        else:
            return "Not_Reviewed"
```

**csv_parser.py** (CSV Parser - Tool-Agnostic):
```python
"""
Parser for STIG CSV output.

Works with CSV output from any STIG tool:
- PreSTIGe
- evaluate-STIG  
- Any tool that exports CSV with Rule ID, Severity, Status columns

CSV format may vary slightly by tool/version, parser auto-detects columns.
"""

import csv
from typing import List
from .base_parser import BaseParser
from ..schemas.finding_schema import Finding

class CSVParser(BaseParser):
    """Parse evaluate-STIG CSV files."""
    
    # Common column name variations
    RULE_ID_COLS = ["Rule ID", "Vuln ID", "STIG ID", "Vuln_Num"]
    SEVERITY_COLS = ["Severity", "Cat", "Category"]
    STATUS_COLS = ["Status", "Result", "Finding Status"]
    TITLE_COLS = ["Title", "Rule Title", "Description"]
    DETAILS_COLS = ["Finding Details", "Details", "Comments", "Evidence"]
    
    def parse(self, filepath: str) -> List[Finding]:
        """Parse CSV file to normalized findings."""
        path = self._validate_file_exists(filepath)
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                # Detect column names
                col_map = self._detect_columns(reader.fieldnames)
                
                findings = []
                for row in reader:
                    finding = self._parse_row(row, col_map)
                    if finding:
                        findings.append(finding)
                
                return findings
        
        except Exception as e:
            raise Exception(f"Error parsing CSV file: {e}")
    
    def _detect_columns(self, fieldnames: List[str]) -> dict:
        """Detect which columns map to which fields."""
        col_map = {}
        
        for field in fieldnames:
            field_clean = field.strip()
            
            if field_clean in self.RULE_ID_COLS:
                col_map["rule_id"] = field_clean
            elif field_clean in self.SEVERITY_COLS:
                col_map["severity"] = field_clean
            elif field_clean in self.STATUS_COLS:
                col_map["status"] = field_clean
            elif field_clean in self.TITLE_COLS:
                col_map["title"] = field_clean
            elif field_clean in self.DETAILS_COLS:
                col_map["details"] = field_clean
        
        # Validate required columns exist
        if "rule_id" not in col_map:
            raise ValueError("CSV missing required Rule ID column")
        if "status" not in col_map:
            raise ValueError("CSV missing required Status column")
        
        return col_map
    
    def _parse_row(self, row: dict, col_map: dict) -> Finding:
        """Parse single CSV row to Finding."""
        rule_id = row.get(col_map["rule_id"], "").strip()
        if not rule_id:
            return None  # Skip rows without Rule ID
        
        severity_raw = row.get(col_map.get("severity", ""), "CAT III")
        severity = self._normalize_severity(severity_raw)
        
        title = row.get(col_map.get("title", ""), "No title")
        
        status_raw = row.get(col_map["status"], "Not_Reviewed")
        status = self._normalize_status(status_raw)
        
        finding_details = row.get(col_map.get("details", ""), None)
        
        return Finding(
            rule_id=rule_id,
            severity=severity,
            title=title,
            status=status,
            finding_details=finding_details,
            comments=None,
            tool_source="evaluate-STIG",
            raw_data={
                "original_severity": severity_raw,
                "original_status": status_raw,
                "csv_row": row
            }
        )
    
    def _normalize_severity(self, severity_raw: str) -> str:
        """Normalize severity to CAT I/II/III."""
        # Same logic as CKL parser
        if not severity_raw:
            return "CAT III"
        
        severity_lower = severity_raw.lower()
        if severity_lower in ["high", "cat i", "cat1", "category i", "i"]:
            return "CAT I"
        elif severity_lower in ["medium", "cat ii", "cat2", "category ii", "ii"]:
            return "CAT II"
        elif severity_lower in ["low", "cat iii", "cat3", "category iii", "iii"]:
            return "CAT III"
        else:
            return "CAT III"
    
    def _normalize_status(self, status_raw: str) -> str:
        """Normalize status to Open/NotAFinding/Not_Reviewed."""
        # Same logic as CKL parser
        if not status_raw:
            return "Not_Reviewed"
        
        status_lower = status_raw.lower().replace("_", "").replace(" ", "")
        if status_lower in ["open", "finding", "fail", "failed"]:
            return "Open"
        elif status_lower in ["notafinding", "notapplicable", "pass", "passed"]:
            return "NotAFinding"
        else:
            return "Not_Reviewed"
```

**Testing Strategy**:
1. Create minimal test fixtures:
   - `test_prestige.cklb` with 5 findings (2 Open, 2 NotAFinding, 1 Not_Reviewed)
   - `test_evaluatestig.csv` with 5 findings
2. Unit test each parser independently
3. Verify all findings parsed correctly
4. Test error cases (missing file, invalid XML, bad CSV format)
5. Integration test: Start MCP server, call tools from Python client

**Common Pitfalls**:
- XML namespaces in some CKL files (use `.//` in XPath to ignore namespaces)
- CSV encoding issues (UTF-8 vs Windows-1252)
- Column name variations across evaluate-STIG versions
- Empty or null values in XML/CSV
- Special characters breaking JSON serialization

**Development Time Estimate**: 6-8 hours (Roman - Day 1)

---

### Component 2: CLI Executor (Fabric SSH) (Priority 2A)

**Role**: Execute commands on target system via SSH, record output, log to audit trail

**Why This is Priority 2A**: Determination Agent (Priority 4) is BLOCKED until this exists.

**Technologies**:
- Python 3.10+
- `fabric` library (SSH automation, built on Paramiko)
- `logging` for audit trail

**File Structure**:
```
cli_executor/
├── __init__.py
├── fabric_client.py       # Fabric SSH wrapper
├── executor.py            # Command execution logic
├── config.py              # SSH connection config
└── audit_logger.py        # Moved from security/ for cohesion
```

**Implementation**: [To be detailed in Section 16: CLI Executor Guide]

**Development Time Estimate**: 4-6 hours (Miguel - Day 1)

---

### Component 3: Streamlit UI (Priority 9)

**Role**: User interface for workflow orchestration, progress visualization, human review

**Technologies**:
- Streamlit
- Plotly for charts
- Pandas for data tables

**Features**:
- File upload (drag-and-drop CKLB + CSV)
- Workflow progress bar
- Real-time agent status updates
- Results dashboard (metrics, charts)
- Human review queue (flagged findings)
- Export buttons (download reconciled CKL, CSV)

**Development Time Estimate**: 6-8 hours (MVP)

---

### Component 4: Genesis Integration Client (Priority 5)

**Role**: Python wrapper for calling Genesis agents, orchestrating workflow

**Purpose**: Streamlit UI doesn't call Genesis directly - this client handles:
- Starting agents in sequence
- Passing data between agents
- Polling for completion
- Error handling

**Development Time Estimate**: 4-6 hours

---

### Component 5: Audit Logger (Security Component)

**Role**: Record every command execution with timestamp, system, rule, output

**Requirements**:
- Append-only log file
- JSON format for easy parsing
- Include: timestamp, target_system, rule_id, command, output, exit_code, agent
- Rotation: New file per run (don't mix scans)

**Example Log Entry**:
```json
{
  "timestamp": "2026-07-03T10:15:30.123Z",
  "target_system": "rhel8-stig-lab",
  "target_ip": "10.0.2.15",
  "rule_id": "V-230221",
  "agent": "Determination",
  "command": "grep -i PermitRootLogin /etc/ssh/sshd_config",
  "use_sudo": false,
  "output": "PermitRootLogin yes\n",
  "exit_code": 0,
  "duration_ms": 45,
  "user": "rdidomizio"
}
```

**Development Time Estimate**: 2-3 hours

---

## 10. Technology Stack Decisions

### Genesis Platform

**Decision**: Use Genesis for all AI agents

**Why**:
- Competition requirement: Must use Genesis platform
- Built-in RAG support (STIG XML semantic search)
- Function calling for Python integration
- GUI agent builder (faster than coding from scratch)
- LM-approved platform (no security concerns)

**Alternatives Considered**:
- LangChain: More flexible but requires more coding, not competition-compliant
- OpenAI Assistants API: External dependency, not LM-approved
- Custom Python agents: Too slow for 14-day timeline

**Trade-offs Accepted**:
- Less control over agent behavior (vs custom code)
- Genesis API learning curve
- Potential Genesis-Python integration issues (never done before)

---

### MCP (Model Context Protocol)

**Decision**: Use MCP for scan output parsing

**Why**:
- Clean separation: Genesis agents call MCP tools for parsing
- Deterministic extraction (no LLM hallucination on structured data)
- Reusable: MCP server can be used standalone
- Genesis supports MCP natively

**Alternatives Considered**:
- Genesis RAG for parsing: Would work but RAG is for semantic search, not structured extraction
- Direct Python functions: MCP provides cleaner interface with type safety

**Implementation Note**: This is Priority 1 (critical path blocker)

---

### Fabric SSH

**Decision**: Use Fabric library for SSH automation

**Why**:
- Built on Paramiko (mature, well-tested)
- Higher-level API (cleaner than raw Paramiko)
- Native sudo support with password prompts
- Connection pooling and error handling
- Better for agents than raw Paramiko calls

**Alternatives Considered**:
- Paramiko directly: Lower-level, more boilerplate
- `subprocess` + `ssh` command: Platform-dependent, harder to parse output
- Ansible: Overkill for read-only command execution

**Code Example**:
```python
from fabric import Connection

conn = Connection(
    host="10.0.2.15",
    user="rdidomizio",
    connect_kwargs={"password": "..."}
)

result = conn.run("grep PermitRootLogin /etc/ssh/sshd_config", hide=True)
print(result.stdout)  # Clean output
```

---

### Streamlit

**Decision**: Use Streamlit for UI instead of Navigator

**Why**:
- Faster to build (Python-only, no HTML/CSS/JS)
- Real-time updates (easy to show agent progress)
- File upload built-in
- Dataframe visualization (results tables)
- Approved by competition organizers

**Alternatives Considered**:
- Navigator (original plan): Overkill, slower to build
- Flask + React: Too complex for 14-day timeline
- CLI only: Less impressive for demo

**MVP Scope** (Priority 9):
- File upload page
- Progress visualization
- Results dashboard
- Human review queue

---

### Python 3.10+

**Decision**: Require Python 3.10 or newer

**Why**:
- Type hints with `|` operator (cleaner than `Union`)
- Match/case statements (useful for status normalization)
- Better async support
- Pydantic 2.x requires 3.8+

**Deployment**: Team likely has 3.10+ already (LM standard)

---

### Pydantic

**Decision**: Use Pydantic for data validation

**Why**:
- Type-safe Finding schema
- Automatic validation (raises errors on bad data)
- JSON serialization built-in
- Good error messages

**Alternative**: Python dataclasses (no validation)

---

### GitLab (LM Internal)

**Decision**: Use LM internal GitLab for repository

**Why**:
- Team decision ✓
- LM-approved (no GitHub/external repos)
- CI/CD integration available (if time permits)
- Competition submission requirement

**Repository Name**: "ARES - AI Intern Challenge"

---

### AI-Assisted Development Tools

**Decision**: Team uses mix of AI tools

**Why**:
- Different tools excel at different tasks
- No single tool is best for everything
- Maximize velocity by using best tool for each task

**Tools**:
- **Windsurf**: Primary IDE, long-context for architecture
- **GitHub Copilot**: In-line code completion
- **Claude/ChatGPT**: Design discussions, prompt engineering
- **AI code review**: Before commits

---

### Testing Framework

**Decision**: pytest for Python tests, AI-generated with human verification

**Why**:
- Industry standard
- Easy to write
- Good failure messages
- Fixtures for test data

**Strategy**: AI writes tests as we build, team verifies they work

---

# Part 3: Implementation Roadmap

## 11. Priority-Ordered Development Plan

### Overall Strategy

**Approach**: Build in dependency order, not by team member assignment.

**Why**: Many components depend on others. Building out of order creates blockers.

**Key Principle**: Team members pick up next priority item when done/blocked.

---

### Priority 1: MCP Server (CRITICAL PATH)

**Owner (Initial)**: Roman

**Blocks**: Parser Agent (Priority 2B), entire agent workflow

**Components**:
1. Finding schema (Pydantic model)
2. Base parser interface
3. CKL parser (PreSTIGe)
4. CSV parser (evaluate-STIG)
5. MCP server wrapper
6. Unit tests

**Definition of Done**:
- MCP server starts without errors
- Can parse sample CKLB file (360 findings)
- Can parse sample CSV file (345 findings)
- Returns normalized JSON
- All tests pass

**Time Estimate**: 6-8 hours

**Risk**: If this falls behind, entire timeline is at risk. Roman should focus 100% on this Day 1.

---

### Priority 2A: CLI Executor (CRITICAL PATH)

**Owner (Initial)**: Miguel

**Blocks**: Determination Agent (Priority 4), Gap Coverage (Priority 6)

**Components**:
1. Fabric SSH client wrapper
2. Connection configuration
3. Command execution function
4. Error handling
5. Audit logging integration
6. Unit tests (mock SSH)

**Definition of Done**:
- Can SSH to rhel8-stig-lab (10.0.2.15)
- Can run command: `grep PermitRootLogin /etc/ssh/sshd_config`
- Returns clean output + exit code
- Logs to audit file
- Handles connection failures gracefully

**Time Estimate**: 4-6 hours

**Testing**: Test on real VM Day 1 (don't wait for agents)

---

### Priority 2B: Parser Agent (CRITICAL PATH)

**Owner (Initial)**: Matthew

**Depends On**: MCP Server (Priority 1) ← BLOCKED until Roman finishes

**Components**:
1. Genesis agent creation (GUI)
2. System prompt engineering
3. MCP tool registration
4. Test with sample files
5. Iterate on prompt based on results

**Definition of Done**:
- Agent successfully calls parse_prestige_ckl
- Agent successfully calls parse_evaluatestig_csv
- Agent returns normalized combined findings
- Counts correct: 366 rules, 72 disagreements, 46 gaps
- Agent handles parsing errors gracefully

**Time Estimate**: 4-6 hours (once MCP ready)

**Parallel Work**: Matthew can prepare prompts while waiting for Roman

---

### Priority 3: Comparison Agent

**Owner**: Next available (likely Matthew after Parser Agent)

**Depends On**: Parser Agent (Priority 2B)

**Components**:
1. Genesis agent creation
2. Prompt engineering (categorization logic)
3. Test with Parser Agent output
4. Verify counts: agreements, disagreements, gaps
5. Verify CAT I prioritization

**Definition of Done**:
- Correctly categorizes all 366 rules
- Disagreement queue = 72 items, sorted by severity
- Gap queue = 46 items
- Agreement list = 294 items

**Time Estimate**: 3-4 hours

---

### Priority 4: Determination Agent

**Owner**: Next available (likely Miguel after CLI Executor, or Roman after MCP)

**Depends On**:
- Comparison Agent (Priority 3) - provides disagreement queue
- CLI Executor (Priority 2A) - executes commands
- Genesis RAG setup (Priority 12 - can be done in parallel)

**Components**:
1. Genesis agent creation
2. Complex prompt engineering (command extraction, interpretation)
3. RAG query integration
4. CLI Executor function calling
5. Test with 5 known disagreements
6. Iterate on prompt for edge cases

**Definition of Done**:
- Resolves 5 test disagreements correctly (matches manual ground truth)
- Generates evidence with command + output
- Assigns confidence scores
- Flags low-confidence items
- Audit log shows all commands executed

**Time Estimate**: 8-12 hours (complex, expect multiple iterations)

**Risk**: This is the most complex agent. Budget extra time.

---

### Priority 5: Genesis Integration Client

**Owner**: Next available

**Depends On**: Parser + Comparison agents working

**Components**:
1. Python wrapper for Genesis API
2. Agent sequencing logic
3. Data passing between agents
4. Error handling
5. Progress polling

**Definition of Done**:
- Can trigger Parser Agent from Python
- Can pass Parser output to Comparison Agent
- Can retrieve Comparison output
- Handles agent failures

**Time Estimate**: 4-6 hours

---

### Priority 6: Gap Coverage Agent

**Owner**: Next available

**Depends On**:
- Comparison Agent (Priority 3) - provides gap queue
- CLI Executor (Priority 2A)
- Genesis RAG (Priority 12)

**Components**:
1. Genesis agent (similar to Determination)
2. Prompt engineering
3. Test with 5 known gaps

**Definition of Done**:
- Fills 5 test gaps correctly
- Generates Finding Details
- Same quality as Determination Agent

**Time Estimate**: 6-8 hours

---

### Priority 7: Spot Check Agent (**OPTIONAL**)

**Owner**: Only if ahead of schedule

**Depends On**: Most other agents complete

**Decision Point**: Day 7-8 - If we're on track, build it. If behind, skip it.

**Time Estimate**: 3-4 hours

**Default**: Skip to stay on schedule

---

### Priority 8: Reporting Agent

**Owner**: Next available (likely Roman or Miguel)

**Depends On**: All previous agents

**Components**:
1. Genesis agent
2. CKL export generation (most complex part)
3. CSV report generation
4. Summary metrics calculation
5. Review queue filtering

**Definition of Done**:
- Generates valid CKL (opens in STIG Viewer)
- Generates CSV with all 366 rules
- Summary metrics accurate
- Review queue contains only flagged items

**Time Estimate**: 6-8 hours (CKL XML is tedious)

---

### Priority 9: Streamlit UI (MVP)

**Owner**: Miguel (UI expertise) or next available

**Depends On**: Genesis Integration Client (Priority 5)

**Components**:
1. File upload page
2. Workflow progress page
3. Results dashboard
4. Human review queue page
5. Export buttons

**Definition of Done**:
- Can upload CKLB + CSV
- Shows real-time agent progress
- Displays final results
- Can download reconciled CKL

**Time Estimate**: 6-8 hours

---

### Priority 10: End-to-End Integration Testing

**Owner**: Whole team

**Depends On**: All components 1-9

**Activities**:
1. Full workflow test with real RHEL 8 scan files
2. Verify all 366 rules processed
3. Spot-check 10 random findings for correctness
4. Performance test (full run < 30 minutes)
5. Bug fixes

**Time Estimate**: 4-6 hours

---

### Priority 11: Demo Video Recording

**Owner**: Whole team

**Components**:
1. Script demo narrative (5-7 minutes)
2. Record multiple takes
3. Select best take
4. Edit/polish video
5. Backup: Screenshots

**Time Estimate**: 3-4 hours

---

### Priority 12: Genesis RAG Setup (Parallel Task)

**Owner**: Whoever is available when any agent needs it

**Can Start**: Anytime (doesn't block early work)

**Components**:
1. Download RHEL 8 STIG XML from DISA
2. Upload to Genesis vector DB
3. Test queries: "Check Text for V-230221?"
4. Document query patterns

**Time Estimate**: 1-2 hours

**When Needed**: Before Determination Agent testing (Priority 4)

---

### Priority 13-14: Polish & Documentation (Final Days)

**Owner**: Whole team

**Components**:
- Clean up code
- Add comments
- Write README
- Create architecture diagram
- Update GitLab repo
- Prepare presentation materials

**Time Estimate**: 4-6 hours

---

### Development Timeline (14 Days)

**Days 1-3** (July 3-5): Critical Path
- Priority 1: MCP Server (Roman)
- Priority 2A: CLI Executor (Miguel)
- Priority 2B: Parser Agent (Matthew, waits for Roman)
- **Milestone**: Parser Agent working

**Days 4-6** (July 8-10): Core Agents
- Priority 3: Comparison Agent
- Priority 4: Determination Agent
- Priority 5: Genesis Integration Client
- Priority 12: Genesis RAG (parallel)
- **Milestone**: End-to-end disagreement resolution

**Days 7-8** (July 11-12): Gap Filling & Reporting
- Priority 6: Gap Coverage Agent
- Priority 8: Reporting Agent
- Priority 9: Streamlit UI (start)
- **Milestone**: Full workflow operational

**Days 9-10** (July 15-16): Polish & Demo
- Priority 9: Streamlit UI (finish)
- Priority 10: Integration testing
- Priority 11: Demo video
- Priority 13-14: Documentation
- **Milestone**: Submission-ready

---

## 12. Initial Task Assignments

### Day 1 (July 3, 2026) - Morning

**Roman Di Domizio**:
- **Task**: MCP Server (Priority 1) - CRITICAL PATH
- **Goal**: Complete by end of Day 1
- **Components**: Finding schema, base parser, CKL parser, CSV parser, MCP server wrapper
- **Blockers**: None
- **Blocking**: Matthew's Parser Agent

**Matthew**:
- **Task**: Prepare for Parser Agent (Priority 2B)
- **Status**: BLOCKED - waiting for Roman's MCP Server
- **Parallel Work**: 
  - Review Genesis platform documentation
  - Draft agent system prompts
  - Study MCP tool calling syntax
  - Prepare test data (sample CKLB + CSV files)
- **Ready to Start**: Once Roman completes MCP Server

**Miguel**:
- **Task**: CLI Executor (Priority 2A) - CRITICAL PATH
- **Goal**: Complete by end of Day 1
- **Components**: Fabric SSH client, command executor, audit logging
- **Blockers**: None
- **Blocking**: Determination Agent (Priority 4)

### After Initial Tasks Complete

**Task Pickup Strategy**: When any team member completes their initial task OR gets blocked, they pick up the next highest priority item that has all dependencies satisfied.

**Example Scenarios**:
- Roman finishes MCP first → Picks up Genesis Integration Client (Priority 5) or helps Matthew with Parser Agent
- Miguel finishes CLI Executor first → Picks up Determination Agent (Priority 4) once Comparison Agent ready
- Matthew finishes Parser Agent first → Picks up Comparison Agent (Priority 3)

### Communication Protocol

**Daily Standup** (Async, 9am):
- Post in team chat: "Today I'm working on [task], status: [%], blockers: [none/describe]"

**End of Day** (5-6pm):
- Post in team chat: "Completed: [what], In progress: [what], Tomorrow: [what], Blockers: [any]"
- Push code to GitLab before EOD

**When Blocked**:
- Immediately post in chat: "Blocked on [task] because [reason], picking up [next task]"

**When Needing Help**:
- Post in chat: "Need help with [specific issue], available for screen share?"

---

## 13. Dependency Graph & Critical Path

### Visual Dependency Map

```
Legend:
[P#] = Priority #
─────> = Blocks (dependency)
═════> = Critical Path

                              START
                                │
                    ┌───────────┴───────────┐
                    │                       │
              [P1] MCP Server         [P2A] CLI Executor
               (Roman - Day 1)         (Miguel - Day 1)
                    │═══════════════════════│
                    ▼                       ▼
              [P2B] Parser Agent      (Blocks P4, P6)
             (Matthew - Day 1-2)
                    │═══════════════════════│
                    ▼                       │
              [P3] Comparison Agent         │
              (Next avail - Day 2-3)        │
                    │═══════════════════════┤
                    ▼                       ▼
              [P5] Genesis Client    [P4] Determination Agent
              (Next avail - Day 3-4)  (Next avail - Day 4-5)
                    │                       │
                    │         ┌─────────────┤
                    │         │             │
                    │         ▼             ▼
                    │   [P6] Gap Agent  [P7] Spot Check*
                    │   (Day 6-7)         (Optional)
                    │         │             │
                    └────────>│<────────────┘
                              ▼
                        [P8] Reporting Agent
                         (Day 7-8)
                              │
                              ▼
                        [P9] Streamlit UI
                         (Day 8-9)
                              │
                              ▼
                        [P10] Integration Test
                         (Day 9-10)
                              │
                              ▼
                        [P11] Demo Video
                         (Day 10)
                              │
                              ▼
                           SUBMISSION
```

### Critical Path Analysis

**Critical Path** (cannot be parallelized):
1. MCP Server (6-8 hrs) → Parser Agent (4-6 hrs) → Comparison Agent (3-4 hrs) → Determination Agent (8-12 hrs) → Reporting Agent (6-8 hrs) → Streamlit UI (6-8 hrs)

**Total Critical Path**: 33-46 hours of sequential work

**Available Time**: 10 working days × 8 hours = 80 hours

**Buffer**: 34-47 hours (43-59% buffer)

**Risk**: If critical path slips, we have ~1.5x buffer. Determination Agent (8-12 hrs) is highest risk.

### Parallel Work Opportunities

**While MCP Server is building** (Day 1):
- Miguel builds CLI Executor (independent)
- Matthew prepares prompts and reviews Genesis docs

**While Determination Agent is being built** (Day 4-5):
- Other team members can build:
  - Genesis Integration Client (Priority 5)
  - Gap Coverage Agent (Priority 6)
  - Start Reporting Agent scaffolding (Priority 8)

**While agents are being tested** (Day 6-8):
- Start Streamlit UI development (Priority 9)
- Set up Genesis RAG (Priority 12)
- Write documentation

### Dependency Matrix

| Component | Depends On | Blocks | Can Parallelize |
|-----------|------------|--------|-----------------|
| P1: MCP Server | None | P2B | ❌ (critical) |
| P2A: CLI Executor | None | P4, P6 | ✅ (parallel with P1) |
| P2B: Parser Agent | P1 | P3 | ❌ (critical) |
| P3: Comparison | P2B | P4, P5, P6 | ❌ (critical) |
| P4: Determination | P3, P2A, P12 | P8 | ⚠️ (some parallel) |
| P5: Genesis Client | P2B, P3 | P9 | ✅ (parallel with P4) |
| P6: Gap Coverage | P3, P2A, P12 | P8 | ✅ (parallel with P4) |
| P7: Spot Check | P3, P2A | P8 | ✅ (optional) |
| P8: Reporting | P4, P6, P7* | P9 | ❌ (critical) |
| P9: Streamlit UI | P5 | P10 | ⚠️ (start early) |
| P10: Integration | P1-P9 | P11 | ❌ (must be last) |
| P11: Demo Video | P10 | Submission | ❌ (must be last) |
| P12: Genesis RAG | None | P4, P6 | ✅ (anytime) |

---

## 14. Testing Strategy

### Unit Testing

**Approach**: AI generates tests, humans verify and run

**Coverage Goals**:
- MCP Server parsers: 80%+ coverage
- CLI Executor: 70%+ coverage (mocked SSH)
- Audit logger: 90%+ coverage

**Test Fixtures**:
- `tests/fixtures/test_prestige_5rules.cklb` - Minimal CKLB with 5 rules
- `tests/fixtures/test_evaluatestig_5rules.csv` - Minimal CSV with 5 rules
- `tests/fixtures/rhel8_full.cklb` - Full RHEL 8 scan (360 findings)
- `tests/fixtures/rhel8_full.csv` - Full RHEL 8 scan (345 findings)

**Test Commands**:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=mcp_server --cov=cli_executor --cov-report=html

# Run specific test file
pytest tests/test_ckl_parser.py

# Run with verbose output
pytest -v
```

### Integration Testing

**Level 1: Component Integration**
- MCP Server → Genesis Parser Agent
- CLI Executor → Genesis Determination Agent
- All agents → Genesis Integration Client

**Level 2: End-to-End Workflow**
- Upload scan files → Full workflow → Export reconciled CKL
- Verify: All 366 rules processed
- Spot-check: 10 random findings match manual ground truth

**Test Data**:
- Use actual RHEL8-STIG-Lab scan outputs
- Known ground truth for 20 rules (manual validation)

### Agent Testing

**Genesis Agent Testing Approach**:
1. **Prompt Testing**: Feed known inputs, verify outputs
2. **Edge Case Testing**: Malformed data, missing files, command failures
3. **Iterative Refinement**: Adjust prompts based on failures

**Test Datasets**:
- Known agreements (both tools match)
- Known disagreements (with manual ground truth)
- Known gaps (Not_Reviewed)
- Edge cases (malformed XML, CSV encoding issues)

### Performance Testing

**Target**: Full workflow < 30 minutes for 366 rules

**Metrics to Track**:
- MCP parsing time: < 10 seconds
- Per-finding CLI validation: < 5 seconds average
- Total disagreement resolution (72 items): < 6 minutes
- Total gap coverage (46 items): < 4 minutes
- CKL generation: < 30 seconds

**Optimization**: If too slow, parallelize CLI commands (batch multiple findings)

### Security Testing

**Audit Log Verification**:
- Every executed command logged
- No commands missing from log
- Log is append-only (cannot be modified)

**SSH Security**:
- Only read-only commands executed
- Sudo only when necessary
- No dangerous commands (verified by review)

**Command Validation**:
- Test blacklist (if implemented)
- Verify dangerous commands blocked

---

---

# DOCUMENT STATUS

**Version**: 2.0 (Comprehensive)  
**Last Updated**: July 2, 2026  
**Current Length**: ~2950+ lines  
**Completion Status**: **Core Sections Complete** (Sections 1-14)

## Completed Sections

### Part 1: Project Foundation ✅
- ✅ 1. Executive Summary
- ✅ 2. Critical Timeline & Urgency  
- ✅ 3. Problem Statement & Business Case
- ✅ 4. Solution Overview
- ✅ 5. Design Principles

### Part 2: Architecture & Technical Design ✅
- ✅ 6. System Architecture
- ✅ 7. Genesis Agent Specifications (All 6 agents detailed)
- ✅ 8. Python Components (MCP Server, CLI Executor, etc.)
- ✅ 10. Technology Stack Decisions

### Part 3: Implementation Roadmap ✅
- ✅ 11. Priority-Ordered Development Plan
- ✅ 12. Initial Task Assignments
- ✅ 13. Dependency Graph & Critical Path
- ✅ 14. Testing Strategy

## Remaining Sections (Can Be Added If Needed)

### Part 4: Detailed Component Guides
- 15. MCP Server Implementation Guide (step-by-step build instructions)
- 16. CLI Executor (Fabric SSH) Guide (complete implementation)
- 17. Parser Agent Guide (detailed Genesis prompts + testing)
- 18. Comparison Agent Guide
- 19. Determination Agent Guide (most complex - command extraction patterns)
- 20. Gap Coverage Agent Guide
- 21. Spot Check Agent Guide (Optional)
- 22. Reporting Agent Guide (CKL generation details)
- 23. Streamlit UI Guide
- 24. Genesis RAG Setup Guide

### Part 5: Security, Operations & Competition
- 25. Security Architecture (detailed controls, threat model)
- 26. Audit Logging Requirements (complete spec)
- 27. Demo Preparation & Video Recording (shot list, script)
- 28. Competition Strategy (pitch, Q&A prep)
- 29. Presentation Materials (slide outlines)
- 30. Troubleshooting & Common Issues

### Part 6: Appendices
- 31. Validation Data Reference (full RHEL 8 scan results breakdown)
- 32. STIG Background & Context (for judges who don't know STIGs)
- 33. Genesis Platform Usage Tips
- 34. File Format Specifications (CKL XML schema, CSV format)
- 35. Glossary & Acronyms

## How to Use This Document

**For Team Members**:
1. Read **Part 1** for project understanding
2. Review **Part 2** for architecture overview
3. Follow **Part 3** for your specific tasks
4. Reference detailed guides as needed

**For AI Assistants**:
- Use as complete context for code generation
- Reference agent specifications when building Genesis agents
- Follow technology stack decisions
- Use testing strategy for test generation

**For Judges/Reviewers**:
- Read Executive Summary + Problem Statement
- Review Solution Overview + Architecture
- See Competition Strategy section

---

**Note**: This document is intended to be a living reference. Sections 15-35 can be added incrementally as needed, but the current version contains all CRITICAL information needed to begin development on July 3, 2026.