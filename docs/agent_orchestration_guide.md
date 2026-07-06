# Agent Orchestration Guide

How to connect ARES agents together and pass data between them.

---

## Architecture Overview

```
Streamlit UI
    ↓ (file upload)
Local Disk (data/input/)
    ↓ (file paths)
Python Orchestrator
    ↓ (Genesis API call)
Parser Agent (with MCP tools)
    ↓ (JSON output)
Python Orchestrator
    ↓ (Genesis API call)
Comparison Agent
    ↓ (JSON output)
Python Orchestrator
    ↓ (continues...)
Determination Agent → Gap Coverage Agent → Reporting Agent
```

**Key Point**: Python orchestrator calls each agent via Genesis API and passes outputs between agents **programmatically**, not via Genesis knowledge base or file uploads.

---

## Parser Agent Output Format

The Parser Agent must return this exact JSON structure:

```json
{
  "findings": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "title": "RHEL 8 must be a vendor-supported release",
      "tool1_result": {
        "status": "NotAFinding",
        "finding_details": "Red Hat Enterprise Linux release 8.4...",
        "comments": null,
        "tool_source": "PreSTIGe"
      },
      "tool2_result": {
        "status": "NotAFinding", 
        "finding_details": "Red Hat Enterprise Linux release 8.4...",
        "comments": "",
        "tool_source": "CSV"
      },
      "has_disagreement": false
    },
    {
      "rule_id": "V-230222",
      "severity": "CAT II",
      "title": "RHEL 8 must enforce password complexity",
      "tool1_result": {
        "status": "Open",
        "finding_details": "minlen = 8 (should be 14)",
        "comments": "Need to update /etc/security/pwquality.conf",
        "tool_source": "PreSTIGe"
      },
      "tool2_result": {
        "status": "NotAFinding",
        "finding_details": "minlen = 14 (compliant)",
        "comments": "",
        "tool_source": "CSV"
      },
      "has_disagreement": true
    }
  ],
  "summary": {
    "total_rules": 366,
    "tool1_name": "PreSTIGe",
    "tool2_name": "evaluate-STIG",
    "agreements": 294,
    "disagreements": 72,
    "tool1_only": 0,
    "tool2_only": 0
  }
}
```

**Required Fields:**
- `findings` - Array of merged findings
- `findings[].rule_id` - STIG rule ID (e.g., V-230221)
- `findings[].severity` - Normalized CAT I/II/III
- `findings[].title` - Rule title
- `findings[].tool1_result` - Complete finding from tool 1
- `findings[].tool2_result` - Complete finding from tool 2
- `findings[].has_disagreement` - Boolean flag
- `summary` - Statistics about the comparison

---

## Python Orchestrator Implementation

### Prerequisites

```bash
# Install Genesis Python client (example - check your org's library)
pip install genesis-client  # or your org's package
```

### Complete Orchestration Example

