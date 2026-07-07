import streamlit as st
from components.upload import render_upload_page

def main():
    st.set_page_config(
        page_title="ARES - STIG Validation",
        layout="wide",
    )

    st.title("ARES: Automated Reconciliation and Evidence for STIGs")
    

    tab1, tab2, tab3 = st.tabs(["Upload", "Progress", "Results"])

    with tab1:
        tool1_file, tool2_file = render_upload_page()
        # optional: store in session_state
        # st.session_state["tool1_file"] = tool1_file
        # st.session_state["tool2_file"] = tool2_file

    with tab2:
        st.subheader("Workflow Progress")
        st.info("Progress view under construction.")

    with tab3:
        st.subheader("Results & Review Queue")
        st.info("Results view under construction.")

    st.header("Quick Start")
    st.markdown(
        """
        1. Upload scan files from STIG tools (CKL, CKLB, or CSV format)
        2. Start workflow - agents will reconcile findings
        3. Review flagged items in the review queue
        4. Export final reconciled CKL
        """
    )


if __name__ == "__main__":
    main()