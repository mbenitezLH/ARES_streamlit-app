"""
Base parser interface.

All parsers must inherit from this and implement parse().
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from pathlib import Path
from ..schemas.finding_schema import Finding


class BaseParser(ABC):
    """Abstract base class for all scan output parsers."""

    @abstractmethod
    def parse(self, filepath: str) -> List[Finding]:
        """
        Parse scan output file and return list of normalized findings.

        Args:
            filepath: Absolute path to scan output file

        Returns:
            List of Finding objects in normalized schema

        Raises:
            FileNotFoundError: If filepath doesn't exist
            ValueError: If file format is invalid
            Exception: For other parsing errors
        """
        pass

    def parse_content(self, content: str) -> List[Finding]:
        """
        Parse raw file content string and return list of normalized findings.

        Subclasses should override this if they need format-specific handling.
        Default implementation writes to a temp file and delegates to parse().
        """
        import tempfile, os
        suffix = ".ckl" if hasattr(self, '_temp_suffix') else ".txt"
        suffix = getattr(self, '_temp_suffix', suffix)
        fd, tmp_path = tempfile.mkstemp(suffix=suffix)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(content)
            return self.parse(tmp_path)
        finally:
            os.unlink(tmp_path)

    def _validate_file_exists(self, filepath: str) -> Path:
        """Validate file exists and is readable."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        if not path.is_file():
            raise ValueError(f"Path is not a file: {filepath}")
        return path
