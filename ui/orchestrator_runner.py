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
# Parsers removed - using production MCP workflow only (no local fallback)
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

# SSL Configuration (for Genesis API)
SSL_CERT_FILE = os.environ.get('SSL_CERT_FILE', '')
if SSL_CERT_FILE:
    os.environ['REQUESTS_CA_BUNDLE'] = SSL_CERT_FILE
    os.environ['CURL_CA_BUNDLE'] = SSL_CERT_FILE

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
    
    DEPRECATED: Use execute_next_step() instead for real-time progress.
    This function runs all steps at once and doesn't show intermediate progress.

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


def execute_next_step(use_mock: bool = True) -> bool:
    """
    Execute the NEXT step in the pipeline based on current workflow_step.
    Returns True if more steps remain, False if workflow is complete.
    
    This allows the UI to show progress after each step.
    
    Args:
        use_mock: If True, use mock data for agent steps. If False, call Genesis API.
        
    Returns:
        True if there are more steps to execute, False if complete
    """
    current_step = st.session_state.workflow_step
    logger.info(f"Executing step {current_step}...")
    
    # Initialize step timing on first run
    if "step_durations" not in st.session_state:
        st.session_state.step_durations = {}
    if "pipeline_start_time" not in st.session_state:
        st.session_state.pipeline_start_time = time.time()
    
    step_start = time.time()
    
    try:
        if current_step == 0:
            # Step 0: Parser Agent (ALWAYS PRODUCTION - NO MOCK DATA)
            logger.info("Running Parser Agent (PRODUCTION MODE ONLY)...")
            result = _run_parser(use_mock=False)  # Force production mode
            st.session_state.parser_output = result
            st.session_state.step_durations["parser_output"] = time.time() - step_start
            st.session_state.workflow_step = 1
            logger.info(f"Parser complete: {len(result.get('tool1_findings', []))} + {len(result.get('tool2_findings', []))} findings")
            
        elif current_step == 1:
            # Step 1: Gap Identifier (ALWAYS PRODUCTION - NO MOCK DATA)
            logger.info("Running Gap Identifier (PRODUCTION MODE ONLY)...")
            result = _run_gap_identifier(st.session_state.parser_output)
            st.session_state.identified_gaps = result
            st.session_state.step_durations["identified_gaps"] = time.time() - step_start
            st.session_state.workflow_step = 2
            logger.info(f"Gap Identifier complete: {len(result)} gaps found")
            
        elif current_step == 2:
            # Step 2: Gap Coverage Agent
            logger.info("Running Gap Coverage Agent...")
            result = _run_gap_coverage(st.session_state.identified_gaps, use_mock)
            st.session_state.gap_coverage_results = result
            st.session_state.step_durations["gap_coverage_results"] = time.time() - step_start
            st.session_state.workflow_step = 3
            logger.info(f"Gap Coverage complete: {len(result)} gaps validated")
            
        elif current_step == 3:
            # Step 3: Comparison Script
            logger.info("Running Comparison Script...")
            result = _run_comparison(st.session_state.parser_output, st.session_state.gap_coverage_results)
            st.session_state.comparison_output = result
            st.session_state.step_durations["comparison_output"] = time.time() - step_start
            st.session_state.workflow_step = 4
            agreements = len(result.get("agreements", []))
            disagreements = len(result.get("disagreements", []))
            logger.info(f"Comparison complete: {agreements} agreements, {disagreements} disagreements")
            
        elif current_step == 4:
            # Step 4: Determination Agent
            logger.info("Running Determination Agent...")
            result = _run_determination(st.session_state.comparison_output, use_mock)
            st.session_state.determination_output = result
            st.session_state.step_durations["determination_output"] = time.time() - step_start
            st.session_state.workflow_step = 5
            logger.info(f"Determination complete: {len(result)} disagreements resolved")
            
        elif current_step == 5:
            # Step 5: Reporting Agent
            logger.info("Running Reporting Agent...")
            all_results = {
                "parser": st.session_state.parser_output,
                "gap_identifier": st.session_state.identified_gaps,
                "gap_coverage": st.session_state.gap_coverage_results,
                "comparison": st.session_state.comparison_output,
                "determination": st.session_state.determination_output,
            }
            result = _run_reporting(all_results, use_mock)
            st.session_state.final_report = result
            st.session_state.review_queue = result.get("review_queue", [])
            st.session_state.step_durations["final_report"] = time.time() - step_start
            st.session_state.workflow_step = 6
            st.session_state.workflow_complete = True
            st.session_state.pipeline_elapsed = time.time() - st.session_state.pipeline_start_time
            logger.info("Reporting complete: Workflow finished!")
            return False  # No more steps
            
        else:
            logger.warning(f"Invalid step number: {current_step}")
            return False
            
    except Exception as e:
        logger.error(f"Pipeline failed at step {current_step}: {type(e).__name__}: {e}", exc_info=True)
        st.session_state.pipeline_error = {
            "step": current_step,
            "step_name": STEP_DEFINITIONS[current_step]["name"],
            "error": str(e),
            "type": type(e).__name__,
        }
        st.session_state.workflow_started = False
        raise  # Re-raise so UI can catch and display
    
    # More steps remain
    return True


