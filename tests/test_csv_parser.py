"""
Tests for CSV parser.

Handles CSV files with classification banners and various column name formats.
"""

import pytest
from mcp_server.parsers.csv_parser import CSVParser
from mcp_server.schemas.finding_schema import Finding


class TestCSVParser:
    """Test suite for CSV parser."""
    
    def test_parse_sample_csv(self, sample_csv_file):
        """Test parsing sample CSV file with 3 findings."""
        parser = CSVParser()
        findings = parser.parse(str(sample_csv_file))
        
        assert len(findings) == 3
        assert all(isinstance(f, Finding) for f in findings)
        
        # Check first finding
        assert findings[0].rule_id == "V-230221"
        assert findings[0].severity == "CAT I"
        assert findings[0].status == "Open"
    
    def test_parse_prestige_csv(self, prestige_csv_file):
        """Test parsing real PreSTIGe CSV file with classification banner (366 findings)."""
        if not prestige_csv_file.exists():
            pytest.skip("Real PreSTIGe CSV file not available")
        
        parser = CSVParser()
        findings = parser.parse(str(prestige_csv_file))
        
        assert len(findings) == 366
        assert all(isinstance(f, Finding) for f in findings)
        
        # Verify severity distribution
        cat1 = sum(1 for f in findings if f.severity == "CAT I")
        cat2 = sum(1 for f in findings if f.severity == "CAT II")
        cat3 = sum(1 for f in findings if f.severity == "CAT III")
        
        assert cat1 == 29
        assert cat2 == 311
        assert cat3 == 26
    
    def test_parse_evaluatestig_csv(self, evaluatestig_csv_file):
        """Test parsing real evaluate-STIG CSV file with classification banner (366 findings)."""
        if not evaluatestig_csv_file.exists():
            pytest.skip("Real evaluate-STIG CSV file not available")
        
        parser = CSVParser()
        findings = parser.parse(str(evaluatestig_csv_file))
        
        assert len(findings) == 366
        assert all(isinstance(f, Finding) for f in findings)
    
    def test_detect_columns(self):
        """Test column detection for various CSV formats."""
        parser = CSVParser()
        
        # Test with standard column names
        columns1 = ["Rule ID", "Severity", "Status", "Title", "Finding Details"]
        col_map1 = parser._detect_columns(columns1)
        assert "rule_id" in col_map1
        assert "severity" in col_map1
        assert "status" in col_map1
        
        # Test with alternative column names
        columns2 = ["Group ID", "Cat", "Result", "Description", "Evidence"]
        col_map2 = parser._detect_columns(columns2)
        assert "rule_id" in col_map2  # Group ID maps to rule_id
        assert "severity" in col_map2  # Cat maps to severity
        assert "status" in col_map2  # Result maps to status
    
    def test_parse_missing_file(self):
        """Test error handling for missing file."""
        parser = CSVParser()
        with pytest.raises(FileNotFoundError):
            parser.parse("nonexistent.csv")
    
    def test_parse_missing_required_column(self, tmp_path):
        """Test error handling for missing required columns."""
        csv_file = tmp_path / "missing_column.csv"
        csv_file.write_text("SomeColumn,AnotherColumn\nvalue1,value2\n")
        
        parser = CSVParser()
        with pytest.raises(Exception, match="CSV missing required"):
            parser.parse(str(csv_file))
    
    def test_normalize_severity(self):
        """Test severity normalization."""
        parser = CSVParser()
        
        # Test all severity variations
        assert parser._normalize_severity("high") == "CAT I"
        assert parser._normalize_severity("medium") == "CAT II"
        assert parser._normalize_severity("low") == "CAT III"
        assert parser._normalize_severity("CAT I") == "CAT I"
        assert parser._normalize_severity("CAT II") == "CAT II"
        assert parser._normalize_severity("CAT III") == "CAT III"
    
    def test_normalize_status(self):
        """Test status normalization."""
        parser = CSVParser()
        
        # Test all status variations
        assert parser._normalize_status("Open") == "Open"
        assert parser._normalize_status("NotAFinding") == "NotAFinding"
        assert parser._normalize_status("Not_Reviewed") == "Not_Reviewed"
        assert parser._normalize_status("pass") == "NotAFinding"
        assert parser._normalize_status("fail") == "Open"
    
    def test_classification_banner_handling(self, tmp_path):
        """Test that classification banners are properly skipped."""
        csv_file = tmp_path / "with_banner.csv"
        csv_file.write_text(
            "~~~~~~~ Unclassified ~~~~~~\n"
            "Rule ID,Severity,Status,Title\n"
            "V-12345,high,Open,Test finding\n"
        )
        
        parser = CSVParser()
        findings = parser.parse(str(csv_file))
        
        assert len(findings) == 1
        assert findings[0].rule_id == "V-12345"
