# ARES System Architecture

[TODO: Add architecture diagram]

## Component Overview

See `../ARES-PROJECT-CONTEXT.md` Section 6 for complete details.

### Key Components

**Genesis AI Agents (4 total - MVP)**:
- **Parser Agent**: Normalizes scan outputs to common schema via MCP tools
- **Gap Coverage Agent**: Validates ALL Not_Reviewed findings via CLI (one tool OR both tools)
- **Determination Agent**: Resolves ALL disagreements via CLI validation (Tool1 vs Tool2 vs Gap Coverage)
- **Reporting Agent**: Generates comprehensive reports (CKL, metrics, POA&M, recommendations, root cause analysis)

**Python Scripts (2 total - MVP)**:
- **Gap Identifier**: Deterministic script identifies ALL Not_Reviewed findings
- **Comparison**: Deterministic script categorizes agreements and disagreements

**Python Execution Framework**:
- **MCP Server**: Format-based parsers (CKL, CSV) - tool-agnostic, NO CKLB in MVP
- **CLI Executor**: Fabric SSH client for autonomous command execution
- **Streamlit UI**: Workflow orchestration and human review interface
- **Audit Logger**: Records all command executions
- **Security Validator**: Command safety validation

**External Systems**:
- **Genesis RAG**: RHEL 8 STIG XML semantic search
- **Target System**: rhel8-stig-lab (10.0.2.15) - SSH access for validation

## Data Flow

[TODO: Add data flow diagram]

### Workflow

1. **Upload**: User uploads scan files (CKL or CSV format only, NO CKLB in MVP)
2. **Parse**: Parser Agent calls MCP tools (parse_ckl or parse_csv) to normalize findings
3. **Identify Gaps**: Gap Identifier script (Python) identifies ALL Not_Reviewed findings
4. **Validate Gaps**: Gap Coverage Agent validates gaps via RAG + CLI
5. **Compare**: Comparison script (Python) categorizes agreements and disagreements
6. **Resolve Disagreements**: Determination Agent resolves all conflicts via RAG + CLI
7. **Report**: Reporting Agent generates CKL, metrics, POA&M, recommendations, root cause analysis
8. **Review**: Human reviews low-confidence findings (<80%), approves/overrides verdicts

## Integration Points

[TODO: Document integration details]

### Genesis ↔ MCP Server
- Protocol: MCP (Model Context Protocol)
- Tools exposed (MVP): `parse_ckl()`, `parse_csv()`
- Tools planned: `execute_command()`, `generate_ckl()`
- Data format: JSON (Finding schema)
- NO CKLB parser in MVP

### Genesis ↔ CLI Executor
- Protocol: Genesis API function calling
- Function: `execute_command(command, rule_id, use_sudo)`
- Returns: Output, exit code, duration

### Python ↔ Genesis
- Genesis Integration Client wraps Genesis API
- Workflow Orchestrator sequences agents
- Polls for completion, retrieves outputs

### Streamlit ↔ All Components
- File upload → Local storage
- Workflow trigger → Genesis Integration Client
- Progress updates → Genesis API status polling
- Results display → Compiled agent outputs

## Deployment Architecture

[TODO: Add deployment diagram]

### Local Development Setup
```
Developer Workstation
├── Streamlit UI (localhost:8501)
├── MCP Server (localhost:8000)
├── Genesis Integration Client
└── SSH connection → rhel8-stig-lab VM (10.0.2.15)

Genesis Platform (cloud)
├── 6 AI Agents
├── RAG Vector DB (RHEL 8 STIG XML)
└── API endpoints
```

### Security Zones
- **Trusted**: Developer workstation, Genesis platform
- **DMZ**: SSH connection (read-only access)
- **Target**: rhel8-stig-lab (validation target)

## Tool-Agnostic Design

### Format-Based Parser Architecture

Parsers are organized by **file format**, not by tool:

- `parse_ckl()`: Handles CKL XML from ANY tool (PreSTIGe, evaluate-STIG, SCC, STIG Viewer)
- `parse_csv()`: Handles CSV from ANY tool

**MVP supports CKL and CSV only. CKLB is a future enhancement.**

### Adding New Tools

To support a new STIG scanner:

1. If it outputs CKL or CSV → No changes needed, use existing parsers
2. If it outputs new format (e.g., JSON, CKLB) → Add new parser module
3. Update MCP server to expose new parser as tool
4. Zero changes to Genesis agents or core logic

**Future Format Support (Post-MVP):**
- CKLB (binary CKL format)
- Nessus .nessus XML
- OpenSCAP XML
- JSON formats from custom scanners

## Performance Considerations

### Expected Timings

For RHEL 8 (366 rules):
- **Parsing**: < 10 seconds (both files)
- **Comparison**: < 5 seconds
- **Determination**: 5-10 minutes (72 disagreements × ~5 sec/command)
- **Gap Coverage**: 3-5 minutes (46 gaps × ~4 sec/command)
- **Reporting**: < 30 seconds
- **Total**: < 20 minutes (vs 3-4 hours manual)

### Optimization Opportunities

- Parallel CLI execution (batch commands)
- Caching command results (same command for multiple rules)
- Incremental processing (don't re-validate agreements)

## Scalability

### Current Limitations

- Single-threaded CLI execution
- One system at a time
- Manual workflow triggering

### Future Enhancements (Post-MVP)

**Format Support:**
- CKLB parser (binary CKL format)
- Additional scanner formats (Nessus, OpenSCAP, custom JSON)

**Agent Features:**
- Spot Check Agent: Triple-validates CAT I findings
- Fixing Agent: Generates remediation scripts
- Compliance Tracking Agent: Tracks findings over time

**Platform Features:**
- Multi-system parallel processing
- Distributed CLI execution
- Automated scheduling
- Fleet intelligence (learn from previous validations)
- Windows STIG support
- Other OS/software support

## References

- Complete architecture: `../ARES-PROJECT-CONTEXT.md` Section 6
- Component specifications: `../ARES-PROJECT-CONTEXT.md` Sections 7-8
- Technology decisions: `../ARES-PROJECT-CONTEXT.md` Section 10
