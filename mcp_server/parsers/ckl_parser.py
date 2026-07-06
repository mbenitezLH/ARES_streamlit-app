"""
Parser for CKL files (Checklist XML format).

IMPORTANT: This parser handles CKL files which use XML structure.
CKLB files (introduced in STIG Viewer 3+) use JSON format and require a separate parser.

Works with CKL (XML) output from any STIG tool:
- PreSTIGe
- evaluate-STIG
- SCC (SCAP Compliance Checker)
- STIG Viewer (versions 1-2)
- Any tool that exports standard CKL XML format

All use the same XML structure with <CHECKLIST>, <VULN>, and <STIG_DATA> elements.
"""

import xml.etree.ElementTree as ET
from typing import List
from .base_parser import BaseParser
from ..schemas.finding_schema import Finding


class CKLParser(BaseParser):
    """Parse CKL (Checklist XML) files from any STIG tool."""
    
    def parse(self, filepath: str) -> List[Finding]:
        """Parse CKL (XML) file to normalized findings.
        
        Note: CKLB (JSON) files are not supported by this parser.
        """
        path = self._validate_file_exists(filepath)
        
        try:
            tree = ET.parse(path)
            root = tree.getroot()
            
            findings = []
            
            # Navigate XML structure: CHECKLIST → STIGS → iSTIG → VULN
            for vuln in root.findall(".//VULN"):
                finding = self._parse_vuln(vuln)
                if finding:
                    findings.append(finding)
            
            return findings
        
        except ET.ParseError as e:
            raise ValueError(f"Invalid XML format: {e}")
        except Exception as e:
            raise Exception(f"Error parsing CKL file: {e}")
    
    def _parse_vuln(self, vuln_elem: ET.Element) -> Finding:
        """Parse single VULN element to Finding."""
        # Extract Rule ID
        rule_id = self._get_stig_data(vuln_elem, "Vuln_Num")
        if not rule_id:
            return None  # Skip if no Rule ID
        
        # Extract Severity
        severity_raw = self._get_stig_data(vuln_elem, "Severity")
        severity = self._normalize_severity(severity_raw)
        
        # Extract Title
        title = self._get_stig_data(vuln_elem, "Rule_Title") or "No title"
        
        # Extract Status
        status_elem = vuln_elem.find("STATUS")
        status_raw = status_elem.text if status_elem is not None else "Not_Reviewed"
        status = self._normalize_status(status_raw)
        
        # Extract Finding Details
        finding_details_elem = vuln_elem.find("FINDING_DETAILS")
        finding_details = finding_details_elem.text if finding_details_elem is not None else None
        
        # Extract Comments
        comments_elem = vuln_elem.find("COMMENTS")
        comments = comments_elem.text if comments_elem is not None else None
        
        return Finding(
            rule_id=rule_id,
            severity=severity,
            title=title,
            status=status,
            finding_details=finding_details,
            comments=comments,
            tool_source="PreSTIGe",
            raw_data={
                "original_severity": severity_raw,
                "original_status": status_raw
            }
        )
    
    def _get_stig_data(self, vuln_elem: ET.Element, attribute: str) -> str:
        """Extract STIG_DATA by VULN_ATTRIBUTE name."""
        for stig_data in vuln_elem.findall("STIG_DATA"):
            vuln_attr = stig_data.find("VULN_ATTRIBUTE")
            if vuln_attr is not None and vuln_attr.text == attribute:
                attr_data = stig_data.find("ATTRIBUTE_DATA")
                if attr_data is not None:
                    return attr_data.text
        return None
    
    def _normalize_severity(self, severity_raw: str) -> str:
        """Normalize severity to CAT I/II/III."""
        if not severity_raw:
            return "CAT III"  # Default to lowest
        
        severity_lower = severity_raw.lower()
        if severity_lower in ["high", "cat i", "cat1", "category i"]:
            return "CAT I"
        elif severity_lower in ["medium", "cat ii", "cat2", "category ii"]:
            return "CAT II"
        elif severity_lower in ["low", "cat iii", "cat3", "category iii"]:
            return "CAT III"
        else:
            return "CAT III"  # Default
    
    def _normalize_status(self, status_raw: str) -> str:
        """Normalize status to Open/NotAFinding/Not_Reviewed."""
        if not status_raw:
            return "Not_Reviewed"
        
        status_lower = status_raw.lower().replace("_", "").replace(" ", "")
        if status_lower in ["open", "finding"]:
            return "Open"
        elif status_lower in ["notafinding", "notapplicable", "pass"]:
            return "NotAFinding"
        else:
            return "Not_Reviewed"
