# Deploy ARES MCP Server to PCell OpenShift

This guide will deploy your MCP server to AI Factory's PCell infrastructure using Docker + Knative.

## Why This Approach?

✅ **No PyPI credentials needed**  
✅ **Genesis auto-discovers your server**  
✅ **No tool-registry publish required**  

---

## Prerequisites

### 1. Install OpenShift CLI (`oc`)

Download from: https://pcell.ai.us.lmco.com

**Steps:**
1. Go to https://pcell.ai.us.lmco.com and login
2. Click the **?** icon (top-right corner)
3. Select **Command Line Tools**
4. Download the Windows `.zip` file
5. Extract `oc.exe` to a folder in your PATH (e.g., `C:\Windows\System32` or `C:\Program Files\oc\`)
6. Verify: `oc version`

### 2. Install Docker Desktop

Download from: https://www.docker.com/products/docker-desktop/

Make sure Docker is running before proceeding.

---

## Step-by-Step Deployment

### Step 1: Login to OpenShift

Get your login token from the OpenShift console:
1. Go to https://pcell.ai.us.lmco.com
2. Click your username (top-right)
3. Select **Copy login command**
4. Click **Display Token**
5. Copy and run the `oc login --token=... --server=...` command

```powershell
oc login --token=YOUR_TOKEN_HERE --server=https://api.pcell.ai.us.lmco.com:6443
```

This will show you which namespaces/projects you have access to.

### Step 2: Discover Your Namespace

```powershell
# List available projects
oc projects

# Switch to your project (example: if you have access to "my-team-project")
oc project <your-namespace>
```

**Common namespace patterns:**
- `kf-<team-name>` (Kubeflow namespaces)
- `<panel-group-name>`
- Ask your team lead if unsure

### Step 3: Find Image Pull Secret

```powershell
# List secrets in your namespace
oc get secrets | Select-String "kubernetes.io/dockerconfigjson"
```

Copy the secret name (e.g., `default-dockercfg-xxxxx` or `youthful-skunk`).

### Step 4: Get OpenShift Internal Registry URL

```powershell
# Get the internal registry URL
oc get route default-route -n openshift-image-registry -o jsonpath='{.spec.host}'
```

If that doesn't work, the standard URL is:
```
image-registry.openshift-image-registry.svc:5000
```

### Step 5: Update ksvc.yml

Edit `ksvc.yml` and replace these placeholders:

**Line 5:** `namespace: YOUR_NAMESPACE_FROM_STEP_2`  
**Line 15:** `name: YOUR_SECRET_FROM_STEP_3`  
**Line 18:** `image: image-registry.openshift-image-registry.svc:5000/YOUR_NAMESPACE/ares-mcp-server:1.0.2`

### Step 6: Build Docker Image Locally

```powershell
cd c:\Users\e485025\ares-ai-intern-challenge\mcp_server

# Build image
docker build -t ares-mcp-server:1.0.2 .
```

### Step 7: Push Image to OpenShift Registry

```powershell
# Login to OpenShift registry
oc registry login

# Tag image for OpenShift registry
$NAMESPACE = "<your-namespace-from-step-2>"
docker tag ares-mcp-server:1.0.2 "image-registry.openshift-image-registry.svc:5000/$NAMESPACE/ares-mcp-server:1.0.2"

# Push image
docker push "image-registry.openshift-image-registry.svc:5000/$NAMESPACE/ares-mcp-server:1.0.2"
```

### Step 8: Deploy to PCell

```powershell
# Apply the Knative manifest
oc apply -f ksvc.yml
```

### Step 9: Verify Deployment

```powershell
# Check if service is ready
oc get ksvc ares-stig-parser

# Check pod status
oc get pods | Select-String "ares-stig-parser"

# View logs
oc logs -l app=ares-stig-parser --tail=50
```

### Step 10: Check Genesis

1. Go to https://genesis.ai.us.lmco.com/tools
2. Search for "ares-stig-parser"
3. **It should appear automatically with tools visible!**

---

## Troubleshooting

### "Image pull failed"
- Verify image pull secret name in `ksvc.yml`
- Check image was pushed: `oc get imagestream`

### "Service not ready"
- Check logs: `oc logs -l app=ares-stig-parser`
- Check events: `oc get events --sort-by='.lastTimestamp'`

### "Not appearing in Genesis"
- Verify labels in `ksvc.yml`:
  - `factory.ai/resource-type: mcp`
  - `factory.ai/api-env: prod`
- Check annotation: `factory.ai/organization: "ARES - AI Intern Challenge"`
- Wait 2-3 minutes for Genesis to discover

### "No namespace access"
- Request Panel access: https://panel.ai.us.lmco.com
- Create a Panel group or join existing team group
- Redeploy after access granted

---

## Alternative: If You Don't Have OpenShift Access

Contact AI Factory team on Slack:
- Channel: `#ai-factory` or `#help-aif`
- Ask: "I need Panel/PCell access to deploy an MCP server"
- Provide: Your MCP server Docker image and ksvc.yml

They can deploy it for you or grant access.

---

## Summary

**What we built:**
- ✅ `Dockerfile` - Containerizes your MCP server
- ✅ `ksvc.yml` - Knative manifest for PCell deployment
- ✅ This guide - Step-by-step deployment process

**What happens after deployment:**
1. PCell runs your MCP server as a Knative service
2. Genesis auto-discovers it via labels/annotations
3. Tools (parse_ckl, parse_csv) appear in Genesis catalog
4. **No PyPI, no credentials, no tool-registry needed!**

**Questions?** Check `#ai-factory` Slack channel or AI Factory docs.
