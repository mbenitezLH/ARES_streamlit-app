"""
Tests for ARES CLI Executor.

Split into:
- Unit tests (no SSH needed, run anywhere)
- Integration tests (require SSH to rhel8-stig-lab, marked with @pytest.mark.integration)
"""

import pytest
from unittest.mock import MagicMock, patch

from cli_executor.config import SSHConfig
from cli_executor.fabric_client import FabricClient
from cli_executor.executor import CommandExecutor
from security.command_validator import CommandValidator


# ============================================================
# Unit Tests: CommandValidator (no SSH needed)
# ============================================================

class TestCommandValidatorBlacklist:
    """Test that dangerous commands are blocked."""

    @pytest.fixture
    def validator(self):
        return CommandValidator(strict_mode=False)

    @pytest.mark.parametrize("cmd", [
        "rm -rf /tmp/test",
        "rm file.txt",
        "rmdir /etc/something",
        "dd if=/dev/zero of=/dev/sda",
        "mkfs.ext4 /dev/sda1",
        "shutdown -h now",
        "reboot",
        "halt",
        "poweroff",
        "useradd testuser",
        "userdel testuser",
        "passwd root",
        "chmod 777 /etc/shadow",
        "chown root:root /tmp/file",
        "systemctl start sshd",
        "systemctl stop firewalld",
        "systemctl restart auditd",
        "killall python",
        "pkill sshd",
        "mv /etc/passwd /tmp/",
        "cp /etc/shadow /tmp/",
        "touch /tmp/newfile",
        "tee /etc/config",
        "sed -i 's/old/new/' /etc/ssh/sshd_config",
        "yum install nmap",
        "dnf remove openssh",
    ])
    def test_blocks_dangerous_commands(self, validator, cmd):
        assert validator.validate_command(cmd) is False, f"Should block: {cmd}"

    @pytest.mark.parametrize("cmd", [
        "grep -i PermitRootLogin /etc/ssh/sshd_config",
        "cat /etc/passwd",
        "ls -la /etc/ssh/",
        "systemctl status sshd",
        "systemctl is-enabled auditd",
        "systemctl is-active firewalld",
        "ps aux",
        "netstat -tlnp",
        "ss -tlnp",
        "df -h",
        "who",
        "last",
        "stat /etc/shadow",
        "find /etc -name '*.conf'",
        "id",
        "getent passwd root",
        "uname -a",
        "rpm -qa | grep openssh",
        "sestatus",
        "getenforce",
        "auditctl -l",
        "grep ENCRYPT_METHOD /etc/login.defs",
        "cat /etc/pam.d/password-auth",
        "head -20 /etc/audit/auditd.conf",
        "tail -5 /var/log/secure",
        "wc -l /etc/passwd",
        "grep ssh /etc/services | wc -l",
    ])
    def test_allows_safe_commands(self, validator, cmd):
        assert validator.validate_command(cmd) is True, f"Should allow: {cmd}"

    def test_blocks_output_redirect(self, validator):
        assert validator.validate_command("echo bad > /etc/passwd") is False
        assert validator.validate_command("cat /etc/passwd >> /tmp/stolen") is False

    def test_allows_pipes(self, validator):
        assert validator.validate_command("grep ssh /etc/services | wc -l") is True
        assert validator.validate_command("ps aux | grep sshd") is True
        assert validator.validate_command("rpm -qa | grep audit | sort") is True

    def test_blocks_empty_command(self, validator):
        assert validator.validate_command("") is False
        assert validator.validate_command("   ") is False

    def test_no_false_positive_on_substrings(self, validator):
        assert validator.validate_command("grep remove /etc/config") is True
        assert validator.validate_command("cat /etc/init.d/sshd") is True

    def test_blocks_chained_dangerous(self, validator):
        assert validator.validate_command("ls /tmp; rm -rf /tmp/test") is False
        assert validator.validate_command("echo hello && rm file.txt") is False


class TestCommandValidatorStrictMode:
    """Test strict mode (whitelist only)."""

    @pytest.fixture
    def validator(self):
        return CommandValidator(strict_mode=True)

    def test_allows_whitelisted(self, validator):
        assert validator.validate_command("grep PermitRootLogin /etc/ssh/sshd_config") is True
        assert validator.validate_command("systemctl status sshd") is True
        assert validator.validate_command("cat /etc/passwd") is True

    def test_blocks_unknown_commands(self, validator):
        assert validator.validate_command("curl http://evil.com") is False
        assert validator.validate_command("wget http://evil.com") is False


# ============================================================
# Unit Tests: SSHConfig
# ============================================================

