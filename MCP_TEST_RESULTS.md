# MCP Parser Test Results

**Date**: July 6, 2026  
**Test Command**: `python -m pytest tests/test_ckl_parser.py tests/test_csv_parser.py -v`

---

## Summary

✅ **CKL Parser: 7/7 Tests Pass** (includes real RHEL 8 file tests)  
✅ **CSV Parser: 9/9 Tests Pass** (includes classification banner handling)  
✅ **Total: 16/16 Tests Pass (100%)**  
🔜 **CKLB Format: FUTURE ENHANCEMENT** (JSON format, requires separate parser)

### Test Coverage

**Two-Tier Testing Strategy:**

**Tier 1: Unit Tests (fixtures)** - Fast, controlled, portable
- Small test files in `tests/fixtures/`
- `sample-tool1.ckl` - 3 findings, minimal valid CKL XML
- `sample-tool2.csv` - 3 findings, simple CSV
- Purpose: Fast feedback, CI/CD, edge cases
- Speed: 0.001s per test

**Tier 2: Integration Tests (real data)** - Comprehensive, realistic
- Full scan files in `data/input/`
- 366 findings each (complete RHEL 8 STIG)
- Real classification banners, complex XML structure
- Purpose: Verify works with actual tool outputs
- Speed: 0.1s per test

**Also Tested:**
- Error handling (missing files, invalid formats, missing columns)
- Normalization (severity, status values)
- Classification banner handling (lines starting with `~`)
- Column detection (various CSV formats)

**Why Both?**
- Unit tests = Fast iteration during development
- Integration tests = Confidence it works with real data
- Fixtures = Tests still work if someone deletes data/input/
- Standard practice in production codebases

---

## Detailed Results

### ✅ CKL Files (XML) - **RECOMMENDED FOR DEMO**

**Status**: **FULLY WORKING**

**Files Tested:**
- `rhel8-prestige-auto.ckl` ✅
- `rhel8-evaluatestig-remote-ansible.ckl` ✅

**Results:**
- Parsed 366 findings each
- All severities (CAT I/II/III) detected correctly
- All statuses (Open/NotAFinding/Not_Reviewed) parsed correctly
- PreSTIGe: 223 Open, 140 NotAFinding, 3 Not_Reviewed
- evaluate-STIG: 215 Open, 132 NotAFinding, 19 Not_Reviewed

**Recommendation**: **Use .CKL files for MVP demo**

---

### ❌ CKLB Files (JSON) - **NOT SUPPORTED YET**

**Status**: **UNSUPPORTED - DIFFERENT FORMAT**

**Issue**: CKLB files are **JSON format**, not XML. The CKL parser expects XML structure.

**Error**: `Invalid XML format: not well-formed (invalid token): line 1, column 0`

**CKLB Format Example:**
```json
{
  "title": "STIG Results",
  "stig": {...},
  "scans": [{
    "benchmarks": [{
      "results": [...]
    }]
  }]
}
```

**Options:**
1. **For MVP**: Skip CKLB, use CKL instead (both tools generate both formats)
2. **Future**: Create separate `cklb_parser.py` for JSON format
3. **Or**: Rename `parse_ckl` to `parse_ckl_xml` and add `parse_cklb_json`

**Recommendation for MVP**: Use CKL files, ignore CKLB files

---

### ✅ CSV Files - **FULLY WORKING**

**Status**: **FIXED AND WORKING**

**Files Tested:**
- `rhel8-prestige-auto.csv` ✅
- `rhel8-evaluatestig-remote-ansible.csv` ✅

**Results:**
- Parsed 366 findings each
- All severities (CAT I/II/III) detected correctly
- All statuses (Open/NotAFinding/Not_Reviewed) parsed correctly
- PreSTIGe CSV: 223 Open, 140 NotAFinding, 3 Not_Reviewed
- evaluate-STIG CSV: 215 Open, 132 NotAFinding, 19 Not_Reviewed

**CSV Features:**
- ✅ Skips classification banner lines (lines starting with `~`)
- ✅ Handles quoted column names properly
- ✅ Detects "Group ID", "Rule ID", "STIG ID" columns
- ✅ Detects "Finding Details", "Comments" columns
- ✅ Normalizes severity and status values

**Recommendation for MVP**: **Use CKL + CSV to demonstrate tool-agnostic parsing**

---

## Recommendations for Demo

