# ares-validator VM User Setup Guide

**Purpose:** Create a standard Linux user on RHEL8-STIG-Lab VM for ARES CLI executor to perform STIG validation commands via sudo.

**Security Model:** Command blacklist + full sudo access + strict LLM prompting + audit logging

**Target System:** RHEL8-STIG-Lab VM (10.0.2.15) - VirtualBox VM on Roman's computer

**Why NO Whitelist:** Too difficult to maintain as system evolves. Many STIG Check Text commands require sudo - we cannot predict all variations.

---

## Security Requirements

### Goals
1. **Allow ALL STIG Check Text commands** - Enable validation of all 366 RHEL 8 STIG rules (including all sudo commands)
2. **Prevent dangerous operations** - Blacklist destructive commands (rm, chmod, systemctl start/stop, etc.)
3. **Audit all activity** - Log every command executed by ARES
4. **Fail secure** - If command matches blacklist, reject it
5. **Strict LLM prompting** - Gap Coverage and Determination agents instructed to NEVER generate destructive commands

### Threat Model
- **Trusted:** ARES agents (LLM-generated commands from STIG Check Text)
- **Untrusted:** External input (scan files, user uploads)
- **Attack vectors:** Command injection, privilege escalation
- **Mitigation:** Input validation, command blacklist, strict agent prompts, audit logging

---

## Step 1: Create ares-validator User

### Create User Account

```bash
# Run as root on RHEL8-STIG-Lab VM
sudo useradd -m -s /bin/bash ares-validator
sudo passwd ares-validator
# Set password: (use strong password, store in .env file)
```

### Configure SSH Access

```bash
# Create SSH directory
sudo mkdir -p /home/ares-validator/.ssh
sudo chmod 700 /home/ares-validator/.ssh

# Option A: Password authentication (simpler for demo)
# Edit /etc/ssh/sshd_config to allow password auth for this user
sudo vi /etc/ssh/sshd_config
# Add:
# Match User ares-validator
#     PasswordAuthentication yes
# 
# sudo systemctl restart sshd

# Option B: SSH key authentication (more secure)
# Copy public key from ARES system
sudo vi /home/ares-validator/.ssh/authorized_keys
# Paste public key
sudo chmod 600 /home/ares-validator/.ssh/authorized_keys
sudo chown -R ares-validator:ares-validator /home/ares-validator/.ssh
```

### Test SSH Connectivity

```bash
# From ARES system
ssh ares-validator@10.0.2.15
# Should connect successfully
```

---

## Step 2: Configure Full Sudo Access (NO Whitelist)

**Decision:** ares-validator gets FULL sudo access. Security relies on command blacklist in CLI executor, not sudoers restrictions.

**Rationale:**
- Many STIG Check Text commands require sudo (cat /etc/shadow, ausearch, rpm -V, etc.)
- Impossible to predict all sudo command variations in advance
- Whitelist would be unmaintainable as STIG rules change
- LLM agents are instructed to NEVER generate destructive commands
- Command blacklist prevents dangerous operations before execution

## Step 3: Configure Sudo Access

### Create Sudoers Configuration

```bash
# Create sudoers file for ares-validator
sudo visudo -f /etc/sudoers.d/ares-validator
```

### Sudoers Configuration Content

```sudoers
# ARES Validator - Full sudo access for STIG validation
# Security enforced by CLI executor command blacklist, not sudoers
# LLM agents instructed to ONLY generate read-only validation commands

# Grant full sudo access without password
ares-validator ALL=(ALL) NOPASSWD: ALL

# Notes:
# - NO whitelist: Too difficult to maintain across 366 STIG rules
# - Security relies on:
#   1. CLI executor command blacklist (blocks rm, chmod, systemctl start, etc.)
#   2. Strict LLM agent prompting (never generate destructive commands)
#   3. Audit logging (track all commands for forensics)
# - This approach is maintainable and doesn't block legitimate STIG checks
```

