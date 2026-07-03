"""
ARES Streamlit UI - Main Application

Workflow orchestration and results visualization.
"""

import streamlit as st


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="ARES - STIG Validation",
        page_icon="🛡️",
        layout="wide"
    )
    
    st.title("ARES: Automated Reconciliation and Evidence for STIGs")
    st.markdown("**AI-powered meta-validation for STIG compliance**")
    
    # TODO: Add navigation/tabs
    # tab1, tab2, tab3 = st.tabs(["Upload", "Progress", "Results"])
    # 
    # with tab1:
    #     # File upload interface
    #     pass
    # 
    # with tab2:
    #     # Workflow progress
    #     pass
    # 
    # with tab3:
    #     # Results and review queue
    #     pass
    
    st.info("🚧 UI under construction - See pages/ for individual components")
    
    # Placeholder sections
    st.header("Quick Start")
    st.markdown("""
    1. Upload scan files from STIG tools (CKL, CKLB, or CSV format)
    2. Start workflow - agents will reconcile findings
    3. Review flagged items in the review queue
    4. Export final reconciled CKL
    """)


if __name__ == "__main__":
    main()
