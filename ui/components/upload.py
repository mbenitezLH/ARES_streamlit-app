"""
File Upload Component
"""

import streamlit as st


def render_upload_page():
    """File upload interface for the Upload tab. Returns (tool1_file, tool2_file)."""
    st.title("Upload Scan Files")
    st.markdown("Upload STIG scan outputs from any tool (CKL, CKLB, or CSV format).")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Tool 1 Scan Output")
        tool1_file = st.file_uploader(
            "Upload first scan file",
            type=["ckl", "cklb", "csv"],
            key="tool1",
        )

    with col2:
        st.subheader("Tool 2 Scan Output")
        tool2_file = st.file_uploader(
            "Upload second scan file",
            type=["ckl", "cklb", "csv"],
            key="tool2",
        )

    if st.button("Start Workflow"):
        if tool1_file and tool2_file:
            st.success("Files uploaded successfully! ✅")

            with st.expander("Tool 1 file details"):
                st.write(f"Name: {tool1_file.name}")
                st.write(f"Type: {tool1_file.type}")
                st.write(f"Size: {tool1_file.size} bytes")

            with st.expander("Tool 2 file details"):
                st.write(f"Name: {tool2_file.name}")
                st.write(f"Type: {tool2_file.type}")
                st.write(f"Size: {tool2_file.size} bytes")

            # Example: access file contents (in-memory)
            # content = tool1_file.read()
            # process content here...

        else:
            st.error("Please upload both scan files before starting the workflow.")

    st.caption("Tip: Drag and drop files into the upload boxes above.")

    # Return the files so the main app can use them if needed
    return tool1_file, tool2_file