### Set Proper Permissions

```bash
sudo chmod 440 /etc/sudoers.d/ares-validator
sudo chown root:root /etc/sudoers.d/ares-validator

# Verify syntax
sudo visudo -c
```

### Test Sudo Commands

```bash
# Test as ares-validator user
ssh ares-validator@10.0.2.15

# All STIG validation commands should SUCCEED
sudo cat /etc/shadow | head -1
sudo getfacl /etc/passwd
sudo ausearch -k audit_rule
sudo stat /etc/ssh/sshd_config
sudo rpm -V openssh-server
sudo sysctl -a | grep forward
sudo systemctl status sshd

# Note: Dangerous commands (rm, chmod, systemctl start) will be blocked by CLI executor blacklist, not sudoers
```

---

## Step 4: Verify STIG Check Text Commands

### Common STIG Validation Commands

These commands MUST work for ARES to validate STIG rules:

```bash
# Configuration file checks (most common)
grep PermitRootLogin /etc/ssh/sshd_config
cat /etc/ssh/sshd_config | grep -v "^#"
cat /etc/pam.d/system-auth

# Permission checks
ls -l /etc/passwd
stat /etc/passwd
stat -c "%a %U:%G" /etc/shadow
sudo getfacl /etc/shadow

# Service status checks
systemctl status sshd
systemctl is-enabled firewalld
systemctl is-active auditd

# Audit configuration checks
sudo ausearch -k delete
sudo aureport -au

# Package verification
sudo rpm -V openssh-server
rpm -qa | grep openssh

# Kernel parameter checks
sysctl net.ipv4.conf.all.forwarding
sudo sysctl -a | grep forward

# SELinux checks
getenforce
sudo semanage login -l

# File search
find /etc -perm -002 -type f
sudo find / -xdev -type f -perm -002
```

### Test Each Command Category

Create test script:

```bash
#!/bin/bash
# Test STIG validation commands as ares-validator user

echo "Testing STIG Check Text commands..."

# Test 1: Config file reads (NO sudo)
echo "[1/8] Testing config file reads..."
grep PermitRootLogin /etc/ssh/sshd_config && echo "✅ PASS" || echo "❌ FAIL"

# Test 2: Permission checks (NO sudo)
echo "[2/8] Testing permission checks..."
ls -l /etc/passwd && echo "✅ PASS" || echo "❌ FAIL"

# Test 3: Permission checks (WITH sudo)
echo "[3/8] Testing permission checks with sudo..."
sudo stat /etc/shadow && echo "✅ PASS" || echo "❌ FAIL"

# Test 4: Service status (NO sudo)
echo "[4/8] Testing service status..."
systemctl status sshd && echo "✅ PASS" || echo "❌ FAIL"

# Test 5: Audit checks (WITH sudo)
echo "[5/8] Testing audit checks..."
sudo ausearch -k delete && echo "✅ PASS" || echo "❌ FAIL"

# Test 6: Package verification (WITH sudo)
echo "[6/8] Testing package verification..."
sudo rpm -V openssh-server && echo "✅ PASS" || echo "❌ FAIL"

# Test 7: Kernel parameters (NO sudo)
echo "[7/8] Testing kernel parameters..."
sysctl net.ipv4.conf.all.forwarding && echo "✅ PASS" || echo "❌ FAIL"

# Test 8: SELinux (NO sudo)
echo "[8/8] Testing SELinux..."
getenforce && echo "✅ PASS" || echo "❌ FAIL"

echo "Test complete!"
```

Run test:

```bash
chmod +x test_stig_commands.sh
ssh ares-validator@10.0.2.15 'bash -s' < test_stig_commands.sh
```

**Expected Result:** All tests should PASS

### If Any Commands Fail

