"""
Normalized Finding schema for ARES.

All parsers must output findings in this format.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal
from datetime import datetime


class Finding(BaseModel):
    """Normalized STIG finding across all tools."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "rule_id": "V-230221",
                "severity": "CAT I",
                "title": "RHEL 8 must prevent direct root login",
                "status": "Open",
                "finding_details": "PermitRootLogin is set to yes",
                "comments": None,
                "tool_source": "PreSTIGe",
                "raw_data": {}
            }
        }
    )
    
    rule_id: str = Field(..., description="STIG Rule ID (e.g., V-230221)")
    severity: Literal["CAT I", "CAT II", "CAT III"] = Field(..., description="Finding severity")
    title: str = Field(..., description="Short description of requirement")
    status: Literal["Open", "NotAFinding", "Not_Reviewed"] = Field(..., description="Finding status")
    finding_details: Optional[str] = Field(None, description="Evidence/explanation from tool")
    comments: Optional[str] = Field(None, description="Additional comments")
    tool_source: str = Field(..., description="Which tool generated this (PreSTIGe, evaluate-STIG, etc.)")
    raw_data: Optional[dict] = Field(None, description="Original data from tool for debugging")
