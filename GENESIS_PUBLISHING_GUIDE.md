# Genesis Publishing Guide - ARES MCP Server

Complete walkthrough for publishing the ARES MCP Server to Genesis Tool Registry.

---

## Prerequisites

### 1. Genesis Account Setup

1. **Log in to Genesis** at your organization's Genesis URL
2. **Enable Experimental Features**:
   - Click your profile icon (top right)
   - Go to "Profile" or "Settings"
   - Enable "Experimental Features" toggle
   - This enables MCP server functionality

3. **Get Organization Token**:
   - Go to your organization settings
   - Navigate to "API" or "Tokens" section
   - Generate new organization token
   - **Save this token** - you'll need it for publishing

### 2. Install Tool Registry CLI

```bash
pip install --extra-index-url https://factory.ai.us.lmco.com/pypi/ aif.toolregistry
```

**Windows PATH Fix** (if `tool-registry` command not found):

The tool installs to `C:\Users\<username>\AppData\Roaming\Python\Python313\Scripts` which may not be on your PATH.

**Option 1: Use full path**
```powershell
C:\Users\e485025\AppData\Roaming\Python\Python313\Scripts\tool-registry.exe --version
```

**Option 2: Add to PATH for session**
```powershell
$env:PATH += ";C:\Users\e485025\AppData\Roaming\Python\Python313\Scripts"
tool-registry --version
```

**Option 3: Add to PATH permanently**
1. Search Windows for "Environment Variables"
2. Edit "Path" in User variables
3. Add: `C:\Users\e485025\AppData\Roaming\Python\Python313\Scripts`
4. Restart PowerShell
5. Run: `tool-registry --version`

Verify installation shows version `0.7.6` or later.

### 3. Verify Tests Pass

```bash
# Run all parser tests
python -m pytest tests/test_ckl_parser.py tests/test_csv_parser.py -v

# Expected: 16/16 tests pass
```

### 4. (Optional) Test MCP Server with MCP Inspector

**Highly Recommended** - Test that Genesis can actually call your MCP server before publishing.

Install MCP Inspector:
```bash
npm install -g @modelcontextprotocol/inspector
```

Run inspector against your server:
```bash
npx @modelcontextprotocol/inspector python -m mcp_server
```

This opens a web interface at `http://localhost:5173` where you can:
1. See your registered tools (`parse_ckl`, `parse_csv`)
2. View tool input/output schemas
3. Manually call tools with test inputs
4. Verify JSON responses match expected format

**Test both tools:**

**parse_ckl:**
```json
{
  "filepath": "c:/Users/e485025/ares-ai-intern-challenge/data/input/rhel8-prestige-auto.ckl"
}
```
Expected: JSON with 366 findings

**parse_csv:**
```json
{
  "filepath": "c:/Users/e485025/ares-ai-intern-challenge/data/input/rhel8-prestige-auto.csv"
}
```
Expected: JSON with 366 findings, same schema

**If tools work in inspector, they'll work in Genesis.**

---

## Publishing Steps

### Step 1: Login to Tool Registry

```bash
tool-registry login --token=<your-genesis-org-token>
```

Replace `<your-genesis-org-token>` with the token from Prerequisites step 3.

Expected output:
```
Successfully logged in to Genesis Tool Registry
Organization: ARES - AI Intern Challenge
```

### Step 2: Build Python Package

```bash
# Navigate to mcp_server directory
cd mcp_server/

# Build the package
python -m build
```

Expected output:
```
Successfully built ares-mcp-server-1.0.0.tar.gz and ares_mcp_server-1.0.0-py3-none-any.whl
```

This creates files in `mcp_server/dist/`:
- `ares-mcp-server-1.0.0.tar.gz` (source distribution)
- `ares_mcp_server-1.0.0-py3-none-any.whl` (wheel distribution)

### Step 3: Publish to Genesis Registry

```bash
# From mcp_server/ directory
tool-registry publish --file genesis-tool-registry.json
```

