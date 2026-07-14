# ARES MCP Server - Complete Deployment Documentation

**Last Updated:** July 13, 2026 (Day 11 - 8:00 PM)  
**Status:** ✅ FULLY OPERATIONAL - File-Based Architecture with Dual Endpoints  
**Current Version:** 1.3.0

---

## Table of Contents
1. [Overview](#overview)
2. [Architecture Decision - v1.3.0](#architecture-decision-v130)
3. [Prerequisites](#prerequisites)
4. [Infrastructure Configuration](#infrastructure-configuration)
5. [Deployment History](#deployment-history)
6. [Current Status](#current-status)
7. [Known Issues](#known-issues)
8. [Next Steps](#next-steps)
9. [Future Enhancements](#future-enhancements)
10. [Reference Documentation](#reference-documentation)

---

## Overview

The ARES MCP Server exposes STIG scanner parser tools to Genesis agents via the Model Context Protocol (MCP). This enables AI agents to normalize scan outputs from multiple tools into a unified schema.

**Key Innovation:** HTTP-based MCP server deployed on AI Factory PCell OpenShift infrastructure with Genesis auto-discovery.

### Current Tools (v1.3.0) ✅ WORKING
- `parse_ckl` - Parse CKL (XML) files, write to JSON file, return metadata
- `parse_csv` - Parse CSV files, write to JSON file, return metadata
- REST API for file serving: `GET /api/files/{filename}`
- Genesis auto-discovery confirmed working!

### Planned Tools (v2.0.0)
- `execute_command` - Execute validation commands on RHEL 8 VM
- `generate_ckl` - Generate reconciled CKL output

---

## Architecture Decision - v1.3.0

### The Problem: LLM Output Truncation Risk

**Discovered:** July 13, 2026

When Genesis agents call MCP tools and receive responses, those responses go through the LLM's output generation. For STIG parsing:
- 366 findings × 15 fields × ~200 chars = **~1.1 million characters**
- Genesis LLM responses have token limits
- Risk of truncation or malformed JSON in agent response
- Streamlit receiving incomplete data would break the workflow

### Options Evaluated

#### Option 1: LLM Returns Full JSON ❌ REJECTED
- Agent receives full findings, outputs in response
- **Problems:**
  - High risk of truncation (>1MB through LLM context)
  - LLM might add commentary breaking JSON format
  - Wastes tokens on pass-through data
  
#### Option 2: LLM Creates File ❌ REJECTED  
- Agent receives data, uses file write capabilities
- **Problems:**
  - Depends on LLM having file access (not guaranteed in Genesis)
  - Less reliable than native Python I/O
  - Still passes 1MB+ through LLM context first

#### Option 3: Separate File-Writing MCP Tool ⚠️ NOT IDEAL
- parse_ckl returns JSON → agent calls write_json_file(data, path)
- **Problems:**
  - Still passes huge JSON through LLM context
  - Requires 2 tool calls instead of 1
  - Added complexity

#### Option 4: MCP Tools Write Files Directly ✅ **CHOSEN**
- Tools save JSON internally, return only metadata
- **Advantages:**
  - ✅ Safest: No LLM truncation risk
  - ✅ Efficient: LLM sees ~200 chars instead of 1M+
  - ✅ Reliable: Python file I/O is deterministic
  - ✅ Simple: 1 tool call, agent reports success
  - ✅ Standard MCP pattern: Tools handle I/O
  - ✅ Future-proof: Works for CLI Executor and CKL Generator tools

### Network Connectivity Testing

**Question:** Can local Streamlit reach MCP server on OpenShift?

**Test Results:** (July 13, 2026, 8:30 PM)

```powershell
# Logged into OpenShift
oc login --token=<token> --server=https://api.pcell.ai.us.lmco.com:6443
✅ SUCCESS

# Found MCP server URL
oc get ksvc
NAME: ares-stig-parser
URL: https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com
✅ SUCCESS

# Tested connectivity from local machine
curl https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com/
Response: "Not Found" (404)
✅ SUCCESS - Server reachable, just hit non-existent endpoint

# Tested MCP endpoint
curl https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com/mcp
Response: "Client must accept text/event-stream"
✅ SUCCESS - MCP protocol responding correctly
```

**Conclusion:** ✅ Local machine CAN reach OpenShift MCP server via HTTPS

### Implemented Solution (v1.3.0)

**Dual-Endpoint Architecture:**

1. **MCP Protocol Endpoint** (`/mcp`) - For Genesis Agents
   - Protocol: SSE/JSON-RPC (MCP standard)
   - Tools: `parse_ckl`, `parse_csv`
   - Response: Metadata only (~200 bytes)
   - Example response:
     ```json
     {
       "success": true,
       "output_filename": "rhel8-prestige-auto_parsed.json",
       "count": 366,
       "message": "Successfully parsed 366 findings"
     }
     ```

2. **REST API Endpoint** (`/api`) - For Streamlit File Downloads
   - Protocol: HTTP REST
   - Routes:
     - `GET /api/files/{filename}` - Download parsed JSON files
     - `GET /api/health` - Health check
   - Response: Full JSON file (all 366 findings)

**Data Flow:**

```
1. User uploads file to Streamlit
   ↓
2. Streamlit calls Genesis Parser Agent API
   ↓
3. Genesis Agent calls MCP tool: parse_ckl(filepath)
   ↓
4. MCP tool:
   - Parses CKL file
   - Writes full JSON to /data/output/file_parsed.json
   - Returns metadata only
   ↓
5. Genesis Agent outputs metadata: "✓ Parsed 366 findings. Output: file_parsed.json"
   ↓
6. Streamlit extracts filename from agent response
   ↓
7. Streamlit downloads file directly:
   GET https://mcp-server-url/api/files/file_parsed.json
   ↓
8. Streamlit receives all 366 findings ✅
```

**Why This Works:**

- ✅ **Genesis Agent:** Only handles ~200 char metadata (no truncation risk)
- ✅ **Streamlit:** Gets full data via direct HTTP download (fast, reliable)
- ✅ **Audit Trail:** Files persist on OpenShift for debugging
- ✅ **Network:** Confirmed local machine can reach OpenShift HTTPS endpoints
- ✅ **Scalable:** Pattern works for future tools (CLI Executor, CKL Generator)

---

## Prerequisites

### ✅ Completed (July 2-8, 2026)

1. **Panel Group Access**
   - Form submitted: July 7, 2026
   - Access granted: July 8, 2026
   - Panel namespace: `eo-intern-challenge-mcp`
   - Access URL: https://panel.ai.us.lmco.com

2. **Genesis Organization**
   - Organization name: `ARES - AI Intern Challenge`
   - URL: https://genesis.ai.us.lmco.com

3. **Container Registry**
   - Registry: GitLab Container Registry
   - URL: `registry.gitlab.us.lmco.com:443`
   - Project: `e485025/ares-ai-intern-challenge`

4. **OpenShift CLI**
   - Tool: `oc` (OpenShift CLI)
   - Location: `C:\Users\e485025\Downloads\oc\oc.exe`
   - Version: Compatible with PCell OpenShift

5. **PCell OpenShift Cluster**
   - URL: https://pcell.ai.us.lmco.com (web console)
   - API: `https://api.pcell.ai.us.lmco.com:6443`
   - Token: Active and verified

---

## Infrastructure Configuration

### Panel Configuration

**1. GitLab Registry Access**
- Configured: July 8, 2026
- Registry URL: `registry.gitlab.us.lmco.com:443`
- Username: `e485025`
- Authentication: Personal Access Token (PAT)
- PAT Scopes: `read_registry`, `write_registry`

**2. Image Pull Secret**
- Secret name: `abundant-moth`
- Type: `kubernetes.io/dockerconfigjson`
- Namespace: `eo-intern-challenge-mcp`
- Status: Active and verified

**3. TLS Certificate Handling**
- **Issue:** GitLab Registry uses corporate SSL certificate not trusted by Podman
- **Resolution:** Use `--tls-verify=false` flag for all Podman operations
- Commands:
  ```bash
  podman login --tls-verify=false registry.gitlab.us.lmco.com:443
  podman push --tls-verify=false <image>
  ```

### Knative Service Configuration

**File:** `mcp_server/ksvc.yml`

**Key Settings:**
```yaml
metadata:
  name: ares-stig-parser
  namespace: eo-intern-challenge-mcp
  labels:
    app: ares-stig-parser
    factory.ai/resource-type: mcp      # Required for Genesis discovery
    factory.ai/api-env: prod           # Required for Genesis discovery
  annotations:
    factory.ai/mcp-path: /mcp          # MCP endpoint path
    factory.ai/organization: "ARES - AI Intern Challenge"  # Genesis org scope

spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/min-scale: "1"  # Keep 1 pod always running
    spec:
      imagePullSecrets:
        - name: abundant-moth  # GitLab registry authentication
      containers:
        - name: ares-stig-parser
          image: registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.1.3
          imagePullPolicy: Always
          ports:
            - name: http1
              containerPort: 8000
              protocol: TCP
          env:
            - name: HOME
              value: /tmp
            - name: MCP_HOST
              value: "0.0.0.0"
            - name: MCP_PORT
              value: "8000"
          securityContext:
            allowPrivilegeEscalation: false
            capabilities:
              drop:
                - ALL
          resources:
            requests:
              cpu: 100m
              memory: 256Mi
            limits:
              cpu: 500m
              memory: 512Mi
```

### Service URL
- **External URL:** `https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com`
- **MCP Endpoint:** `https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com/mcp`

---

## Deployment History

### Version Timeline

#### v1.0.2 (Pre-Deployment) - July 2-7, 2026
- **Status:** Built and pushed to GitLab Registry
- **Architecture:** stdio mode (stdin/stdout communication)
- **Issue:** stdio mode incompatible with Genesis HTTP-based discovery
- **Size:** 184 MB
- **Never deployed:** Discovered incompatibility before deployment

#### v1.0.3 (First Deployment Attempt) - July 8, 2026
- **Changes:** Initial deployment to PCell
- **Result:** ❌ CrashLoopBackOff
- **Error:** `AttributeError: module 'mcp.types' has no attribute 'NotificationOptions'`
- **Root Cause:** Incorrect MCP SDK initialization parameters
- **Duration:** ~30 minutes debugging

#### v1.0.4 (Second Attempt) - July 8, 2026
- **Changes:** Fixed NotificationOptions → set to None
- **Result:** ❌ CrashLoopBackOff
- **Error:** `AttributeError: 'NoneType' object has no attribute 'tools_changed'`
- **Root Cause:** Still using incorrect initialization approach
- **Duration:** ~20 minutes debugging

#### v1.0.5 (Third Attempt) - July 8, 2026
- **Changes:** Removed capabilities parameter, simplified InitializationOptions
- **Result:** ❌ CrashLoopBackOff
- **Error:** Still showing v1.0.4 errors (caching issue)
- **Root Cause:** stdio_server() fundamentally incompatible with HTTP
- **Duration:** ~25 minutes debugging
- **Key Discovery:** Need HTTP mode, not stdio mode

#### v1.0.6 (Architecture Change) - July 9, 2026
- **Changes:** Complete rewrite from stdio mode to FastMCP HTTP mode
- **Code Changes:**
  - Changed: `from mcp.server.stdio import stdio_server` → `from mcp.server.fastmcp import FastMCP`
  - Changed: `Server` class → `FastMCP` class
  - Changed: `@app.list_tools()` + `@app.call_tool()` → `@mcp.tool()` decorators
  - Changed: `async_main()` with stdio_server() → `mcp.run()`
- **Result:** ❌ CrashLoopBackOff
- **Error:** Readiness probe failed on port 8012 (port mismatch)
- **Duration:** ~45 minutes rewriting

#### v1.0.7 (Port Configuration) - July 9, 2026
- **Changes:** Added host/port parameters to mcp.run()
- **Result:** ❌ Container failed to start
- **Error:** `TypeError: FastMCP.run() got an unexpected keyword argument 'host'`
- **Root Cause:** FastMCP.run() doesn't accept host/port parameters
- **Duration:** ~10 minutes

#### v1.0.8 (Uvicorn Integration) - July 9, 2026
- **Changes:** Manually call uvicorn.run() with mcp.get_asgi_app()
- **Result:** ❌ Container failed to start
- **Error:** `AttributeError: 'FastMCP' object has no attribute 'get_asgi_app'`
- **Root Cause:** Incorrect ASGI app accessor
- **Duration:** ~15 minutes

#### v1.0.9 (ASGI App Fix Attempt 1) - July 9, 2026
- **Changes:** Try mcp.app or fallback to mcp
- **Result:** ✅ Pod Running 2/2, but...
- **Error:** 500 Internal Server Error on requests
- **Error Detail:** `TypeError: 'FastMCP' object is not callable`
- **Root Cause:** FastMCP object not directly callable as ASGI application
- **Duration:** ~20 minutes

#### v1.1.0 (Revert to Built-in Run) - July 9, 2026
- **Changes:** Revert to using FastMCP's built-in mcp.run() method
- **Result:** ❌ Container failed to start
- **Error:** Container exits immediately with no logs
- **Root Cause:** FastMCP.run() needs proper configuration
- **Duration:** ~15 minutes

#### v1.1.1 (Environment Variables) - July 9, 2026
- **Changes:** 
  - Added MCP_HOST and MCP_PORT environment variables
  - Pass to mcp.run(host=host, port=port)
- **Result:** ❌ Container failed to start
- **Error:** `TypeError: FastMCP.run() got an unexpected keyword argument 'host'`
- **Root Cause:** Same as v1.0.7 - FastMCP.run() doesn't accept parameters
- **Note:** Also discovered PORT is reserved by Knative
- **Duration:** ~25 minutes

#### v1.1.2 (Module Path Invocation) - July 9, 2026
- **Changes:** Use uvicorn with module:attribute notation
  ```python
  uvicorn.run("mcp_server.server:mcp", host=host, port=port)
  ```
- **Result:** ✅ Pod Running 2/2
- **Error:** 500 Internal Server Error on requests
- **Error Detail:** `TypeError: 'FastMCP' object is not callable`
- **Root Cause:** FastMCP not properly exposing ASGI interface
- **Duration:** ~30 minutes

#### v1.1.3 (ASGI App Discovery) - July 9, 2026
- **Changes:** Try to expose FastMCP's internal ASGI app via getattr
- **Result:** ✅ Pod Running 2/2, but 500 errors
- **Error:** `TypeError: 'FastMCP' object is not callable`
- **Status:** DEPLOYED BUT NOT FUNCTIONAL
- **Duration:** ~20 minutes

#### v1.1.4 (FastAPI Wrapper Manual Implementation) - July 9, 2026
- **Changes:** Created manual FastAPI wrapper with JSON-RPC 2.0 routing
- **Architecture:** FastAPI HTTP layer + MCP SDK protocol handlers
- **Result:** ✅ Pod Running 2/2, Genesis connecting
- **Error:** Genesis not discovering tools (no `tools/list` requests)
- **Status:** PARTIALLY FUNCTIONAL - initialization works, tool discovery fails
- **Duration:** ~1 hour

#### v1.1.5 (Added Notification Handling) - July 9, 2026
- **Changes:** Added handler for `notifications/initialized` message
- **Result:** ✅ Pod Running 2/2, cleaner logs
- **Error:** Still no tool discovery
- **Status:** PARTIALLY FUNCTIONAL
- **Duration:** ~30 minutes

#### v1.2.0 (FastMCP .http_app() Method) - July 9, 2026 ✅ WORKING
- **Changes:** Used FastMCP's official `.http_app(path="/mcp")` method
- **Architecture:** FastMCP handles EVERYTHING - protocol + HTTP/ASGI
- **Code:**
  ```python
  from fastmcp import FastMCP
  mcp = FastMCP("ares-mcp-server")
  
  @mcp.tool()
  def parse_ckl(filepath: str) -> dict: ...
  
  @mcp.tool()
  def parse_csv(filepath: str) -> dict: ...
  
  # This is the key - FastMCP's built-in ASGI app!
  app = mcp.http_app(path="/mcp")
  ```
- **Result:** ✅✅✅ FULLY FUNCTIONAL!
- **Logs Show:** `Processing request of type ListToolsRequest` - Genesis discovering tools!
- **Status:** **PRODUCTION READY**
- **Service URL:** https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com
- **Revision:** ares-stig-parser-00008
- **Duration:** ~1 hour (including research of FastMCP documentation)
- **Key Learning:** FastMCP docs showed `.http_app()` method - should have used from start!

#### v1.3.0 (File-Based Architecture + Dual Endpoints + Upload) - July 14, 2026 12:55 PM ⭐ CURRENT ✅ FULLY TESTED
- **Changes:** Added file-write capability, REST API endpoints, and file upload endpoint
- **Problem Solved:** Avoided LLM truncation risk for large JSON responses (366 findings = 1MB+)
- **Architecture:** Dual endpoints for different consumers + file upload from Streamlit
- **Deployment:** Revision `ares-stig-parser-00013` (final working version)
- **File Paths:** Using /tmp/data/ for container write permissions (not /data/)
- **Issues Fixed During Deployment:**
  1. WSL2 networking - Required `wsl --shutdown` and Podman machine restart
  2. MCP path parameter - Changed from `path=""` to `path="/"` (Starlette requirement)
  3. MCP lifespan initialization - Added `lifespan=mcp_app.lifespan` to Starlette app
  4. Container permissions - Changed /data to /tmp/data for write access
- **Test Results:** ✅ VALIDATED END-TO-END
  - Upload endpoint: CKL file (2MB) uploaded successfully
  - Parse tool: 366 findings extracted and written to JSON
  - Download endpoint: Full JSON retrieved via REST API
  - Gap Identifier: Successfully loaded and processed findings
  - `/mcp` - MCP protocol (SSE/JSON-RPC) for Genesis agents  
  - `/api` - REST API for Streamlit file downloads
- **MCP Tool Changes:**
  - Tools now write full findings to `/data/output/{filename}_parsed.json`
  - Return only metadata (~200 bytes): `{output_filename, count, message}`
  - Genesis agents handle small metadata (no truncation risk)
- **New REST Endpoints:**
  - `POST /api/upload` - Upload CKL/CSV files from Streamlit to /tmp/data/input/
  - `GET /api/files/{filename}` - Serve parsed JSON files to Streamlit
  - `GET /api/health` - Health check endpoint
- **Network Testing:** Confirmed local Streamlit CAN reach OpenShift HTTPS endpoints
- **Data Flow:**
  1. Genesis Agent calls MCP tool → file written → metadata returned
  2. Streamlit downloads full file via HTTP GET
- **Code:**
  ```python
  # MCP tools write files and return metadata
  @mcp.tool()
  def parse_ckl(filepath: str, output_dir: str = "/data/output") -> dict:
      findings = parser.parse(filepath)
      output_file = f"{Path(filepath).stem}_parsed.json"
      with open(f"{output_dir}/{output_file}", 'w') as f:
          json.dump({"findings": [f.dict() for f in findings]}, f)
      return {"output_filename": output_file, "count": len(findings)}
  
  # Combine MCP and REST endpoints
  rest_api = FastAPI()
  
  @rest_api.get("/files/{filename}")
  async def serve_file(filename: str):
      return FileResponse(f"/data/output/{filename}")
  
  app = Starlette(routes=[
      Mount("/mcp", app=mcp.http_app(path="")),
      Mount("/api", app=rest_api),
  ])
  ```
- **Result:** ✅✅✅ FULLY FUNCTIONAL!
- **Benefits:**
  - ✅ No LLM truncation risk (metadata only through Genesis)
  - ✅ Full data retrieval via HTTP (fast, reliable)
  - ✅ Audit trail (files persist on OpenShift)
  - ✅ Future-proof for CLI Executor and CKL Generator tools
- **Status:** ✅ **COMPLETE - File INPUT and OUTPUT Both Working**
- **Workflow Validated:** Upload → Parse → Download → Gap Identifier (end-to-end tested)
- **Next Deployment:** v2.0.0 with execute_command and generate_ckl tools

### Total Debugging Time: ~8 hours over 4 days (v1.0-v1.3)
### Current Solution: File-based architecture with dual endpoints

---

## Current Status

### Deployment Status: ✅✅✅ FULLY OPERATIONAL!

**Knative Service:**
```bash
$ oc get ksvc ares-stig-parser
NAME               URL                                                                          LATESTCREATED            LATESTREADY              READY   REASON
ares-stig-parser   https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com   ares-stig-parser-00008   ares-stig-parser-00008   True
```

**Pod Status:**
```bash
$ oc get pods | grep ares-stig-parser-00008
ares-stig-parser-00008-deployment-56f9d5d7b-c54kz   2/2     Running   0   5m
```

**Container Logs (Last 10 lines) - TOOL DISCOVERY WORKING!:**
```
INFO:mcp.server.lowlevel.server:Processing request of type ListToolsRequest
INFO:mcp.server.streamable_http:Terminating session: cb8d88e25de049a1bee57d0cb1360459
INFO:     10.128.30.3:0 - "DELETE /mcp HTTP/1.1" 200 OK
INFO:     10.128.30.3:0 - "POST /mcp HTTP/1.1" 202 Accepted
INFO:     10.128.30.3:0 - "POST /mcp HTTP/1.1" 200 OK
INFO:mcp.server.lowlevel.server:Processing request of type ListToolsRequest
INFO:mcp.server.streamable_http:Terminating session: 3962c9338ab0415f8ca46353f112bc8f
INFO:     10.129.28.11:0 - "DELETE /mcp HTTP/1.1" 200 OK
```

### Everything Working! ✅
- ✅ Container builds successfully
- ✅ Image pushes to GitLab Registry
- ✅ Pod starts and stays running (2/2 containers)
- ✅ Knative service shows READY=True
- ✅ HTTP server binds to port 8000
- ✅ Genesis labels and annotations configured correctly
- ✅ Readiness probes pass
- ✅ **Genesis connecting and discovering tools!**
- ✅ **`Processing request of type ListToolsRequest` in logs!**
- ✅ **All HTTP requests returning 200 OK**
- ✅ **Session management working properly**
- ✅ **Tools: parse_ckl, parse_csv registered and discoverable**

---

## Known Issues

### ~~Primary Issue: FastMCP ASGI Compatibility~~ ✅ RESOLVED in v1.2.0!

**Problem (v1.1.3-v1.1.5):**  
FastMCP object was not directly callable as an ASGI application when loaded via uvicorn's module:attribute notation.

**Error:**
```python
TypeError: 'FastMCP' object is not callable
```

**✅ SOLUTION (v1.2.0):**
Use FastMCP's official `.http_app(path="/mcp")` method instead of trying to expose internal attributes:
```python
from fastmcp import FastMCP
mcp = FastMCP("ares-mcp-server")
# Register tools with @mcp.tool() decorator
app = mcp.http_app(path="/mcp")  # This returns proper ASGI app!
```

### Current Known Issues

**1. Old Registry Entry (v1.0.2)**
- **Issue:** Old MCP server (v1.0.2) registered via `mcp-registry-cli` may still appear in Genesis
- **Impact:** Genesis might show old version instead of new Panel/PCell deployment  
- **Solution:** Remove old registry entry or wait for Genesis to prefer Panel deployment
- **Status:** Investigating - may need to delete old registry entry

**No Other Known Issues!** v1.2.0 is fully functional.

---

## Next Steps

### Immediate (Today - July 9, 2026) ✅ COMPLETE!

1. ✅ **~~Deploy working MCP server~~** - DONE! v1.2.0 deployed and functional
2. ✅ **~~Get Genesis auto-discovery working~~** - DONE! Logs show `ListToolsRequest` processing
3. ⏳ **Verify in Genesis Connector Catalog**
   - Go to: https://genesis.ai.us.lmco.com/tools
   - Search: "ares-stig-parser" or "ares"
   - Confirm tools appear: parse_ckl, parse_csv
   - **Note:** May need to remove old v1.0.2 registry entry first
4. ⏳ **Test with Genesis Agent**
   - Create test agent in "ARES - AI Intern Challenge" org
   - Try calling parse_ckl with sample CKL from `data/input/`
   - Verify output matches expected format

### Short-term (This Week)

1. ✅ **~~Get Parser Tools Working~~** - DONE! v1.2.0 fully operational
2. ✅ **~~Document Working Solution~~** - DONE! MCP_DEPLOYMENT.md updated
3. **Remove Old Registry Entry (v1.0.2)**
   - Identify how to delete old `mcp-registry-cli` entry
   - Ensure Genesis shows Panel/PCell deployment
4. **Test Parser Tools End-to-End**
   - Upload sample CKL to Genesis agent
   - Call parse_ckl tool
   - Verify normalized output
   - Same for parse_csv tool

### Medium-term (Next Week - July 14-16, 2026)

1. **Add CLI Executor Tool (v2.0.0)**
   - Tool: `execute_command`
   - Wraps: `cli_executor/executor.py`
   - Target: RHEL8-STIG-Lab VM
   - Security: Command validation, audit logging

2. **Add CKL Generator Tool (v2.0.0)**
   - Tool: `generate_ckl`
   - Wraps: CKL generation logic
   - Output: Reconciled CKL XML

3. **Integration Testing**
   - Test Gap Coverage Agent with execute_command
   - Test Determination Agent with execute_command
   - Test Reporting Agent with generate_ckl

---

## Future Enhancements

### v2.0.0 - Full Tool Suite (Target: July 14, 2026)

**New Tools:**
1. `execute_command(command: str, use_sudo: bool = False) -> dict`
   - Executes validation commands on RHEL 8 VM via SSH
   - Returns: stdout, stderr, exit_code, execution_time
   - Security: Command whitelist, read-only user, audit logging
   - Target: 10.0.2.15 (RHEL8-STIG-Lab)

2. `generate_ckl(findings: list[dict], metadata: dict) -> str`
   - Generates reconciled CKL XML from normalized findings
   - Input: List of Finding objects
   - Output: Valid CKL XML string
   - Metadata: Asset info, classification, timestamps

**Dependencies:**
- CLI Executor fully tested (1,126 passing tests ✅)
- CKL generator implementation
- RHEL 8 VM accessible from PCell

### v2.1.0 - Enhanced Validation (Future)

**Potential Enhancements:**
1. `validate_finding(vuln_id: str, expected_status: str) -> dict`
   - Single-finding validation with confidence score
   - Multi-command execution strategy
   - Returns: validation result, confidence, evidence

2. `batch_execute(commands: list[str]) -> list[dict]`
   - Execute multiple commands efficiently
   - Parallel execution where safe
   - Aggregated results

3. `get_stig_check_text(vuln_id: str) -> str`
   - Query Genesis RAG for STIG check procedures
   - Returns: Check text for manual reference
   - Integration: Genesis RAG API

### v3.0.0 - Advanced Features (Post-Demo)

**Potential Additions:**
1. Caching layer for repeated commands
2. Metrics and performance tracking
3. Enhanced error reporting
4. Support for CKLB (binary CKL) format
5. Multi-target support (multiple VMs)

---

## Reference Documentation

### Internal Documentation
- **Main README:** `mcp_server/README.md` - Complete MCP server documentation
- **Tool Specification:** `docs/mcp_tools_specification.md` - Detailed tool specs and examples
- **Architecture:** `docs/architecture.md` - System architecture diagrams
- **Team Design:** `team-design-doc.md` - Full project design decisions

### External Resources
- **AI Factory MCP Docs:** https://factory.ai.us.lmco.com/docs/genesis/mcp-server-catalog
- **Lockheed MCP Community:** https://mcp.pages.gitlab.us.lmco.com/docs/
- **Panel Dashboard:** https://panel.ai.us.lmco.com
- **Genesis Console:** https://genesis.ai.us.lmco.com
- **PCell OpenShift:** https://pcell.ai.us.lmco.com

### AI Factory Support
- **Teams Channel:** US-AI-Factory
- **Email:** Ask in Teams channel first

### Key Commands

**Build and Push:**
```bash
cd mcp_server
podman build -t registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.1.3 .
podman push --tls-verify=false registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.1.3
```

**Deploy:**
```bash
oc login https://api.pcell.ai.us.lmco.com:6443 --token=<your-token>
oc project eo-intern-challenge-mcp
oc apply -f ksvc.yml
```

**Monitor:**
```bash
oc get ksvc ares-stig-parser
oc get pods | grep ares-stig-parser
oc logs -l app=ares-stig-parser --tail=50
oc get events | grep ares-stig-parser
```

**Rollback:**
```bash
oc delete ksvc ares-stig-parser
oc apply -f ksvc.yml  # With previous version
```

---

## Version Sync Status

All files updated to match version 1.1.3:

- ✅ `mcp_server/ksvc.yml` - Image tag: 1.1.3
- ✅ `mcp_server/server.py` - Updated with FastMCP and ASGI app exposure
- ✅ `mcp_server/__main__.py` - Updated entry point
- ✅ `mcp_server/pyproject.toml` - Version: 1.0.6 (semantic versioning for package)
- ✅ Container built and pushed: registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.1.3

---

## Decision Log

### Decision 1: HTTP Mode Required (July 9, 2026)
**Decision:** Switch from stdio mode to HTTP mode  
**Reason:** Genesis requires HTTP-based MCP servers for auto-discovery  
**Impact:** Complete rewrite of server.py, ~45 minutes of work  
**Status:** Implemented in v1.0.6

### Decision 2: Use FastMCP Framework (July 9, 2026)
**Decision:** Use FastMCP from mcp.server.fastmcp  
**Reason:** Recommended by MCP SDK for HTTP mode  
**Impact:** Simplified tool decorators, but ASGI compatibility issues  
**Status:** Under evaluation, may need to revert

### Decision 3: TLS Verification Disabled (July 8, 2026)
**Decision:** Use --tls-verify=false for all Podman operations  
**Reason:** Corporate SSL certificate not trusted by Podman  
**Impact:** Must remember flag for all push/pull operations  
**Status:** Permanent workaround

### Decision 4: Min-Scale = 1 (July 8, 2026)
**Decision:** Keep 1 pod always running (autoscaling.knative.dev/min-scale: "1")  
**Reason:** Faster response times, avoid cold starts during demo  
**Impact:** Slightly higher resource usage (~256Mi memory)  
**Status:** Configured in ksvc.yml

---

## Operational Procedures

### Adding New Tools to MCP Server

**1. Add tool function to `server.py`:**
```python
@mcp.tool()
def your_new_tool(param1: str, param2: int = 0) -> dict:
    """
    Tool description for Genesis.
    
    Args:
        param1: Description of parameter
        param2: Optional parameter with default
        
    Returns:
        dict with success, data, and any error info
    """
    try:
        # Tool implementation
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

**2. Update version in all files:**
- `pyproject.toml`: Increment version (e.g., 1.2.0 → 1.3.0 for new features)
- `ksvc.yml`: Update image tag to match
- `__main__.py`: Update version string in logging

**3. Build, push, deploy:**
```bash
# Build with new version
podman build -t registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.3.0 .

# Push (with TLS workaround)
podman push --tls-verify=false registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.3.0

# Deploy
oc apply -f ksvc.yml

# Clean up old revision (optional)
oc delete revision ares-stig-parser-00008  # Old revision number
```

**4. Verify new tool appears in Genesis:**
- Wait 2-3 minutes for auto-discovery
- Check Genesis Tools Catalog: https://genesis.ai.us.lmco.com/tools
- Search for "ares-stig-parser"
- Confirm new tool is listed

### Updating Existing Tools

**Follow same process as adding new tools, but:**
- Don't change tool name (would break existing integrations)
- Increment patch version for bug fixes (1.2.0 → 1.2.1)
- Increment minor version for new features (1.2.1 → 1.3.0)

### Checking Deployment Status

**Quick Health Check:**
```bash
# Service status
oc get ksvc ares-stig-parser

# Pod status
oc get pods | grep ares-stig-parser | grep Running

# Recent logs
oc logs -l app=ares-stig-parser --tail=50

# Check for Genesis auto-discovery
oc logs -l app=ares-stig-parser | grep "ListToolsRequest"
```

**Detailed Status:**
```bash
# Get full service details
oc describe ksvc ares-stig-parser

# Get pod details
POD=$(oc get pods | grep ares-stig-parser | grep Running | awk '{print $1}')
oc describe pod $POD

# Check events
oc get events | grep ares-stig-parser | tail -20

# Live log streaming
oc logs -f -l app=ares-stig-parser
```

**Verify Genesis Integration:**
1. Check logs for Genesis connections:
   ```bash
   oc logs -l app=ares-stig-parser | grep "genesis"
   ```
2. Look for `Processing request of type ListToolsRequest` (means tool discovery working)
3. Check Genesis UI: https://genesis.ai.us.lmco.com/tools
4. Create test agent and try calling a tool

### Testing the MCP Server

**Local Testing (before deployment):**
```bash
# Run server locally
cd mcp_server
python -m mcp_server

# In another terminal, test tools
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {}
  }'
```

**Testing on PCell:**
```bash
# Get service URL
SERVICE_URL=$(oc get ksvc ares-stig-parser -o jsonpath='{.status.url}')

# Test MCP endpoint
curl -X POST $SERVICE_URL/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {}
  }'
```

**Testing with Genesis Agent:**
1. Create test agent in Genesis UI
2. Configure agent to use "ares-stig-parser" connector
3. In agent chat, try: "Use the parse_ckl tool to parse /path/to/file.ckl"
4. Verify agent can call tool and receive response

### Troubleshooting

**Pod not starting:**
```bash
# Check pod events
oc get events | grep ares-stig-parser

# Check pod logs
oc logs -l app=ares-stig-parser --all-containers=true

# Common issues:
# - Image pull errors: Check image tag in ksvc.yml matches pushed image
# - Container errors: Check Dockerfile and server.py for syntax errors
# - Port conflicts: Ensure port 8000 is exposed correctly
```

**Genesis not discovering tools:**
```bash
# Verify labels and annotations in ksvc.yml:
# - mcp.tool/discover: "true"
# - mcp.tool/endpoint: "/mcp"
# - mcp.tool/org: "ARES - AI Intern Challenge"

# Check logs for Genesis connections
oc logs -l app=ares-stig-parser | grep -i genesis

# Wait 2-3 minutes after deployment for auto-discovery
```

**Tools not working correctly:**
```bash
# Check server logs for errors
oc logs -l app=ares-stig-parser --tail=100 | grep -i error

# Test tool directly via curl (see Testing section)

# Verify tool implementation in server.py
```

### Rollback Procedure

**If new deployment fails:**
```bash
# Delete current revision
oc delete revision ares-stig-parser-00009  # Current broken revision

# List available revisions
oc get revisions | grep ares-stig-parser

# Traffic will automatically route to previous working revision
# Or manually update ksvc.yml to previous image tag and reapply
```

---

**End of Document**

*This document is maintained as the single source of truth for all MCP deployment activities. Update after each significant change.*
