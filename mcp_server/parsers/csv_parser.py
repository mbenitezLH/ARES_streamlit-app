"""
Parser for STIG CSV output.

Works with CSV output from any STIG tool:
- PreSTIGe
- evaluate-STIG  
- Any tool that exports CSV with Rule ID, Severity, Status columns

CSV format may vary slightly by tool/version, parser auto-detects columns.
"""

import csv
from typing import List
from .base_parser import BaseParser
from ..schemas.finding_schema import Finding


class CSVParser(BaseParser):
    """Parse evaluate-STIG CSV files."""
    
    # Common column name variations
    RULE_ID_COLS = ["Rule ID", "Vuln ID", "STIG ID", "Vuln_Num", "Group ID"]
    SEVERITY_COLS = ["Severity", "Cat", "Category"]
    STATUS_COLS = ["Status", "Result", "Finding Status"]
    TITLE_COLS = ["Title", "Rule Title", "Description"]
    DETAILS_COLS = ["Finding Details", "Details", "Evidence"]
    COMMENTS_COLS = ["Comments", "Comment"]
    
    def parse(self, filepath: str) -> List[Finding]:
        """Parse CSV file to normalized findings."""
        path = self._validate_file_exists(filepath)
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                # Skip classification banner lines (lines starting with ~)
                lines = []
                for line in f:
                    if not line.strip().startswith('~'):
                        lines.append(line)
                
                # Parse CSV from remaining lines
                import io
                csv_text = ''.join(lines)
                reader = csv.DictReader(io.StringIO(csv_text))
                
                # Detect column names
                col_map = self._detect_columns(reader.fieldnames)
                
                findings = []
                for row in reader:
                    finding = self._parse_row(row, col_map)
                    if finding:
                        findings.append(finding)
                
                return findings
        
        except Exception as e:
            raise Exception(f"Error parsing CSV file: {e}")
    
    def _detect_columns(self, fieldnames: List[str]) -> dict:
        """Detect which columns map to which fields."""
        col_map = {}
        
        for field in fieldnames:
            field_clean = field.strip()
            
            if field_clean in self.RULE_ID_COLS:
                col_map["rule_id"] = field_clean
            elif field_clean in self.SEVERITY_COLS:
                col_map["severity"] = field_clean
            elif field_clean in self.STATUS_COLS:
                col_map["status"] = field_clean
            elif field_clean in self.TITLE_COLS:
                col_map["title"] = field_clean
            elif field_clean in self.DETAILS_COLS:
                col_map["details"] = field_clean
            elif field_clean in self.COMMENTS_COLS:
                col_map["comments"] = field_clean
        
        # Validate required columns exist
        if "rule_id" not in col_map:
            raise ValueError(f"CSV missing required Rule ID column. Available columns: {fieldnames}")
        if "status" not in col_map:
            raise ValueError(f"CSV missing required Status column. Available columns: {fieldnames}")
        
        return col_map
    
    def _parse_row(self, row: dict, col_map: dict) -> Finding:
        """Parse single CSV row to Finding."""
        rule_id = row.get(col_map["rule_id"], "").strip()
        if not rule_id:
            return None  # Skip rows without Rule ID
        
        severity_raw = row.get(col_map.get("severity", ""), "CAT III")
        severity = self._normalize_severity(severity_raw)
        
        title = row.get(col_map.get("title", ""), "No title")
        
        status_raw = row.get(col_map["status"], "Not_Reviewed")
        status = self._normalize_status(status_raw)
        
        finding_details = row.get(col_map.get("details", ""), None)
        if finding_details:
            finding_details = finding_details.strip() or None
        
        comments = row.get(col_map.get("comments", ""), None)
        if comments:
            comments = comments.strip() or None
        
        return Finding(
            rule_id=rule_id,
            severity=severity,
            title=title,
            status=status,
            finding_details=finding_details,
            comments=comments,
            tool_source="CSV",
            raw_data={
                "original_severity": severity_raw,
                "original_status": status_raw,
                "csv_row": row
            }
        )
    
    def _normalize_severity(self, severity_raw: str) -> str:
        """Normalize severity to CAT I/II/III."""
        # Same logic as CKL parser
        if not severity_raw:
            return "CAT III"
        
        severity_lower = severity_raw.lower()
        if severity_lower in ["high", "cat i", "cat1", "category i", "i"]:
            return "CAT I"
        elif severity_lower in ["medium", "cat ii", "cat2", "category ii", "ii"]:
            return "CAT II"
        elif severity_lower in ["low", "cat iii", "cat3", "category iii", "iii"]:
            return "CAT III"
        else:
            return "CAT III"
    
    def _normalize_status(self, status_raw: str) -> str:
        """Normalize status to Open/NotAFinding/Not_Reviewed."""
        # Same logic as CKL parser
        if not status_raw:
            return "Not_Reviewed"
        
        status_lower = status_raw.lower().replace("_", "").replace(" ", "")
        if status_lower in ["open", "finding", "fail", "failed"]:
            return "Open"
        elif status_lower in ["notafinding", "notapplicable", "pass", "passed"]:
            return "NotAFinding"
        else:
            return "Not_Reviewed"
