"""
Workflow Orchestrator for ARES.

DEPRECATED: This module is superseded by ui/orchestrator_runner.py which
handles both mock and real agent calls via the Streamlit session state.

Kept for backward compatibility with scripts/run_full_workflow.py.
"""

from .agent_client import GenesisAgentClient, AGENT_IDS


class WorkflowOrchestrator:
    """Legacy orchestrator — use ui/orchestrator_runner.run_pipeline() instead."""

    def __init__(self, genesis_client: GenesisAgentClient):
        self.client = genesis_client

    def run_full_workflow(self, scan_files: dict) -> dict:
        raise NotImplementedError(
            "Use ui/orchestrator_runner.run_pipeline() for the full pipeline. "
            "This class is deprecated."
        )
