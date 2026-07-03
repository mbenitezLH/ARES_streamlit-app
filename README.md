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

## Architecture

See `docs/architecture.md` for detailed system design.

**Components**:
- **6 Genesis AI agents**: Parser, Comparison, Determination, Gap Coverage, Spot Check (optional), Reporting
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
2. Parser Agent normalizes both to common schema
3. Comparison Agent categorizes: agreements, disagreements, gaps
4. Determination Agent resolves disagreements via CLI validation
5. Gap Coverage Agent fills Not_Reviewed items via CLI validation
6. Reporting Agent generates reconciled CKL + CSV + review queue
7. Human reviews flagged low-confidence findings
8. Export final CKL for STIG Viewer

## Team

- **Roman Di Domizio** - MCP Server, Genesis Integration, Architecture
- **Matthew** - Genesis Agents (Parser, Comparison, Determination)
- **Miguel** - CLI Executor, Streamlit UI, Testing

## Timeline

**Start**: July 2, 2026 (EOD)  
**Due**: July 16, 2026 (EOD)  
**Total**: 14 calendar days (10 working days)

**Milestones**:
- Day 1-3: MCP Server + CLI Executor + Parser Agent (critical path)
- Day 4-6: Comparison + Determination agents (core workflow)
- Day 7-8: Gap Coverage + Reporting agents (full workflow)
- Day 9-10: Streamlit UI + Integration Testing + Demo Video

See `ARES-PROJECT-CONTEXT.md` (3,285 lines) and `team-design-doc.md` (1,059 lines) for complete timeline and specifications.

## Development

**Priority-Ordered Tasks**:
1. MCP Server (Priority 1) - CRITICAL PATH
2. CLI Executor (Priority 2A) - CRITICAL PATH
3. Parser Agent (Priority 2B) - Depends on MCP Server
4. Comparison Agent (Priority 3)
5. Determination Agent (Priority 4) - Most complex
6. Genesis Integration Client (Priority 5)
7. Gap Coverage Agent (Priority 6)
8. Reporting Agent (Priority 8)
9. Streamlit UI (Priority 9)
10. Integration Testing (Priority 10)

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