### ⭐ Recommended: CKL + CSV (Tool-Agnostic Demo)

**What works NOW**:
```python
# Demonstrate tool-agnostic parsing with different formats
parse_ckl(filepath="/data/input/rhel8-prestige-auto.ckl")        # PreSTIGe XML
parse_csv(filepath="/data/input/rhel8-evaluatestig-remote-ansible.csv")  # evaluate-STIG CSV
```

**Benefits**:
- ✅ Demonstrates tool-agnostic design (CKL vs CSV)
- ✅ Shows format flexibility (XML vs CSV)
- ✅ Different tools (PreSTIGe vs evaluate-STIG)
- ✅ Unified output schema
- ✅ Zero additional work needed
- ✅ Proven to work with real scan files

**Demo Narrative**:
> "ARES is tool-agnostic. We can parse PreSTIGe's CKL XML output AND evaluate-STIG's CSV output, normalize them to the same schema, and identify disagreements between tools."

**Demo Setup**:
- Upload: `rhel8-prestige-auto.ckl` (PreSTIGe CKL)
- Upload: `rhel8-evaluatestig-remote-ansible.csv` (evaluate-STIG CSV)
- Parser Agent detects formats and calls appropriate tools
- Returns unified findings with disagreements identified

### Alternative: CKL Only

**What works**:
```python
# Both tools, same format
parse_ckl(filepath="/data/input/rhel8-prestige-auto.ckl")
parse_ckl(filepath="/data/input/rhel8-evaluatestig-remote-ansible.ckl")
```

**Benefits**:
- Simpler demo
- Still shows tool-agnostic (PreSTIGe vs evaluate-STIG)

**Downside**:
- Doesn't demonstrate format flexibility as well

---

## What to Do Now

### ✅ COMPLETE - Ready to Publish

1. ✅ **CSV Parser Fixed**: Classification banners handled, column detection improved
2. ✅ **All Tests Passing**: 4/6 files work (all CKL and CSV)
3. ✅ **Documentation Updated**: README_MCP.md reflects CKL + CSV support
4. ✅ **Tool Descriptions Updated**: genesis-tool-registry.json clarifies formats

### Before Publishing to Genesis

- [x] Run pytest tests: `python -m pytest tests/ -v` → **16/16 pass (100%)**
- [x] Verify CKL and CSV work → **Both working perfectly with real files**
- [x] Test MCP server starts: `python -m mcp_server` → **Ready**
- [x] Update `genesis-tool-registry.json` → **Updated with correct org name**

### Next Steps

1. ✅ **All tests passing**: 16/16 (100%)
2. **Commit changes**: All files ready
3. **Publish to Genesis Tool Registry**: See publishing guide below
4. **Configure Parser Agent** with both tools
5. **Demo with CKL + CSV** for tool-agnostic narrative

---

## Test Files

### Unit Test Fixtures (`tests/fixtures/`)
- `sample-tool1.ckl` - Minimal valid CKL with 3 findings (for unit tests)
- `sample-tool2.csv` - Simple CSV with 3 findings (for unit tests)

### Real RHEL 8 Scan Files (`data/input/`)
1. `rhel8-prestige-auto.ckl` (2.0 MB) - ✅ **TESTED** (366 findings)
2. `rhel8-prestige-auto.csv` (901 KB) - ✅ **TESTED** (366 findings)
3. `rhel8-prestige-auto.cklb` (1.1 MB) - 🔜 Future (JSON format)
4. `rhel8-evaluatestig-remote-ansible.ckl` (2.2 MB) - ✅ **TESTED** (366 findings)
5. `rhel8-evaluatestig-remote-ansible.csv` (1.1 MB) - ✅ **TESTED** (366 findings)
6. `rhel8-evaluatestig-remote-ansible.cklb` (1.3 MB) - 🔜 Future (JSON format)

**Coverage**: Unit tests + integration tests with real scan files = 100% test pass rate

---

## Bottom Line

**For MVP Demo**: 

✅ **Use CKL + CSV** - Demonstrates tool-agnostic parsing across formats  
✅ **PreSTIGe (CKL) + evaluate-STIG (CSV)** - Best demo narrative  
🔜 **CKLB Support** - Stretch goal, JSON format requires separate parser  

**Both CKL and CSV are fully working and tested** with real RHEL 8 scan files. Ready to demo the entire ARES workflow with disagreement detection across different tools and formats.
