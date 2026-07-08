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
# - tool1-scan.cklb or .ckl or .csv (e.g., PreSTIGe output)
# - tool2-scan.cklb or .ckl or .csv (e.g., evaluate-STIG output)

# Workflow runs automatically, results displayed in UI
```

## MCP Server Deployment

The ARES STIG Parser MCP Server is deployed to AI Factory's PCell OpenShift infrastructure for Genesis integration.

**Status:** Container built and ready in GitLab Container Registry

**Full deployment guide:** See `mcp_server/README.md`

**Quick deployment (once Panel access granted):**
```bash
# 1. Configure GitLab registry in Panel
# 2. Update ksvc.yml with your namespace and image pull secret
# 3. Deploy to PCell:
cd mcp_server
oc apply -f ksvc.yml
```

Genesis will auto-discover the MCP server and expose `parse_ckl` and `parse_csv` tools to AI agents.

## Architecture

See `docs/architecture.md` for detailed system design.

**Components**:
- **4 Genesis AI agents**: Parser, Gap Coverage, Determination, Reporting
- **2 Python scripts**: Gap Identifier (deterministic gap detection), Comparison (deterministic status comparison)
- **MCP Server**: Exposes 4 tools - parse_ckl, parse_csv, execute_command, generate_ckl
- **CLI Executor**: Fabric SSH client for autonomous command execution
- **Streamlit UI**: Workflow orchestration and human review interface
- **Genesis RAG (Tool Mode)**: RHEL 8 STIG documentation for Check Text retrieval

**Demo Target**: RHEL8-STIG-Lab VM (VirtualBox)
- IP: 10.0.2.15
- User: ares-validator (restricted read-only user with limited sudo)
- STIG: RHEL 8 V2R7 (366 rules)
- Test Data: 72 known disagreements, 46 gaps, 294 agreements

**Workflow**:
1. Upload scan files from any STIG tool (CKL/CKLB/CSV format)
2. **Parser Agent** (Genesis): Normalizes both tool outputs via MCP parse_ckl/parse_csv tools
3. **Gap Identifier Script** (Python): Deterministic set comparison identifies gaps (not reviewed by one/both tools)
4. **Gap Coverage Agent** (Genesis): Validates gaps via RAG (Tool Mode) + CLI executor
   - Queries Genesis RAG for Check Text
   - Extracts validation commands
   - Executes via SSH (execute_command tool)
   - Interprets output to assign status
5. **Comparison Script** (Python): Deterministic status comparison → agreements + disagreements
6. **Determination Agent** (Genesis): Resolves disagreements via RAG + CLI executor
   - Similar to Gap Coverage but handles contradictions
   - Determines which tool was correct
7. **Reporting Agent** (Genesis): Comprehensive reporting
   - Generates reconciled CKL via generate_ckl tool
   - Metrics, recommendations, POA&M comments
   - Root cause analysis, human review queue
8. Human reviews low-confidence findings in Streamlit UI
9. Export final reconciled CKL for STIG Viewer

## Team

- **Roman Di Domizio** - MCP Server, Genesis Integration, Architecture
- **Matthew** - Genesis Agents (Parser, Comparison, Determination)
- **Miguel** - CLI Executor, Streamlit UI, Testing

## Timeline

**Start**: July 2, 2026 (EOD)  
**Due**: July 16, 2026 (EOD)  
**Total**: 14 calendar days (10 working days)

**Milestones**:
- Day 1-3: MCP Server + CLI Executor + Parser Agent (critical path) ✅
- Day 4-6: Gap Coverage + Comparison + Determination agents (core workflow)
- Day 7-8: Spot Check (optional) + Reporting agents (full workflow)
- Day 9-10: Streamlit UI + Integration Testing + Demo Video

See `ARES-PROJECT-CONTEXT.md` (3,285 lines) and `team-design-doc.md` (1,059 lines) for complete timeline and specifications.

## Development

**Priority-Ordered Tasks**:
1. ✅ MCP Server (Priority 1) - parse_ckl, parse_csv tools
2. ✅ CLI Executor (Priority 2A) - Fabric SSH, 1,126 passing tests
3. ✅ Gap Identifier Script (Priority 2B) - Deterministic gap detection
4. 🚧 Parser Agent (Priority 3) - Genesis agent with MCP connector
5. 🚧 Gap Coverage Agent (Priority 4) - Genesis + RAG Tool Mode + CLI executor
6. ⏳ Comparison Script (Priority 5) - Python script, deterministic comparison
7. ⏳ Determination Agent (Priority 6) - Genesis + RAG Tool Mode + CLI executor
8. ⏳ Genesis Integration Client (Priority 7) - API client for agent calls
9. ⏳ Reporting Agent (Priority 8) - Genesis with generate_ckl tool
10. ⏳ Streamlit UI (Priority 9) - Full workflow orchestration
11. ⏳ Integration Testing (Priority 10) - End-to-end validation

**Current Focus:** Gap Coverage Agent configuration and testing (Priority 4)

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