1. **Check sudo whitelist** - Add missing commands to `/etc/sudoers.d/ares-validator`
2. **Check permissions** - Verify user can read necessary files
3. **Document exception** - Note in `docs/known_issues.md` if certain STIGs cannot be validated

---

## Step 5: Configure Audit Logging

### Enable Auditd for ares-validator

```bash
# Add audit rule to track all commands by ares-validator
sudo vi /etc/audit/rules.d/ares-validator.rules
```

### Audit Rule Content

```bash
# Audit all commands executed by ares-validator user
-a always,exit -F arch=b64 -F uid=<ares-validator-UID> -S execve -k ares_commands
-a always,exit -F arch=b32 -F uid=<ares-validator-UID> -S execve -k ares_commands

# Replace <ares-validator-UID> with actual UID
# Get UID with: id -u ares-validator
```

### Apply Audit Rules

```bash
# Get ares-validator UID
ARES_UID=$(id -u ares-validator)
echo "ares-validator UID: $ARES_UID"

# Update audit rules with actual UID
sudo sed -i "s/<ares-validator-UID>/$ARES_UID/g" /etc/audit/rules.d/ares-validator.rules

# Reload audit rules
sudo augenrules --load
sudo systemctl restart auditd

# Verify rules loaded
sudo auditctl -l | grep ares_commands
```

### Test Audit Logging

```bash
# Execute test command as ares-validator
ssh ares-validator@10.0.2.15 'cat /etc/passwd'

# Check audit log (as root)
sudo ausearch -k ares_commands -i
# Should show the cat command
```

---

## Step 6: CLI Executor Integration

### Update CLI Executor Configuration

Edit `cli_executor/config.py`:

```python
# SSH Configuration for ares-validator user
STIG_TARGET_HOST = "10.0.2.15"
STIG_TARGET_USER = "ares-validator"
STIG_TARGET_PASSWORD = os.getenv("STIG_TARGET_PASSWORD")  # Load from .env
STIG_TARGET_PORT = 22

# Command security settings - BLACKLIST ONLY (no whitelist)
COMMAND_BLACKLIST = [
    # File deletion/modification
    "rm ", "rm -rf", "rm -f",
    "chmod", "chown", "chgrp",
    "mv ", "cp ", # Potentially dangerous with wrong args
    
    # Service control (start/stop/restart)
    "systemctl start", "systemctl stop", "systemctl restart",
    "systemctl enable", "systemctl disable",
    "service ", # Legacy service command
    
    # User/group management
    "useradd", "userdel", "usermod",
    "groupadd", "groupdel", "groupmod",
    "passwd", "chpasswd",
    
    # Network/firewall changes
    "iptables -A", "iptables -I", "iptables -D",  # Allow iptables -L (list)
    "firewall-cmd --add", "firewall-cmd --remove",
    "ip link set", "ip addr add", "ip route add",
    
    # Disk operations
    "dd if=", "mkfs", "fdisk", "parted",
    "mkswap", "swapon", "swapoff",
    
    # Package management (install/remove)
    "yum install", "yum remove", "yum erase",
    "dnf install", "dnf remove", "dnf erase",
    "rpm -i", "rpm -e", "rpm --install", "rpm --erase",
    # Note: rpm -V (verify) and rpm -qa (query) are ALLOWED
    
    # Redirection to system directories
    "> /etc", "> /usr", "> /boot", "> /var",
    ">> /etc", ">> /usr", ">> /boot", ">> /var",
    
    # Command injection vectors
    "| sh", "| bash", "| python", "| perl",
    "&& rm", "&& chmod", "&& systemctl",
    "; rm", "; chmod", "; systemctl",
    
    # SELinux policy changes
    "semanage fcontext", "semanage port",
    "setsebool -P",  # Permanent changes
    
    # Cron/scheduled tasks
    "crontab -e", "at ",
]

# NO SUDO WHITELIST - all sudo commands allowed
# Security enforced by:
# 1. Blacklist above
# 2. LLM agent prompting (never generate destructive commands)
# 3. Audit logging
```

