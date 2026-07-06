# ARES MCP Server - Quick Start

Everything you need to know in one place.

---

## ✅ Current Status

**Tests:** 16/16 passing (100%)
**Parsers:** CKL (XML) ✅ | CSV ✅ | CKLB (JSON) 🔜 future
**Documentation:** Complete
**Ready to:** Publish to Genesis

---

## 📁 Test Files Explained

### `tests/fixtures/` - Unit Test Fixtures
- `sample-tool1.ckl` (2.4 KB, 3 findings) - Fast unit tests
- `sample-tool2.csv` (305 bytes, 3 findings) - Fast unit tests
- **Why?** Fast (0.001s), controlled, portable, CI/CD friendly

### `data/input/` - Real RHEL 8 Scans
- `rhel8-prestige-auto.ckl` (2.0 MB, 366 findings) ✅
- `rhel8-prestige-auto.csv` (901 KB, 366 findings) ✅
- `rhel8-evaluatestig-remote-ansible.ckl` (2.2 MB, 366 findings) ✅
- `rhel8-evaluatestig-remote-ansible.csv` (1.1 MB, 366 findings) ✅
- `*.cklb` files (JSON format) 🔜 future
- **Why?** Comprehensive (0.1s), realistic, validates real tool outputs

**We use BOTH** - Unit tests for speed, integration tests for confidence.

---

## 🧪 What We Test

### Automated Tests (pytest)
```bash
python -m pytest tests/ -v
# 16/16 tests pass
```

**What's tested:**
1. **Parsers work** - CKL and CSV parse correctly
2. **Real data works** - 366-finding files parse successfully
3. **Error handling** - Missing files, invalid formats gracefully fail
4. **Normalization** - Severity/status values standardized
5. **Format features** - Classification banners, column detection

**What's NOT tested yet:**
- ❌ MCP stdio protocol communication
- ❌ Genesis actually calling our MCP server
- ❌ Agent-to-agent data handoff

### Manual Tests (MCP Inspector)
```bash
npx @modelcontextprotocol/inspector python -m mcp_server
```

**This tests the actual MCP protocol** - opens web UI to:
1. See tools (parse_ckl, parse_csv)
2. Call tools manually
3. Verify Genesis-compatible responses

**If it works here, it works in Genesis.**

---

## 📖 Documentation Guide

### Main Docs
- **`mcp_server/README_MCP.md`** - Complete MCP server guide
  - What it does, how to test, how to publish
  - Use this as primary reference

### Publishing
- **`GENESIS_PUBLISHING_GUIDE.md`** - Step-by-step publishing
  - Prerequisites (Genesis token, tool-registry CLI)
  - Publishing commands
  - Agent configuration in Genesis
  - Troubleshooting

### Orchestration
- **`docs/agent_orchestration_guide.md`** - Agent integration
  - **Exact Parser Agent output format** (critical!)
  - Python orchestrator implementation
  - Complete Parser Agent system prompt
  - How agents pass data to each other

### Test Results
- **`MCP_TEST_RESULTS.md`** - Test results and strategy
  - Explains fixtures vs real data
  - Shows what's tested (CKL/CSV) and what's not (CKLB)

---

## 🚀 Publishing Walkthrough

### 1. Fix tool-registry PATH (Windows)
```powershell
$env:PATH += ";C:\Users\e485025\AppData\Roaming\Python\Python313\Scripts"
tool-registry --version
```

### 2. Login to Genesis Tool Registry
```bash
tool-registry login --token=<your-genesis-org-token>
```

### 3. Build and Publish
```bash
cd mcp_server/
python -m build
tool-registry publish --file genesis-tool-registry.json
```

### 4. Configure Parser Agent in Genesis
1. Create agent: "ARES Parser Agent"
2. Add MCP server: Search "ares-stig-parser"
3. Copy system prompt from `docs/agent_orchestration_guide.md`
4. Test with file paths

---

## 🎯 Parser Agent Output Format

**CRITICAL:** Parser Agent must return this exact structure:

```json
{
  "findings": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "title": "...",
      "tool1_result": {
        "status": "NotAFinding",
        "finding_details": "...",
        "comments": "...",
        "tool_source": "PreSTIGe"
      },
      "tool2_result": {
        "status": "Open",
        "finding_details": "...",
        "comments": "...",
        "tool_source": "CSV"
      },
      "has_disagreement": true
    }
  ],
  "summary": {
    "total_rules": 366,
    "tool1_name": "PreSTIGe",
    "tool2_name": "evaluate-STIG",
    "agreements": 294,
    "disagreements": 72,
    "tool1_only": 0,
    "tool2_only": 0
  }
}
```