```python
"""
ARES Workflow Orchestrator

Calls Genesis agents in sequence and passes data between them.
"""

import json
from pathlib import Path
from genesis_client import GenesisClient  # Replace with actual client library


class AresOrchestrator:
    """Orchestrates ARES multi-agent workflow."""
    
    def __init__(self, api_key: str):
        """Initialize with Genesis API key."""
        self.client = GenesisClient(api_key=api_key)
        
        # Agent IDs (get these from Genesis after creating agents)
        self.parser_agent_id = "parser-agent-uuid"
        self.comparison_agent_id = "comparison-agent-uuid"
        self.determination_agent_id = "determination-agent-uuid"
        self.gap_coverage_agent_id = "gap-coverage-agent-uuid"
        self.reporting_agent_id = "reporting-agent-uuid"
    
    def run_full_workflow(
        self,
        tool1_filepath: str,
        tool2_filepath: str
    ) -> dict:
        """
        Run complete ARES workflow.
        
        Args:
            tool1_filepath: Absolute path to first scan file (CKL or CSV)
            tool2_filepath: Absolute path to second scan file (CKL or CSV)
        
        Returns:
            Final report JSON from Reporting Agent
        """
        print("=" * 60)
        print("ARES Workflow Starting")
        print("=" * 60)
        
        # Step 1: Parser Agent
        print("\n[1/5] Calling Parser Agent...")
        parser_output = self.call_parser_agent(tool1_filepath, tool2_filepath)
        print(f"  ✓ Parsed {parser_output['summary']['total_rules']} rules")
        print(f"  ✓ Found {parser_output['summary']['disagreements']} disagreements")
        
        # Step 2: Comparison Agent
        print("\n[2/5] Calling Comparison Agent...")
        comparison_output = self.call_comparison_agent(parser_output)
        print(f"  ✓ Categorized disagreements")
        
        # Step 3: Determination Agent
        print("\n[3/5] Calling Determination Agent...")
        determination_output = self.call_determination_agent(comparison_output)
        print(f"  ✓ Analyzed root causes")
        
        # Step 4: Gap Coverage Agent
        print("\n[4/5] Calling Gap Coverage Agent...")
        gap_output = self.call_gap_coverage_agent(parser_output)
        print(f"  ✓ Identified coverage gaps")
        
        # Step 5: Reporting Agent
        print("\n[5/5] Calling Reporting Agent...")
        final_report = self.call_reporting_agent(
            parser_output,
            comparison_output,
            determination_output,
            gap_output
        )
        print(f"  ✓ Generated final report")
        
        print("\n" + "=" * 60)
        print("ARES Workflow Complete")
        print("=" * 60)
        
        return final_report
    
    def call_parser_agent(
        self,
        filepath_tool1: str,
        filepath_tool2: str
    ) -> dict:
        """
        Call Parser Agent to parse and merge scan files.
        
        Agent uses MCP tools (parse_ckl, parse_csv) internally.
        """
        response = self.client.agents.run(
            agent_id=self.parser_agent_id,
            inputs={
                "filepath_tool1": filepath_tool1,
                "filepath_tool2": filepath_tool2
            },
            # Optional: Set timeout for long-running parsing
            timeout=120  # 2 minutes
        )
        
        # Extract output (format depends on Genesis client)
        output = response.output  # or response['output'] or response.get_output()
        
        # Validate output structure
        assert "findings" in output, "Parser Agent must return 'findings' array"
        assert "summary" in output, "Parser Agent must return 'summary' object"
        
        return output
    
    def call_comparison_agent(self, parser_output: dict) -> dict:
        """
        Call Comparison Agent to categorize disagreements.
        
        Takes Parser Agent output as input.
        """
        # Filter to only disagreements
        disagreements = [
            f for f in parser_output["findings"]
            if f.get("has_disagreement", False)
        ]
        
        response = self.client.agents.run(
            agent_id=self.comparison_agent_id,
            inputs={
                "disagreements": disagreements,
                "summary": parser_output["summary"]
            }
        )
        
        return response.output
    
    def call_determination_agent(self, comparison_output: dict) -> dict:
        """
        Call Determination Agent to analyze root causes.
        
        Takes Comparison Agent output as input.
        """
        response = self.client.agents.run(
            agent_id=self.determination_agent_id,
            inputs={
                "categorized_disagreements": comparison_output
            }
        )
        
        return response.output
    
    def call_gap_coverage_agent(self, parser_output: dict) -> dict:
        """
        Call Gap Coverage Agent to identify missing checks.
        
        Takes Parser Agent output to find gaps.
        """
        response = self.client.agents.run(
            agent_id=self.gap_coverage_agent_id,
            inputs={
                "findings": parser_output["findings"],
                "expected_rule_count": 366  # RHEL 8 STIG has 366 rules
            }
        )
        
        return response.output
    
    def call_reporting_agent(
        self,
        parser_output: dict,
        comparison_output: dict,
        determination_output: dict,
        gap_output: dict
    ) -> dict:
        """
        Call Reporting Agent to generate final report.
        
        Combines all agent outputs into comprehensive report.
        """
        response = self.client.agents.run(
            agent_id=self.reporting_agent_id,
            inputs={
                "parser_results": parser_output,
                "comparison_results": comparison_output,
                "determination_results": determination_output,
                "gap_results": gap_output
            }
        )
        
        return response.output


def main():
    """Example usage."""
    # Get API key from environment or config
    import os
    api_key = os.getenv("GENESIS_API_KEY")
    
    # Initialize orchestrator
    orchestrator = AresOrchestrator(api_key=api_key)
    
    # Define file paths (absolute paths)
    tool1_file = "/data/input/rhel8-prestige-auto.ckl"
    tool2_file = "/data/input/rhel8-evaluatestig-remote-ansible.csv"
    
    # Run workflow
    report = orchestrator.run_full_workflow(tool1_file, tool2_file)
    
    # Save report
    output_file = Path("output/ares_report.json")
    output_file.parent.mkdir(exist_ok=True)
    output_file.write_text(json.dumps(report, indent=2))
    
    print(f"\nReport saved to: {output_file}")


if __name__ == "__main__":
    main()
```

---

## Parser Agent System Prompt (COMPLETE)

