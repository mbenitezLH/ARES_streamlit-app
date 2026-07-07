"""
Command Validator for ARES.

Validates that commands are read-only and safe to execute.
"""

import re
import logging
from typing import List

logger = logging.getLogger(__name__)


class CommandValidator:
    """Validates commands against a blacklist (and optionally a whitelist).

    In default mode, only known-dangerous commands are blocked.
    In strict mode, only explicitly whitelisted commands are allowed.
    """

    DANGEROUS_COMMANDS = [
        'rm', 'rmdir', 'del', 'delete',
        'dd', 'mkfs', 'fdisk', 'parted',
        'shutdown', 'reboot', 'init', 'halt', 'poweroff',
        'useradd', 'userdel', 'usermod',
        'groupadd', 'groupdel', 'groupmod',
        'passwd', 'chpasswd',
        'chmod', 'chown', 'chgrp',
        'iptables', 'firewall-cmd',
        'systemctl start', 'systemctl stop', 'systemctl restart',
        'systemctl enable', 'systemctl disable', 'systemctl mask',
        'service start', 'service stop', 'service restart',
        'killall', 'pkill', 'kill',
        'mv', 'cp', 'touch',
        'tee',
        'sed -i',
        'yum install', 'yum remove', 'dnf install', 'dnf remove',
        'rpm -i', 'rpm -e',
    ]

    SAFE_COMMANDS = [
        'grep', 'egrep', 'fgrep',
        'cat', 'less', 'more', 'head', 'tail',
        'ls', 'find', 'locate', 'which', 'whereis',
        'ps', 'top',
        'systemctl status', 'systemctl is-enabled', 'systemctl is-active',
        'systemctl show', 'systemctl list-units', 'systemctl list-unit-files',
        'service status',
        'netstat', 'ss', 'ip',
        'df', 'du', 'mount',
        'who', 'w', 'last', 'lastlog',
        'stat', 'file', 'wc',
        'getent', 'id', 'groups',
        'uname', 'hostname',
        'sshd', 'auditctl -l', 'aureport',
        'rpm -q', 'rpm -qa', 'rpm -V',
        'sestatus', 'getenforce',
        'awk', 'cut', 'sort', 'uniq', 'tr', 'xargs',
        'test', 'echo',
    ]

    def __init__(self, strict_mode: bool = False):
        self.strict_mode = strict_mode
        # Pre-compile dangerous command regexes for performance.
        # Trailing [.\s] allows matching subcommands like mkfs.ext4.
        self._dangerous_regexes: List[re.Pattern[str]] = [
            re.compile(
                rf'(^|[|;&]\s*|&&\s*|\|\|\s*){re.escape(pattern)}([.\s]|$)'
            )
            for pattern in self.DANGEROUS_COMMANDS
        ]

    def validate_command(self, command: str) -> bool:
        """
        Validate that command is safe to execute.

        Returns True if command passes validation, False if blocked.
        """
        if not command or not command.strip():
            logger.error("Empty command rejected")
            return False

        command_stripped = command.strip()

        if self._has_write_redirect(command_stripped):
            logger.error(f"Output redirection detected: {command_stripped}")
            return False

        if self._matches_dangerous(command_stripped):
            return False

        if self.strict_mode and not self._matches_safe(command_stripped):
            logger.warning(f"Command not in whitelist (strict mode): {command_stripped}")
            return False

        return True

    def _has_write_redirect(self, command: str) -> bool:
        """Check for output redirection operators that write to files."""
        segments = command.split('|')
        for segment in segments:
            stripped = segment.strip()
            unquoted = re.sub(r'"[^"]*"', '', stripped)
            unquoted = re.sub(r"'[^']*'", '', unquoted)
            if '>>' in unquoted or ('>' in unquoted):
                return True
        return False

    def _matches_dangerous(self, command: str) -> bool:
        """Check if command matches any dangerous pattern using pre-compiled regexes."""
        command_lower = command.lower()

        for i, regex in enumerate(self._dangerous_regexes):
            if regex.search(command_lower):
                logger.error(
                    f"Dangerous pattern '{self.DANGEROUS_COMMANDS[i]}' matched in: {command}"
                )
                return True
        return False

    def _matches_safe(self, command: str) -> bool:
        """Check if command starts with a safe pattern."""
        command_lower = command.lower().strip()

        first_cmd = command_lower.split('|')[0].strip()

        for safe in self.SAFE_COMMANDS:
            if ' ' in safe:
                if first_cmd.startswith(safe + ' ') or first_cmd == safe:
                    return True
            else:
                first_word = first_cmd.split()[0] if first_cmd.split() else ""
                base_word = first_word.split('/')[-1]
                if base_word == safe:
                    return True

        return False

    def _is_command_match(self, command: str, pattern: str) -> bool:
        """
        Check if pattern appears as an actual command in the string,
        not as a substring of another word.

        Matches at: start of command, after pipe, after semicolon, after &&/||
        Allows pattern to be followed by a dot (e.g., mkfs.ext4), space, or end.
        """
        escaped = re.escape(pattern)
        regex = rf'(^|[|;&]\s*|&&\s*|\|\|\s*){escaped}([.\s]|$)'
        return bool(re.search(regex, command))

    def get_dangerous_patterns(self) -> List[str]:
        """Get list of dangerous command patterns."""
        return self.DANGEROUS_COMMANDS

    def get_safe_patterns(self) -> List[str]:
        """Get list of safe command patterns."""
        return self.SAFE_COMMANDS