**See `docs/agent_orchestration_guide.md` for complete specification.**

---

## 🔧 How Agents Communicate

**NOT via:**
- ❌ Genesis file store
- ❌ Knowledge base uploads
- ❌ Chat messages

**YES via:**
- ✅ Genesis API calls (Python orchestrator)
- ✅ JSON in API request bodies
- ✅ Direct data passing

**Example:**
```python
# Orchestrator calls Parser Agent
parser_output = client.agents.run(
    agent_id="parser-agent-id",
    inputs={
        "filepath_tool1": "/data/input/file1.ckl",
        "filepath_tool2": "/data/input/file2.csv"
    }
)

# Orchestrator calls Comparison Agent with Parser output
comparison_output = client.agents.run(
    agent_id="comparison-agent-id",
    inputs={
        "findings": parser_output["findings"]  # Direct handoff
    }
)
```

**See full implementation in `docs/agent_orchestration_guide.md`**

---

## 🎭 Demo Strategy

**Recommended Setup:**
- Tool 1: `rhel8-prestige-auto.ckl` (PreSTIGe CKL/XML)
- Tool 2: `rhel8-evaluatestig-remote-ansible.csv` (evaluate-STIG CSV)

**Demo Narrative:**
> "ARES is tool-agnostic AND format-agnostic. We can parse PreSTIGe's XML output and evaluate-STIG's CSV output, normalize them to the same schema, and automatically identify the 72 disagreements between tools."

**Why this works:**
- ✅ Different tools (PreSTIGe vs evaluate-STIG)
- ✅ Different formats (XML vs CSV)
- ✅ Unified Finding schema
- ✅ Real disagreements: 72 out of 366 rules

---

## ❓ Common Questions

### Q: Why do we have fixtures AND real data?
**A:** Unit tests (fixtures) are fast for CI/CD. Integration tests (real data) prove it works with actual tool outputs. Standard practice in production systems.

### Q: How do I know Genesis can actually call my MCP server?
**A:** Use MCP Inspector to test the protocol before publishing:
```bash
npx @modelcontextprotocol/inspector python -m mcp_server
```

### Q: How does Parser Agent know to call parse_ckl vs parse_csv?
**A:** Agent system prompt instructs it to check file extension (.ckl → parse_ckl, .csv → parse_csv). See prompt in `docs/agent_orchestration_guide.md`.

### Q: How does Comparison Agent get Parser Agent's output?
**A:** Python orchestrator calls Parser Agent, gets JSON response, then passes that JSON as input to Comparison Agent. Not via file upload or Genesis knowledge base.

### Q: What about CKLB files?
**A:** CKLB = JSON format (different from CKL XML). Requires separate parser. Marked as future enhancement. Not needed for MVP - CKL and CSV are sufficient.

---

## 📝 Next Steps

1. ✅ Tests passing → DONE (16/16)
2. ✅ Documentation complete → DONE
3. **Fix tool-registry PATH** → See commands above
4. **Test with MCP Inspector** → Optional but recommended
5. **Publish to Genesis** → Follow GENESIS_PUBLISHING_GUIDE.md
6. **Configure Parser Agent** → Use prompt from agent_orchestration_guide.md
7. **Test Parser Agent** → Call with file paths
8. **Build other agents** → Comparison, Determination, Gap Coverage, Reporting
9. **Build orchestrator** → Use example from agent_orchestration_guide.md
10. **Demo!** → CKL + CSV for tool-agnostic narrative

---

## 📚 File Reference

**Code:**
- `mcp_server/` - MCP server implementation
- `mcp_server/parsers/` - CKL and CSV parsers
- `tests/` - Unit and integration tests
- `tests/fixtures/` - Small test files (3 findings each)
- `data/input/` - Real RHEL 8 scans (366 findings each)

**Docs:**
- `mcp_server/README_MCP.md` - Main MCP guide
- `GENESIS_PUBLISHING_GUIDE.md` - Publishing walkthrough
- `docs/agent_orchestration_guide.md` - Agent communication guide
- `MCP_TEST_RESULTS.md` - Test results
- `QUICK_START.md` - This file

**Ready to commit!** See COMMIT_MESSAGE.txt for commit message.