class TestSSHConfig:
    """Test SSH configuration validation."""

    def test_default_values(self):
        config = SSHConfig()
        assert config.host == "10.0.2.15"
        assert config.port == 22
        assert config.user == "rdidomizio"
        assert config.timeout == 30

    def test_validate_requires_auth(self):
        config = SSHConfig(password=None, key_path=None)
        with pytest.raises(ValueError, match="either password or key_path"):
            config.validate()

    def test_validate_with_password(self):
        config = SSHConfig(password="testpass")
        assert config.validate() is True

    def test_validate_with_key_path(self, tmp_path):
        key_file = tmp_path / "id_rsa"
        key_file.write_text("fake key")
        config = SSHConfig(key_path=str(key_file))
        assert config.validate() is True

    def test_validate_missing_key_file(self):
        config = SSHConfig(key_path="/nonexistent/path/id_rsa")
        with pytest.raises(ValueError, match="key file not found"):
            config.validate()

    def test_validate_empty_host(self):
        config = SSHConfig(host="", password="test")
        with pytest.raises(ValueError, match="host must be a non-empty string"):
            config.validate()

    def test_from_env(self, monkeypatch):
        monkeypatch.setenv("ARES_SSH_HOST", "192.168.1.100")
        monkeypatch.setenv("ARES_SSH_PORT", "2222")
        monkeypatch.setenv("ARES_SSH_USER", "stig-checker")
        monkeypatch.setenv("ARES_SSH_PASSWORD", "secret")
        monkeypatch.setenv("ARES_SSH_TIMEOUT", "60")

        config = SSHConfig.from_env()
        assert config.host == "192.168.1.100"
        assert config.port == 2222
        assert config.user == "stig-checker"
        assert config.password == "secret"
        assert config.timeout == 60


# ============================================================
# Unit Tests: CommandExecutor (mocked client)
# ============================================================

class TestCommandExecutorValidation:
    """Test executor command validation without SSH."""

    @pytest.fixture
    def mock_client(self):
        client = MagicMock(spec=FabricClient)
        client.execute_command.return_value = {
            "output": "test output",
            "exit_code": 0,
            "error": None,
            "duration_ms": 50.0,
        }
        return client

    @pytest.fixture
    def executor(self, mock_client):
        return CommandExecutor(mock_client, strict_mode=False)

    def test_rejects_dangerous_command(self, executor, mock_client):
        result = executor.execute_validation_command("rm -rf /", rule_id="TEST")
        assert result["exit_code"] == -2
        assert "rejected" in result["error"]
        mock_client.execute_command.assert_not_called()

    def test_allows_safe_command(self, executor, mock_client):
        result = executor.execute_validation_command(
            "grep PermitRootLogin /etc/ssh/sshd_config", rule_id="V-230221"
        )
        assert result["exit_code"] == 0
        assert result["output"] == "test output"
        mock_client.execute_command.assert_called_once()

    def test_passes_sudo_flag(self, executor, mock_client):
        executor.execute_validation_command(
            "auditctl -l", rule_id="V-230300", use_sudo=True
        )
        mock_client.execute_command.assert_called_once_with(
            "auditctl -l", use_sudo=True, rule_id="V-230300"
        )

    def test_retries_on_connection_failure(self, executor, mock_client):
        mock_client.execute_command.side_effect = [
            {"output": "", "exit_code": -1, "error": "Connection reset", "duration_ms": 0},
            {"output": "", "exit_code": -1, "error": "Connection reset", "duration_ms": 0},
            {"output": "success", "exit_code": 0, "error": None, "duration_ms": 30},
        ]
        result = executor.execute_validation_command(
            "grep test /etc/hosts", rule_id="V-TEST"
        )
        assert result["exit_code"] == 0
        assert result["output"] == "success"
        assert mock_client.execute_command.call_count == 3

    def test_no_retry_on_nonzero_exit(self, executor, mock_client):
        mock_client.execute_command.return_value = {
            "output": "", "exit_code": 1, "error": None, "duration_ms": 20
        }
        result = executor.execute_validation_command(
            "grep NONEXISTENT /etc/hosts", rule_id="V-TEST"
        )
        assert result["exit_code"] == 1
        assert mock_client.execute_command.call_count == 1

    def test_returns_last_failure_after_max_retries(self, executor, mock_client):
        mock_client.execute_command.return_value = {
            "output": "", "exit_code": -1, "error": "Connection refused", "duration_ms": 0
        }
        result = executor.execute_validation_command(
            "echo test", rule_id="V-TEST", max_retries=2
        )
        assert result["exit_code"] == -1
        assert mock_client.execute_command.call_count == 2

    def test_check_connection(self, executor, mock_client):
        mock_client.execute_command.return_value = {
            "output": "ares_ping\n", "exit_code": 0, "error": None, "duration_ms": 10
        }
        assert executor.check_connection() is True

    def test_check_connection_failure(self, executor, mock_client):
        mock_client.execute_command.return_value = {
            "output": "", "exit_code": -1, "error": "timeout", "duration_ms": 30000
        }
        assert executor.check_connection() is False


# ============================================================
# Unit Tests: FabricClient (mocked Connection)
# ============================================================

