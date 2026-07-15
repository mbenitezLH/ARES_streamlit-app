"""
Export Component

Generates downloadable files from the final reconciled findings:
- CSV: All findings with ARES verdicts, confidence, evidence
- JSON: Full structured report with all pipeline outputs
- CKL: STIG Viewer-compatible XML via shared CKLGenerator
"""

import csv
import json
import io
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import streamlit as st

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from mcp_server.generators.ckl_generator import CKLGenerator


def render_export():
    """Render export buttons and generate downloadable files."""
    report = st.session_state.get("final_report")
    if not report:
        return

    st.subheader("Export Results")

    findings = report.get("reconciled_findings", [])
    decisions = st.session_state.get("review_decisions", {})

    col1, col2, col3 = st.columns(3)

    with col1:
        csv_bytes = _generate_csv(findings, decisions)
        st.download_button(
            label="Download CSV",
            data=csv_bytes,
            file_name=f"ares_reconciled_{_timestamp()}.csv",
            mime="text/csv",
            type="primary",
        )
        st.caption("All findings with ARES verdicts and confidence scores")

    with col2:
        json_bytes = _generate_json(report, decisions)
        st.download_button(
            label="Download JSON Report",
            data=json_bytes,
            file_name=f"ares_report_{_timestamp()}.json",
            mime="application/json",
        )
        st.caption("Full structured report with metrics and recommendations")

    with col3:
        ckl_bytes = _generate_ckl(findings, decisions)
        st.download_button(
            label="Download CKL",
            data=ckl_bytes,
            file_name=f"ares_reconciled_{_timestamp()}.ckl",
            mime="application/xml",
        )
        st.caption("STIG Viewer-compatible checklist XML")


def _generate_csv(findings: List[Dict], decisions: Dict) -> bytes:
    """Generate a CSV file from reconciled findings."""
    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        "Vuln_ID",
        "Rule_ID",
        "Severity",
        "ARES_Verdict",
        "Tool1_Status",
        "Tool2_Status",
        "Confidence",
        "Source",
        "Human_Decision",
    ])

    for f in findings:
        vuln_id = f.get("vuln_id", "")
        decision = decisions.get(vuln_id, "")

        # Apply override to final status
        final_status = f.get("final_status", "")
        if decision.startswith("overridden:"):
            _, _, final_status = decision.partition(":")

        writer.writerow([
            vuln_id,
            f.get("rule_id", ""),
            f.get("severity", ""),
            final_status,
            f.get("tool1_status", ""),
            f.get("tool2_status", ""),
            f.get("confidence_score", ""),
            f.get("source", ""),
            decision,
        ])

    return output.getvalue().encode("utf-8")


def _generate_json(report: Dict, decisions: Dict) -> bytes:
    """Generate full JSON report including human decisions."""
    export = {
        "export_metadata": {
            "generated_at": datetime.now().isoformat(),
            "tool": "ARES - Automated Reconciliation and Evidence for STIGs",
            "version": "1.0.0",
        },
        "metrics": report.get("metrics", {}),
        "reconciled_findings": _apply_decisions(report.get("reconciled_findings", []), decisions),
        "review_decisions": decisions,
        "recommendations": report.get("recommendations", []),
    }
    return json.dumps(export, indent=2).encode("utf-8")


def _generate_ckl(findings: List[Dict], decisions: Dict) -> bytes:
    """Generate a STIG Viewer-compatible CKL XML file via shared CKLGenerator."""
    findings_with_decisions = _apply_decisions(findings, decisions)

    metadata = {
        "stig_title": "Red Hat Enterprise Linux 8 Security Technical Implementation Guide",
        "version": "2",
        "releaseinfo": f"ARES Reconciled {_timestamp()}",
        "stigid": "RHEL_8_STIG",
    }
    asset_info = {
        "host_name": "rhel8-stig-lab",
        "host_ip": "10.0.2.15",
    }

    generator = CKLGenerator()
    xml_str = generator.generate(findings_with_decisions, metadata, asset_info)
    return xml_str.encode("utf-8")


def _apply_decisions(findings: List[Dict], decisions: Dict) -> List[Dict]:
    """Return findings with human override decisions applied."""
    result = []
    for f in findings:
        updated = dict(f)
        vuln_id = f.get("vuln_id", "")
        decision = decisions.get(vuln_id, "")
        if decision.startswith("overridden:"):
            _, _, override_value = decision.partition(":")
            updated["final_status"] = override_value
            updated["human_override"] = True
        elif decision.startswith("approved:"):
            updated["human_override"] = False
        result.append(updated)
    return result


def _timestamp() -> str:
    """Generate timestamp for filenames."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")
