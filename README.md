# ARES: Automated Reconciliation and Evidence for STIGs

**LM AI Intern Challenge 2026 Submission**

## Overview

ARES is an AI-powered meta-validation system that reconciles STIG compliance scan outputs from multiple tools by autonomously connecting to target systems via SSH and running validation commands to determine ground truth.

**Key Innovation**: No other AI STIG tool performs autonomous CLI validation.

**Problem Solved**: When 2+ STIG scanners disagree, manual validation takes 3-4 hours per system. ARES automates this using AI agents that read STIG requirements, extract validation commands, execute them remotely, and interpret results - reducing validation time by 80-90%.

## Getting started

To make it easy for you to get started with ARES, follow the installation and usage instructions below.

### Prerequisites
- Python 3.10+
- SSH access to target system (rhel8-stig-lab: 10.0.2.15)
- Genesis Platform account
- RHEL 8 STIG XML uploaded to Genesis RAG

### Installation

```bash
# Clone repository
git clone https://gitlab.us.lmco.com/e485025/ares-ai-intern-challenge.git
cd ares-ai-intern-challenge

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest
```

### Usage

```bash
# Start MCP server (terminal 1)
python -m mcp_server.server

# Start Streamlit UI (terminal 2)
streamlit run ui/streamlit_app.py

# Upload scan files via UI:
# - tool1-scan.ckl or .csv (e.g., PreSTIGe .ckl output)
# - tool2-scan.csv (e.g., evaluate-STIG .csv output)
# Note: CKLB (binary CKL) is NOT supported in MVP - CKL XML and CSV only

# Workflow runs automatically, results displayed in UI
```

## MCP Server Deployment

### Current Status: ⚠️ Awaiting Panel Group Access

The ARES MCP Server is built and ready for deployment to AI Factory's PCell OpenShift infrastructure, but we are **blocked waiting for Panel group access** (1-2 days expected).

**What's Blocked:**
- Deploying MCP server to PCell OpenShift
- Genesis agents calling MCP tools remotely
- Full end-to-end integration testing

**What We're Doing in the Meantime:**
1. **Using sample MCP output** (`mcp_server/example_parser_output.json`) to test downstream components
2. **Local MCP server testing** (run server locally, test tools directly)
3. **Python wrapper augmentation** - Genesis agents can call Python functions directly until MCP server is deployed
4. **Building/testing all other components** (CLI executor, Gap Identifier, Comparison script)
5. **Finalizing agent prompts** for immediate deployment once Panel access granted

**MCP Server Components:**
- ✅ **v1.0.2 (Current)** - Container built: `registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.0.2`
  - ✅ `parse_ckl` tool (CKL XML parser) - **Used by Parser Agent**
  - ✅ `parse_csv` tool (CSV parser) - **Used by Parser Agent**
- ⏳ **v1.1.0 (Planned once Panel access granted)**
  - ⏳ `execute_command` tool (CLI executor integration) - **Used by Gap Coverage Agent & Determination Agent**
  - ⏳ `generate_ckl` tool (CKL generation) - **Used by Reporting Agent**

### MCP Tool Dependencies & Fallback Plan

**Critical MCP tools for core workflow:**

1. **Parser Agent** → `parse_ckl`, `parse_csv` MCP tools
   - **Status:** Tools ready, Panel access needed for deployment
   - **Fallback:** Call Python parsers directly (`mcp_server.parsers.ckl_parser`, `mcp_server.parsers.csv_parser`)

2. **Gap Coverage Agent** → `execute_command` MCP tool
   - **Status:** Tool to be added once Panel access granted (v1.1.0)
   - **Dependency:** Wraps `cli_executor` Python module
   - **Fallback:** Register `cli_executor.execute_command` as Genesis function (direct Python call)

3. **Determination Agent** → `execute_command` MCP tool
   - **Status:** Tool to be added once Panel access granted (v1.1.0)
   - **Dependency:** Wraps `cli_executor` Python module
   - **Fallback:** Register `cli_executor.execute_command` as Genesis function (direct Python call)

4. **Reporting Agent** → `generate_ckl` MCP tool
   - **Status:** Tool to be added once Panel access granted (v1.1.0)
   - **Dependency:** New CKL generator to be implemented
   - **Fallback:** Agent formats CKL XML directly (less preferred, but viable)

