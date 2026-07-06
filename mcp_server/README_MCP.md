# ARES MCP Server - Complete Guide

MCP server for parsing STIG scan outputs to normalized Finding schema.

## Supported Formats

**✅ CKL (Checklist XML)** - Fully working, recommended  
**✅ CSV (Comma-Separated Values)** - Fully working, handles classification banners  
**🔜 CKLB (Checklist JSON)** - Future enhancement (different parser needed)

**⭐ For MVP Demo**: Use CKL and CSV to demonstrate tool-agnostic parsing

**Note**: CKLB files use JSON format (not XML like CKL), so they require a separate parser implementation. This is a stretch goal for future releases and not needed for the MVP demo.

---

## Quick Start

### Local Testing

```bash
# Install dependencies
pip install -r requirements.txt

# Run MCP server
python -m mcp_server

# Run tests
pytest tests/test_ckl_parser.py tests/test_csv_parser.py -v
```

### Publishing to Genesis

```bash
# Install tool registry CLI
pip install --extra-index-url https://factory.ai.us.lmco.com/pypi/ aif.toolregistry

# Login
tool-registry login --token=<your-genesis-org-token>

# Build package
cd mcp_server/
python -m build

# Publish
tool-registry publish --file genesis-tool-registry.json
```

---

## MCP Tools Provided

### 1. `parse_ckl` ✅
Parses **CKL (Checklist XML)** files from any STIG tool (PreSTIGe, evaluate-STIG, STIG Viewer, etc.).

**Input:**
```json
{
  "filepath": "/data/input/rhel8-prestige-auto.ckl"
}
```

**Output:**
```json
{
  "success": true,
  "findings": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "title": "RHEL 8 must be a vendor-supported release",
      "status": "NotAFinding",
      "finding_details": "Red Hat Enterprise Linux release 8.4...",
      "comments": null,
      "tool_source": "PreSTIGe",
      "raw_data": {}
    }
  ],
  "count": 366
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "File not found: /data/input/missing.ckl",
  "tool": "parse_ckl"
}
```

### 2. `parse_csv` ✅
Parses **CSV files** from any STIG tool. Handles classification banners and various column name formats.

**Input:**
```json
{
  "filepath": "/data/input/rhel8-evaluatestig-remote-ansible.csv"
}
```

**Output:**
```json
{
  "success": true,
  "findings": [
    {
      "rule_id": "RHEL-08-010000",
      "severity": "CAT I",
      "title": "RHEL 8 must be a vendor-supported release",
      "status": "NotAFinding",
      "finding_details": "Red Hat Enterprise Linux release 8.4...",
      "comments": "",
      "tool_source": "CSV",
      "raw_data": {}
    }
  ],
  "count": 366
}
```

## Tool-Agnostic Design

**Format-based, not tool-specific**: These parsers work with **CKL** and **CSV** outputs from ANY STIG tool:
- ✅ PreSTIGe (tested with both CKL and CSV)
- ✅ evaluate-STIG (tested with both CKL and CSV)
- ✅ SCAP Compliance Checker (SCC)
- ✅ STIG Viewer
- ✅ Any tool that outputs standard CKL or CSV format

**Future Enhancement**: CKLB (JSON format) support requires separate parser - stretch goal

---

## Demo Data Flow (How It All Works)

### For MVP Demo (Streamlit → Genesis → MCP Server)

```
1. User uploads files in Streamlit UI
   ├─ rhel8-prestige-auto.ckl (PreSTIGe CKL format)
   └─ rhel8-evaluatestig-remote-ansible.csv (evaluate-STIG CSV format)

2. Streamlit saves to local disk
   └─ /data/input/rhel8-prestige-auto.ckl
   └─ /data/input/rhel8-evaluatestig-remote-ansible.csv

3. Python orchestrator calls Parser Agent via Genesis API
   ├─ Sends: {"filepath_tool1": "/data/input/rhel8-prestige-auto.ckl", 
   │          "filepath_tool2": "/data/input/rhel8-evaluatestig-remote-ansible.csv"}
   └─ Parser Agent is configured with ares-stig-parser MCP server

4. Parser Agent calls appropriate MCP tools based on format
   ├─ parse_ckl(filepath="/data/input/rhel8-prestige-auto.ckl")
   └─ parse_csv(filepath="/data/input/rhel8-evaluatestig-remote-ansible.csv")

5. MCP Server returns normalized findings to Parser Agent
   └─ JSON with unified Finding objects (366 findings each)

6. Parser Agent merges findings from both tools by rule_id
   └─ Returns combined findings to Python orchestrator

7. Python orchestrator passes output to Comparison Agent
   └─ Direct programmatic handoff (not via Genesis file store)

8. Comparison Agent categorizes findings
   └─ Returns agreements, disagreements, gaps

9. Continue workflow with other agents...
```

**This demonstrates tool-agnostic parsing**: Different formats (CKL vs CSV), different tools (PreSTIGe vs evaluate-STIG), unified output schema.

**Key Points:**
- Files live on **local disk** (not Genesis file store)
- Agents receive **file paths** as input parameters
- Agent outputs passed between agents via **Python code** (not Genesis knowledge base)
- MCP server reads from local filesystem using provided paths

