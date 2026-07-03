# ARES Deployment Guide

## Prerequisites

### Software Requirements
- Python 3.10 or newer
- Git
- SSH client
- Genesis Platform account

### System Access
- SSH access to target system (rhel8-stig-lab: 10.0.2.15)
- Genesis Platform API credentials
- RHEL 8 STIG XML file (for RAG upload)

### Network Requirements
- Outbound HTTPS to Genesis Platform
- SSH access to target systems (port 22)
- No inbound ports required (Streamlit runs locally)

## Installation

### 1. Clone Repository

```bash
git clone https://gitlab.us.lmco.com/e485025/ares-ai-intern-challenge.git
cd ares-ai-intern-challenge
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
# Run tests
pytest

# Check Python version
python --version  # Should be 3.10+
```

## Configuration

### 1. SSH Connection Setup

Create `.env` file in project root:

```bash
# SSH Configuration
ARES_SSH_HOST=10.0.2.15
ARES_SSH_PORT=22
ARES_SSH_USER=rdidomizio
ARES_SSH_PASSWORD=your-password-here
# OR use key-based auth:
# ARES_SSH_KEY_PATH=/path/to/private/key

# Connection timeout
ARES_SSH_TIMEOUT=30
```

**Security Note**: Never commit `.env` file to Git. It's in `.gitignore`.

### 2. Test SSH Connection

```bash
python scripts/test_ssh_connection.py
```

Expected output:
```
✓ Connection established
✓ Commands executed successfully
✓ SSH CONNECTION TEST PASSED
```

### 3. Genesis Platform Setup

1. Log in to Genesis Platform
2. Create API key
3. Add to `.env`:

```bash
# Genesis Configuration
GENESIS_API_URL=https://genesis.lmco.com/api
GENESIS_API_KEY=your-api-key-here
```

### 4. Upload STIG XML to Genesis RAG

```bash
python scripts/upload_stig_rag.py
```

[TODO: Update with actual Genesis RAG API endpoint]

## Running ARES

### Option 1: Full UI Workflow (Recommended)

```bash
# Terminal 1: Start MCP Server
python -m mcp_server.server

# Terminal 2: Start Streamlit UI
streamlit run ui/streamlit_app.py
```

Open browser to: http://localhost:8501

### Option 2: Programmatic Workflow

```bash
python scripts/run_full_workflow.py
```

### Option 3: Individual Components

```bash
# Test parsers
python -c "from mcp_server.parsers.ckl_parser import CKLParser; print(CKLParser().parse('path/to/file.ckl'))"

# Test CLI executor
python -c "from cli_executor.fabric_client import FabricClient; client = FabricClient('10.0.2.15', 'rdidomizio'); print(client.execute_command('whoami'))"
```

## Workflow Steps

### 1. Prepare Scan Files

Ensure you have scan outputs from 2+ STIG tools:
- Format: CKL, CKLB, or CSV
- Content: RHEL 8 STIG findings
- Location: Can be anywhere (will upload via UI)

Example files:
- `rhel8-tool1.cklb` (PreSTIGe output)
- `rhel8-tool2.csv` (evaluate-STIG output)

### 2. Upload via UI

1. Navigate to Upload tab
2. Drag-and-drop or browse for files
3. Click "Start Workflow"

### 3. Monitor Progress

- Progress tab shows real-time agent status
- Each agent updates as it completes
- Estimated time: 15-20 minutes

### 4. Review Results

1. Navigate to Results tab
2. Review summary metrics
3. Check Review Queue for flagged findings
4. Approve or override ARES verdicts

### 5. Export Final Report

1. Click "Download Reconciled CKL"
2. Open in STIG Viewer to verify
3. Use for POA&M generation

## Troubleshooting

### SSH Connection Issues

**Problem**: Connection timeout

**Solutions**:
- Verify VM is running
- Check IP address: `ip addr show` on VM
- Verify SSH service: `systemctl status sshd` on VM
- Check firewall: `sudo firewall-cmd --list-all` on VM

**Problem**: Permission denied

**Solutions**:
- Verify username/password
- Check SSH key permissions: `chmod 600 ~/.ssh/id_rsa`
- Test manual SSH: `ssh user@10.0.2.15`

### MCP Server Issues

**Problem**: Import errors

**Solutions**:
- Verify virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version`

**Problem**: Parser fails

**Solutions**:
- Verify file format (CKL/CSV)
- Check file encoding (should be UTF-8)
- Test with minimal fixture: `tests/fixtures/sample-tool1.cklb`

### Genesis Integration Issues

**Problem**: Agent execution fails

**Solutions**:
- Verify API key is valid
- Check Genesis Platform status
- Review agent logs in Genesis UI
- Test with smaller dataset first

### Streamlit UI Issues

**Problem**: UI won't start

**Solutions**:
- Check port 8501 availability: `netstat -an | findstr 8501`
- Try different port: `streamlit run ui/streamlit_app.py --server.port 8502`
- Clear Streamlit cache: Delete `.streamlit/` folder

## Production Deployment

[TODO: Document production deployment when ready]

### Recommended Architecture

- Deploy Streamlit UI on secure workstation
- MCP server as background service
- Genesis agents in Genesis cloud
- Secure SSH tunnels to target systems

### Security Checklist

- [ ] Use SSH key authentication (not password)
- [ ] Create read-only user on target systems
- [ ] Enable audit logging
- [ ] Restrict Genesis API key permissions
- [ ] Review command validator blacklist
- [ ] Test in isolated environment first

## Maintenance

### Log Files

Audit logs: `data/logs/audit_*.jsonl`

Review regularly for:
- Failed commands
- Suspicious activity
- Performance issues

### Updates

```bash
# Update from Git
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Re-run tests
pytest
```

### Backup

Backup these directories:
- `data/logs/` (audit trail)
- `data/output/` (generated reports)
- `.env` (configuration - store securely)

## Support

- **Documentation**: `ARES-PROJECT-CONTEXT.md` (3,285 lines)
- **Team Design Doc**: `team-design-doc.md` (1,059 lines)
- **Issues**: GitLab issue tracker
- **Team**: Roman, Matthew, Miguel
