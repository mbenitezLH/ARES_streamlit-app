# ARES Repository Structure

## Root Directory Files

### Documentation
- **`README.md`** - Project overview, setup instructions, current status
- **`team-design-doc.md`** - Detailed architectural design and specifications
- **`TESTING_AND_FIXES_COMPLETE.md`** - Comprehensive testing history, bug fixes, and lessons learned
- **`ARES-PROJECT-CONTEXT.md`** - Project context and background information

### Configuration
- **`.env.example`** - Example environment variables (copy to `.env` and fill in values)
- **`requirements.txt`** - Python dependencies

### Scripts
- **`restart.ps1`** - Quick restart script for UI development (clears cache, restarts Streamlit)

### Git
- **`.gitignore`** - Files/directories excluded from Git
- **`.git/`** - Git repository data

## Directory Structure

```
ares-ai-intern-challenge/
├── .windsurf/              # Windsurf IDE configuration
├── cli_executor/           # SSH command execution module
│   ├── executor.py         # Main execution logic
│   ├── validator.py        # Command validation
│   └── tests/              # 1,126 passing tests
├── data/                   # Test data
│   └── input/              # Sample CKL and CSV files
├── docs/                   # Additional documentation
│   ├── architecture.md     # System architecture diagrams
│   └── mcp_tools_specification.md  # MCP tool specifications
├── genesis_agents/         # Genesis agent prompts
│   ├── parser_agent_prompt.txt
│   ├── gap_coverage_agent_prompt.txt
│   ├── determination_agent_prompt.txt
│   └── reporting_agent_prompt.txt
├── genesis_integration/    # Genesis API client and scripts
│   ├── agent_client.py     # Genesis API client
│   ├── gap_identifier.py   # Gap detection script
│   └── comparison.py       # Comparison script
├── mcp_server/             # MCP server (FastMCP + REST API)
│   ├── server.py           # Main server (v1.3.0)
│   ├── parsers/            # CKL and CSV parsers
│   ├── Dockerfile          # Container definition
│   └── MCP_DEPLOYMENT.md   # Deployment history
├── ui/                     # Streamlit frontend
│   ├── streamlit_app.py    # Main app entry point
│   ├── orchestrator_runner.py  # Workflow orchestration
│   ├── mock_data.py        # Mock data for development
│   └── components/         # UI components
│       ├── workflow.py     # Workflow execution UI
│       └── results.py      # Results display
└── venv/                   # Python virtual environment (gitignored)
```

## Key Files by Purpose

### Frontend Development
- `ui/streamlit_app.py` - Main application
- `ui/components/workflow.py` - Workflow UI
- `ui/orchestrator_runner.py` - Step execution logic
- `restart.ps1` - **Use this to restart after UI changes**

### Backend Development
- `mcp_server/server.py` - MCP server
- `mcp_server/parsers/` - File parsers
- `cli_executor/executor.py` - CLI execution
- `genesis_integration/agent_client.py` - Genesis API client

### Testing
- `cli_executor/tests/` - CLI executor unit tests (1,126 passing tests)
- For component testing, add tests to appropriate `tests/` directories

### Configuration & Setup
- `.env.example` → Copy to `.env` and configure:
  - `GENESIS_API_KEY` - Genesis API token
  - `ARES_PARSER_AGENT_ID` - Parser agent ID
  - `MCP_SERVER_URL` - MCP server URL
  - `SSH_HOST`, `SSH_USER`, `SSH_PASSWORD` - VM credentials

## Development Workflow

### 1. Making UI Changes
```powershell
# Edit files in ui/
# Then restart:
.\restart.ps1
# Open in incognito (Ctrl+Shift+N) or hard refresh (Ctrl+Shift+R)
```

### 2. Running Full Workflow
```powershell
python -m streamlit run ui/streamlit_app.py
# Upload files and execute workflow
```

## Important Notes

### Why restart.ps1?
Python caches compiled bytecode in `__pycache__/` directories. When you change `.py` files, Python may still load old `.pyc` files. The restart script:
1. Kills Python processes
2. Deletes all `__pycache__` and `.pyc` files
3. Starts fresh Streamlit instance

**Always use `.\restart.ps1` after UI changes** to ensure changes appear.

### Branch Strategy
- **`main`** - Stable releases only
- **`dev`** - Active development (current branch)
- **Feature branches** - Named `feature/<name>`, created from `dev`

### Deployment
- **MCP Server:** Deployed to OpenShift PCell via GitLab CI/CD
- **Streamlit UI:** Local execution during development
- **CLI Executor:** Connects to RHEL8-STIG-Lab VM via SSH

## Quick Reference

### Start Development
```powershell
cd c:\Users\e485025\ares-ai-intern-challenge
git checkout dev
git pull origin dev
python -m streamlit run ui/streamlit_app.py
```

### After Making Changes
```powershell
.\restart.ps1
```

### Before Committing
```powershell
git status
git add <files>
git commit -m "Clear, descriptive message"
# Get approval from team lead before pushing
```

### Testing Checklist
- [ ] UI changes visible in browser
- [ ] Both CKL and CSV files parse successfully
- [ ] No runtime errors in terminal
- [ ] Logs are clean and informative
- [ ] Download links work
- [ ] Gap Identifier runs successfully
