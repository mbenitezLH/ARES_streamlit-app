import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import streamlit as st

# Ensure project root is on path for genesis_integration imports
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ui.orchestrator_runner import run_pipeline, STEP_DEFINITIONS
from components.results import render_results


def init_session_state():
    """Initialize all session state keys used across the pipeline."""
    defaults = {
        # Upload
        "uploaded_files": None,
        "workflow_started": False,
        "workflow_step": 0,
        "workflow_complete": False,

        # Pipeline outputs
        "parser_output": None,
        "identified_gaps": None,
        "gap_coverage_results": None,
        "comparison_output": None,
        "determination_output": None,
        "final_report": None,

        # Human review
        "review_queue": None,
        "review_decisions": {},

        # Timing
        "step_durations": {},
        "pipeline_elapsed": 0,
        "pipeline_error": None,

        # Demo mode
        "demo_mode": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_sidebar():
    """Persistent sidebar with workflow status."""
    with st.sidebar:
        st.markdown("# :shield:")
        st.title("ARES")
        st.caption("Automated Reconciliation and Evidence for STIGs")

        st.divider()

        # Mode indicator
        use_mock = os.environ.get("ARES_USE_MOCK", "true").lower() != "false"
        if use_mock:
            st.markdown(":orange[**Mode: Mock Agents**]")
            st.caption("Set ARES_USE_MOCK=false for live Genesis agents.")
        else:
            st.markdown(":green[**Mode: Live Agents**]")

        # Mock data mode toggle for demo
        demo = st.toggle("Mock Data Mode", value=st.session_state.demo_mode, key="demo_toggle")
        if demo != st.session_state.demo_mode:
            st.session_state.demo_mode = demo
        if st.session_state.demo_mode:
            st.caption("Using pre-canned mock data for development/testing.")

        st.divider()

        # Workflow status
        st.markdown("**Workflow Status**")
        if not st.session_state.workflow_started:
            st.markdown("Not started")
            st.progress(0, text="0 of 6 steps")
        elif st.session_state.workflow_complete:
            elapsed = st.session_state.get("pipeline_elapsed", 0)
            st.markdown(f"Complete ({elapsed:.1f}s)")
            st.progress(1.0, text="6 of 6 steps")
        elif st.session_state.get("pipeline_error"):
            st.markdown("Failed")
        else:
            step = st.session_state.workflow_step
            progress_pct = step / 6.0
            st.markdown("Running")
            st.progress(progress_pct, text=f"{step} of 6 steps")

        # Step list
        step_names = [
            "Parser Agent",
            "Gap Identifier",
            "Gap Coverage Agent",
            "Comparison Script",
            "Determination Agent",
            "Reporting Agent",
        ]
        current = st.session_state.workflow_step
        for i, name in enumerate(step_names):
            duration = st.session_state.get("step_durations", {}).get(
                STEP_DEFINITIONS[i]["key"]
            )
            dur_str = f" ({duration:.1f}s)" if duration else ""
            if i < current:
                st.markdown(f"  ~~{name}~~{dur_str}")
            elif i == current and st.session_state.workflow_started and not st.session_state.workflow_complete:
                st.markdown(f"  **{name}**")
            else:
                st.markdown(f"  {name}")

        st.divider()
        st.caption("LM AI Intern Challenge 2026")


def render_pipeline_page():
    """Single page: upload, run, show progress and results."""

    # --- Upload + Run Section ---
    if not st.session_state.workflow_started:
        st.subheader("Upload Scan Files")
        st.markdown("Upload STIG scan outputs from two tools (CKL or CSV format).")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Tool 1** (e.g., PreSTIGe)")
            tool1_file = st.file_uploader(
                "Tool 1 scan file",
                type=["ckl", "csv"],
                key="tool1_upload",
                label_visibility="collapsed",
            )
            if tool1_file:
                st.caption(f"{tool1_file.name} ({tool1_file.size:,} bytes)")

        with col2:
            st.markdown("**Tool 2** (e.g., evaluate-STIG)")
            tool2_file = st.file_uploader(
                "Tool 2 scan file",
                type=["ckl", "csv"],
                key="tool2_upload",
                label_visibility="collapsed",
            )
            if tool2_file:
                st.caption(f"{tool2_file.name} ({tool2_file.size:,} bytes)")

        st.divider()

        can_run = tool1_file and tool2_file
        if st.button("Run Pipeline", disabled=not can_run, type="primary"):
            st.session_state.uploaded_files = {
                "tool1_name": tool1_file.name,
                "tool1_bytes": tool1_file.getvalue(),
                "tool2_name": tool2_file.name,
                "tool2_bytes": tool2_file.getvalue(),
            }
            _start_and_run()
            st.rerun()

        if not can_run:
            st.info("Upload both scan files to run the pipeline.")
        return

    # --- Error State ---
    pipeline_error = st.session_state.get("pipeline_error")
    if pipeline_error:
        st.error(
            f"**Pipeline failed at Step {pipeline_error['step'] + 1}** "
            f"({pipeline_error['type']}): {pipeline_error['error']}"
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Retry Pipeline", type="primary"):
                st.session_state.pipeline_error = None
                st.session_state.workflow_step = 0
                st.session_state.workflow_complete = False
                use_mock = os.environ.get("ARES_USE_MOCK", "true").lower() != "false"
                run_pipeline(use_mock=use_mock)
                st.rerun()
        with col2:
            if st.button("Reset"):
                _reset_all()
                st.rerun()
        st.divider()
        _render_progress_steps()
        return

    # --- Completed: Show Progress + Results ---
    if st.session_state.workflow_complete:
        elapsed = st.session_state.get("pipeline_elapsed", 0)
        st.success(f"Pipeline complete in {elapsed:.1f}s")

        # Show progress steps (collapsed)
        with st.expander("Pipeline Steps", expanded=False):
            _render_progress_steps()

        st.divider()

        # Show results
        render_results()

        st.divider()
        if st.button("Start New Workflow"):
            _reset_all()
            st.rerun()
    else:
        # In progress (shouldn't normally reach here since pipeline runs synchronously)
        st.info("Pipeline is running...")
        _render_progress_steps()


def _render_progress_steps():
    """Render step-by-step progress."""
    current_step = st.session_state.workflow_step
    for i, step_def in enumerate(STEP_DEFINITIONS):
        key = step_def["key"]
        data = st.session_state.get(key)
        duration = st.session_state.get("step_durations", {}).get(key)
        is_complete = i < current_step and data is not None

        if is_complete:
            dur_str = f" ({duration:.2f}s)" if duration else ""
            label = f"Step {i+1}: {step_def['name']} -- Complete{dur_str}"
        elif i == current_step and not st.session_state.workflow_complete:
            label = f"Step {i+1}: {step_def['name']} -- Running"
        else:
            label = f"Step {i+1}: {step_def['name']} -- Pending"

        st.markdown(label)

        if is_complete and data is not None:
            _render_step_summary(key, data)


def _render_step_summary(key: str, data):
    """One-line summary for each completed step."""
    if key == "parser_output" and isinstance(data, dict):
        t1 = len(data.get("tool1_findings", []))
        t2 = len(data.get("tool2_findings", []))
        st.caption(f"   Parsed: {t1} findings (Tool 1), {t2} findings (Tool 2)")
    elif key == "identified_gaps" and isinstance(data, list):
        st.caption(f"   Found {len(data)} gaps")
    elif key == "gap_coverage_results" and isinstance(data, list):
        st.caption(f"   Validated {len(data)} gaps")
    elif key == "comparison_output" and isinstance(data, dict):
        s = data.get("summary", {})
        st.caption(f"   {s.get('agreements', 0)} agreements, {s.get('disagreements', 0)} disagreements")
    elif key == "determination_output" and isinstance(data, list):
        st.caption(f"   Resolved {len(data)} disagreements")
    elif key == "final_report" and isinstance(data, dict):
        m = data.get("metrics", {})
        st.caption(f"   Report: {m.get('total_rules', 0)} rules, {m.get('requires_review', 0)} need review")


def _start_and_run():
    """Initialize workflow and run pipeline with real-time progress."""
    st.session_state.workflow_started = True
    st.session_state.workflow_step = 0
    st.session_state.workflow_complete = False
    st.session_state.parser_output = None
    st.session_state.identified_gaps = None
    st.session_state.gap_coverage_results = None
    st.session_state.comparison_output = None
    st.session_state.determination_output = None
    st.session_state.final_report = None
    st.session_state.review_queue = None
    st.session_state.review_decisions = {}
    st.session_state.pipeline_error = None

    use_mock = os.environ.get("ARES_USE_MOCK", "true").lower() != "false"
    run_pipeline(use_mock=use_mock)


def _reset_all():
    """Reset all workflow state."""
    for key in [
        "uploaded_files", "workflow_started", "workflow_step", "workflow_complete",
        "parser_output", "identified_gaps", "gap_coverage_results",
        "comparison_output", "determination_output", "final_report",
        "review_queue", "pipeline_error",
    ]:
        st.session_state[key] = None
    st.session_state.workflow_started = False
    st.session_state.workflow_step = 0
    st.session_state.workflow_complete = False
    st.session_state.review_decisions = {}
    st.session_state.step_durations = {}
    st.session_state.pipeline_elapsed = 0


def main():
    st.set_page_config(
        page_title="ARES - STIG Validation",
        page_icon=":shield:",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_session_state()
    render_sidebar()

    # Header
    st.title("ARES: Automated Reconciliation and Evidence for STIGs")
    st.caption(
        "Multi-tool STIG reconciliation via Genesis AI agents | "
        "4 Agents + 2 Scripts | RHEL 8 STIG V2R7"
    )

    render_pipeline_page()


if __name__ == "__main__":
    main()
