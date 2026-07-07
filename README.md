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
- **6 Genesis AI agents**: Parser, Gap Coverage, Comparison, Determination, Spot Check (optional), Reporting
- **MCP Server**: Parses CKL/CKLB/CSV scan outputs to normalized schema (format-based, tool-agnostic)
- **CLI Executor**: Fabric SSH client for autonomous command execution
- **Streamlit UI**: Workflow orchestration and human review interface
- **Genesis RAG**: RHEL 8 STIG XML semantic search

**Demo Target**: RHEL8-STIG-Lab VM (VirtualBox on Roman's computer)
- IP: 10.0.2.15
- User: rdidomizio
- STIG: RHEL 8 (366 rules)
- Test Data: 72 known disagreements, 46 gaps

**Workflow**:
1. Upload scan files from any STIG tool (CKL/CKLB/CSV format)
2. **Parser Agent**: Normalizes both tool outputs to common Finding schema via MCP server
3. **Gap Identifier** (Python): Deterministic script identifies findings reviewed by only one tool
4. **Gap Coverage Agent**: Validates identified gaps via autonomous CLI validation (fills gaps)
5. **Comparison Agent**: Categorizes findings from both tools + gap coverage results into: agreements, disagreements
6. **Determination Agent**: Resolves disagreements via autonomous CLI validation to determine ground truth
7. **Reporting Agent**: Generates reconciled CKL + CSV + human review queue for low-confidence findings
8. Human reviews flagged items in Streamlit UI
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
1. MCP Server (Priority 1) - CRITICAL PATH ✅ Complete
2. CLI Executor (Priority 2A) - CRITICAL PATH ✅ Complete
3. Gap Identifier Script (Priority 2B) - Deterministic gap detection ✅ Complete
4. Parser Agent (Priority 3) - Depends on MCP Server
5. Gap Coverage Agent (Priority 4) - Validates identified gaps via CLI
6. Comparison Agent (Priority 5) - Compares tools + gap coverage
7. Determination Agent (Priority 6) - Most complex, resolves disagreements
8. Genesis Integration Client (Priority 7)
9. Reporting Agent (Priority 8)
10. Streamlit UI (Priority 9)
11. Integration Testing (Priority 10)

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

- `ARES-PROJECT-CONTEXT.md` (3,285 lines) - Complete implementation guide
- `team-design-doc.md` (1,059 lines) - Team design document
- `docs/architecture.md` - System architecture diagrams
- `docs/agent_prompts.md` - Genesis agent system prompts
- `docs/deployment.md` - Deployment guide
- `genesis_agents/*.txt` - Individual agent prompt templates

## Security

**Read-Only Operations**: CLI Executor only runs read-only commands (grep, cat, ls, systemctl status, etc.)

**Audit Logging**: Every command execution logged to append-only JSON log with timestamp, system, rule, command, output, exit code.

**Human Oversight**: Low-confidence findings flagged for manual review before final CKL export.

**Command Validation**: Optional blacklist for dangerous commands (rm, dd, mkfs, etc.)

## License

Internal Lockheed Martin Use Only