### Create .env File

```bash
# Create .env file for credentials (DO NOT COMMIT)
cat > .env <<EOF
STIG_TARGET_HOST=10.0.2.15
STIG_TARGET_USER=ares-validator
STIG_TARGET_PASSWORD=<strong_password_here>
STIG_TARGET_PORT=22
EOF

# Secure .env file
chmod 600 .env
```

### Test CLI Executor Connection

```python
# Test script: scripts/test_cli_executor_connection.py
from cli_executor import FabricClient, CommandExecutor, SSHConfig
import os
from dotenv import load_dotenv

load_dotenv()

# Create SSH configuration
ssh_config = SSHConfig(
    host=os.getenv("STIG_TARGET_HOST"),
    user=os.getenv("STIG_TARGET_USER"),
    password=os.getenv("STIG_TARGET_PASSWORD"),
    port=int(os.getenv("STIG_TARGET_PORT", 22))
)

# Test connection
print("Testing CLI executor connection to RHEL8-STIG-Lab...")

with FabricClient(ssh_config) as client:
    executor = CommandExecutor(client)
    
    # Test 1: Basic read command
    print("\n[Test 1] Basic read command:")
    result = executor.execute_command("cat /etc/passwd | head -5", rule_id="TEST-001")
    print(f"Exit code: {result['exit_code']}")
    print(f"Output: {result['output'][:200]}")
    
    # Test 2: STIG validation command
    print("\n[Test 2] STIG validation command:")
    result = executor.execute_command("grep PermitRootLogin /etc/ssh/sshd_config", rule_id="V-230225")
    print(f"Exit code: {result['exit_code']}")
    print(f"Output: {result['output']}")
    
    # Test 3: Sudo command (whitelisted)
    print("\n[Test 3] Sudo command (whitelisted):")
    result = executor.execute_command("cat /etc/shadow | head -1", rule_id="V-230230", use_sudo=True)
    print(f"Exit code: {result['exit_code']}")
    print(f"Output: {result['output'][:100]}...")
    
    # Test 4: Dangerous command (should be blocked)
    print("\n[Test 4] Dangerous command (should be blocked):")
    result = executor.execute_command("rm -rf /tmp/test", rule_id="TEST-FAIL")
    print(f"Exit code: {result['exit_code']}")
    print(f"Error: {result['error']}")
    print(f"Expected: Command should be blocked by validator")

print("\n✅ CLI executor tests complete!")
```

Run test:

```bash
python scripts/test_cli_executor_connection.py
```

---

## Step 7: Command Validation Matrix

### Command Categories

