"""
File Upload Page
"""

import streamlit as st


def main():
    """File upload interface."""
    st.title("📁 Upload Scan Files")
    
    # TODO: Implement file upload
    # st.markdown("Upload STIG scan outputs from any tool (CKL, CKLB, or CSV format)")
    # 
    # col1, col2 = st.columns(2)
    # 
    # with col1:
    #     st.subheader("Tool 1 Scan Output")
    #     tool1_file = st.file_uploader(
    #         "Upload first scan file",
    #         type=["ckl", "cklb", "csv"],
    #         key="tool1"
    #     )
    # 
    # with col2:
    #     st.subheader("Tool 2 Scan Output")
    #     tool2_file = st.file_uploader(
    #         "Upload second scan file",
    #         type=["ckl", "cklb", "csv"],
    #         key="tool2"
    #     )
    # 
    # if st.button("Start Workflow"):
    #     if tool1_file and tool2_file:
    #         # Save files and trigger workflow
    #         pass
    #     else:
    #         st.error("Please upload both scan files")
    
    st.info("🚧 File upload interface under construction")


if __name__ == "__main__":
    main()
