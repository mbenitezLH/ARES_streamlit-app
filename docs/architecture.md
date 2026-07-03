# ARES System Architecture

[TODO: Add architecture diagram]

## Component Overview

See `../ARES-PROJECT-CONTEXT.md` Section 6 for complete details.

### Key Components

**Genesis AI Agents (6 total)**:
- **Parser Agent**: Normalizes scan outputs to common schema
- **Comparison Agent**: Categorizes findings (agreements, disagreements, gaps)
- **Determination Agent**: Resolves disagreements via CLI validation
- **Gap Coverage Agent**: Fills Not_Reviewed gaps via CLI validation
- **Spot Check Agent** (optional): Triple-validates CAT I findings
- **Reporting Agent**: Compiles results and generates CKL/CSV output

**Python Execution Framework**:
- **MCP Server**: Format-based parsers (CKL/CKLB, CSV) - tool-agnostic
- **CLI Executor**: Fabric SSH client for autonomous command execution
- **Streamlit UI**: Workflow orchestration and human review interface
- **Audit Logger**: Records all command executions
- **Security Validator**: Command safety validation

**External Systems**:
- **Genesis RAG**: RHEL 8 STIG XML semantic search
- **Target System**: rhel8-stig-lab (10.0.2.15) - SSH access for validation

## Data Flow

[TODO: Add data flow diagram]

### 8-Step Workflow

Reference: ARES-PROJECT-CONTEXT.md Section 6 has complete data flow

1. **Upload**: User uploads scan files (any format: CKL, CKLB, CSV)
2. **Parse**: Parser Agent calls MCP tools to normalize findings
3. **Compare**: Comparison Agent categorizes by agreement/disagreement/gap
4. **Determine**: Determination Agent resolves disagreements via SSH validation
5. **Fill Gaps**: Gap Coverage Agent validates Not_Reviewed items
6. **Spot Check** (optional): Validates high-risk findings
7. **Report**: Reporting Agent compiles results, generates CKL/CSV
8. **Review**: Human reviews flagged items, approves/overrides verdicts

## Integration Points

[TODO: Document integration details]

### Genesis ↔ MCP Server
- Protocol: MCP (Model Context Protocol)
- Tools exposed: `parse_ckl()`, `parse_csv()`
- Data format: JSON (Finding schema)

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

- `parse_ckl()`: Handles CKL/CKLB XML from ANY tool (PreSTIGe, evaluate-STIG, SCC, STIG Viewer)
- `parse_csv()`: Handles CSV from ANY tool

Both PreSTIGe and evaluate-STIG can generate all three formats. User chooses which format to use from each tool.

### Adding New Tools

To support a new STIG scanner:

1. If it outputs CKL/CKLB/CSV → No changes needed, use existing parsers
2. If it outputs new format (e.g., JSON) → Add new parser module
3. Update MCP server to expose new parser as tool
4. Zero changes to Genesis agents or core logic

Example: Adding Nessus .nessus format:
1. Create `mcp_server/parsers/nessus_parser.py`
2. Implement `parse()` method returning `List[Finding]`
3. Add `parse_nessus()` tool to MCP server
4. Done - agents can now use it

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

### Future Enhancements

- Multi-system parallel processing
- Distributed CLI execution
- Automated scheduling
- Fleet intelligence (learn from previous validations)

## References

- Complete architecture: `../ARES-PROJECT-CONTEXT.md` Section 6
- Component specifications: `../ARES-PROJECT-CONTEXT.md` Sections 7-8
- Technology decisions: `../ARES-PROJECT-CONTEXT.md` Section 10
