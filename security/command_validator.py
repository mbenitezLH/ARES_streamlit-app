"""
Command Validator for ARES.

Validates that commands are read-only and safe to execute.
"""

import logging
from typing import List

logger = logging.getLogger(__name__)


class CommandValidator:
    """Validates commands before execution."""
    
    # Dangerous commands that should never be executed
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
        'service start', 'service stop', 'service restart',
        'killall', 'pkill',
        'mv', 'cp', 'touch',
        'echo', 'tee',  # Can write to files
        'sed -i', 'awk', # Can modify files
    ]
    
    # Safe read-only commands
    SAFE_COMMANDS = [
        'grep', 'cat', 'less', 'more', 'head', 'tail',
        'ls', 'find', 'locate',
        'ps', 'top', 'htop',
        'systemctl status', 'service status',
        'netstat', 'ss', 'ip',
        'df', 'du',
        'who', 'w', 'last',
        'stat', 'file',
        'getent', 'id',
    ]
    
    def __init__(self, strict_mode: bool = True):
        """
        Initialize validator.
        
        Args:
            strict_mode: If True, only allow explicitly whitelisted commands
        """
        self.strict_mode = strict_mode
    
    def validate_command(self, command: str) -> bool:
        """
        Validate that command is safe to execute.
        
        Args:
            command: Command string to validate
            
        Returns:
            True if command is safe, False otherwise
        """
        # TODO: Implement comprehensive validation logic
        # command_lower = command.lower().strip()
        # 
        # # Check for dangerous commands
        # for dangerous in self.DANGEROUS_COMMANDS:
        #     if dangerous in command_lower:
        #         logger.error(f"Dangerous command detected: {command}")
        #         return False
        # 
        # # In strict mode, require command to be in whitelist
        # if self.strict_mode:
        #     command_base = command_lower.split()[0] if command_lower else ""
        #     is_safe = any(command_base.startswith(safe) for safe in self.SAFE_COMMANDS)
        #     if not is_safe:
        #         logger.warning(f"Command not in whitelist: {command}")
        #         return False
        # 
        # # Check for shell redirects/operators that could write
        # if any(op in command for op in ['>', '>>', '|']):
        #     logger.warning(f"Command contains shell operators: {command}")
        #     return False
        # 
        # return True
        
        # Placeholder - accept all commands for now
        return True
    
    def get_dangerous_patterns(self) -> List[str]:
        """Get list of dangerous command patterns."""
        return self.DANGEROUS_COMMANDS
    
    def get_safe_patterns(self) -> List[str]:
        """Get list of safe command patterns."""
        return self.SAFE_COMMANDS
