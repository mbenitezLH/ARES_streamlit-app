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
# Start Streamlit UI
python -m streamlit run ui/streamlit_app.py

# Upload scan files via UI:
# - tool1-scan.ckl or .csv (e.g., PreSTIGe .ckl output)
# - tool2-scan.csv (e.g., evaluate-STIG .csv output)
# Supports: CKL+CKL, CSV+CSV, CKL+CSV, CSV+CKL
# Note: CKLB (binary CKL) is NOT supported in MVP - CKL XML and CSV only

# Workflow runs automatically:
# 1. Upload files to MCP server
# 2. Parser Agent processes via Genesis
# 3. Gap Identifier detects gaps
# 4-6. (Next: Gap Coverage, Comparison, Determination, Reporting)

# After UI changes, use standardized restart:
.\restart.ps1  # Clears Python cache and restarts Streamlit
```

## MCP Server Deployment

### Current Status: ✅ DEPLOYED AND OPERATIONAL! (v1.3.0)

The ARES MCP Server is **successfully deployed** to AI Factory's PCell OpenShift infrastructure and **Genesis auto-discovery is working!**

**✅ What's Working:**
- ✅ MCP server deployed to PCell OpenShift (Knative Service)
- ✅ Genesis connecting and discovering tools (`ListToolsRequest` processing)
- ✅ Parser tools (parse_ckl, parse_csv) registered and accessible
- ✅ Full HTTP/ASGI integration using FastMCP's `.http_app()` method
- ✅ Service URL: https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com

**⏳ Next Steps:**
1. Verify tools appear in Genesis Connector Catalog (https://genesis.ai.us.lmco.com/tools)
2. Test parse_ckl and parse_csv with Genesis agents
3. Add execute_command and generate_ckl tools (v2.0.0)

**MCP Server Components:**
- ✅ **v1.3.0 (CURRENT - DEPLOYED)** - `registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.3.0`
  - ✅ `parse_ckl` tool (CKL XML parser) - Writes files, returns metadata - **Parser Agent READY**
  - ✅ `parse_csv` tool (CSV parser) - Writes files, returns metadata - **Parser Agent READY**
  - ✅ REST API for file serving - **Streamlit downloads full findings via HTTP**
  - ✅ Genesis auto-discovery working
  - ✅ File-based architecture avoids LLM truncation (metadata only through agents)
  - ✅ FastMCP .http_app() architecture
- ⏳ **v2.0.0 (Planned - This Week)**
  - ⏳ `execute_command` tool (CLI executor) - **Gap Coverage & Determination Agents**
  - ⏳ `generate_ckl` tool (CKL generation) - **Reporting Agent**

### MCP Tool Dependencies

**Critical MCP tools for core workflow:**

1. **Parser Agent** → `parse_ckl`, `parse_csv` MCP tools
   - **Status:** ✅ DEPLOYED (v1.3.0) - Genesis auto-discovery working, file-based architecture
   - **Service:** https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com

2. **Gap Coverage Agent** → `execute_command` MCP tool
   - **Status:** ⏳ Planned for v2.0.0 (this week)
   - **Dependency:** Will wrap `cli_executor` Python module
   - **Current:** Using Python function calling until MCP tool added

3. **Determination Agent** → `execute_command` MCP tool
   - **Status:** ⏳ Planned for v2.0.0 (this week)
   - **Dependency:** Will wrap `cli_executor` Python module
   - **Current:** Using Python function calling until MCP tool added

4. **Reporting Agent** → `generate_ckl` MCP tool
   - **Status:** ⏳ Planned for v2.0.0 (this week)
   - **Dependency:** New CKL generator to be implemented
   - **Current:** Agent formats CKL XML directly (viable approach)

**Full deployment documentation:** See `mcp_server/MCP_DEPLOYMENT.md` (complete deployment history) and `mcp_server/README.md`

**Deployment History:**
- ✅ Panel group access granted (July 8, 2026)
- ✅ GitLab registry configured in Panel
- ✅ MCP server v1.2.0 deployed to PCell OpenShift (July 9, 2026)
- ✅ MCP server v1.3.0 file-based architecture (July 14, 2026 12:55 PM - FULLY TESTED)
- ✅ Genesis auto-discovery working (logs show `ListToolsRequest`)
- ✅ Service accessible at: https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com
- ✅ File INPUT working: Upload endpoint accepts CKL/CSV files from Streamlit (POST /api/upload)
- ✅ File OUTPUT working: Tools write files to /tmp/data/output/, return metadata, Streamlit downloads via REST
- ✅ Complete workflow tested: Upload → Parse (366 findings) → Download → Gap Identifier validated

**MCP Server Architecture (Dual Endpoints):**
- `/mcp` endpoint - MCP Protocol (SSE/JSON-RPC) for Genesis agents
- `/api` endpoint - REST API for Streamlit (upload/download/health)
- File-based architecture avoids LLM truncation (366 findings = 1MB+ JSON)

## Architecture

See `docs/architecture.md` for detailed system design.

**Components**:
- **4 Genesis AI agents**: Parser, Gap Coverage, Determination, Reporting
- **2 Python scripts**: Gap Identifier (deterministic gap detection), Comparison (deterministic status comparison)
- **MCP Server**: Exposes 4 tools (v1.3.0 deployed, v2.0.0 planned)
  - ✅ `parse_ckl`, `parse_csv` (v1.3.0 DEPLOYED - File-based architecture, Genesis auto-discovery working!)
  - ⏳ `execute_command`, `generate_ckl` (v2.0.0 planned this week)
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

**Current Status (Day 13 - July 15, 2026):**
- ✅ **Parser Agent + Gap Identifier**: COMPLETE and working in production!
  - Production MCP workflow with Genesis integration
  - All file types supported (CKL XML, CSV, all combinations)
  - Dynamic timeouts (180s CKL, 120s CSV)
  - Explicit tool calling (parse_ckl, parse_csv)
  - Comprehensive UI with logs, LLM responses, download links
  - Standardized restart method for testing (restart.ps1)
- 🚧 **Next Steps**: Gap Coverage, Comparison, Determination, Reporting agents
- Matthew & Miguel: CLI executor complete (1,126 passing tests), Streamlit UI foundation built
- Roman: Parser Agent deployed, UI refinements complete, ready for next agents

## Timeline

**Start**: July 2, 2026 (EOD)  
**Due**: July 16, 2026 (EOD)  
**Total**: 14 calendar days (10 working days)

**Milestones**:
- Day 1-3: MCP Server + CLI Executor + Gap Identifier (critical path) ✅
- Day 4-6: Agent prompts (Parser, Gap Coverage, Determination, Reporting) ✅
- Day 7-13: Parser Agent + Gap Identifier production deployment + UI refinements ✅
- Day 14: Gap Coverage, Comparison, Determination, Reporting agents 🚧
- Day 15-16: Integration Testing + Genesis RAG Upload + Demo Video ⏳
- **Note:** Spot Check Agent is POST-MVP (future enhancement)

See `ARES-PROJECT-CONTEXT.md` (3,285 lines) and `team-design-doc.md` (1,059 lines) for complete timeline and specifications.

## Development

**Priority-Ordered Tasks**:
1. ✅ MCP Server (Priority 1) - v1.3.0 deployed with parse_ckl, parse_csv working in production
2. ✅ CLI Executor (Priority 2A) - Fabric SSH, 1,126 passing tests, COMPLETE
3. ✅ Gap Identifier Script (Priority 2B) - Deterministic gap detection, COMPLETE and integrated
4. ✅ Parser Agent (Priority 3) - DEPLOYED and working with Genesis + MCP in production!
5. ✅ Streamlit UI Foundation (Priority 9) - Parser + Gap Identifier workflow complete with comprehensive logging
6. ✅ UI/UX Refinements - All emojis rendering, download links, concise logs, standardized restart
7. ⏳ Gap Coverage Agent (Priority 4) - Next to implement
8. ⏳ Comparison Script (Priority 5) - Deterministic status comparison
9. ⏳ Determination Agent (Priority 6) - Resolve disagreements via CLI
10. ⏳ Reporting Agent (Priority 8) - Generate reconciled CKL
11. ⏳ Genesis RAG Upload (Priority 10) - Convert STIG XML to Markdown, upload to Genesis
12. ⏳ Integration Testing (Priority 12) - End-to-end validation with live CLI

**Current Focus:** Ready to implement Gap Coverage, Comparison, Determination, and Reporting agents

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