### Parser Agent Configuration in Genesis

**System Prompt** (from `genesis_agents/parser_agent_prompt.txt`):
```
You are the Parser Agent for ARES.

MISSION: Parse STIG scan outputs from two tools and normalize to common schema.

INPUTS:
- filepath_tool1: Absolute path to first scan file (CKL or CSV)
- filepath_tool2: Absolute path to second scan file (CKL or CSV)

PROCESS:
1. Determine format of tool1 (check extension)
   - .ckl → call parse_ckl(filepath=filepath_tool1)
   - .csv → call parse_csv(filepath=filepath_tool1)
2. Determine format of tool2
   - .ckl → call parse_ckl(filepath=filepath_tool2)
   - .csv → call parse_csv(filepath=filepath_tool2)
3. Merge findings from both tools by rule_id
4. Return unified JSON with all findings normalized

TOOLS AVAILABLE: 
- parse_ckl: For CKL (Checklist XML) files
- parse_csv: For CSV files with classification banners

OUTPUT: JSON with all findings normalized to common Finding schema
```

**Agent Setup:**
1. Create agent in Genesis: "ARES Parser Agent"
2. Add MCP server: Search "ares-stig-parser", add to agent
3. Copy system prompt from genesis_agents/parser_agent_prompt.txt
4. Test with sample files

### Tool Call Example

```python
# Python orchestrator calls Parser Agent:
response = genesis_client.call_agent(
    agent_id="parser-agent-id",
    inputs={
        "filepath_tool1": "/data/input/rhel8-prestige-auto.ckl",
        "filepath_tool2": "/data/input/rhel8-evaluatestig-remote-ansible.csv"
    }
)

# Parser Agent internally calls:
parse_ckl(filepath="/data/input/rhel8-prestige-auto.ckl")       # Returns 366 findings
parse_csv(filepath="/data/input/rhel8-evaluatestig-remote-ansible.csv")  # Returns 366 findings

# Parser Agent merges and returns:
{
  "findings": [
    {
      "rule_id": "V-230221",
      "tool1_status": "NotAFinding",
      "tool2_status": "NotAFinding",
      "has_disagreement": false,
      ...
    },
    {
      "rule_id": "V-230222",
      "tool1_status": "Open",
      "tool2_status": "NotAFinding",
      "has_disagreement": true,
      ...
    }
  ],
  "summary": {
    "total_rules": 366,
    "agreements": 294,
    "disagreements": 72
  }
}

# Python orchestrator then calls Comparison Agent with this output
```

**Demonstrates tool-agnostic parsing**: PreSTIGe CKL + evaluate-STIG CSV → Unified schema

**For complete agent setup and orchestration**: See `docs/agent_orchestration_guide.md` for:
- Exact Parser Agent output format specification
- Python orchestrator implementation examples
- Complete system prompt for Parser Agent
- How to pass data between agents

---

## Testing Before Publishing

### Step 1: Install Dependencies

```bash
# From project root
pip install -r requirements.txt
```

**Common errors:**
- `ModuleNotFoundError: No module named 'mcp'` → Install requirements.txt
- `pytest: command not found` → Install requirements.txt

### Step 2: Test with Real Scan Files

**Test Files Location:** `data/input/`
- `rhel8-prestige-auto.ckl` ✅ **WORKS** - 366 findings
- `rhel8-prestige-auto.csv` ✅ **WORKS** - 366 findings
- `rhel8-prestige-auto.cklb` 🔜 (JSON format - future enhancement)
- `rhel8-evaluatestig-remote-ansible.ckl` ✅ **WORKS** - 366 findings
- `rhel8-evaluatestig-remote-ansible.csv` ✅ **WORKS** - 366 findings
- `rhel8-evaluatestig-remote-ansible.cklb` 🔜 (JSON format - future enhancement)

**✅ For MVP Demo**: Use CKL from one tool + CSV from another tool to demonstrate tool-agnostic parsing

### Step 3: Run Parser Tests

```python
# Test CKL parser with PreSTIGe
from mcp_server.parsers.ckl_parser import CKLParser

ckl_parser = CKLParser()
ckl_findings = ckl_parser.parse("data/input/rhel8-prestige-auto.ckl")
print(f"CKL: Parsed {len(ckl_findings)} findings")
print(f"First finding: {ckl_findings[0].rule_id}")

# Test CSV parser with evaluate-STIG
from mcp_server.parsers.csv_parser import CSVParser

csv_parser = CSVParser()
csv_findings = csv_parser.parse("data/input/rhel8-evaluatestig-remote-ansible.csv")
print(f"CSV: Parsed {len(csv_findings)} findings")
print(f"First finding: {csv_findings[0].rule_id}")
```

Expected output:
```
CKL: Parsed 366 findings
First finding: V-230221
CSV: Parsed 366 findings
First finding: RHEL-08-010000
```

### Step 4: Run Unit Tests