**If Panel access is NOT granted before demo:**
- **Option A:** Use Genesis function calling to call Python modules directly (bypasses MCP server)
- **Option B:** Run local MCP server and configure Genesis agents to call `http://localhost:8000` (if Genesis can reach localhost)
- **Option C:** Streamlit calls Python modules directly, displays results without Genesis agents (demonstrates architecture but not full integration)
- **Preferred:** Option A (Genesis function calling) - maintains agent architecture without MCP server deployment

**Full deployment guide:** See `mcp_server/README.md` and `mcp_server/PANEL_DEPLOYMENT_CHECKLIST.md`

**Quick deployment (once Panel access granted):**
```bash
# 1. Configure GitLab registry in Panel
# 2. Update ksvc.yml with namespace and image pull secret
# 3. Deploy to PCell:
cd mcp_server
oc apply -f ksvc.yml
```

Genesis will auto-discover the MCP server and expose tools to AI agents.

## Architecture

See `docs/architecture.md` for detailed system design.

**Components**:
- **4 Genesis AI agents**: Parser, Gap Coverage, Determination, Reporting
- **2 Python scripts**: Gap Identifier (deterministic gap detection), Comparison (deterministic status comparison)
- **MCP Server**: Exposes 4 tools
  - `parse_ckl`, `parse_csv` (v1.0.2 ready, awaiting Panel deployment)
  - `execute_command`, `generate_ckl` (v1.1.0 planned once Panel access granted)
- **CLI Executor**: Fabric SSH client for autonomous command execution (used by execute_command MCP tool)
- **Streamlit UI**: Workflow orchestration and human review interface
- **Genesis RAG (Tool Mode)**: RHEL 8 STIG V2R7 documentation (743 KB Markdown, 366 rules)
  - **Converted from XML** using `scripts/convert_stig_to_markdown.py`
  - **Comprehensive metadata per rule:**
    - Group ID (V-230221), Rule ID, STIG ID (RHEL-08-010000)
    - Severity (CAT I/II/III), Classification, Rule Title
    - **Discussion** (CRITICAL): Rule context, rationale, expected state
    - **Check Text** (CRITICAL): Validation commands to execute
    - **Fix Text** (WARNING): Remediation commands (NEVER execute, reference only)
    - CCI (Control Correlation Identifiers)
  - **Used by Gap Coverage & Determination agents** for deeper reasoning when confidence <80%

**Demo Target**: RHEL8-STIG-Lab VM (VirtualBox)
- IP: 10.0.2.15
- User: ares-validator (restricted read-only user with limited sudo)
- STIG: RHEL 8 V2R7 (366 rules)
- Test Data: 72 known disagreements, 46 gaps, 294 agreements

**Workflow**:
1. Upload scan files from any STIG tool (CKL XML or CSV format - NO CKLB in MVP)
2. **Parser Agent** (Genesis): Normalizes both tool outputs via **MCP tools: parse_ckl, parse_csv**
3. **Gap Identifier Script** (Python): Deterministic set comparison identifies gaps (not reviewed by one/both tools)
4. **Gap Coverage Agent** (Genesis): Validates gaps via RAG (Tool Mode) + **MCP tool: execute_command**
   - Queries Genesis RAG: "What is the Check Text for V-230225?" → Receives all metadata
   - Reads **Discussion** to understand rule context
   - Extracts validation commands from **Check Text**
   - Calls **execute_command MCP tool** (wraps cli_executor Python module)
   - Interprets output to assign status
   - **If confidence <80%:** Uses Discussion + Fix Text (reference only) to craft additional validation commands
   - **NEVER executes commands from Fix Text** (remediation only, not validation)
5. **Comparison Script** (Python): Deterministic status comparison → agreements + disagreements
6. **Determination Agent** (Genesis): Resolves disagreements via RAG + **MCP tool: execute_command**
   - Queries RAG for complete rule metadata (Check Text, Discussion, Severity, etc.)
   - Reads **Discussion** to understand which scanner might be correct
   - Executes Check Text commands via **execute_command MCP tool**
   - **If confidence <80%:** Uses Discussion to craft additional validation commands
   - Determines which tool was correct (or both wrong)
   - **Higher severity (CAT I) requires >90% confidence**
7. **Reporting Agent** (Genesis): Comprehensive reporting
   - Generates reconciled CKL via **MCP tool: generate_ckl**
   - Metrics, recommendations, POA&M comments
   - Root cause analysis, human review queue
8. Human reviews low-confidence findings in Streamlit UI
9. Export final reconciled CKL for STIG Viewer

**Note:** Steps 4, 6, and 7 require MCP server v1.1.0 tools (execute_command, generate_ckl). If Panel access is delayed, we'll use Genesis function calling to Python modules directly (fallback plan).