# LOCAL PARSING FALLBACK REMOVED
# Parser Agent must work via production MCP workflow:
# Upload to MCP → Genesis Agent → MCP parse tools → Download parsed files
# No local fallback allowed for production validation.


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

    # Helper to add status message to UI
    def add_status(msg: str, level: str = "info"):
        """Add status message to session state for UI display."""
        if "all_step_logs" not in st.session_state:
            st.session_state.all_step_logs = {}
        if "parser_output" not in st.session_state.all_step_logs:
            st.session_state.all_step_logs["parser_output"] = []
        st.session_state.all_step_logs["parser_output"].append({"level": level, "message": msg})
        logger.info(msg)
    
    # PRODUCTION MODE ONLY - NO MOCK DATA FOR PARSER
    if use_mock:
        raise ValueError(
            "Parser Agent does not support mock mode. "
            "Production workflow is required: MCP upload → Genesis Agent → MCP parse → Download."
        )
    else:
        # Production mode: Full MCP workflow
        add_status("PARSER AGENT STATUS LOGS", "header")
        add_status("📌 Data Source: REAL production data from uploaded files (not mock)", "info")
        uploaded = st.session_state.get("uploaded_files", {})
        
        if not uploaded or not uploaded.get("tool1_bytes") or not uploaded.get("tool2_bytes"):
            raise ValueError("No uploaded files found in session state")
        
        tool1_name = uploaded["tool1_name"]
        tool2_name = uploaded["tool2_name"]
        tool1_bytes = uploaded["tool1_bytes"]
        tool2_bytes = uploaded["tool2_bytes"]
        
        add_status(f"\n📁 Input Files", "info")
        add_status(f"• Tool 1: {tool1_name} ({len(tool1_bytes):,} bytes)", "info")
        add_status(f"• Tool 2: {tool2_name} ({len(tool2_bytes):,} bytes)", "info")
        
        # Step 1: Upload both files to MCP server
        add_status(f"\n📤 STEP 1/5: Uploading files to MCP server", "header")
        add_status(f"MCP Server: {MCP_SERVER_URL}", "info")
        
        add_status(f"Uploading Tool 1: {tool1_name}...", "info")
        files1 = {'file': (tool1_name, tool1_bytes)}
        upload1_response = requests.post(
            f"{MCP_SERVER_URL}/api/upload",
            files=files1,
            verify=False,
            timeout=60
        )
        upload1_response.raise_for_status()
        upload1 = upload1_response.json()
        add_status(f"Tool 1 uploaded → {upload1['path']}", "success")
        
        add_status(f"Uploading Tool 2: {tool2_name}...", "info")
        files2 = {'file': (tool2_name, tool2_bytes)}
        upload2_response = requests.post(
            f"{MCP_SERVER_URL}/api/upload",
            files=files2,
            verify=False,
            timeout=60
        )
        upload2_response.raise_for_status()
        upload2 = upload2_response.json()
        add_status(f"Tool 2 uploaded → {upload2['path']}", "success")
        
        # Step 2: Call Genesis Parser Agent (TWO SEPARATE CALLS - one per file)
        client = _get_client()
        agent_id = AGENT_IDS["parser"]
        if not agent_id:
            raise GenesisAgentError(
                "ARES_PARSER_AGENT_ID not configured. "
                "Set it in .env or environment variables."
            )
        
        # CALL 1: Parse first file (Tool 1)
        add_status(f"\n📝 STEP 2/5: Calling Genesis Parser Agent (File 1)", "header")
        add_status(f"Agent ID: {agent_id}", "info")
        add_status(f"File: {tool1_name} → {upload1['path']}", "info")
        
        # Determine which tool to use based on file extension
        file_ext1 = Path(tool1_name).suffix.lower()
        tool_name1 = "parse_ckl" if file_ext1 == ".ckl" else "parse_csv"
        # Create explicit prompt with tool name for clarity
        prompt1 = f"Use {tool_name1} to parse {upload1['path']}"
        add_status(f"Tool: {tool_name1}", "info")
        
        # CKL files take longer to parse, use 180s timeout
        timeout1 = 180 if file_ext1 == ".ckl" else 120
        
        try:
            add_status(f"Calling agent... (timeout: {timeout1}s)", "info")
            agent_response1 = client.call_agent(
                agent_id=agent_id,
                prompt=prompt1,
                auto_approve_tools=AGENT_TOOLS["parser"],
                timeout=timeout1
            )
            add_status(f"Tool 1 parsing complete", "success")
            
            # Extract output filename from response
            tool1_output_filename = Path(upload1['path']).stem + "_parsed.json"
            
            # Add LLM response
            add_status(f"\nAgent Response:", "info")
            add_status(f"{agent_response1}", "info")
            
            # Add download link
            download_url1 = f"{MCP_SERVER_URL}/api/files/{tool1_output_filename}"
            add_status(f"\nDownload: {download_url1}", "info")
            
        except Exception as e:
            logger.error(f"Parser Agent (Tool 1) failed: {e}", exc_info=True)
            raise RuntimeError(
                f"Parser Agent failed on Tool 1 ({tool1_name}): {str(e)}\n\n"
                f"Production workflow requires:\n"
                f"1. MCP server accessible at {MCP_SERVER_URL}\n"
                f"2. Genesis API accessible with valid token\n"
                f"3. Parser Agent ID configured: {agent_id}\n\n"
                f"Check your .env configuration and network connectivity."
            ) from e
        
        # CALL 2: Parse second file (Tool 2)
        add_status(f"\n📝 STEP 3/5: Calling Genesis Parser Agent (File 2)", "header")
        add_status(f"Agent ID: {agent_id}", "info")
        add_status(f"File: {tool2_name} → {upload2['path']}", "info")
        
        # Determine which tool to use based on file extension
        file_ext2 = Path(tool2_name).suffix.lower()
        tool_name2 = "parse_ckl" if file_ext2 == ".ckl" else "parse_csv"
        # Create explicit prompt with tool name for clarity
        prompt2 = f"Use {tool_name2} to parse {upload2['path']}"
        add_status(f"Tool: {tool_name2}", "info")
        
        # CKL files take longer to parse, use 180s timeout
        timeout2 = 180 if file_ext2 == ".ckl" else 120
        
        try:
            add_status(f"Calling agent... (timeout: {timeout2}s)", "info")
            agent_response2 = client.call_agent(
                agent_id=agent_id,
                prompt=prompt2,
                auto_approve_tools=AGENT_TOOLS["parser"],
                timeout=timeout2
            )
            add_status(f"Tool 2 parsing complete", "success")
            
            # Extract output filename from response
            tool2_output_filename = Path(upload2['path']).stem + "_parsed.json"
            
            # Add LLM response
            add_status(f"\nAgent Response:", "info")
            add_status(f"{agent_response2}", "info")
            
            # Add download link
            download_url2 = f"{MCP_SERVER_URL}/api/files/{tool2_output_filename}"
            add_status(f"\nDownload: {download_url2}", "info")
            
            # Store both output filenames for download
            metadata = {
                "tool1_output_filename": tool1_output_filename,
                "tool2_output_filename": tool2_output_filename,
            }
        except Exception as e:
            logger.error(f"Parser Agent call failed: {e}", exc_info=True)
            # NO FALLBACK - Production mode must work
            raise RuntimeError(
                f"Parser Agent failed: {str(e)}\n\n"
                f"Production workflow requires:\n"
                f"1. MCP server accessible at {MCP_SERVER_URL}\n"
                f"2. Genesis API accessible with valid token\n"
                f"3. Parser Agent ID configured: {agent_id}\n\n"
                f"Check your .env configuration and network connectivity."
            ) from e
        
        # Step 3: Download parsed files from MCP server
        add_status(f"\n⬇️  STEP 4/5: Downloading parsed files from MCP server", "header")
        parsed1_filename = metadata.get('tool1_output_filename', Path(upload1['path']).stem + "_parsed.json")
        parsed2_filename = metadata.get('tool2_output_filename', Path(upload2['path']).stem + "_parsed.json")
        
        add_status(f"Downloading: {parsed1_filename}", "info")
        parsed1_response = requests.get(
            f"{MCP_SERVER_URL}/api/files/{parsed1_filename}",
            verify=False,
            timeout=30
        )
        parsed1_response.raise_for_status()
        parsed1_data = parsed1_response.json()
        add_status(f"Tool 1 downloaded ({len(parsed1_response.content):,} bytes)", "success")
        
        add_status(f"Downloading: {parsed2_filename}", "info")
        parsed2_response = requests.get(
            f"{MCP_SERVER_URL}/api/files/{parsed2_filename}",
            verify=False,
            timeout=30
        )
        parsed2_response.raise_for_status()
        parsed2_data = parsed2_response.json()
        add_status(f"Tool 2 downloaded ({len(parsed2_response.content):,} bytes)", "success")
        
        # Step 4: Extract findings and return in expected format
        add_status(f"\n📊 STEP 5/5: Extracting findings from downloaded files", "header")
        tool1_findings = parsed1_data.get('findings', [])
        tool2_findings = parsed2_data.get('findings', [])
        
        add_status(f"Tool 1: {len(tool1_findings)} findings extracted", "success")
        add_status(f"Tool 2: {len(tool2_findings)} findings extracted", "success")
        
        add_status(f"\nParser Agent complete!", "success")
        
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
    # Helper to add status message to UI
    def add_status(msg: str, level: str = "info"):
        """Add status message to session state for UI display."""
        if "all_step_logs" not in st.session_state:
            st.session_state.all_step_logs = {}
        if "identified_gaps" not in st.session_state.all_step_logs:
            st.session_state.all_step_logs["identified_gaps"] = []
        st.session_state.all_step_logs["identified_gaps"].append({"level": level, "message": msg})
        logger.info(msg)
    
    add_status("GAP IDENTIFIER STATUS LOGS", "header")
    tool1 = parser_output.get("tool1_findings", [])
    tool2 = parser_output.get("tool2_findings", [])
    
    # Get metadata for file names
    metadata = parser_output.get("metadata", {})
    tool1_name = metadata.get("source_tools", {}).get("tool1", {}).get("file", "Tool 1")
    tool2_name = metadata.get("source_tools", {}).get("tool2", {}).get("file", "Tool 2")
    
    # Run gap detection (no status message needed)
    gaps = identify_gaps(tool1, tool2)
    
    tool1_only = len([g for g in gaps if g.get('reviewed_by') == 'tool1_only'])
    tool2_only = len([g for g in gaps if g.get('reviewed_by') == 'tool2_only'])
    neither = len([g for g in gaps if g.get('reviewed_by') == 'neither'])
    
    # Detailed analysis per file (moved from Parser Agent)
    add_status(f"\n📊 Detailed Analysis", "header")
    
    # Tool 1 status breakdown
    tool1_not_reviewed = len([f for f in tool1 if f.get('status') == 'Not_Reviewed'])
    tool1_open = len([f for f in tool1 if f.get('status') == 'Open'])
    tool1_not_finding = len([f for f in tool1 if f.get('status') == 'NotAFinding'])
    tool1_not_applicable = len([f for f in tool1 if f.get('status') == 'Not_Applicable'])
    
    add_status(f"\n📄 {tool1_name}", "info")
    add_status(f"• Total rules: {len(tool1)}", "info")
    add_status(f"• Not Reviewed: {tool1_not_reviewed}", "info")
    add_status(f"• Open (failures): {tool1_open}", "info")
    add_status(f"• NotAFinding (passes): {tool1_not_finding}", "info")
    add_status(f"• Not Applicable: {tool1_not_applicable}", "info")
    
    # Tool 2 status breakdown
    tool2_not_reviewed = len([f for f in tool2 if f.get('status') == 'Not_Reviewed'])
    tool2_open = len([f for f in tool2 if f.get('status') == 'Open'])
    tool2_not_finding = len([f for f in tool2 if f.get('status') == 'NotAFinding'])
    tool2_not_applicable = len([f for f in tool2 if f.get('status') == 'Not_Applicable'])
    
    add_status(f"\n📄 {tool2_name}", "info")
    add_status(f"• Total rules: {len(tool2)}", "info")
    add_status(f"• Not Reviewed: {tool2_not_reviewed}", "info")
    add_status(f"• Open (failures): {tool2_open}", "info")
    add_status(f"• NotAFinding (passes): {tool2_not_finding}", "info")
    add_status(f"• Not Applicable: {tool2_not_applicable}", "info")
    
    # Gap Analysis
    add_status(f"\n🔍 Gap Analysis", "header")
    add_status(f"• Total gaps identified: {len(gaps)}", "success")
    add_status(f"• Reviewed by Tool 1 only: {tool1_only}", "info")
    add_status(f"• Reviewed by Tool 2 only: {tool2_only}", "info")
    add_status(f"• Not reviewed by either tool: {neither}", "info")
    
    add_status(f"\nGap Identifier complete!", "success")
    
    return gaps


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
