# ARES Genesis Agent Prompts

## Overview

This document provides guidance on Genesis agent prompt engineering for ARES. Individual agent prompts are stored in `genesis_agents/*.txt`.

## Agent Prompt Templates

### Available Agents

1. **Parser Agent** (`genesis_agents/parser_agent_prompt.txt`)
2. **Comparison Agent** (`genesis_agents/comparison_agent_prompt.txt`)
3. **Determination Agent** (`genesis_agents/determination_agent_prompt.txt`)
4. **Gap Coverage Agent** (`genesis_agents/gap_coverage_agent_prompt.txt`)
5. **Spot Check Agent** (`genesis_agents/spot_check_agent_prompt.txt`) - OPTIONAL
6. **Reporting Agent** (`genesis_agents/reporting_agent_prompt.txt`)

## Prompt Engineering Best Practices

### Structure

All agent prompts follow this structure:

1. **Identity**: "You are the [Agent Name] for ARES..."
2. **Mission**: Clear one-sentence purpose
3. **Input**: What data the agent receives
4. **Process**: Step-by-step instructions
5. **Tools**: Available functions (MCP tools, CLI executor, RAG)
6. **Output Format**: Expected output structure with examples
7. **Constraints**: What NOT to do
8. **Edge Cases**: How to handle unusual situations
9. **Options**: Configurable parameters (placeholders)

### Key Principles

**Be Specific**: 
- Don't say "analyze findings" - say "for each finding, compare tool1_status to tool2_status"
- Don't say "run validation" - say "execute grep command, interpret exit code and output"

**Show Examples**:
- Include JSON output examples
- Show sample commands
- Demonstrate expected behavior

**Safety First**:
- Explicitly state constraints (READ-ONLY commands)
- Include examples of what NOT to do
- Conservative approach on uncertainty

**Structured Output**:
- Request JSON format (easier to parse)
- Define schema clearly
- Include confidence scores

## Testing Agent Prompts

### Unit Testing

Test each agent individually in Genesis:

1. Create agent with prompt
2. Feed sample input data
3. Verify output matches expected format
4. Check edge case handling

### Integration Testing

Test agent sequencing:

1. Parser → Comparison → Determination
2. Verify data passes correctly between agents
3. Check for token limit issues (summarize if needed)

### Prompt Iteration

Common issues and fixes:

**Issue**: Agent hallucinates data
**Fix**: Add constraint "Do NOT invent data. Only use provided inputs."

**Issue**: Agent skips steps
**Fix**: Number steps explicitly, request confirmation after each

**Issue**: Agent output doesn't parse
**Fix**: Provide explicit JSON schema, use triple backticks for code blocks

**Issue**: Agent too verbose
**Fix**: Add "Be concise. Omit explanatory text." constraint

## Tool-Agnostic Language

### Correct Language (Format-Based)

✅ "Call parse_ckl() for CKL/CKLB files from any tool"
✅ "Scan file 1 and scan file 2" (not "PreSTIGe file" and "evaluate-STIG file")
✅ "Tool 1 verdict" and "Tool 2 verdict" (generic labels)

### Incorrect Language (Tool-Specific)

❌ "Call parse_prestige_ckl() for PreSTIGe output"
❌ "PreSTIGe finding" and "evaluate-STIG finding"
❌ Assuming tool 1 is always PreSTIGe

### Why This Matters

Users may upload:
- PreSTIGe CKL + evaluate-STIG CSV
- PreSTIGe CSV + SCC CKL
- evaluate-STIG CKLB + OpenSCAP CSV
- Any combination

Agents should work with any tool combination without modification.

## Configurable Options

Each agent prompt includes `OPTIONS` section with placeholders:

```
OPTIONS (configurable):
[THRESHOLD_VALUE]: 80  # Adjust based on environment
[ENABLE_FEATURE]: true  # Toggle functionality
[MAX_ITEMS]: 100  # Resource limits
```

These can be adjusted without changing core prompt logic.

## Command Extraction Patterns

### For Determination & Gap Coverage Agents

Common patterns in STIG Check Text:

**Pattern 1**: Direct command
```
Check Text: "Verify with the following command:
# grep PermitRootLogin /etc/ssh/sshd_config"

Extract: grep PermitRootLogin /etc/ssh/sshd_config
```

**Pattern 2**: Descriptive validation
```
Check Text: "Verify the TMOUT variable is set in /etc/profile"

Infer: grep TMOUT /etc/profile
```

**Pattern 3**: Multiple commands
```
Check Text: "Verify... with:
# ls -l /etc/hosts
# cat /etc/hosts"

Extract both: ls -l /etc/hosts && cat /etc/hosts
```

**Pattern 4**: Policy-based (no command)
```
Check Text: "Verify the organization has documented..."

Action: Flag as policy-based, skip CLI validation
```

## Confidence Scoring Guidelines

### Determination & Gap Coverage Agents

**95-100% (Very High)**:
- Clear command output matches expected pattern exactly
- Binary yes/no result (file exists or doesn't)
- Unambiguous interpretation

**80-94% (High)**:
- Output mostly matches, minor variation
- Exit code is decisive
- Well-understood command

**60-79% (Medium)**:
- Multiple interpretations possible
- Ambiguous Check Text
- Complex multi-step validation

**<60% (Low)**:
- Highly uncertain
- Command failed unexpectedly
- Cannot determine from output
- **Action**: Always flag for human review

## Security Considerations

### Command Safety

Agents instructed to ONLY run:
- Read commands: `grep`, `cat`, `less`, `head`, `tail`
- Status checks: `systemctl status`, `ps`, `netstat`
- File queries: `ls`, `stat`, `find`
- Config queries: `getent`, `id`

Never run:
- Write commands: `rm`, `chmod`, `echo >`, `tee`
- State-changing: `systemctl start/stop`, `reboot`
- Dangerous: `dd`, `mkfs`, `shutdown`

### Prompt Safety

Include in every agent that calls CLI executor:

```
CRITICAL SAFETY:
You are running commands on a live system. Be extremely conservative:
- If command looks potentially destructive → DO NOT RUN IT
- If uncertain about safety → Flag for human review
- ONLY run READ-ONLY commands
```

## Prompt Maintenance

### When to Update Prompts

- New STIG version released (adjust command patterns)
- False positives/negatives detected (refine interpretation)
- Performance issues (optimize instructions)
- New tools added (update examples)

### Version Control

Track prompt changes in Git with clear commit messages:

```
git commit -m "determination_agent: Improve SSH config parsing for V-230221"
```

### A/B Testing

When updating prompts:

1. Create variant with `_v2` suffix
2. Test both versions with same data
3. Compare accuracy and confidence
4. Keep better-performing version

## References

- Full agent specifications: `../ARES-PROJECT-CONTEXT.md` Section 7
- Command extraction examples: `../team-design-doc.md`
- Genesis Platform docs: [Genesis documentation URL]
