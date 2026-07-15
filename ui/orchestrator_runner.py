"""
Orchestrator Runner for ARES Streamlit UI

Thin orchestration layer that runs the ARES pipeline step by step,
updating st.session_state as each step completes.

Supports two modes:
- use_mock=True: Uses pre-canned responses for agents (dev/demo)
- use_mock=False: Calls real Genesis agents via API (production)

The two Python scripts (Gap Identifier, Comparison) always run locally
regardless of mode — they don't need an LLM.
"""

import json
import sys
import time
import logging
import os
from pathlib import Path
from typing import Dict, Any, List

import streamlit as st
import requests
import urllib3

# Disable SSL warnings for self-signed certs
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from genesis_integration.gap_identifier import identify_gaps
from genesis_integration.comparison_script import compare_findings
from genesis_integration.agent_client import (
    GenesisAgentClient,
    GenesisAgentError,
    AGENT_IDS,
)
from mcp_server.parsers.ckl_parser import CKLParser
from mcp_server.parsers.csv_parser import CSVParser
from ui.mock_data import (
    MOCK_GAP_COVERAGE_OUTPUT,
    MOCK_DETERMINATION_OUTPUT,
    MOCK_REPORTING_OUTPUT,
)

logger = logging.getLogger(__name__)

# MCP Server Configuration
MCP_SERVER_URL = os.environ.get(
    'MCP_SERVER_URL',
    'https://ares-stig-parser-eo-intern-challenge-mcp.apps.pcell.ai.us.lmco.com'
)

# MCP tools each agent is allowed to call autonomously
AGENT_TOOLS = {
    "parser": ["parse_ckl", "parse_csv"],
    "gap_coverage": ["query_genesis_rag", "execute_command"],
    "determination": ["query_genesis_rag", "execute_command"],
    "reporting": ["query_genesis_rag"],
}

# Lazy-initialized client (created on first real agent call)
_genesis_client: GenesisAgentClient | None = None


def _get_client() -> GenesisAgentClient:
    global _genesis_client
    if _genesis_client is None:
        _genesis_client = GenesisAgentClient()
    return _genesis_client


STEP_DEFINITIONS = [
    {
        "name": "Parser Agent",
        "key": "parser_output",
        "type": "agent",
        "description": "Normalizing scan files to common schema via MCP tools",
    },
    {
        "name": "Gap Identifier",
        "key": "identified_gaps",
        "type": "script",
        "description": "Finding all Not_Reviewed items (Python script)",
    },
    {
        "name": "Gap Coverage Agent",
        "key": "gap_coverage_results",
        "type": "agent",
        "has_cli": True,
        "description": "Validating gaps via RAG + CLI execution on target system",
    },
    {
        "name": "Comparison Script",
        "key": "comparison_output",
        "type": "script",
        "description": "Categorizing agreements and disagreements (Python script)",
    },
    {
        "name": "Determination Agent",
        "key": "determination_output",
        "type": "agent",
        "has_cli": True,
        "description": "Resolving all disagreements via RAG + CLI execution",
    },
    {
        "name": "Reporting Agent",
        "key": "final_report",
        "type": "agent",
        "description": "Generating reconciled CKL, metrics, and recommendations",
    },
]


