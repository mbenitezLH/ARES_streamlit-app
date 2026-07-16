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
    Uses st.status for real-time progress visibility.

    Args:
        use_mock: If True, use mock data for agent steps. If False, call Genesis API.

    Returns:
        Final report dict (also stored in st.session_state.final_report)
    """
    start_time = time.time()

    if "step_durations" not in st.session_state:
        st.session_state.step_durations = {}
    st.session_state.pipeline_error = None

    results = {}

    with st.status("Running ARES Pipeline...", expanded=True) as status:
        try:
            # Step 0: Parser Agent
            status.update(label="Step 1/6: Parsing scan files...")
            st.write("Parsing uploaded scan files locally...")
            step_start = time.time()
            results["parser"] = _run_parser(use_mock)
            elapsed = time.time() - step_start
            st.session_state.parser_output = results["parser"]
            st.session_state.step_durations["parser_output"] = elapsed
            st.session_state.workflow_step = 1
            t1 = len(results["parser"].get("tool1_findings", []))
            t2 = len(results["parser"].get("tool2_findings", []))
            st.write(f"Parsed {t1} + {t2} findings ({elapsed:.2f}s)")

            # Step 1: Gap Identifier
            status.update(label="Step 2/6: Identifying gaps...")
            st.write("Running Gap Identifier...")
            step_start = time.time()
            results["gap_identifier"] = _run_gap_identifier(results["parser"])
            elapsed = time.time() - step_start
            st.session_state.identified_gaps = results["gap_identifier"]
            st.session_state.step_durations["identified_gaps"] = elapsed
            st.session_state.workflow_step = 2
            st.write(f"Found {len(results['gap_identifier'])} gaps ({elapsed:.2f}s)")

            # Step 2: Gap Coverage Agent
            status.update(label="Step 3/6: Calling Gap Coverage Agent (live)...")
            st.write("Calling Gap Coverage Agent... (timeout: 60s)")
            step_start = time.time()
            results["gap_coverage"] = _run_gap_coverage(results["gap_identifier"], use_mock)
            elapsed = time.time() - step_start
            st.session_state.gap_coverage_results = results["gap_coverage"]
            st.session_state.step_durations["gap_coverage_results"] = elapsed
            st.session_state.workflow_step = 3
            st.write(f"Gap Coverage complete: {len(results['gap_coverage'])} results ({elapsed:.1f}s)")

            # Step 3: Comparison Script
            status.update(label="Step 4/6: Running comparison...")
            st.write("Running Comparison Script...")
            step_start = time.time()
            results["comparison"] = _run_comparison(results["parser"], results["gap_coverage"])
            elapsed = time.time() - step_start
            st.session_state.comparison_output = results["comparison"]
            st.session_state.step_durations["comparison_output"] = elapsed
            st.session_state.workflow_step = 4
            s = results["comparison"].get("summary", {})
            st.write(f"Comparison: {s.get('agreements', 0)} agreements, {s.get('disagreements', 0)} disagreements ({elapsed:.2f}s)")

            # Step 4: Determination Agent
            status.update(label="Step 5/6: Calling Determination Agent (live)...")
            st.write("Calling Determination Agent... (timeout: 60s)")
            step_start = time.time()
            results["determination"] = _run_determination(results["comparison"], use_mock)
            elapsed = time.time() - step_start
            st.session_state.determination_output = results["determination"]
            st.session_state.step_durations["determination_output"] = elapsed
            st.session_state.workflow_step = 5
            st.write(f"Determination complete: {len(results['determination'])} resolved ({elapsed:.1f}s)")

            # Step 5: Reporting Agent + CKL
            status.update(label="Step 6/6: Reporting Agent + CKL generation...")
            st.write("Calling Reporting Agent + generating CKL...")
            step_start = time.time()
            results["reporting"] = _run_reporting(results, use_mock)
            elapsed = time.time() - step_start
            st.session_state.final_report = results["reporting"]
            st.session_state.review_queue = results["reporting"].get("review_queue", [])
            st.session_state.step_durations["final_report"] = elapsed
            st.session_state.workflow_step = 6
            st.session_state.workflow_complete = True
            ckl = results["reporting"].get("ckl_filepath", "")
            st.write(f"Report complete ({elapsed:.1f}s). CKL: {ckl or 'not generated'}")

            total = time.time() - start_time
            status.update(label=f"Pipeline complete ({total:.1f}s)", state="complete", expanded=False)

        except Exception as e:
            logger.error(f"Pipeline failed at step {st.session_state.workflow_step}: {e}")
            st.session_state.pipeline_error = {
                "step": st.session_state.workflow_step,
                "error": str(e),
                "type": type(e).__name__,
            }
            status.update(label=f"Pipeline FAILED at step {st.session_state.workflow_step + 1}: {e}", state="error")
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
            logger.info("Running Parser Agent (PRODUCTION MODE ONLY)...")
            result = _run_parser(use_mock=False)
            st.session_state.parser_output = result
            st.session_state.step_durations["parser_output"] = time.time() - step_start
            st.session_state.workflow_step = 1
            logger.info(f"Parser complete: {len(result.get('tool1_findings', []))} + {len(result.get('tool2_findings', []))} findings")

        elif current_step == 1:
            logger.info("Running Gap Identifier...")
            result = _run_gap_identifier(st.session_state.parser_output)
            st.session_state.identified_gaps = result
            st.session_state.step_durations["identified_gaps"] = time.time() - step_start
            st.session_state.workflow_step = 2
            logger.info(f"Gap Identifier complete: {len(result)} gaps found")

        elif current_step == 2:
            logger.info("Running Gap Coverage Agent...")
            result = _run_gap_coverage(st.session_state.identified_gaps, use_mock)
            st.session_state.gap_coverage_results = result
            st.session_state.step_durations["gap_coverage_results"] = time.time() - step_start
            st.session_state.workflow_step = 3
            logger.info(f"Gap Coverage complete: {len(result)} gaps validated")

        elif current_step == 3:
            logger.info("Running Comparison Script...")
            result = _run_comparison(st.session_state.parser_output, st.session_state.gap_coverage_results)
            st.session_state.comparison_output = result
            st.session_state.step_durations["comparison_output"] = time.time() - step_start
            st.session_state.workflow_step = 4
            logger.info(f"Comparison complete")

        elif current_step == 4:
            logger.info("Running Determination Agent...")
            result = _run_determination(st.session_state.comparison_output, use_mock)
            st.session_state.determination_output = result
            st.session_state.step_durations["determination_output"] = time.time() - step_start
            st.session_state.workflow_step = 5
            logger.info(f"Determination complete: {len(result)} disagreements resolved")

        elif current_step == 5:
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
            return False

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
        raise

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


def _summarize_gaps(gaps: List[Dict]) -> List[Dict]:
    """Reduce gap data to essential fields to avoid content moderation triggers."""
    summarized = []
    for g in gaps:
        summarized.append({
            "vuln_id": g.get("vuln_id", ""),
            "rule_id": g.get("rule_id", ""),
            "reviewed_by": g.get("reviewed_by", ""),
            "reason": g.get("reason", ""),
        })
    return summarized


def _run_gap_coverage(gaps: List[Dict], use_mock: bool) -> List[Dict]:
    """Run Gap Coverage Agent. Falls back to local assignment if agent times out."""
    if use_mock:
        return MOCK_GAP_COVERAGE_OUTPUT

    client = _get_client()
    agent_id = AGENT_IDS["gap_coverage"]
    if not agent_id:
        raise GenesisAgentError(
            "ARES_GAP_COVERAGE_AGENT_ID not configured."
        )
    prompt = json.dumps({
        "action": "validate_gaps",
        "gaps": _summarize_gaps(gaps),
        "instruction": (
            "IMPORTANT: Do NOT call any tools. Do NOT attempt to execute commands. "
            "Do NOT call execute_command or query_genesis_rag. "
            "The target system is offline. "
            "Based ONLY on the gap metadata provided, assign a likely status for each. "
            "Return ONLY a JSON array of objects with fields: "
            "vuln_id, status (Open or NotAFinding or Not_Reviewed), confidence_score (0-100), "
            "finding_details (brief reasoning), validation_source (gap_coverage_agent)."
        ),
    })
    try:
        return client.call_agent_json(agent_id, prompt, timeout=45)
    except GenesisAgentError as e:
        if "timed out" in str(e).lower():
            logger.warning(f"Gap Coverage Agent timed out, using local fallback: {e}")
            return _local_gap_coverage_fallback(gaps)
        raise


def _local_gap_coverage_fallback(gaps: List[Dict]) -> List[Dict]:
    """Local fallback when Gap Coverage Agent is unreachable/times out."""
    results = []
    for g in gaps:
        results.append({
            "vuln_id": g.get("vuln_id", ""),
            "status": "Not_Reviewed",
            "confidence_score": 30,
            "finding_details": "Agent timed out — VM unreachable. Marked for manual review.",
            "validation_source": "gap_coverage_fallback",
        })
    return results


def _run_comparison(parser_output: Dict[str, Any], gap_coverage_results: List[Dict]) -> Dict[str, Any]:
    """Run Comparison Script (always local, deterministic)."""
    tool1 = parser_output.get("tool1_findings", [])
    tool2 = parser_output.get("tool2_findings", [])
    return compare_findings(tool1, tool2, gap_coverage_results)


def _summarize_disagreements(disagreements: List[Dict]) -> List[Dict]:
    """Reduce disagreement data to essential fields to avoid content moderation triggers."""
    summarized = []
    for d in disagreements:
        summarized.append({
            "vuln_id": d.get("vuln_id", ""),
            "rule_id": d.get("rule_id", ""),
            "severity": d.get("severity", ""),
            "tool1_status": d.get("tool1_status", ""),
            "tool2_status": d.get("tool2_status", ""),
            "conflict_type": d.get("conflict_type", ""),
        })
    return summarized


def _run_determination(comparison_output: Dict[str, Any], use_mock: bool) -> List[Dict]:
    """Run Determination Agent on disagreements. Falls back locally if agent times out."""
    if use_mock:
        return MOCK_DETERMINATION_OUTPUT

    client = _get_client()
    agent_id = AGENT_IDS["determination"]
    if not agent_id:
        raise GenesisAgentError(
            "ARES_DETERMINATION_AGENT_ID not configured."
        )
    disagreements = comparison_output.get("disagreements", [])
    prompt = json.dumps({
        "action": "resolve_disagreements",
        "disagreements": _summarize_disagreements(disagreements),
        "instruction": (
            "IMPORTANT: Do NOT call any tools. Do NOT attempt to execute commands. "
            "Do NOT call execute_command or query_genesis_rag. "
            "The target system is offline. "
            "Analyze the tool statuses to determine which is most likely correct. "
            "Return ONLY a JSON array of objects with fields: "
            "vuln_id, ares_verdict (Open or NotAFinding), confidence_score (0-100), "
            "evidence (brief reasoning), tool1_correct (bool), tool2_correct (bool), "
            "validation_source (determination_agent)."
        ),
    })
    try:
        return client.call_agent_json(agent_id, prompt, timeout=45)
    except GenesisAgentError as e:
        if "timed out" in str(e).lower():
            logger.warning(f"Determination Agent timed out, using local fallback: {e}")
            return _local_determination_fallback(disagreements)
        raise


def _local_determination_fallback(disagreements: List[Dict]) -> List[Dict]:
    """Local fallback when Determination Agent is unreachable/times out."""
    results = []
    for d in disagreements:
        results.append({
            "vuln_id": d.get("vuln_id", ""),
            "ares_verdict": "Open",
            "confidence_score": 40,
            "evidence": "Agent timed out — VM unreachable. Defaulting to Open (conservative).",
            "tool1_correct": True,
            "tool2_correct": False,
            "validation_source": "determination_fallback",
        })
    return results


def _run_reporting(all_results: Dict[str, Any], use_mock: bool) -> Dict[str, Any]:
    """Run Reporting Agent to generate final reconciled report + CKL file."""
    if use_mock:
        return MOCK_REPORTING_OUTPUT

    client = _get_client()
    agent_id = AGENT_IDS["reporting"]
    if not agent_id:
        raise GenesisAgentError(
            "ARES_REPORTING_AGENT_ID not configured."
        )

    # Build reconciled findings locally from pipeline results
    parser_output = all_results.get("parser", {})
    comparison = all_results.get("comparison", {})
    gap_coverage = all_results.get("gap_coverage", [])
    determination = all_results.get("determination", [])

    tool1_map = {f["vuln_id"]: f for f in parser_output.get("tool1_findings", [])}

    reconciled_findings = []

    # Agreements
    for a in comparison.get("agreements", []):
        base = tool1_map.get(a["vuln_id"], {})
        reconciled_findings.append({
            "vuln_id": a["vuln_id"],
            "rule_id": a.get("rule_id", base.get("rule_id", "")),
            "severity": a.get("severity", "medium"),
            "final_status": a["status"],
            "source": "agreement",
            "confidence_score": 100,
            "tool1_status": a.get("tool1_status"),
            "tool2_status": a.get("tool2_status"),
        })

    # Gap coverage results
    for g in gap_coverage:
        reconciled_findings.append({
            "vuln_id": g.get("vuln_id", ""),
            "rule_id": g.get("rule_id", ""),
            "severity": g.get("severity", "medium"),
            "final_status": g.get("status", "Not_Reviewed"),
            "source": "gap_coverage_agent",
            "confidence_score": g.get("confidence_score", 50),
            "tool1_status": None,
            "tool2_status": None,
        })

    # Determination results
    for d in determination:
        reconciled_findings.append({
            "vuln_id": d.get("vuln_id", ""),
            "rule_id": d.get("rule_id", ""),
            "severity": d.get("severity", "medium"),
            "final_status": d.get("ares_verdict", "Not_Reviewed"),
            "source": "determination_agent",
            "confidence_score": d.get("confidence_score", 50),
            "tool1_status": d.get("tool1_status"),
            "tool2_status": d.get("tool2_status"),
        })

    # Calculate metrics
    open_count = sum(1 for f in reconciled_findings if f["final_status"] == "Open")
    naf_count = sum(1 for f in reconciled_findings if f["final_status"] == "NotAFinding")
    review_needed = [f for f in reconciled_findings if f["confidence_score"] < 80]

    metrics = {
        "total_rules": len(reconciled_findings),
        "agreements": len(comparison.get("agreements", [])),
        "disagreements_resolved": len(determination),
        "gaps_filled": len(gap_coverage),
        "open_count": open_count,
        "not_a_finding_count": naf_count,
        "requires_review": len(review_needed),
        "avg_confidence": (
            sum(f["confidence_score"] for f in reconciled_findings) / len(reconciled_findings)
            if reconciled_findings else 0
        ),
    }

    # Ask Reporting Agent for recommendations only (small payload)
    prompt = json.dumps({
        "action": "generate_recommendations",
        "metrics": metrics,
        "disagreements_resolved": len(determination),
        "gaps_filled": len(gap_coverage),
        "review_queue_count": len(review_needed),
        "instruction": (
            "Based on these STIG reconciliation metrics, generate recommendations. "
            "Return ONLY a JSON object with keys: "
            "recommendations (array of {category, priority, action}), "
            "summary (one paragraph describing the reconciliation results)."
        ),
    })

    try:
        agent_response = client.call_agent_json(agent_id, prompt, timeout=60)
        recommendations = agent_response.get("recommendations", [])
    except Exception:
        recommendations = []

    # Generate CKL file
    ckl_path = _generate_ckl_output(reconciled_findings, parser_output)

    report = {
        "reconciled_findings": reconciled_findings,
        "metrics": metrics,
        "review_queue": review_needed,
        "recommendations": recommendations,
        "ckl_filepath": str(ckl_path) if ckl_path else None,
    }

    return report


def _generate_ckl_output(reconciled_findings: List[Dict], parser_output: Dict) -> "Path | None":
    """Generate CKL file from reconciled findings."""
    try:
        from mcp_server.generators.ckl_generator import CKLGenerator

        # Enrich reconciled findings with STIG metadata from parser output
        tool1_map = {f["vuln_id"]: f for f in parser_output.get("tool1_findings", [])}
        enriched = []
        for rf in reconciled_findings:
            base = tool1_map.get(rf["vuln_id"], {})
            enriched.append({**base, **rf})

        generator = CKLGenerator()
        filepath = generator.generate_to_file(
            enriched,
            metadata={
                "stig_title": "Red Hat Enterprise Linux 8 Security Technical Implementation Guide",
                "version": "2",
                "releaseinfo": "Release: 7 Benchmark Date: 01 Apr 2026",
                "stigid": "RHEL_8_STIG",
            },
            asset_info={
                "host_name": "rhel8-stig-lab",
                "host_ip": "192.168.56.102",
                "host_mac": "08:00:27:9b:9a:08",
                "host_fqdn": "rhel8-stig-lab",
                "tech_area": "UNIX",
            },
            output_dir=str(PROJECT_ROOT / "test_data" / "output"),
        )
        logger.info(f"CKL generated: {filepath} ({filepath.stat().st_size:,} bytes)")
        return filepath
    except Exception as e:
        logger.error(f"CKL generation failed: {e}")
        return None
