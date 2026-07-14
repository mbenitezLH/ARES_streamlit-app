# Streamlit UI — Implementation & Integration Guide

**Author:** Matthew Nguyen  
**Branch:** `feature/streamlit-ui`  
**Last Updated:** 2026-07-13  
**Status:** Complete (mock mode) / Ready for live agents (pending tokens)

---

## What This Is

The Streamlit UI is the **orchestration layer and demo interface** for ARES. It replaces Genesis Navigator with a full multi-agent workflow dashboard that:

1. Accepts STIG scan file uploads (CKL or CSV)
2. Runs 6 pipeline steps (4 Genesis agents + 2 local Python scripts)
3. Displays real-time progress with CLI terminal output
4. Presents results with charts, filterable tables, and confidence scores
5. Provides a human review queue for low-confidence findings
6. Exports reconciled findings (CSV, JSON, CKL)

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run in mock/demo mode (no agents needed)
streamlit run ui/streamlit_app.py

# Run with real Genesis agents (requires tokens)
cp .env.example .env
# Edit .env with real values
ARES_USE_MOCK=false streamlit run ui/streamlit_app.py
```

**Demo mode:** Toggle "Demo Mode" in the sidebar → click "Run Demo" on the Upload tab → full pipeline runs with mock data in <1 second.

---

## File Structure

```
ui/
├── streamlit_app.py              — Main entry point (tabs, sidebar, session state)
├── orchestrator_runner.py        — Pipeline orchestration (6 steps, mock/real toggle)
├── mock_data.py                  — Pre-canned agent responses for dev/demo
├── components/
│   ├── upload.py                 — File upload + "Use Sample Data" + demo auto-run
│   ├── progress.py               — Step-by-step execution view with CLI output
│   ├── results.py                — Findings table, filters, expandable details
│   ├── metrics_dashboard.py      — Summary tiles + bar charts
│   ├── review_queue.py           — Human approve/override for low-confidence items
│   └── export.py                 — CSV, JSON, CKL download generation

genesis_integration/
├── agent_client.py               — Genesis API client (chat/completions endpoint)
├── gap_identifier.py             — Python script: finds Not_Reviewed findings
├── comparison_script.py          — Python script: categorizes agreements/disagreements
└── workflow_orchestrator.py      — DEPRECATED (points to orchestrator_runner)

.env.example                      — Template for environment variables
.streamlit/config.toml            — Dark theme + server config
test_data/                        — Sample CKL/CSV files for testing
```

---

## Pipeline Architecture

```
Upload (.ckl / .csv files)
    │
    ▼
┌─────────────────────┐
│  1. Parser Agent     │  ← Genesis agent (or mock)
│     [AGENT]          │     Normalizes scan files to common schema
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  2. Gap Identifier   │  ← Local Python script (always runs)
│     [SCRIPT]         │     Finds all Not_Reviewed findings
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  3. Gap Coverage     │  ← Genesis agent (or mock)
│     [AGENT]          │     Validates gaps via RAG + CLI
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  4. Comparison       │  ← Local Python script (always runs)
│     [SCRIPT]         │     Categorizes agreements vs disagreements
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  5. Determination    │  ← Genesis agent (or mock)
│     [AGENT]          │     Resolves disagreements via RAG + CLI
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  6. Reporting Agent  │  ← Genesis agent (or mock)
│     [AGENT]          │     Generates final report, metrics, review queue
└─────────┬───────────┘
          ▼
Results Tab → Human Review → Export
```

---

## How Mock vs Real Mode Works

The pipeline is controlled by a single environment variable:

| `ARES_USE_MOCK` | Behavior |
|-----------------|----------|
| `true` (default) | Agent steps return pre-canned data from `ui/mock_data.py` |
| `false` | Agent steps call real Genesis agents via `agent_client.py` |

**Python scripts (Gap Identifier + Comparison) always run locally** regardless of mode.

In `orchestrator_runner.py`, each agent function looks like:

```python
def _run_gap_coverage(gaps, use_mock):
    if use_mock:
        return MOCK_GAP_COVERAGE_OUTPUT
    else:
        client = _get_client()
        return client.call_agent_json(AGENT_IDS["gap_coverage"], prompt)
```

---

## Genesis API Integration

### How It Works

The client uses Genesis's **OpenAI-compatible chat/completions endpoint**:

```
POST https://api.ai.us.lmco.com/api/v1/agents/<agent-id>/chat/completions
Authorization: Bearer <GENESIS_TOKEN>
Content-Type: application/json

{
  "stream": false,
  "messages": [{"role": "user", "content": "<JSON payload>"}]
}
```

Response follows OpenAI format: `choices[0].message.content` contains the agent's text output (which we parse as JSON).

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GENESIS_TOKEN` | Yes (for real mode) | Bearer token from Genesis > Tokens page |
| `GENESIS_ORG` | Optional | Organization header (only if using personal token cross-org) |
| `ARES_PARSER_AGENT_ID` | Has default | `d708cb3a-b2a9-49ae-a147-ebe8ad7af17` |
| `ARES_GAP_COVERAGE_AGENT_ID` | Needed | UUID from Genesis Panel |
| `ARES_DETERMINATION_AGENT_ID` | Needed | UUID from Genesis Panel |
| `ARES_REPORTING_AGENT_ID` | Needed | UUID from Genesis Panel |
| `ARES_USE_MOCK` | Optional | `true` (default) or `false` |

### MCP Tool Auto-Approval

