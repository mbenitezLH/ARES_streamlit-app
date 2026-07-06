"""
pytest configuration and fixtures for ARES tests.
"""

import pytest
from pathlib import Path


@pytest.fixture
def test_data_dir():
    """Path to test fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_ckl_file(test_data_dir):
    """Path to sample CKL (XML) file for testing."""
    return test_data_dir / "sample-tool1.ckl"


@pytest.fixture
def sample_csv_file(test_data_dir):
    """Path to sample CSV file."""
    return test_data_dir / "sample-tool2.csv"


@pytest.fixture
def real_data_dir():
    """Path to real RHEL 8 scan files."""
    return Path(__file__).parent.parent / "data" / "input"


@pytest.fixture
def prestige_ckl_file(real_data_dir):
    """Path to real PreSTIGe CKL file."""
    return real_data_dir / "rhel8-prestige-auto.ckl"


@pytest.fixture
def prestige_csv_file(real_data_dir):
    """Path to real PreSTIGe CSV file."""
    return real_data_dir / "rhel8-prestige-auto.csv"


@pytest.fixture
def evaluatestig_ckl_file(real_data_dir):
    """Path to real evaluate-STIG CKL file."""
    return real_data_dir / "rhel8-evaluatestig-remote-ansible.ckl"


@pytest.fixture
def evaluatestig_csv_file(real_data_dir):
    """Path to real evaluate-STIG CSV file."""
    return real_data_dir / "rhel8-evaluatestig-remote-ansible.csv"


@pytest.fixture
def sample_findings():
    """Sample normalized findings for testing."""
    from mcp_server.schemas.finding_schema import Finding
    
    return [
        Finding(
            rule_id="V-230221",
            severity="CAT I",
            title="RHEL 8 must prevent direct root login",
            status="Open",
            finding_details="PermitRootLogin is set to yes",
            comments=None,
            tool_source="TestTool",
            raw_data={}
        ),
        Finding(
            rule_id="V-230222",
            severity="CAT II",
            title="RHEL 8 must enforce password complexity",
            status="NotAFinding",
            finding_details="Password complexity is configured",
            comments=None,
            tool_source="TestTool",
            raw_data={}
        ),
        Finding(
            rule_id="V-230223",
            severity="CAT III",
            title="RHEL 8 must configure session timeout",
            status="Not_Reviewed",
            finding_details=None,
            comments=None,
            tool_source="TestTool",
            raw_data={}
        )
    ]