## Team

- **Roman Di Domizio** - MCP Server, Genesis Integration, Architecture, Agent Prompts
- **Matthew** - CLI Executor (complete), Streamlit UI (in progress), Genesis Agent Creation
- **Miguel** - CLI Executor (complete), Streamlit UI (in progress), Testing

**Current Status (Day 6 - July 8, 2026):**
- Matthew & Miguel: Core CLI executor built and tested → Now building Streamlit UI
- Roman: All agent prompts finalized → Waiting on Panel access for MCP deployment → Preparing STIG XML for Genesis RAG

## Timeline

**Start**: July 2, 2026 (EOD)  
**Due**: July 16, 2026 (EOD)  
**Total**: 14 calendar days (10 working days)

**Milestones**:
- Day 1-3: MCP Server + CLI Executor + Gap Identifier (critical path) ✅
- Day 4-6: Agent prompts (Parser, Gap Coverage, Determination, Reporting) ✅
- Day 7-8: Comparison Script + Streamlit UI (core workflow) 🚧
- Day 9-10: Integration Testing + Genesis RAG Upload + Demo Video ⏳
- **Note:** Spot Check Agent is POST-MVP (future enhancement)

See `ARES-PROJECT-CONTEXT.md` (3,285 lines) and `team-design-doc.md` (1,059 lines) for complete timeline and specifications.

## Development

**Priority-Ordered Tasks**:
1. ✅ MCP Server (Priority 1) - parse_ckl, parse_csv built, execute_command/generate_ckl pending
2. ✅ CLI Executor (Priority 2A) - Fabric SSH, 1,126 passing tests, COMPLETE
3. ✅ Gap Identifier Script (Priority 2B) - Deterministic gap detection, COMPLETE
4. ✅ Parser Agent Prompt (Priority 3) - Ultra-detailed prompt ready for Genesis deployment
5. ✅ Gap Coverage Agent Prompt (Priority 4) - Tool RAG + multi-command verification strategy
6. ✅ Comparison Script (Priority 5) - Skeleton complete with TODOs
7. ✅ Determination Agent Prompt (Priority 6) - Tool RAG + exhaustive verification
8. ✅ Reporting Agent Prompt (Priority 8) - POA&M, recommendations, root cause analysis
9. 🚧 Streamlit UI (Priority 9) - Matthew & Miguel working on workflow orchestration
10. ⏳ Genesis RAG Upload (Priority 10) - Convert STIG XML to Markdown, upload to Genesis
11. ⏳ Genesis Agent Creation (Priority 11) - Create 4 agents in Genesis UI with prompts
12. ⏳ Integration Testing (Priority 12) - End-to-end validation with live CLI

**Current Focus:** Streamlit UI development + awaiting Panel access for MCP deployment

**Testing**:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=mcp_server --cov=cli_executor --cov-report=html

# Run specific component
pytest tests/test_ckl_parser.py -v
```

## Competition

**LM AI Intern Challenge 2026**  
**Category**: AI/ML Innovation  
**Submission Requirements**:
- Genesis agents (6 agents created in Genesis Platform)
- Python execution framework (this repository)
- Demo video (5-7 minutes)
- Technical documentation (ARES-PROJECT-CONTEXT.md)

**Key Differentiators**:
- Only solution with autonomous CLI validation
- Tool-agnostic (works with any STIG scanner)
- Security-first (audit logging, human oversight)
- Evidence-based (stores command outputs for review)

## Documentation

- `ARES-PROJECT-CONTEXT.md` - Complete implementation guide
- `team-design-doc.md` - Detailed agent specifications
- `docs/architecture.md` - System architecture and data flow
- `docs/genesis_agent_configurations.md` - Complete agent config reference
- `docs/mcp_tools_specification.md` - MCP tool specifications
- `docs/deployment.md` - Deployment guide
- `genesis_agents/*.txt` - Agent prompts (Parser, Gap Coverage, Determination, Reporting)

## Security

**Restricted SSH User**: `ares-validator` with hybrid security approach:
- Read-only filesystem permissions (except /tmp)
- Sudoers blacklist blocks destructive commands
- Python command validator provides additional safety

**Audit Logging**: Every command execution logged with timestamp, system, rule, command, output, exit code.

**Human Oversight**: Low-confidence findings (<80%) flagged for manual review before final CKL export.

**Multi-Layer Validation**: 
- OS-level: sudoers blacklist
- Application-level: Python command validator
- Filesystem-level: Read-only permissions

## License

Internal Lockheed Martin Use Only