def run_pipeline(use_mock: bool = True) -> Dict[str, Any]:
    """
    Run the full ARES pipeline, updating session state at each step.

    Args:
        use_mock: If True, use mock data for agent steps. If False, call Genesis API.

    Returns:
        Final report dict (also stored in st.session_state.final_report)
    """
    start_time = time.time()

    # Initialize step timing and clear any prior error
    if "step_durations" not in st.session_state:
        st.session_state.step_durations = {}
    st.session_state.pipeline_error = None

    results = {}

    try:
        # Step 0: Parser Agent
        step_start = time.time()
        results["parser"] = _run_parser(use_mock)
        st.session_state.parser_output = results["parser"]
        st.session_state.step_durations["parser_output"] = time.time() - step_start
        st.session_state.workflow_step = 1

        # Step 1: Gap Identifier (always local Python)
        step_start = time.time()
        results["gap_identifier"] = _run_gap_identifier(results["parser"])
        st.session_state.identified_gaps = results["gap_identifier"]
        st.session_state.step_durations["identified_gaps"] = time.time() - step_start
        st.session_state.workflow_step = 2

        # Step 2: Gap Coverage Agent
        step_start = time.time()
        results["gap_coverage"] = _run_gap_coverage(results["gap_identifier"], use_mock)
        st.session_state.gap_coverage_results = results["gap_coverage"]
        st.session_state.step_durations["gap_coverage_results"] = time.time() - step_start
        st.session_state.workflow_step = 3

        # Step 3: Comparison Script (always local Python)
        step_start = time.time()
        results["comparison"] = _run_comparison(results["parser"], results["gap_coverage"])
        st.session_state.comparison_output = results["comparison"]
        st.session_state.step_durations["comparison_output"] = time.time() - step_start
        st.session_state.workflow_step = 4

        # Step 4: Determination Agent
        step_start = time.time()
        results["determination"] = _run_determination(results["comparison"], use_mock)
        st.session_state.determination_output = results["determination"]
        st.session_state.step_durations["determination_output"] = time.time() - step_start
        st.session_state.workflow_step = 5

        # Step 5: Reporting Agent
        step_start = time.time()
        results["reporting"] = _run_reporting(results, use_mock)
        st.session_state.final_report = results["reporting"]
        st.session_state.review_queue = results["reporting"].get("review_queue", [])
        st.session_state.step_durations["final_report"] = time.time() - step_start
        st.session_state.workflow_step = 6
        st.session_state.workflow_complete = True

    except Exception as e:
        logger.error(f"Pipeline failed at step {st.session_state.workflow_step}: {e}")
        st.session_state.pipeline_error = {
            "step": st.session_state.workflow_step,
            "error": str(e),
            "type": type(e).__name__,
        }
        return {}
    finally:
        st.session_state.pipeline_elapsed = time.time() - start_time

    return results["reporting"]


def _parse_files_locally(
    tool1_name: str, tool1_content: str, tool2_name: str, tool2_content: str
) -> Dict[str, Any]:
    """Parse scan files locally using MCP parsers (same code as the MCP server)."""
    def _parse_one(filename: str, content: str) -> List[Dict]:
        if not content.strip():
            return []
        if filename.lower().endswith(".ckl"):
            parser = CKLParser()
        elif filename.lower().endswith(".csv"):
            parser = CSVParser()
        else:
            raise ValueError(f"Unsupported file format: {filename} (expected .ckl or .csv)")
        findings = parser.parse_content(content)
        results = []
        for f in findings:
            d = f.dict()
            # Downstream scripts (gap_identifier, comparison) use vuln_id as primary key
            if "vuln_id" not in d:
                d["vuln_id"] = d["rule_id"]
            results.append(d)
        return results

    return {
        "tool1_findings": _parse_one(tool1_name, tool1_content),
        "tool2_findings": _parse_one(tool2_name, tool2_content),
    }


