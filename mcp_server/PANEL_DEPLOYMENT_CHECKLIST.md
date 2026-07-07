# Panel/PCell Deployment Checklist

## ✅ Already Complete

- [x] MCP server code implemented and tested
- [x] Container image built (184 MB)
- [x] Image pushed to GitLab Container Registry
  - Location: `registry.gitlab.us.lmco.com:443/e485025/ares-ai-intern-challenge/ares-mcp-server:1.0.2`
- [x] Knative service manifest created (`mcp_server/ksvc.yml`)
- [x] Genesis labels configured for auto-discovery
- [x] OpenShift CLI (`oc`) installed
- [x] Panel onboarding form submitted

## ⏳ Waiting On

- [ ] Panel group access approval (1-2 business days)
  - Form submitted: July 7, 2026
  - Check status: https://panel.ai.us.lmco.com

## 📋 To Do Once Panel Access Arrives

### Step 1: Configure GitLab Registry in Panel (5 minutes)

1. Log in: https://panel.ai.us.lmco.com
2. Navigate to your panel-group
3. Go to: `Settings` → `Image Registries`
4. Click `+ Registry` and add:
   - **Registry URL:** `registry.gitlab.us.lmco.com:443`
   - **Username:** `e485025`
   - **Password:** Your GitLab Personal Access Token
     - If you need to create one: https://gitlab.us.lmco.com/-/user_settings/personal_access_tokens
     - Required scopes: `read_registry`, `write_registry`

### Step 2: Find Image Pull Secret (2 minutes)

1. Log in to OpenShift: https://pcell.ai.us.lmco.com
2. Select your Panel namespace (top-left dropdown)
3. Navigate: `Workloads` → `Secrets`
4. Find secret with type `kubernetes.io/dockerconfigjson`
5. Copy the secret name (e.g., `youthful-skunk`)

### Step 3: Update ksvc.yml (1 minute)

Edit `mcp_server/ksvc.yml`:

```yaml
metadata:
  namespace: YOUR_PANEL_NAMESPACE  # Replace this
  
spec:
  template:
    spec:
      imagePullSecrets:
        - name: YOUR_IMAGE_PULL_SECRET  # Replace this (from Step 2)
```

### Step 4: Deploy (2 minutes)

```bash
# 1. Get login command from OpenShift
# Go to: https://pcell.ai.us.lmco.com
# Click username → "Copy login command" → "Display Token"
# Copy and run the command

# 2. Deploy
cd mcp_server
oc apply -f ksvc.yml

# 3. Verify
oc get ksvc ares-stig-parser
oc get pods | grep ares-stig-parser
```

### Step 5: Verify in Genesis (3 minutes)

1. Wait 2-3 minutes for Genesis to discover
2. Go to: https://genesis.ai.us.lmco.com/tools
3. Search: `ares-stig-parser`
4. Verify tools: `parse_ckl`, `parse_csv`

---

## 🎯 Total Time: ~15 minutes once Panel access granted

---

## 📚 Documentation

**Full deployment guide:** `mcp_server/README.md`

**Key files:**
- `mcp_server/ksvc.yml` - Deployment manifest
- `mcp_server/Dockerfile` - Container build instructions
- `mcp_server/server.py` - MCP server implementation

---

## 🆘 If Something Goes Wrong

**Issue: Image pull error**
- Verify GitLab registry configured in Panel
- Check image pull secret name matches ksvc.yml

**Issue: Pod not starting**
- Check logs: `oc logs -l app=ares-stig-parser`
- Check events: `oc get events | grep ares-stig-parser`

**Issue: Genesis doesn't show tools**
- Wait 2-3 minutes for discovery
- Verify labels in ksvc.yml (should be correct already)
- Check pod is running: `oc get pods -l app=ares-stig-parser`

**Get help:**
- Teams: US-AI-Factory
- Docs: https://mcp.pages.gitlab.us.lmco.com/docs/

---

## ✨ You're Ready!

Everything is built, tested, and configured. Just waiting on Panel access approval.
