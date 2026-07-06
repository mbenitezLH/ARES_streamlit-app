"""
Tests for CKL parser (Checklist XML format).

Note: CKL files are XML format. CKLB files are JSON format and require a separate parser.
"""

import pytest
from mcp_server.parsers.ckl_parser import CKLParser
from mcp_server.schemas.finding_schema import Finding


class TestCKLParser:
    """Test suite for CKL (XML) parser."""
    
    def test_parse_sample_ckl(self, sample_ckl_file):
        """Test parsing sample CKL file with 3 findings."""
        parser = CKLParser()
        findings = parser.parse(str(sample_ckl_file))
        
        assert len(findings) == 3
        assert all(isinstance(f, Finding) for f in findings)
        
        # Check first finding
        assert findings[0].rule_id == "V-230221"
        assert findings[0].severity == "CAT I"
        assert findings[0].status == "Open"
        assert "root login" in findings[0].title
    
    def test_parse_prestige_ckl(self, prestige_ckl_file):
        """Test parsing real PreSTIGe CKL file (366 findings)."""
        if not prestige_ckl_file.exists():
            pytest.skip("Real PreSTIGe CKL file not available")
        
        parser = CKLParser()
        findings = parser.parse(str(prestige_ckl_file))
        
        assert len(findings) == 366
        assert all(isinstance(f, Finding) for f in findings)
        
        # Verify severity distribution
        cat1 = sum(1 for f in findings if f.severity == "CAT I")
        cat2 = sum(1 for f in findings if f.severity == "CAT II")
        cat3 = sum(1 for f in findings if f.severity == "CAT III")
        
        assert cat1 == 29
        assert cat2 == 311
        assert cat3 == 26
    
    def test_parse_evaluatestig_ckl(self, evaluatestig_ckl_file):
        """Test parsing real evaluate-STIG CKL file (366 findings)."""
        if not evaluatestig_ckl_file.exists():
            pytest.skip("Real evaluate-STIG CKL file not available")
        
        parser = CKLParser()
        findings = parser.parse(str(evaluatestig_ckl_file))
        
        assert len(findings) == 366
        assert all(isinstance(f, Finding) for f in findings)
    
    def test_parse_missing_file(self):
        """Test error handling for missing file."""
        parser = CKLParser()
        with pytest.raises(FileNotFoundError):
            parser.parse("nonexistent.ckl")
    
    def test_normalize_severity(self):
        """Test severity normalization."""
        parser = CKLParser()
        
        # Test all severity variations
        assert parser._normalize_severity("high") == "CAT I"
        assert parser._normalize_severity("medium") == "CAT II"
        assert parser._normalize_severity("low") == "CAT III"
        assert parser._normalize_severity("CAT I") == "CAT I"
        assert parser._normalize_severity("CAT II") == "CAT II"
        assert parser._normalize_severity("CAT III") == "CAT III"
    
    def test_normalize_status(self):
        """Test status normalization."""
        parser = CKLParser()
        
        # Test all status variations
        assert parser._normalize_status("Open") == "Open"
        assert parser._normalize_status("NotAFinding") == "NotAFinding"
        assert parser._normalize_status("Not_Reviewed") == "Not_Reviewed"
        assert parser._normalize_status("Not Applicable") == "NotAFinding"
    
    def test_parse_invalid_xml(self, tmp_path):
        """Test error handling for invalid XML."""
        invalid_file = tmp_path / "invalid.ckl"
        invalid_file.write_text("This is not XML")
        
        parser = CKLParser()
        with pytest.raises(ValueError, match="Invalid XML format"):
            parser.parse(str(invalid_file))