```
You are the Parser Agent for ARES (Automated Reconciliation and Evidence for STIGs).

MISSION:
Parse STIG scan outputs from two different tools and merge them into a unified schema for comparison.

INPUTS YOU RECEIVE:
- filepath_tool1: Absolute path to first scan file (CKL or CSV format)
- filepath_tool2: Absolute path to second scan file (CKL or CSV format)

YOUR TOOLS (MCP):
- parse_ckl(filepath: str) → Parses CKL (XML) files, returns JSON with findings array
- parse_csv(filepath: str) → Parses CSV files with classification banners, returns JSON with findings array

YOUR PROCESS:

1. PARSE TOOL 1:
   - Check filepath_tool1 extension:
     * If ends with .ckl → call parse_ckl(filepath=filepath_tool1)
     * If ends with .csv → call parse_csv(filepath=filepath_tool1)
   - Store result as tool1_findings

2. PARSE TOOL 2:
   - Check filepath_tool2 extension:
     * If ends with .ckl → call parse_ckl(filepath=filepath_tool2)
     * If ends with .csv → call parse_csv(filepath=filepath_tool2)
   - Store result as tool2_findings

3. MERGE FINDINGS:
   - Both tools scan the same rules, so merge by rule_id
   - For each unique rule_id:
     * Find corresponding finding in tool1_findings
     * Find corresponding finding in tool2_findings
     * Create merged finding with both results
     * Flag if status values disagree

4. CALCULATE SUMMARY:
   - Total rules scanned
   - Number of agreements (same status)
   - Number of disagreements (different status)
   - Gaps (rules in one tool but not the other)

OUTPUT FORMAT (REQUIRED):
{
  "findings": [
    {
      "rule_id": "V-230221",
      "severity": "CAT I",
      "title": "Rule title from either tool",
      "tool1_result": {
        "status": "NotAFinding",
        "finding_details": "...",
        "comments": "...",
        "tool_source": "PreSTIGe" or "CSV"
      },
      "tool2_result": {
        "status": "Open",
        "finding_details": "...",
        "comments": "...",
        "tool_source": "CSV" or "PreSTIGe"
      },
      "has_disagreement": true
    }
  ],
  "summary": {
    "total_rules": 366,
    "tool1_name": "extracted from tool_source",
    "tool2_name": "extracted from tool_source",
    "agreements": 294,
    "disagreements": 72,
    "tool1_only": 0,
    "tool2_only": 0
  }
}

CRITICAL REQUIREMENTS:
- Return ONLY the JSON structure above, no additional text
- Ensure every finding has rule_id, severity, title, tool1_result, tool2_result
- Set has_disagreement=true if tool1_result.status != tool2_result.status
- Summary must include accurate counts
```

---

## Testing the Orchestrator

### Unit Test the Orchestrator

```python
# tests/test_orchestrator.py
def test_parser_agent_mock():
    """Test parser agent call with mocked Genesis client."""
    # Mock the Genesis client
    mock_response = {
        "findings": [...],
        "summary": {...}
    }
    
    # Test orchestrator handles response correctly
    pass

def test_full_workflow_integration():
    """Integration test with real Genesis agents."""
    # Requires actual Genesis credentials
    # Should be run manually, not in CI/CD
    pass
```

### Manual End-to-End Test

1. **Create Parser Agent in Genesis** with MCP server and system prompt
2. **Test Parser Agent directly** via Genesis UI with file paths
3. **Verify output format** matches specification above
4. **Then test orchestrator** Python script
5. **Then create other agents** and test full workflow

---

## Troubleshooting Data Flow

### Parser Agent Not Calling MCP Tools

**Check:**
- MCP server added to agent in Genesis?
- Agent system prompt instructs to call tools?
- File paths are absolute and exist?

**Debug:**
- Call parse_ckl directly in Genesis UI to test
- Check Genesis logs for tool call errors

### Agent Output Format Wrong

**Check:**
- Agent returning JSON or plain text?
- All required fields present?
- Nested structure correct?

**Debug:**
- Test agent manually in Genesis UI
- Print response.output to inspect structure
- Add validation in orchestrator

### Orchestrator Can't Pass Data

**Check:**
- Genesis client library syntax correct?
- Input parameter names match agent expectations?
- JSON serialization working?

**Debug:**
- Print inputs before each agent call
- Print agent responses
- Test each agent individually first

---

## Summary

**Data Flow:**
1. Streamlit → Saves files to disk
2. Orchestrator → Calls Parser Agent with file paths
3. Parser Agent → Uses MCP tools (parse_ckl, parse_csv)
4. MCP Server → Returns findings JSON to Parser Agent
5. Parser Agent → Merges and returns to orchestrator
6. Orchestrator → Passes JSON to next agent
7. Repeat for all agents

**Key Points:**
- Agents communicate via **Genesis API** (orchestrator calls them)
- Data passed as **JSON in API calls** (not files or knowledge base)
- Parser Agent output **must match exact format** for downstream agents
- MCP tools return findings array, Parser Agent merges them
