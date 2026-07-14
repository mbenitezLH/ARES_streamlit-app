# MCP-to-Streamlit Integration Guide

**For:** Roman (backend/MCP)  
**From:** Frontend (Streamlit UI)  
**Goal:** Replace mock agent responses with real Genesis MCP calls

---

## Architecture Overview

```
Upload Tab -> [Parser Agent] -> Gap Identifier (script) -> [Gap Coverage Agent]
           -> Comparison Script -> [Determination Agent] -> [Reporting Agent] -> Results Tab
```

- **Brackets `[...]`** = Genesis agents via MCP (your code)
- **No brackets** = local Python scripts (already done, never touch MCP)

The UI runs everything through `ui/orchestrator_runner.py`. Each agent has a function with a `use_mock` flag:
- `use_mock=True` → returns canned data from `ui/mock_data.py` (current demo mode)
- `use_mock=False` → calls your real agent (you fill this in)

---

## What You Need To Do

Edit **one file**: `ui/orchestrator_runner.py`

There are 4 functions with `# TODO: Call real Genesis...` — replace each `raise NotImplementedError(...)` with your actual API call.

### Function 1: `_run_parser` (line ~183)

```python
def _run_parser(use_mock: bool) -> Dict[str, Any]:
    # ...
    else:
        # YOUR CODE HERE: Call Parser Agent via Genesis API
        # Input: st.session_state.uploaded_files has tool1_bytes and tool2_bytes
        # Return: dict matching schema below
        raise NotImplementedError("Real Parser Agent integration not yet implemented")
```

### Function 2: `_run_gap_coverage` (line ~199)

```python
def _run_gap_coverage(gaps: List[Dict], use_mock: bool) -> List[Dict]:
    # ...
    else:
        # YOUR CODE HERE: Call Gap Coverage Agent
        # Input: `gaps` — list of Not_Reviewed findings to validate
        # Return: list of validated findings (schema below)
        raise NotImplementedError(...)
```

### Function 3: `_run_determination` (line ~214)

```python
def _run_determination(comparison_output: Dict[str, Any], use_mock: bool) -> List[Dict]:
    # ...
    else:
        # YOUR CODE HERE: Call Determination Agent
        # Input: `comparison_output["disagreements"]` — list of conflicting findings
        # Return: list of resolved findings (schema below)
        raise NotImplementedError(...)
```

### Function 4: `_run_reporting` (line ~225)

```python
def _run_reporting(all_results: Dict[str, Any], use_mock: bool) -> Dict[str, Any]:
    # ...
    else:
        # YOUR CODE HERE: Call Reporting Agent
        # Input: `all_results` dict with keys: parser, gap_identifier, gap_coverage, comparison, determination
        # Return: full report dict (schema below)
        raise NotImplementedError(...)
```

---

## Required Return Schemas

These are the exact shapes the UI reads. Your agents MUST return data matching these keys. Extra keys are fine (ignored), but missing keys will break the display.

### Parser Agent Return Schema

```json
{
  "tool1_findings": [
    {
      "vuln_id": "V-230221",
      "rule_id": "SV-230221r627750_rule",
      "severity": "high",
      "status": "Open",
      "finding_details": "Description of finding...",
      "comments": "",
      "stig_title": "RHEL 8 must..."
    }
  ],
  "tool2_findings": [
    // Same shape as tool1_findings
  ],
  "metadata": {
    "source_tools": {
      "tool1": {"name": "PreSTIGe", "file": "scan1.ckl"},
      "tool2": {"name": "evaluate-STIG", "file": "scan2.csv"}
    }
  }
}
```

**Reference file:** `mcp_server/example_parser_output.json` (this is a real example you already have)

### Gap Coverage Agent Return Schema

```json
[
  {
    "vuln_id": "V-230225",
    "rule_id": "SV-230225r627750_rule",
    "severity": "high",
    "status": "NotAFinding",
    "finding_details": "Symlink protection enabled. fs.protected_symlinks = 1",
    "confidence_score": 92,
    "validation_source": "gap_coverage_agent",
    "commands_executed": [
      "sysctl fs.protected_symlinks",
      "cat /proc/sys/fs/protected_symlinks"
    ],
    "command_outputs": [
      "fs.protected_symlinks = 1",
      "1"
    ]
  }
]
```

**Key fields the UI renders:**
- `vuln_id` — displayed as header
- `status` — the verdict (Open / NotAFinding / Not_Applicable)
- `confidence_score` — integer 0-100
- `commands_executed` — list of shell commands (rendered in terminal view)
- `command_outputs` — list of outputs, same order as commands_executed

### Determination Agent Return Schema

```json
[
  {
    "vuln_id": "V-230221",
    "rule_id": "SV-230221r627750_rule",
    "severity": "high",
    "tool1_status": "Open",
    "tool2_status": "NotAFinding",
    "ares_verdict": "Open",
    "confidence_score": 88,
    "evidence": "yum check-update shows 3 security patches pending.",
    "tool1_correct": true,
    "tool2_correct": false,
    "tool2_error_type": "false_negative",
    "validation_source": "determination_agent",
    "commands_executed": [
      "yum check-update --security",
      "rpm -qa --last | head -5"
    ],
    "command_outputs": [
      "kernel-4.18.0-553.el8_10.x86_64   updates\n...",
      "gpg-pubkey-fd431d51-4ae0493b   Wed 22 May 2026\n..."
    ]
  }
]
```