Expected output:
```
Publishing MCP server: ARES - AI Intern Challenge/ares-stig-parser
Version: 1.0.0
Status: Success

Successfully published server to Genesis Tool Registry
Server ID: <uuid>
Server Name: ARES - AI Intern Challenge/ares-stig-parser
Version: 1.0.0
Tools Available: 2 (parse_ckl, parse_csv)
```

**If publishing fails**: See troubleshooting section below.

### Step 4: Verify Publication

```bash
# Search for your server in registry
tool-registry get | grep ares-stig-parser

# Get full details
tool-registry get --id <server-id-from-step-3>
```

Expected output shows:
- Server name: `ARES - AI Intern Challenge/ares-stig-parser`
- Version: `1.0.0`
- Status: `active`
- Tools: `parse_ckl`, `parse_csv`

---

## Configure Parser Agent in Genesis

### Step 1: Create New Agent

1. Go to Genesis interface
2. Navigate to "Agents" or "Assistants"
3. Click "Create New Agent"
4. Name: `ARES Parser Agent`
5. Description: `Parses STIG scan outputs from multiple tools to normalized schema`

### Step 2: Add MCP Server to Agent

1. In agent configuration, find "MCP Servers" or "Tools" section
2. Click "Add MCP Server"
3. Search for: `ares-stig-parser`
4. Select: `ARES - AI Intern Challenge/ares-stig-parser`
5. Version: `1.0.0`
6. Click "Add" or "Enable"

The agent now has access to two tools:
- `parse_ckl` - Parse CKL (XML) files
- `parse_csv` - Parse CSV files with classification banners

### Step 3: Configure Agent System Prompt

Copy and paste this prompt into the agent's system prompt:

```
You are the Parser Agent for ARES (Automated Reconciliation and Evidence for STIGs).

MISSION: Parse STIG scan outputs from two different tools and normalize them to a common Finding schema.

INPUTS YOU WILL RECEIVE:
- filepath_tool1: Absolute path to first scan file (CKL or CSV format)
- filepath_tool2: Absolute path to second scan file (CKL or CSV format)

YOUR PROCESS:
1. Examine filepath_tool1 extension:
   - If .ckl → call parse_ckl(filepath=filepath_tool1)
   - If .csv → call parse_csv(filepath=filepath_tool1)
   
2. Examine filepath_tool2 extension:
   - If .ckl → call parse_ckl(filepath=filepath_tool2)
   - If .csv → call parse_csv(filepath=filepath_tool2)

3. Merge the findings from both tools by rule_id:
   - Each rule_id appears in both tool outputs
   - Compare status values (Open, NotAFinding, Not_Reviewed)
   - Identify disagreements where tool1_status != tool2_status
   - Identify gaps where one tool has findings the other doesn't

4. Return JSON with:
   {
     "findings": [
       {
         "rule_id": "V-230221",
         "tool1_status": "NotAFinding",
         "tool2_status": "Open",
         "has_disagreement": true,
         "severity": "CAT I",
         "title": "...",
         ...
       }
     ],
     "summary": {
       "total_rules": 366,
       "agreements": 294,
       "disagreements": 72,
       "gaps": 0
     }
   }

TOOLS AVAILABLE:
- parse_ckl: Parses CKL (Checklist XML) files from PreSTIGe, evaluate-STIG, STIG Viewer, etc.
- parse_csv: Parses CSV files with classification banners from any STIG tool

OUTPUT FORMAT: Return complete JSON with all findings merged and categorized.

IMPORTANT: Both CKL and CSV return the same Finding schema, so merging is straightforward by rule_id.
```

### Step 4: Test the Agent

Test with sample inputs:

**Input to agent:**
```json
{
  "filepath_tool1": "/data/input/rhel8-prestige-auto.ckl",
  "filepath_tool2": "/data/input/rhel8-evaluatestig-remote-ansible.csv"
}
```