def _run_parser(use_mock: bool) -> Dict[str, Any]:
    """
    Run Parser Agent step with full MCP workflow.
    
    Production workflow (use_mock=False):
    1. Upload files to MCP server (POST /api/upload)
    2. Call Genesis Parser Agent with file paths
    3. Agent calls MCP parse tools → files written to /tmp/data/output/
    4. Download parsed JSON files (GET /api/files/{filename})
    5. Return combined findings
    
    If parser_output already exists in session state (e.g., from "Use Sample Data"),
    just return it. Otherwise, call the agent or use mock.
    """
    existing = st.session_state.get("parser_output")
    if existing is not None:
        logger.info("Parser: using existing parser_output from session state")
        return existing

    if use_mock:
        # Demo mode: Load pre-canned sample data
        sample_path = PROJECT_ROOT / "mcp_server" / "example_parser_output.json"
        if not sample_path.exists():
            raise FileNotFoundError(
                f"Sample parser output not found at {sample_path}. "
                "Ensure mcp_server/example_parser_output.json exists."
            )
        with open(sample_path) as f:
            return json.load(f)
    else:
        # Production mode: Full MCP workflow
        logger.info("Parser: Starting production MCP workflow")
        uploaded = st.session_state.get("uploaded_files", {})
        
        if not uploaded or not uploaded.get("tool1_bytes") or not uploaded.get("tool2_bytes"):
            raise ValueError("No uploaded files found in session state")
        
        tool1_name = uploaded["tool1_name"]
        tool2_name = uploaded["tool2_name"]
        tool1_bytes = uploaded["tool1_bytes"]
        tool2_bytes = uploaded["tool2_bytes"]
        
        # Step 1: Upload both files to MCP server
        logger.info(f"Uploading {tool1_name} to MCP server...")
        files1 = {'file': (tool1_name, tool1_bytes)}
        upload1_response = requests.post(
            f"{MCP_SERVER_URL}/api/upload",
            files=files1,
            verify=False,
            timeout=60
        )
        upload1_response.raise_for_status()
        upload1 = upload1_response.json()
        logger.info(f"Tool1 uploaded: {upload1['path']}")
        
        logger.info(f"Uploading {tool2_name} to MCP server...")
        files2 = {'file': (tool2_name, tool2_bytes)}
        upload2_response = requests.post(
            f"{MCP_SERVER_URL}/api/upload",
            files=files2,
            verify=False,
            timeout=60
        )
        upload2_response.raise_for_status()
        upload2 = upload2_response.json()
        logger.info(f"Tool2 uploaded: {upload2['path']}")
        
        # Step 2: Call Genesis Parser Agent with file paths
        client = _get_client()
        agent_id = AGENT_IDS["parser"]
        if not agent_id:
            raise GenesisAgentError(
                "ARES_PARSER_AGENT_ID not configured. "
                "Set it in .env or environment variables."
            )
        
        # Prepare prompt for Genesis Parser Agent
        prompt = json.dumps({
            "action": "parse_scan_files",
            "mcp_server_url": MCP_SERVER_URL,
            "tool1_filepath": upload1['path'],
            "tool2_filepath": upload2['path'],
            "tool1_filename": tool1_name,
            "tool2_filename": tool2_name,
        }, indent=2)
        
        logger.info("Calling Genesis Parser Agent...")
        try:
            # Call agent with auto-approve for parse tools
            agent_response = client.call_agent(
                agent_id=agent_id,
                prompt=prompt,
                auto_approve_tools=AGENT_TOOLS["parser"],
                timeout=120
            )
            logger.info(f"Parser Agent response: {agent_response[:200]}...")
            
            # Try to parse as JSON (agent should return metadata with filenames)
            try:
                metadata = json.loads(agent_response)
            except json.JSONDecodeError:
                # If agent returns text, extract filenames from upload response
                logger.warning("Agent response is not JSON, using fallback filenames")
                metadata = {
                    "tool1_output_filename": Path(upload1['path']).stem + "_parsed.json",
                    "tool2_output_filename": Path(upload2['path']).stem + "_parsed.json",
                }
        except Exception as e:
            logger.error(f"Parser Agent call failed: {e}")
            # Fallback: Parse files locally
            logger.warning("Falling back to local parsing...")
            tool1_content = tool1_bytes.decode("utf-8", errors="replace")
            tool2_content = tool2_bytes.decode("utf-8", errors="replace")
            return _parse_files_locally(tool1_name, tool1_content, tool2_name, tool2_content)
        
        # Step 3: Download parsed files from MCP server
        parsed1_filename = metadata.get('tool1_output_filename', Path(upload1['path']).stem + "_parsed.json")
        parsed2_filename = metadata.get('tool2_output_filename', Path(upload2['path']).stem + "_parsed.json")
        
        logger.info(f"Downloading parsed file: {parsed1_filename}")
        parsed1_response = requests.get(
            f"{MCP_SERVER_URL}/api/files/{parsed1_filename}",
            verify=False,
            timeout=30
        )
        parsed1_response.raise_for_status()
        parsed1_data = parsed1_response.json()
        
        logger.info(f"Downloading parsed file: {parsed2_filename}")
        parsed2_response = requests.get(
            f"{MCP_SERVER_URL}/api/files/{parsed2_filename}",
            verify=False,
            timeout=30
        )
        parsed2_response.raise_for_status()
        parsed2_data = parsed2_response.json()
        
        # Step 4: Extract findings and return in expected format
        tool1_findings = parsed1_data.get('findings', [])
        tool2_findings = parsed2_data.get('findings', [])
        
        logger.info(f"Parser complete: Tool1={len(tool1_findings)} findings, Tool2={len(tool2_findings)} findings")
        
        return {
            "tool1_findings": tool1_findings,
            "tool2_findings": tool2_findings,
            "metadata": {
                "source_tools": {
                    "tool1": {"file": tool1_name, "count": len(tool1_findings)},
                    "tool2": {"file": tool2_name, "count": len(tool2_findings)}
                },
                "parsed_at": parsed1_data.get('parsed_at'),
                "parser_version": "1.3.0",
                "mcp_server_url": MCP_SERVER_URL
            }
        }


