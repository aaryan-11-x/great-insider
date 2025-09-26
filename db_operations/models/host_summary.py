from pydantic import BaseModel, Field
from typing import Optional

class HostSummary(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    host: str = Field(..., description="Host IP address")
    vulnerability_count: int = Field(..., description="Total number of vulnerabilities")
    vulnerabilities_with_cve: int = Field(..., description="Number of vulnerabilities with CVE")
    critical: int = Field(..., description="Number of critical vulnerabilities")
    high: int = Field(..., description="Number of high vulnerabilities")
    medium: int = Field(..., description="Number of medium vulnerabilities")
    low: int = Field(..., description="Number of low vulnerabilities") 