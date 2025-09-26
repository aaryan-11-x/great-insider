from pydantic import BaseModel, Field
from typing import Optional

class UniqueVulnerability(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    vulnerability_name: str = Field(..., description="Name of the vulnerability")
    affected_hosts: int = Field(..., description="Number of affected hosts")
    cve: Optional[str] = Field(None, description="CVE identifier")
    severity: str = Field(..., description="Severity level of the vulnerability")
    instance_count: int = Field(..., description="Number of instances")
    kev_listed: bool = Field(..., description="Whether the vulnerability is listed in KEV")
    cvss_score: str = Field(..., description="CVSS score")
    epss_score: str = Field(..., description="EPSS score")
    remediation: str = Field(..., description="Remediation action")