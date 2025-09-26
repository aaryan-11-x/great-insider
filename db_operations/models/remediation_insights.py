from pydantic import BaseModel, Field
from typing import Optional

class RemediationInsight(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    rank: int = Field(..., description="Rank of the remediation")
    remediation: str = Field(..., description="Remediation steps")
    critical: int = Field(0, description="Number of critical vulnerabilities")
    high: int = Field(0, description="Number of high vulnerabilities")
    low: int = Field(0, description="Number of low vulnerabilities")
    medium: int = Field(0, description="Number of medium vulnerabilities")
    none: int = Field(0, description="Number of vulnerabilities with no severity")
    total_vulnerabilities_closed: int = Field(0, description="Total number of vulnerabilities closed") 