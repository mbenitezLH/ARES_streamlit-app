"""
Human Review Queue Component
"""

import streamlit as st
from typing import List, Dict


def render_review_queue(findings: List[Dict]):
    """
    Render review queue for low-confidence findings.
    
    Args:
        findings: List of flagged findings requiring review
    """
    # TODO: Implement review queue component
    # st.subheader(f"🔍 {len(findings)} findings require review")
    # 
    # for finding in findings:
    #     with st.expander(f"{finding['rule_id']} - {finding['title']}"):
    #         st.write(f"**Severity**: {finding['severity']}")
    #         st.write(f"**ARES Verdict**: {finding['ares_verdict']}")
    #         st.write(f"**Confidence**: {finding['confidence']}%")
    #         st.write(f"**Evidence**: {finding['evidence']}")
    #         
    #         col1, col2 = st.columns(2)
    #         with col1:
    #             if st.button("Approve", key=f"approve_{finding['rule_id']}"):
    #                 # TODO: Handle approval
    #                 pass
    #         with col2:
    #             if st.button("Override", key=f"override_{finding['rule_id']}"):
    #                 # TODO: Handle override
    #                 pass
    
    st.info("🚧 Review queue component under construction")