def _run_gap_identifier(parser_output: Dict[str, Any]) -> List[Dict]:
    """Run Gap Identifier script (always local, deterministic)."""
    tool1 = parser_output.get("tool1_findings", [])
    tool2 = parser_output.get("tool2_findings", [])
    return identify_gaps(tool1, tool2)


def _run_gap_coverage(gaps: List[Dict], use_mock: bool) -> List[Dict]:
    """Run Gap Coverage Agent."""
    if use_mock:
        return MOCK_GAP_COVERAGE_OUTPUT
    else:
        client = _get_client()
        agent_id = AGENT_IDS["gap_coverage"]
        if not agent_id:
            raise GenesisAgentError(
                "ARES_GAP_COVERAGE_AGENT_ID not configured."
            )
        prompt = json.dumps({
            "action": "validate_gaps",
            "gaps": gaps,
        })
        return client.call_agent_json(
            agent_id, prompt, auto_approve_tools=AGENT_TOOLS["gap_coverage"], timeout=180
        )


def _run_comparison(parser_output: Dict[str, Any], gap_coverage_results: List[Dict]) -> Dict[str, Any]:
    """Run Comparison Script (always local, deterministic)."""
    tool1 = parser_output.get("tool1_findings", [])
    tool2 = parser_output.get("tool2_findings", [])
    return compare_findings(tool1, tool2, gap_coverage_results)


def _run_determination(comparison_output: Dict[str, Any], use_mock: bool) -> List[Dict]:
    """Run Determination Agent on disagreements."""
    if use_mock:
        return MOCK_DETERMINATION_OUTPUT
    else:
        client = _get_client()
        agent_id = AGENT_IDS["determination"]
        if not agent_id:
            raise GenesisAgentError(
                "ARES_DETERMINATION_AGENT_ID not configured."
            )
        prompt = json.dumps({
            "action": "resolve_disagreements",
            "disagreements": comparison_output.get("disagreements", []),
        })
        return client.call_agent_json(
            agent_id, prompt, auto_approve_tools=AGENT_TOOLS["determination"], timeout=180
        )


def _run_reporting(all_results: Dict[str, Any], use_mock: bool) -> Dict[str, Any]:
    """Run Reporting Agent to generate final reconciled report."""
    if use_mock:
        return MOCK_REPORTING_OUTPUT
    else:
        client = _get_client()
        agent_id = AGENT_IDS["reporting"]
        if not agent_id:
            raise GenesisAgentError(
                "ARES_REPORTING_AGENT_ID not configured."
            )
        prompt = json.dumps({
            "action": "generate_report",
            "parser": all_results.get("parser", {}),
            "gap_identifier": all_results.get("gap_identifier", []),
            "gap_coverage": all_results.get("gap_coverage", []),
            "comparison": all_results.get("comparison", {}),
            "determination": all_results.get("determination", []),
        })
        return client.call_agent_json(
            agent_id, prompt, auto_approve_tools=AGENT_TOOLS["reporting"], timeout=120
        )
