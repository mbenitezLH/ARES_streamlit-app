# Streamlit UI Branch Comparison & Integration Plan

**Date:** July 14, 2026  
**Branches Compared:**  
- `feature/roman-initial-agent-flow` (YOUR BRANCH - MCP v1.3.0 with upload endpoint)
- `feature/streamlit-ui-complete` (TEAMMATE'S BRANCH - Full UI implementation)

---

## EXECUTIVE SUMMARY

Your teammate (Matthew) has built a **comprehensive, production-ready Streamlit UI** with:
- ✅ Complete 6-step pipeline orchestration
- ✅ Beautiful progress tracking with CLI output visualization
- ✅ Results dashboard with charts, filters, and tables
- ✅ Mock mode for demos (works without live agents)
- ✅ Genesis API integration scaffolding (ready to wire up)
- ✅ Export functionality (CSV, JSON, CKL)
- ✅ Human review queue interface

**CRITICAL ISSUE:** Their branch has **OLD MCP server code** (v1.2.0 without your upload endpoint and dual endpoints architecture from v1.3.0).

---

## WHAT YOUR TEAMMATE DID CORRECTLY ✅

### 1. **Complete UI Architecture** ⭐⭐⭐⭐⭐
**Files:** `ui/streamlit_app.py`, all components
- Proper session state management for entire workflow
- Clean separation: main app → tabs → components
- Sidebar with workflow status tracker
- Demo mode toggle for reliable demos
- **VERDICT:** **EXCELLENT** - Keep all of this

### 2. **Orchestrator Pattern** ⭐⭐⭐⭐⭐
**File:** `ui/orchestrator_runner.py`
- Central pipeline runner with 6 defined steps
- `use_mock` flag for dev/demo mode
- Proper error handling and timing metrics
- Updates `session_state` after each step
- **VERDICT:** **PERFECT** - This is exactly what we need

### 3. **Mock Data for Development** ⭐⭐⭐⭐⭐
**File:** `ui/mock_data.py`
- Realistic agent responses
- Includes CLI command outputs
- Confidence scores, evidence, etc.
- **VERDICT:** **ESSENTIAL** - Allows demo without live agents

### 4. **Progress Visualization** ⭐⭐⭐⭐
**File:** `ui/components/progress.py`
- Step-by-step status (pending/running/complete)
- CLI terminal output display for agents
- Duration tracking per step
- **VERDICT:** **GREAT** - Minor tweaks needed for MCP integration

### 5. **Results Dashboard** ⭐⭐⭐⭐⭐
**Files:** `ui/components/results.py`, `metrics_dashboard.py`, `review_queue.py`, `export.py`
- Metrics tiles with charts
- Filterable findings table
- Expandable evidence details
- Export to CSV/JSON/CKL
- Human review queue
- **VERDICT:** **PRODUCTION-READY** - Keep all

### 6. **Genesis API Client** ⭐⭐⭐⭐
**File:** `genesis_integration/agent_client.py`
- OpenAI-compatible chat/completions endpoint
- Bearer token auth
- Proper error handling
- JSON request/response parsing
- **VERDICT:** **SOLID** - Ready to use

### 7. **Sample Data & Documentation** ⭐⭐⭐⭐
**Files:** `test_data/`, `docs/STREAMLIT_UI_README.md`, `docs/MCP_HOOKUP_GUIDE.md`
- Complete integration guide for you
- Sample CKL/CSV files
- Excellent documentation
- **VERDICT:** **HELPFUL** - Good handoff docs

---

## WHAT NEEDS FIXING ❌

### 1. **MCP Server Code is OLD** ❌❌❌ CRITICAL
**Their `mcp_server/server.py`:** Old v1.2.0 without:
- ❌ Upload endpoint (POST /api/upload)
- ❌ Dual endpoints architecture (/mcp + /api)
- ❌ File-based architecture (write to /tmp/data/output/)
- ❌ Download endpoint (GET /api/files/{filename})
- ❌ Health check endpoint (GET /api/health)

**VERDICT:** **MUST MERGE YOUR v1.3.0 CODE** - Their MCP server is outdated

### 2. **Parser Agent Integration is Incomplete** ⚠️
**File:** `ui/orchestrator_runner.py` line 175-218

```python
def _run_parser(use_mock: bool) -> Dict[str, Any]:
    if use_mock:
        # Works: loads example_parser_output.json
    else:
        # Calls Genesis agent but doesn't use MCP upload endpoint
        # Tries to pass file bytes directly to Genesis
        # PROBLEM: Genesis can't access files on Streamlit's machine
```

**WHAT'S WRONG:**
- Doesn't upload files to MCP server first
- Passes `tool1_bytes` and `tool2_bytes` to Genesis
- Genesis has no way to write those to MCP server filesystem

**VERDICT:** **NEEDS YOUR MCP v1.3.0 UPLOAD FLOW**

### 3. **Gap Identifier Uses Old Function Signature** ⚠️
**File:** `genesis_integration/gap_identifier.py` (their version)

```python
def identify_gaps(tool1_findings, tool2_findings):
    # Direct data, not files
```

**YOUR VERSION (correct for v1.3.0):**
```python
def identify_gaps_from_files(tool1_file, tool2_file):
    # Loads from files
```

**VERDICT:** **MERGE YOUR v1.3.0 GAP IDENTIFIER** - File-based is correct

### 4. **Comparison Script Different Implementation** ⚠️
**Their:** `compare_findings(tool1, tool2, gap_coverage)`  
**Yours:** Different structure with file support

**VERDICT:** **NEED TO RECONCILE** - Check which is more complete

---

## WHAT'S NOT NEEDED / REDUNDANT ❌

### 1. **Old MCP Deployment Docs** ❌
**Their:** `mcp_server/MCP_DEPLOYMENT.md` is 968 lines deleted (outdated)  
**Yours:** Current `MCP_DEPLOYMENT.md` with v1.3.0 history

**VERDICT:** **KEEP YOURS**

### 2. **Old Test Fixtures** ❌
**Their branch adds back:**
- `tests/fixtures/sample-tool1.ckl`
- `tests/fixtures/sample-tool2.csv`

**You deleted these** (redundant with `data/input/` files)

**VERDICT:** **KEEP DELETED** - Use `data/input/` instead

### 3. **Deprecated Workflow Orchestrator** ❌
**Their:** `genesis_integration/workflow_orchestrator.py` marked DEPRECATED  
**Replacement:** `ui/orchestrator_runner.py`

**VERDICT:** **DELETE OLD FILE** - New one is better

### 4. **Example Parser Output in Wrong Place** ⚠️
**Their:** `mcp_server/example_parser_output.json` (deleted on your branch)  
**Better:** Should be in `data/` or `test_data/`

**VERDICT:** **MOVE TO `test_data/` IF NEEDED**

---

## WHAT TO ADD TO TEAMMATE'S WORK ✅

### 1. **MCP Upload Flow in Parser** 🔥 CRITICAL
**File:** `ui/orchestrator_runner.py` line 175-218

Replace their `_run_parser()` with:

```python
def _run_parser(use_mock: bool) -> Dict[str, Any]:
    """Run Parser Agent step with MCP v1.3.0 upload flow."""
    existing = st.session_state.get("parser_output")
    if existing is not None:
        return existing
    
    if use_mock:
        # Their code - keep this
        sample_path = PROJECT_ROOT / "test_data" / "example_parser_output.json"
        with open(sample_path) as f:
            return json.load(f)
    else:
        # NEW: Your MCP v1.3.0 upload flow
        import requests
        import urllib3
        urllib3.disable_warnings()
        
        MCP_URL = os.environ.get(
            'MCP_SERVER_URL',
            'https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com'
        )
        
        uploaded = st.session_state.get("uploaded_files", {})
        
        # Step 1: Upload both files to MCP server
        files1 = {'file': (uploaded['tool1_name'], uploaded['tool1_bytes'])}
        upload1 = requests.post(f"{MCP_URL}/api/upload", files=files1, verify=False).json()
        
        files2 = {'file': (uploaded['tool2_name'], uploaded['tool2_bytes'])}
        upload2 = requests.post(f"{MCP_URL}/api/upload", files=files2, verify=False).json()
        
        # Step 2: Call Genesis Parser Agent with file paths
        client = _get_client()
        agent_id = AGENT_IDS["parser"]
        if not agent_id:
            raise GenesisAgentError("ARES_PARSER_AGENT_ID not configured")
        
        prompt = json.dumps({
            "action": "parse_scan_files",
            "tool1_filepath": upload1['path'],  # e.g., "/tmp/data/input/tool1.ckl"
            "tool2_filepath": upload2['path'],  # e.g., "/tmp/data/input/tool2.csv"
        })
        
        # Step 3: Genesis calls MCP parse tools, returns metadata
        metadata = client.call_agent_json(agent_id, prompt, 
                                          auto_approve_tools=["parse_ckl", "parse_csv"],
                                          timeout=120)
        
        # Step 4: Download full parsed files from MCP server
        parsed1_filename = metadata['tool1_output_filename']  # e.g., "tool1_parsed.json"
        parsed2_filename = metadata['tool2_output_filename']
        
        parsed1 = requests.get(f"{MCP_URL}/api/files/{parsed1_filename}", verify=False).json()
        parsed2 = requests.get(f"{MCP_URL}/api/files/{parsed2_filename}", verify=False).json()
        
        # Step 5: Return in expected format
        return {
            "tool1_findings": parsed1['findings'],
            "tool2_findings": parsed2['findings'],
            "metadata": {
                "source_tools": {
                    "tool1": {"file": uploaded['tool1_name'], "count": len(parsed1['findings'])},
                    "tool2": {"file": uploaded['tool2_name'], "count": len(parsed2['findings'])}
                },
                "parsed_at": parsed1.get('parsed_at'),
                "parser_version": "1.3.0"
            }
        }
```

### 2. **MCP Config Constants** ✅
**New file:** `ui/config.py`

```python
import os

# MCP Server Configuration
MCP_SERVER_URL = os.getenv(
    'MCP_SERVER_URL',
    'https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com'
)

# SSL Verification (disabled for self-signed certs)
VERIFY_SSL = False

# Parser Agent ID (from Genesis)
PARSER_AGENT_ID = os.getenv('ARES_PARSER_AGENT_ID', '')
```

### 3. **Update .env.example** ✅
**File:** `.env.example` (merge both versions)

```bash
# Genesis API Configuration
GENESIS_API_BASE=https://api.ai.us.lmco.com
GENESIS_TOKEN=your_genesis_token_here
GENESIS_ORG=ARES - AI Intern Challenge

# Genesis Agent IDs (from Panel > Build > Agents)
ARES_PARSER_AGENT_ID=your_parser_agent_id
ARES_GAP_COVERAGE_AGENT_ID=your_gap_coverage_agent_id
ARES_DETERMINATION_AGENT_ID=your_determination_agent_id
ARES_REPORTING_AGENT_ID=your_reporting_agent_id

# MCP Server Configuration
MCP_SERVER_URL=https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com

# Mock Mode (set to false for live agents)
ARES_USE_MOCK=true
```

### 4. **File-Based Gap Identifier Integration** ✅
**File:** `ui/orchestrator_runner.py` line 221-225

```python
def _run_gap_identifier(parser_output: Dict[str, Any]) -> Dict:
    """Run Gap Identifier script (always local, deterministic)."""
    # Save parser output to temp files
    temp_dir = Path("temp_workflow")
    temp_dir.mkdir(exist_ok=True)
    
    tool1_file = temp_dir / "tool1_parsed.json"
    tool2_file = temp_dir / "tool2_parsed.json"
    
    with open(tool1_file, 'w') as f:
        json.dump({"findings": parser_output['tool1_findings']}, f)
    with open(tool2_file, 'w') as f:
        json.dump({"findings": parser_output['tool2_findings']}, f)
    
    # Call YOUR v1.3.0 gap identifier
    from genesis_integration.gap_identifier import identify_gaps_from_files
    return identify_gaps_from_files(str(tool1_file), str(tool2_file))
```

### 5. **Progress Tab: Show Upload Status** ✅
**File:** `ui/components/progress.py`

Add before step loop:

```python
# Show file upload status if not using sample data
if st.session_state.get('uploaded_files'):
    files = st.session_state.uploaded_files
    if files.get('tool1_bytes'):  # Real upload (not sample data)
        st.info(f"📤 Files uploaded: {files['tool1_name']} + {files['tool2_name']}")
```

---

## INTEGRATION STRATEGY 🎯

### PHASE 1: Merge Teammate's UI (Keep Good Stuff)
1. **Checkout teammate's branch as reference:**
   ```bash
   git checkout origin/feature/streamlit-ui-complete
   git checkout -b feature/streamlit-mcp-integration
   ```

2. **Cherry-pick your MCP v1.3.0 commits:**
   ```bash
   git cherry-pick <your-mcp-v1.3.0-commit-hash>
   ```

3. **OR manually merge:**
   - Keep their entire `ui/` directory
   - Keep their `ui/orchestrator_runner.py` structure
   - Keep their `genesis_integration/agent_client.py`
   - Replace `mcp_server/` with YOUR v1.3.0 code
   - Replace `genesis_integration/gap_identifier.py` with YOUR file-based version

### PHASE 2: Wire Up MCP Upload Flow
1. Update `ui/orchestrator_runner.py` `_run_parser()` with upload logic (see above)
2. Update `_run_gap_identifier()` to use file-based version
3. Add `ui/config.py` for MCP constants
4. Update `.env.example` with MCP_SERVER_URL

### PHASE 3: Test End-to-End
1. **Demo mode (use_mock=True):**
   ```bash
   streamlit run ui/streamlit_app.py
   # Toggle "Demo Mode" → Click "Run Demo"
   # Should complete in <1s with mock data
   ```

2. **Real mode with MCP but mock agents:**
   ```bash
   ARES_USE_MOCK=false streamlit run ui/streamlit_app.py
   # Upload real files → should call MCP upload → mock Gap Coverage/Determination/Reporting
   ```

3. **Full production (all real):**
   - Create Genesis agents
   - Set agent IDs in .env
   - `ARES_USE_MOCK=false`
   - Run full pipeline

---

## FINAL RECOMMENDATION 🎯

### What to Do NOW:

1. **Merge teammate's UI code** - It's excellent, production-ready
2. **Keep YOUR MCP v1.3.0 server code** - Upload endpoint is critical
3. **Update `orchestrator_runner.py`** with MCP upload flow (30 minutes)
4. **Test in demo mode first** - Should work immediately
5. **Then test MCP upload flow** - Upload → Parse → Download → Gap Identifier

### Division of Labor:

**Already Done by Teammate:**
- ✅ Complete UI (upload, progress, results, export)
- ✅ Mock mode for demos
- ✅ Genesis API client
- ✅ Results visualization

**Already Done by You:**
- ✅ MCP v1.3.0 upload endpoint
- ✅ Dual endpoints architecture
- ✅ File-based Gap Identifier
- ✅ Full MCP deployment

**What's Missing (30-60 min work):**
- ❌ Wire `orchestrator_runner._run_parser()` to use MCP upload flow
- ❌ Wire `_run_gap_identifier()` to use file-based version
- ❌ Add MCP config constants
- ❌ Test end-to-end

---

## VERDICT: YOUR TEAMMATE DID GREAT WORK ⭐⭐⭐⭐⭐

**Strengths:**
- Professional UI/UX
- Clean architecture
- Mock mode for reliable demos
- Excellent documentation

**Only Issue:**
- Didn't have your latest MCP v1.3.0 code (branched earlier)

**Integration Effort:** **LOW** - Just wire up MCP upload flow in one function

**Recommendation:** **MERGE IT ALL** - This is production-quality work that just needs your MCP v1.3.0 plumbing connected.
