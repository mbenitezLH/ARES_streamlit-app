"""
Tests for CKL/CKLB parser.
"""

import pytest
from mcp_server.parsers.ckl_parser import CKLParser
from mcp_server.schemas.finding_schema import Finding


class TestCKLParser:
    """Test suite for CKL parser."""
    
    def test_parse_valid_ckl(self, sample_ckl_file):
        """Test parsing a valid CKL file."""
        # TODO: Implement test
        # parser = CKLParser()
        # findings = parser.parse(str(sample_ckl_file))
        # assert len(findings) > 0
        # assert all(isinstance(f, Finding) for f in findings)
        pass
    
    def test_parse_missing_file(self):
        """Test error handling for missing file."""
        # TODO: Implement test
        # parser = CKLParser()
        # with pytest.raises(FileNotFoundError):
        #     parser.parse("nonexistent.cklb")
        pass
    
    def test_normalize_severity(self):
        """Test severity normalization."""
        # TODO: Implement test
        # parser = CKLParser()
        # assert parser._normalize_severity("high") == "CAT I"
        # assert parser._normalize_severity("medium") == "CAT II"
        # assert parser._normalize_severity("low") == "CAT III"
        pass
    
    def test_normalize_status(self):
        """Test status normalization."""
        # TODO: Implement test
        # parser = CKLParser()
        # assert parser._normalize_status("Open") == "Open"
        # assert parser._normalize_status("NotAFinding") == "NotAFinding"
        # assert parser._normalize_status("Not_Reviewed") == "Not_Reviewed"
        pass
    
    def test_parse_invalid_xml(self):
        """Test error handling for invalid XML."""
        # TODO: Implement test with malformed XML
        pass