**Key fields:**
- `ares_verdict` — the final call (NOT `status`, use `ares_verdict`)
- `confidence_score` — if < 90% for CAT I or < 80% for others, item goes to human review queue
- `commands_executed` / `command_outputs` — same as Gap Coverage, renders in terminal

### Reporting Agent Return Schema

```json
{
  "reconciled_findings": [
    {
      "vuln_id": "V-230221",
      "rule_id": "SV-230221r627750_rule",
      "severity": "high",
      "final_status": "Open",
      "source": "determination_agent",
      "confidence_score": 88,
      "tool1_status": "Open",
      "tool2_status": "NotAFinding"
    }
  ],
  "metrics": {
    "total_rules": 6,
    "agreements": 3,
    "disagreements_resolved": 1,
    "gaps_filled": 2,
    "open_count": 3,
    "not_a_finding_count": 3,
    "requires_review": 1,
    "avg_confidence": 93.2
  },
  "review_queue": [
    {
      "vuln_id": "V-230221",
      "rule_id": "SV-230221r627750_rule",
      "severity": "high",
      "ares_verdict": "Open",
      "confidence_score": 88,
      "tool1_status": "Open",
      "tool2_status": "NotAFinding",
      "evidence": "Human-readable evidence string",
      "reason": "CAT I finding with confidence < 90% requires human review"
    }
  ],
  "recommendations": [
    {
      "vuln_id": "V-230221",
      "severity": "high",
      "recommendation": "Apply pending security patches: yum update --security",
      "effort": "Low"
    }
  ]
}
```

**Key fields:**
- `reconciled_findings[].final_status` — the rendered verdict in the table
- `reconciled_findings[].source` — displayed in "Finding Sources" chart (use: `"agreement"`, `"gap_coverage_agent"`, `"determination_agent"`)
- `review_queue` — only items needing human review (low confidence)
- `metrics` — drives the 5 summary tiles at the top of Results tab

---

## Status Values (Use These Exactly)

The UI normalizes status strings, but for cleanest rendering use these canonical values:

| Status | Meaning |
|--------|---------|
| `"Open"` | Finding is a vulnerability |
| `"NotAFinding"` | System is compliant |
| `"Not_Applicable"` | Rule doesn't apply |
| `"Not_Reviewed"` | Not yet assessed |

---

## How To Test Integration

### Step 1: Quick Swap Test

Replace one mock at a time. For example, to test Gap Coverage:

```python
# In ui/orchestrator_runner.py, _run_gap_coverage:
def _run_gap_coverage(gaps: List[Dict], use_mock: bool) -> List[Dict]:
    if use_mock:
        return MOCK_GAP_COVERAGE_OUTPUT
    else:
        # Your real call here
        from genesis_integration.your_module import call_gap_coverage_agent
        return call_gap_coverage_agent(gaps)
```

### Step 2: Toggle Mock Off

In `ui/orchestrator_runner.py` the pipeline is called with `run_pipeline(use_mock=True)`. To go live:

1. Open `ui/components/upload.py` line 107 — change `use_mock=True` to `use_mock=False`
2. Open `ui/components/progress.py` line 218 — change `use_mock=True` to `use_mock=False`

Or add an environment variable:
```python
import os
use_mock = os.environ.get("ARES_USE_MOCK", "true").lower() == "true"
run_pipeline(use_mock=use_mock)
```

Then run with: `ARES_USE_MOCK=false streamlit run ui/streamlit_app.py`

### Step 3: Verify in UI

1. Run the app: `streamlit run ui/streamlit_app.py`
2. Toggle Demo Mode OFF
3. Click "Use Sample Data" (loads parser output, skips Parser Agent)
4. Click "Run Pipeline" on the Progress tab
5. Check: all 6 steps show green, Results tab has data, CLI commands visible

---

## What You DON'T Need To Touch

| Component | Why |
|-----------|-----|
| `genesis_integration/gap_identifier.py` | Local Python script, already works |
| `genesis_integration/comparison_script.py` | Local Python script, already works |
| `ui/components/*.py` | UI rendering — reads from session state |
| `ui/mock_data.py` | Only used when `use_mock=True` |
| `.streamlit/config.toml` | Theme/server config |

---

## Pipeline Data Flow (What Feeds Into What)

```
Parser Agent output
    ├── tool1_findings ──┐
    └── tool2_findings ──┼── Gap Identifier (script) ── gaps list
                         │                                  │
                         │                    Gap Coverage Agent ── validated gaps
                         │                                  │
                         ├──────────────────────────────────┼── Comparison Script ── agreements + disagreements
                         │                                                              │
                         │                                          Determination Agent ── resolved disagreements
                         │                                                              │
                         └──────────────────────────────────────── Reporting Agent ──── final report
```

Each agent only needs its direct inputs — the orchestrator handles the wiring.

---

## Questions?

If your agent returns a different structure, we have two options:
1. You adjust your agent's output format to match the schemas above
2. I add a transform layer in the orchestrator to map your format → UI format

Option 1 is cleaner. The schemas above are based on what we agreed in the team design doc.