class TestFabricClient:
    """Test FabricClient with mocked Fabric Connection."""

    @patch('cli_executor.fabric_client.Connection')
    def test_init(self, mock_conn_cls):
        client = FabricClient(host="10.0.2.15", user="testuser", password="pass")
        assert client.host == "10.0.2.15"
        assert client.user == "testuser"
        mock_conn_cls.assert_called_once()

    @patch('cli_executor.fabric_client.Connection')
    def test_from_config(self, mock_conn_cls):
        config = SSHConfig(host="192.168.1.1", user="admin", password="secret", port=2222)
        client = FabricClient.from_config(config)
        assert client.host == "192.168.1.1"
        assert client.user == "admin"
        assert client.port == 2222

    @patch('cli_executor.fabric_client.Connection')
    def test_context_manager(self, mock_conn_cls):
        mock_conn = MagicMock()
        mock_conn_cls.return_value = mock_conn

        with FabricClient(host="10.0.2.15", user="test", password="pw") as client:
            mock_conn.open.assert_called_once()

        mock_conn.close.assert_called_once()

    @patch('cli_executor.fabric_client.Connection')
    def test_execute_command_success(self, mock_conn_cls):
        mock_conn = MagicMock()
        mock_result = MagicMock()
        mock_result.stdout = "PermitRootLogin yes\n"
        mock_result.stderr = ""
        mock_result.return_code = 0
        mock_conn.run.return_value = mock_result
        mock_conn_cls.return_value = mock_conn

        client = FabricClient(host="10.0.2.15", user="test", password="pw")
        result = client.execute_command(
            "grep PermitRootLogin /etc/ssh/sshd_config", rule_id="V-230221"
        )

        assert result["exit_code"] == 0
        assert "PermitRootLogin yes" in result["output"]
        assert result["error"] is None
        assert result["duration_ms"] >= 0

    @patch('cli_executor.fabric_client.Connection')
    def test_execute_command_with_sudo(self, mock_conn_cls):
        mock_conn = MagicMock()
        mock_result = MagicMock()
        mock_result.stdout = "audit rules\n"
        mock_result.stderr = ""
        mock_result.return_code = 0
        mock_conn.sudo.return_value = mock_result
        mock_conn_cls.return_value = mock_conn

        client = FabricClient(host="10.0.2.15", user="test", password="pw")
        result = client.execute_command("auditctl -l", use_sudo=True, rule_id="V-230386")

        mock_conn.sudo.assert_called_once()
        mock_conn.run.assert_not_called()
        assert result["exit_code"] == 0

    @patch('cli_executor.fabric_client.Connection')
    def test_execute_command_ssh_failure(self, mock_conn_cls):
        mock_conn = MagicMock()
        mock_conn.run.side_effect = Exception("Connection refused")
        mock_conn_cls.return_value = mock_conn

        client = FabricClient(host="10.0.2.15", user="test", password="pw")
        result = client.execute_command("echo test", rule_id="TEST")

        assert result["exit_code"] == -1
        assert "Connection refused" in result["error"]


# ============================================================
# Integration Tests (require SSH access to rhel8-stig-lab)
# ============================================================

@pytest.mark.integration
class TestLiveExecution:
    """
    Integration tests that require SSH access to rhel8-stig-lab.

    Run with: pytest -m integration
    Requires: ARES_SSH_PASSWORD or ARES_SSH_KEY_PATH env var set
    """

    @pytest.fixture
    def executor(self):
        config = SSHConfig.from_env()
        client = FabricClient.from_config(config)
        client.connect()
        executor = CommandExecutor(client, strict_mode=False)
        yield executor
        client.disconnect()

    def test_echo(self, executor):
        result = executor.execute_validation_command("echo hello", rule_id="TEST-001")
        assert result["exit_code"] == 0
        assert "hello" in result["output"]

    def test_grep_sshd_config(self, executor):
        result = executor.execute_validation_command(
            "grep -i PermitRootLogin /etc/ssh/sshd_config",
            rule_id="V-230221"
        )
        assert result["exit_code"] == 0
        assert "PermitRootLogin" in result["output"]

    def test_systemctl_is_enabled(self, executor):
        result = executor.execute_validation_command(
            "systemctl is-enabled auditd",
            rule_id="V-230223"
        )
        assert result["exit_code"] in [0, 1]

    def test_grep_login_defs(self, executor):
        result = executor.execute_validation_command(
            "grep ENCRYPT_METHOD /etc/login.defs",
            rule_id="V-230231"
        )
        assert result["exit_code"] == 0
        assert "ENCRYPT_METHOD" in result["output"]

    def test_cat_pam(self, executor):
        result = executor.execute_validation_command(
            "cat /etc/pam.d/password-auth",
            rule_id="V-230340"
        )
        assert result["exit_code"] == 0
        assert len(result["output"]) > 0

    def test_sudo_auditctl(self, executor):
        result = executor.execute_validation_command(
            "auditctl -l", rule_id="V-230386", use_sudo=True
        )
        assert result["exit_code"] in [0, 1, -1]

    def test_dangerous_command_blocked(self, executor):
        result = executor.execute_validation_command("rm -rf /tmp/test", rule_id="TEST-BAD")
        assert result["exit_code"] == -2
        assert "rejected" in result["error"]

    def test_check_connection(self, executor):
        assert executor.check_connection() is True
