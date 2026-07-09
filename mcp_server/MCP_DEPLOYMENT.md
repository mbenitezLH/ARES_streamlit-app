# ARES MCP Server - Complete Deployment Documentation

**Last Updated:** July 9, 2026 (Day 7)  
**Status:** Deployed to PCell, troubleshooting FastMCP ASGI compatibility  
**Current Version:** 1.1.3

---

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Infrastructure Configuration](#infrastructure-configuration)
4. [Deployment History](#deployment-history)
5. [Current Status](#current-status)
6. [Known Issues](#known-issues)
7. [Next Steps](#next-steps)
8. [Future Enhancements](#future-enhancements)
9. [Reference Documentation](#reference-documentation)

---

## Overview

The ARES MCP Server exposes STIG scanner parser tools to Genesis agents via the Model Context Protocol (MCP). This enables AI agents to normalize scan outputs from multiple tools into a unified schema.

**Key Innovation:** HTTP-based MCP server deployed on AI Factory PCell OpenShift infrastructure with Genesis auto-discovery.

### Current Tools (v1.1.3)
- `parse_ckl` - Parse CKL (XML) files from PreSTIGe/STIG Viewer
- `parse_csv` - Parse CSV files from evaluate-STIG

### Planned Tools (v2.0.0)
- `execute_command` - Execute validation commands on RHEL 8 VM
- `generate_ckl` - Generate reconciled CKL output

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

#### v1.1.3 (ASGI App Discovery) - July 9, 2026 ⭐ CURRENT
- **Changes:** Try to expose FastMCP's internal ASGI app
  ```python
  app = getattr(mcp, '_app', getattr(mcp, 'app', mcp))
  ```
- **Result:** ✅ Pod Running 2/2, READY=True
- **Error:** 500 Internal Server Error on requests
- **Error Detail:** `TypeError: 'FastMCP' object is not callable`
- **Status:** **DEPLOYED BUT NOT FUNCTIONAL**
- **Service URL:** https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com
- **Duration:** ~20 minutes (ongoing)

### Total Debugging Time: ~5 hours over 2 days

---

## Current Status

### Deployment Status: ✅ RUNNING (⚠️ NOT FUNCTIONAL)

**Knative Service:**
```bash
$ oc get ksvc ares-stig-parser
NAME               URL                                                                          LATESTCREATED            LATESTREADY              READY   REASON
ares-stig-parser   https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com   ares-stig-parser-00005   ares-stig-parser-00005   True
```

**Pod Status:**
```bash
$ oc get pods | grep ares-stig-parser-00005
ares-stig-parser-00005-deployment-584c78675d-mtwds   2/2     Running   0   5m
```

**Container Logs (Last 20 lines):**
```
ERROR:    Exception in ASGI application
Traceback (most recent call last):
  File "/usr/local/lib/python3.10/site-packages/uvicorn/protocols/http/h11_impl.py", line 416, in run_asgi
    result = await app(  # type: ignore[func-returns-value]
  File "/usr/local/lib/python3.10/site-packages/uvicorn/middleware/proxy_headers.py", line 63, in __call__
    return await self.app(scope, receive, send)
  File "/usr/local/lib/python3.10/site-packages/uvicorn/middleware/asgi2.py", line 14, in __call__
    instance = self.app(scope)
TypeError: 'FastMCP' object is not callable
INFO:     10.128.30.3:0 - "POST /mcp HTTP/1.1" 500 Internal Server Error
```

### What's Working ✅
- Container builds successfully
- Image pushes to GitLab Registry
- Pod starts and stays running (2/2 containers)
- Knative service shows READY=True
- HTTP server binds to port 8000
- Genesis labels and annotations configured correctly
- Readiness probes pass

### What's NOT Working ❌
- FastMCP object is not callable as ASGI application
- All MCP endpoint requests return 500 Internal Server Error
- Tools (parse_ckl, parse_csv) not accessible
- Genesis likely cannot discover tools due to 500 errors

---

## Known Issues

### Primary Issue: FastMCP ASGI Compatibility

**Problem:**  
FastMCP object is not directly callable as an ASGI application when loaded via uvicorn's module:attribute notation.

**Error:**
```python
TypeError: 'FastMCP' object is not callable
```

**Root Cause:**  
The `FastMCP` class from `mcp.server.fastmcp` does not implement the ASGI callable interface (`__call__` method) that uvicorn expects. When uvicorn tries to invoke it as `app(scope, receive, send)`, it fails.

**What We've Tried:**
1. ✅ Using FastMCP.run() → Doesn't accept host/port parameters
2. ✅ Using mcp.get_asgi_app() → Method doesn't exist
3. ✅ Using mcp.app → Attribute doesn't exist (or returns FastMCP itself)
4. ✅ Using getattr to find internal app → No callable ASGI app found
5. ✅ Module path with uvicorn → FastMCP still not callable

**Potential Solutions (Not Yet Tried):**

1. **Switch to Standard MCP SDK (stdio + HTTP wrapper)**
   - Use `mcp.server.stdio.stdio_server()` for core logic
   - Wrap in HTTP server manually (Flask/FastAPI/Starlette)
   - Implement MCP protocol over HTTP endpoint

2. **Investigate FastMCP Source Code**
   - Clone FastMCP repository
   - Find how FastMCP creates its internal ASGI app
   - Access the correct internal attribute

3. **Use Alternative MCP Framework**
   - Research other Python MCP frameworks
   - Check AI Factory documentation for recommended approach
   - Check Lockheed MCP Community examples

4. **Ask AI Factory Team**
   - Post question in US-AI-Factory Teams channel
   - Reference: https://mcp.pages.gitlab.us.lmco.com/docs/
   - Ask for working Python MCP server example

---

## Next Steps

### Immediate (Today - July 9, 2026)

1. **Try Alternative Approach: Standard MCP SDK with HTTP Wrapper**
   - Revert to stdio mode for MCP protocol implementation
   - Create Flask/FastAPI wrapper to expose over HTTP
   - Map HTTP POST to stdio interface
   - Test locally before rebuilding container

2. **Check AI Factory Documentation**
   - Look for official Python MCP server examples
   - Check if FastMCP is the recommended approach
   - Find working reference implementations

3. **Test Genesis Discovery**
   - Even with 500 errors, check if service appears in Genesis catalog
   - URL: https://genesis.ai.us.lmco.com/tools
   - Search: "ares-stig-parser"

### Short-term (This Week)

1. **Get Parser Tools Working**
   - Fix ASGI callable issue
   - Verify parse_ckl works with sample CKL file
   - Verify parse_csv works with sample CSV file
   - Test with Genesis agent

2. **Document Working Solution**
   - Update this document with final approach
   - Create example for future reference
   - Update mcp_tools_specification.md

3. **Version v1.2.0: Stable Parser Tools**
   - Tag working version as v1.2.0
   - Document all configuration details
   - Create runbook for redeployment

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

**End of Document**

*This document is maintained as the single source of truth for all MCP deployment activities. Update after each significant change.*
