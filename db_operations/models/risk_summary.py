from pydantic import BaseModel, Field
from typing import Optional

class RiskSummary(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    count: int = Field(..., description="Number of vulnerabilities")
    severity: str = Field(..., description="Severity level")
    vulnerabilities_with_cve: int = Field(..., description="Number of vulnerabilities with CVE")