| Category | Sudo Required? | Example | Status |
|----------|---------------|---------|--------|
| Config file reads | No | `cat /etc/ssh/sshd_config` | ✅ Allowed |
| Permissions (regular files) | No | `ls -l /etc/passwd` | ✅ Allowed |
| Permissions (shadow files) | **Yes** | `sudo stat /etc/shadow` | ✅ Allowed (full sudo) |
| Service status | No | `systemctl status sshd` | ✅ Allowed |
| Service control | **Yes** | `sudo systemctl restart sshd` | ❌ **BLOCKED** (blacklist) |
| Audit queries | **Yes** | `sudo ausearch -k delete` | ✅ Allowed (full sudo) |
| Package verification | **Yes** | `sudo rpm -V openssh` | ✅ Allowed (full sudo) |
| Kernel parameters | No | `sysctl net.ipv4.conf.all.forwarding` | ✅ Allowed |
| Kernel parameter changes | **Yes** | `sudo sysctl -w net.ipv4=1` | ❌ **BLOCKED** (LLM won't generate) |
| SELinux status | No | `getenforce` | ✅ Allowed |
| SELinux queries | **Yes** | `sudo semanage login -l` | ✅ Allowed (full sudo) |
| File modification | N/A | `echo "test" > /etc/test` | ❌ **BLOCKED** (blacklist) |
| Dangerous commands | N/A | `rm -rf /`, `chmod 777 /etc` | ❌ **BLOCKED** (blacklist) |
| Package install | **Yes** | `sudo yum install package` | ❌ **BLOCKED** (blacklist) |

### Known Limitations

**Commands that CANNOT be validated autonomously:**
1. Commands requiring reboot (e.g., kernel parameter changes)
2. Commands requiring service restart (e.g., sshd configuration validation)
3. Commands requiring write access (e.g., test file creation)

**Workarounds:**
- For reboot/restart checks: Query configuration files only, don't attempt actual restart
- For write tests: Skip validation, flag for manual review
- Document limitations in `docs/known_issues.md`

---

## Step 8: Security Verification Checklist

### Pre-Deployment Checks

- [ ] ares-validator user created with strong password
- [ ] SSH access configured and tested
- [ ] Home directory is read-only (except `.ares_temp`)
- [ ] Sudo whitelist configured in `/etc/sudoers.d/ares-validator`
- [ ] Audit rules configured and active
- [ ] CLI executor configuration updated with credentials
- [ ] Command blacklist implemented in CLI executor
- [ ] All STIG validation commands tested and working
- [ ] Dangerous commands blocked by blacklist
- [ ] `.env` file created and secured (chmod 600)
- [ ] `.env` file added to `.gitignore`

### Post-Deployment Monitoring

- [ ] Monitor audit logs: `sudo ausearch -k ares_commands`
- [ ] Review command execution patterns
- [ ] Check for blocked command attempts
- [ ] Verify no system modifications occurred
- [ ] Rotate ares-validator password monthly

---

## Security Notes

### Security Model: Blacklist + Prompting + Audit

**Layer 1: Strict LLM Prompting** (Genesis agents)
- Gap Coverage and Determination agents instructed to ONLY generate read-only validation commands
- Agents trained on STIG Check Text patterns (all read-only or status queries)
- No incentive for agents to generate destructive commands

**Layer 2: Command Blacklist** (CLI executor)
- Rejects dangerous commands before execution (rm, chmod, systemctl start/stop, etc.)
- Fast fail, no SSH connection attempt
- Comprehensive blacklist covering:
  - File modification/deletion
  - Service control (start/stop/restart)
  - User/group management
  - Network/firewall changes
  - Package installation/removal
  - System configuration changes

**Layer 3: Audit Logging** (auditd)
- All commands logged for forensic analysis
- Detect anomalous activity patterns
- Review audit logs regularly

**Why NO Whitelist:**
- STIG Check Text commands are too varied to enumerate
- Whitelist would block legitimate validation commands
- Unmaintainable as STIG rules evolve
- Blacklist approach is more flexible and maintainable

### Incident Response

If ares-validator user is compromised:

1. **Immediately disable account:**
   ```bash
   sudo passwd -l ares-validator  # Lock password
   ```

2. **Review audit logs:**
   ```bash
   sudo ausearch -k ares_commands -i > ares_audit_$(date +%Y%m%d).log
   ```

3. **Check for system modifications:**
   ```bash
   sudo rpm -Va > rpm_verify_$(date +%Y%m%d).log
   ```

4. **Rotate credentials:**
   ```bash
   sudo passwd ares-validator  # Set new password
   # Update .env file with new password
   ```

5. **Document incident** in `docs/security_incidents.md`

---

## References

- RHEL 8 STIG V2R7: https://public.cyber.mil/stigs/downloads/
- Red Hat Security Guide: https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/8/html/security_hardening/
- Linux auditd: https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/8/html/security_hardening/auditing-the-system_security-hardening
- Sudoers Manual: `man sudoers`

---

**Document Version:** 1.0  
**Last Updated:** 2026-07-08  
**Author:** Roman Di Domizio  
**Status:** Ready for implementation
