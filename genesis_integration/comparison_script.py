"""
Comparison Script - ARES STIG Reconciliation

Deterministic status comparison script that categorizes findings from:
- Tool 1 findings (from parser)
- Tool 2 findings (from parser)
- Gap Coverage validated findings

Outputs:
- Agreements: Both tools have same status
- Disagreements: Tools have contradicting statuses

This is a PYTHON SCRIPT, not a Genesis agent. Logic is deterministic and fast.

Usage:
    from genesis_integration.comparison_script import compare_findings
    
    result = compare_findings(
        tool1_findings=parser_output['tool1_findings'],
        tool2_findings=parser_output['tool2_findings'],
        gap_coverage_findings=gap_coverage_output['validated_findings']
    )
"""

from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


def compare_findings(
    tool1_findings: List[Dict[str, Any]],
    tool2_findings: List[Dict[str, Any]],
    gap_coverage_findings: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Compare findings from multiple sources and categorize into agreements/disagreements.
    
    This function performs deterministic status comparison:
    - If tool1_status == tool2_status → Agreement
    - If tool1_status != tool2_status AND both reviewed → Disagreement
    - Gaps are NOT compared here (already handled by Gap Coverage Agent)
    
    Args:
        tool1_findings: Normalized findings from Tool 1 (e.g., PreSTIGe)
        tool2_findings: Normalized findings from Tool 2 (e.g., evaluate-STIG)
        gap_coverage_findings: Validated findings from Gap Coverage Agent (optional)
        
    Returns:
        {
            "agreements": List[Dict],
            "disagreements": List[Dict],
            "summary": {
                "total_compared": int,
                "agreements": int,
                "disagreements": int
            }
        }
    """
    
    # TODO: Implement comparison logic
    # 1. Build dictionaries keyed by vuln_id for fast lookup
    # 2. Find common vuln_ids (both tools reviewed)
    # 3. For each common vuln_id, compare statuses
    # 4. Categorize as agreement or disagreement
    # 5. Handle gap coverage findings (if provided)
    # 6. Return categorized results
    
    logger.info("Starting comparison of findings...")
    
    # TODO: Build lookup dictionaries
    tool1_map = {}  # {vuln_id: finding}
    tool2_map = {}  # {vuln_id: finding}
    
    # TODO: Find common vuln_ids
    common_ids = set()  # vuln_ids reviewed by both tools
    
    agreements = []
    disagreements = []
    
    # TODO: Compare each common finding
    for vuln_id in common_ids:
        tool1_finding = tool1_map[vuln_id]
        tool2_finding = tool2_map[vuln_id]
        
        tool1_status = tool1_finding.get('status')
        tool2_status = tool2_finding.get('status')
        
        # TODO: Implement status normalization if needed
        # (e.g., "Not_Reviewed" vs "NotReviewed" vs "Not Reviewed")
        
        if tool1_status == tool2_status:
            # Agreement
            # TODO: Create agreement object with metadata
            pass
        else:
            # Disagreement
            # TODO: Create disagreement object with both tool findings
            pass
    
    # TODO: Handle gap coverage findings
    # Gap coverage findings should be merged into the final dataset
    # but don't create "agreements" or "disagreements" since only one source
    
    summary = {
        "total_compared": len(common_ids),
        "agreements": len(agreements),
        "disagreements": len(disagreements)
    }
    
    logger.info(f"Comparison complete: {summary}")
    
    return {
        "agreements": agreements,
        "disagreements": disagreements,
        "summary": summary
    }


def normalize_status(status: str) -> str:
    """
    Normalize status strings to consistent format for comparison.
    
    Different tools may use variations:
    - "Not_Reviewed" vs "NotReviewed" vs "Not Reviewed"
    - "Open" vs "open" vs "OPEN"
    
    Args:
        status: Raw status string from tool
        
    Returns:
        Normalized status string
    """
    
    # TODO: Implement normalization logic
    # 1. Convert to lowercase
    # 2. Remove underscores, spaces, hyphens
    # 3. Map to canonical values: "open", "notafinding", "notapplicable", "notreviewed"
    
    pass


def merge_gap_coverage_findings(
    tool1_findings: List[Dict],
    tool2_findings: List[Dict],
    gap_coverage_findings: List[Dict]
) -> Dict[str, Any]:
    """
    Merge gap coverage validated findings into tool findings.
    
    Gap coverage fills in "Not_Reviewed" findings, so we need to update
    the original tool findings with the validated statuses.
    
    Args:
        tool1_findings: Original Tool 1 findings
        tool2_findings: Original Tool 2 findings
        gap_coverage_findings: Validated findings from Gap Coverage Agent
        
    Returns:
        {
            "tool1_findings_updated": List[Dict],
            "tool2_findings_updated": List[Dict],
            "gap_coverage_applied": int
        }
    """
    
    # TODO: Implement merge logic
    # 1. For each gap coverage finding, find the original tool finding
    # 2. Update the original finding with the validated status
    # 3. Add metadata indicating it was validated by Gap Coverage
    # 4. Return updated findings
    
    pass


def sort_by_severity(findings: List[Dict]) -> List[Dict]:
    """
    Sort findings by severity: CAT I > CAT II > CAT III.
    
    Within same severity, sort alphabetically by vuln_id.
    
    Args:
        findings: List of findings to sort
        
    Returns:
        Sorted list of findings
    """
    
    # TODO: Implement sorting logic
    # 1. Map severity strings to priority: {"CAT I": 1, "CAT II": 2, "CAT III": 3}
    # 2. Sort by (severity_priority, vuln_id)
    
    pass


def categorize_findings_by_severity(findings: List[Dict]) -> Dict[str, List[Dict]]:
    """
    Group findings by severity level for reporting.
    
    Args:
        findings: List of findings
        
    Returns:
        {
            "CAT I": [...],
            "CAT II": [...],
            "CAT III": [...]
        }
    """
    
    # TODO: Implement categorization
    # 1. Create dictionary with CAT I, CAT II, CAT III keys
    # 2. Iterate through findings and append to appropriate list
    
    pass


# Example usage (for testing)
if __name__ == "__main__":
    import json
    from pathlib import Path
    
    # TODO: Load example parser output
    example_path = Path(__file__).parent.parent / "mcp_server" / "example_parser_output.json"
    
    if example_path.exists():
        with open(example_path) as f:
            parser_output = json.load(f)
        
        # TODO: Run comparison
        result = compare_findings(
            tool1_findings=parser_output['tool1_findings'],
            tool2_findings=parser_output['tool2_findings']
        )
        
        # TODO: Print results
        print(json.dumps(result, indent=2))
    else:
        print(f"Example file not found: {example_path}")
        print("Run this script after creating example parser output.")