**Expected agent behavior:**
1. Calls `parse_ckl(filepath="/data/input/rhel8-prestige-auto.ckl")`
2. Calls `parse_csv(filepath="/data/input/rhel8-evaluatestig-remote-ansible.csv")`
3. Merges 366 findings from each tool
4. Returns unified JSON with disagreements identified

---

## Troubleshooting

### "tool-registry: command not found"
**Fix:**
```bash
pip install --extra-index-url https://factory.ai.us.lmco.com/pypi/ aif.toolregistry
```

### "Authentication failed"
**Fix:**
- Verify your organization token is correct
- Check token hasn't expired
- Regenerate token in Genesis if needed
- Try logging in again: `tool-registry login --token=<new-token>`

### "Server name already exists"
**Fix:**
- If updating existing server, increment version in `genesis-tool-registry.json`
- Change version from `1.0.0` to `1.0.1` or `1.1.0`
- Rebuild and republish

### "Package not found in registry"
**Fix:**
1. Verify package was built: `ls mcp_server/dist/`
2. Should see `.tar.gz` and `.whl` files
3. If missing, run: `cd mcp_server/ && python -m build`

### "MCP server not appearing in Genesis"
**Fix:**
- Wait 2-3 minutes for registry to sync
- Refresh Genesis page
- Check server status: `tool-registry get --id <server-id>`
- Verify status is "active"

### Agent can't find tools
**Fix:**
1. Verify MCP server was added to agent
2. Check agent has "parse_ckl" and "parse_csv" in available tools list
3. Ensure experimental features are enabled in your Genesis profile
4. Try removing and re-adding the MCP server to the agent

### Tools return "File not found" errors
**Fix:**
- Ensure file paths are **absolute** (start with `/` or `C:\`)
- Verify files exist on the system where Genesis agents run
- Check file permissions allow reading
- For demo: files should be in accessible location

---

## Updating the MCP Server

When you make changes to parsers or add features:

### 1. Increment Version

Edit `mcp_server/pyproject.toml`:
```toml
version = "1.0.1"  # Increment from 1.0.0
```

Edit `mcp_server/genesis-tool-registry.json`:
```json
"version": "1.0.1"
```

Edit `mcp_server/server.py`:
```python
InitializationOptions(
    server_name="ares-mcp-server",
    server_version="1.0.1"  # Update here too
)
```

### 2. Test Changes

```bash
python -m pytest tests/ -v
# Ensure all 16 tests still pass
```

### 3. Rebuild and Republish

```bash
cd mcp_server/
rm -rf dist/  # Clean old builds
python -m build
tool-registry publish --file genesis-tool-registry.json
```

### 4. Update Agents

In Genesis, update agents to use new version:
1. Go to agent configuration
2. Find ares-stig-parser in MCP servers list
3. Update version from 1.0.0 to 1.0.1
4. Save agent configuration

---

## Next Steps After Publishing

1. ✅ **Test Parser Agent**: Call with sample file paths
2. **Create Comparison Agent**: Uses Parser Agent output
3. **Create Determination Agent**: Analyzes disagreements
4. **Create Gap Coverage Agent**: Identifies missing rules
5. **Create Reporting Agent**: Generates final report
6. **Integrate with Streamlit UI**: Upload files, trigger workflow

---

## Summary

**What You Published:**
- MCP Server: `ARES - AI Intern Challenge/ares-stig-parser`
- Version: `1.0.0`
- Tools: `parse_ckl` (CKL/XML), `parse_csv` (CSV with banners)

**What It Does:**
- Parses STIG scan outputs from any tool
- Normalizes to common Finding schema
- Works with PreSTIGe, evaluate-STIG, SCC, STIG Viewer

**For Demo:**
- Use CKL from one tool + CSV from another
- Demonstrates tool-agnostic and format-agnostic capabilities
- Real RHEL 8 data: 366 findings, 72 disagreements

**Ready for:**
- Parser Agent configuration in Genesis
- Integration with other ARES agents
- Streamlit UI demo workflow