```bash
# Run all parser tests (16 tests total)
python -m pytest tests/test_ckl_parser.py tests/test_csv_parser.py -v

# Or run all tests in tests/ directory
python -m pytest tests/ -v

# Test specific parser
python -m pytest tests/test_ckl_parser.py -v
python -m pytest tests/test_csv_parser.py -v
```

Expected output:
```
16 passed in 0.27s
```

**Test Coverage Breakdown:**
- **Unit tests** (with small fixtures): Fast, controlled, portable
  - `tests/fixtures/sample-tool1.ckl` (3 findings)
  - `tests/fixtures/sample-tool2.csv` (3 findings)
- **Integration tests** (with real RHEL 8 files): Comprehensive, realistic
  - `data/input/rhel8-prestige-auto.ckl` (366 findings)
  - `data/input/rhel8-prestige-auto.csv` (366 findings)
  - `data/input/rhel8-evaluatestig-remote-ansible.ckl` (366 findings)
  - `data/input/rhel8-evaluatestig-remote-ansible.csv` (366 findings)

**Why both?** 
- Unit tests run in 0.001s (fast CI/CD)
- Integration tests verify real-world usage
- Fixtures work even if real data missing

### Step 5: Test MCP Server with Inspector (Recommended)

**This tests that Genesis can actually call your MCP tools.**

Install MCP Inspector (requires Node.js):
```bash
npm install -g @modelcontextprotocol/inspector
```

Run inspector:
```bash
npx @modelcontextprotocol/inspector python -m mcp_server
```

Opens `http://localhost:5173` - you'll see:
1. Your two tools: `parse_ckl`, `parse_csv`
2. Input schemas (filepath parameter)
3. Ability to call tools manually

**Test parse_ckl:**
```json
{"filepath": "c:/Users/e485025/ares-ai-intern-challenge/data/input/rhel8-prestige-auto.ckl"}
```

**Test parse_csv:**
```json
{"filepath": "c:/Users/e485025/ares-ai-intern-challenge/data/input/rhel8-prestige-auto.csv"}
```

Both should return JSON with 366 findings.

**If it works in inspector, it will work in Genesis.**

### Step 6: Test MCP Server Starts

```bash
# Start MCP server (will wait for stdio input)
python -m mcp_server
```

Expected: Server starts without errors, waits for input (Ctrl+C to exit)

### Step 6: Validate Output Format

```python
# Verify Finding schema matches expectations
from mcp_server.schemas.finding_schema import Finding

finding = Finding(
    rule_id="V-230221",
    severity="CAT I",
    title="Test",
    status="Open",
    finding_details="Test details",
    comments=None,
    tool_source="PreSTIGe",
    raw_data={}
)

print(finding.dict())  # Should print valid JSON
```

**Only proceed to publishing after all tests pass!**

---

## Publishing to Genesis Tool Registry

### Prerequisites

1. Install tool registry CLI:
```bash
pip install --extra-index-url https://factory.ai.us.lmco.com/pypi/ aif.toolregistry
```

2. Get Genesis org token:
   - Log in to Genesis
   - Profile menu → Organization settings → Generate token

3. Login:
```bash
tool-registry login --token=<your-genesis-org-token>
```

### Build & Publish

```bash
# Build package
cd mcp_server/
python -m build

# Publish to Genesis registry
tool-registry publish --file genesis-tool-registry.json
```

Expected output:
```
Successfully published server: ARES - AI Intern Challenge/ares-stig-parser version 1.0.0
Server ID: <uuid>
```

### Verify

```bash
# Search for your server
tool-registry get | grep ares-stig-parser

# Get full details
tool-registry get --id <server-id-from-above>
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'mcp'"
**Fix:** Install dependencies: `pip install -r requirements.txt`

### "pytest: command not found"  
**Fix:** Install dependencies: `pip install -r requirements.txt`

### "Server not found in registry"
**Fix:** 
- Check org name: "ARES - AI Intern Challenge/ares-stig-parser"
- Wait 2-3 minutes for registry to update

### "File not found" when parsing
**Fix:**
- Use absolute paths (not relative)
- Verify file exists: `ls data/input/prestige-rhel8.cklb`
- Check file permissions

### Parser returns 0 findings
**Fix:**
- Verify file format (CKL/CKLB/CSV)
- Check file encoding (should be UTF-8)
- Look for XML/CSV structure issues

---

## Security Notes

- Server uses stdio transport (secure, no network)
- Read-only file operations
- Genesis handles OAuth authentication
- Access tokens scoped to specific server

---

## Summary

✅ **MCP Server**: Complete and ready to publish  
✅ **CKL Parser**: Fully working, 7/7 tests pass (includes real scan file tests)  
✅ **CSV Parser**: Fully working, 9/9 tests pass (includes classification banner handling)  
✅ **Genesis Integration**: Configured for ARES - AI Intern Challenge org  
✅ **Tested**: 16/16 unit + integration tests pass (100%)  
🔜 **CKLB Support**: Future enhancement (JSON format, separate parser needed)

**Test Files**:
- Unit tests: `tests/fixtures/` (sample data)
- Integration tests: `data/input/` (real RHEL 8 scans)

**For MVP Demo**: Use CKL + CSV to demonstrate tool-agnostic parsing across different formats and tools
