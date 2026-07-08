"""
Workflow Progress Page
"""

import time
import streamlit as st


def render_progress():
    """Workflow progress visualization."""
    st.title("Workflow Progress")

    st.write("Task Progression")

    # Simulate / control progress
    if "progress" not in st.session_state:
        st.session_state.progress = 0
        st.session_state.agent_status = {}

    agents = [
        "Parser Agent",
        "Comparison Agent",
        "Determination Agent",
        "Gap Coverage Agent",
        "Reporting Agent",
    ]

    total_steps = len(agents)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Start / Reset Workflow"):
            st.session_state.progress = 0
            st.session_state.agent_status = {a: "pending" for a in agents}
    with col2:
        auto_run = st.checkbox("Auto-run simulation", value=False)

    # Progress bar
    progress_bar = st.progress(st.session_state.progress)

    # Agent Status
    st.subheader("Agent Status")

    # Initialize statuses if not already done
    if not st.session_state.agent_status:
        st.session_state.agent_status = {a: "pending" for a in agents}

    # Simulate progress when auto_run is enabled
    if auto_run and st.session_state.progress < 100:
        # Determine which step we're on
        current_step = int((st.session_state.progress / 100) * total_steps)
        for i, agent in enumerate(agents):
            if i < current_step:
                st.session_state.agent_status[agent] = "completed"
            elif i == current_step:
                st.session_state.agent_status[agent] = "running"
            else:
                st.session_state.agent_status[agent] = "pending"

        st.session_state.progress = min(st.session_state.progress + 5, 100)
        progress_bar.progress(st.session_state.progress)
        time.sleep(0.2)
        st.rerun()  # <- updated here

    # Display agents with simple status indication
    status_badge = {
        "pending": ("⚪ Pending", "gray"),
        "running": ("🟡 Running", "orange"),
        "completed": ("🟢 Completed", "green"),
        "failed": ("🔴 Failed", "red"),
    }

    for agent in agents:
        label, color = status_badge[st.session_state.agent_status.get(agent, "pending")]
        with st.expander(agent, expanded=True):
            st.markdown(
                f"**Status:** <span style='color:{color}'>{label}</span>",
                unsafe_allow_html=True,
            )
            st.markdown(
                "_Logs and detailed output will appear here when implemented._"
            )