If agents use MCP tools (like `execute_command`), the client supports auto-approving them:

```python
client.call_agent_json(
    agent_id,
    prompt,
    auto_approve_tools=["execute_command", "parse_ckl"]
)
```

This sends the `metadata.tool_approval` field documented in the Genesis Agent Catalog docs.

---

## Session State Schema

All pipeline data flows through `st.session_state`:

```python
{
    # Upload
    "uploaded_files": {"tool1_name": str, "tool1_bytes": bytes, ...},
    "workflow_started": bool,
    "workflow_step": int,        # 0-6 (current completed step)
    "workflow_complete": bool,

    # Pipeline outputs (populated as each step completes)
    "parser_output": {"tool1_findings": [...], "tool2_findings": [...]},
    "identified_gaps": [...],
    "gap_coverage_results": [...],
    "comparison_output": {"agreements": [...], "disagreements": [...], "summary": {}},
    "determination_output": [...],
    "final_report": {"reconciled_findings": [...], "metrics": {}, "review_queue": [...]},

    # Human review
    "review_queue": [...],
    "review_decisions": {"V-230221": "approved:Open", "V-230225": "overridden:NotAFinding"},

    # Timing & errors
    "step_durations": {"parser_output": 0.5, ...},
    "pipeline_elapsed": float,
    "pipeline_error": None | {"step": int, "error": str, "type": str},
}
```

---

## Connecting Real Agents (For Roman)

See [MCP_HOOKUP_GUIDE.md](MCP_HOOKUP_GUIDE.md) for the full integration guide, including:
- Which functions to edit
- Required JSON return schemas for each agent
- Status values the UI expects
- Testing instructions

**Short version:** Each agent must return JSON matching the schemas in that guide. The orchestrator sends a JSON prompt (with the input data) and expects a JSON response. If the agent wraps output in markdown code fences, the client strips them automatically.

---

## Key Design Decisions

1. **Tab-based layout** — Single-page app with `st.tabs()`. All tabs render on every Streamlit rerun, so buttons must be in mutually exclusive conditional branches to avoid duplicate element IDs.

2. **Synchronous execution** — Pipeline runs synchronously within the button click handler. No background threads or polling. Progress shows after completion (Streamlit reruns to display results).

3. **Unicode emojis only** — Streamlit's `:emoji_name:` shortcodes don't render reliably in expander headers or complex markdown. We use raw Unicode (🟢, 🟠, ⚪) everywhere.

4. **Measured timing** — The "pipeline completed in X seconds" metric uses actual `time.time()` measurements, not the mock data's hardcoded value.

5. **Human overrides persist to export** — Review decisions are applied when generating CSV/JSON/CKL exports. An override changes `final_status` in the exported data.

---

## Testing

### Manual Demo Test
1. Run `streamlit run ui/streamlit_app.py`
2. Toggle "Demo Mode" ON in sidebar
3. Click "Run Demo" on Upload tab
4. Check Progress tab — all 6 steps should show green with timing
5. Check Results tab — metrics tiles, charts, findings table
6. Check review queue — approve or override the flagged finding
7. Download CSV/JSON/CKL exports

### Pipeline Unit Test (no Streamlit)
```bash
python -c "
import sys; sys.path.insert(0, '.')
from ui.orchestrator_runner import run_pipeline
import streamlit as st

# Simulate session state
st.session_state = type('SS', (dict,), {
    '__getattr__': dict.get,
    '__setattr__': dict.__setitem__
})({
    'uploaded_files': None, 'workflow_started': True, 'workflow_step': 0,
    'workflow_complete': False, 'parser_output': None, 'identified_gaps': None,
    'gap_coverage_results': None, 'comparison_output': None,
    'determination_output': None, 'final_report': None,
    'review_queue': None, 'review_decisions': {}, 'step_durations': {},
    'pipeline_elapsed': 0, 'pipeline_error': None, 'demo_mode': True,
})

result = run_pipeline(use_mock=True)
print(f'OK: {len(result[\"reconciled_findings\"])} findings, {result[\"metrics\"]}')
"
```

---

## What's Left

| Task | Owner | Status |
|------|-------|--------|
| Deploy 4 Genesis agents | Roman | In progress |
| Get GENESIS_TOKEN visible/accessible | Roman/Matthew | Blocked (can't see full token in Panel) |
| Get Gap Coverage / Determination / Reporting agent IDs | Roman | Pending deployment |
| End-to-end test with real agents | Matthew | Blocked on above |
| Record demo video | Matthew | Ready (mock mode works now) |
| POA&M export format (stretch) | Matthew | If Reporting Agent outputs it |

---

## Troubleshooting

| Problem | Cause | Fix |
|---------|-------|-----|
| `StreamlitDuplicateElementId` | Button rendered in both branches of an if/else | Ensure buttons are in mutually exclusive conditional paths |
| Emoji shortcodes showing as text (`:green_circle:`) | Streamlit doesn't render shortcodes in all contexts | Use Unicode directly: `🟢` |
| Progress tab blank after demo | Pipeline ran but no rerun triggered | Pipeline now runs inside button handler; rerun happens after |
| `GenesisAgentError: No GENESIS_TOKEN set` | Missing env var | Copy `.env.example` to `.env` and fill in token |
| Agent returns non-JSON | Agent response wrapped in markdown or explanation text | Client auto-strips ` ```json ` fences; if still failing, adjust agent prompt to return raw JSON |
