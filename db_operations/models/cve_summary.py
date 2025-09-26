from pydantic import BaseModel, Field
from typing import Optional

class CVESummary(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    cve: str = Field(..., description="CVE identifier")
    severity: str = Field(..., description="Severity level")
    count: int = Field(0, description="Number of occurrences")
    name: str = Field(..., description="Vulnerability name")
    description: Optional[str] = Field("", description="Vulnerability description")
    hosts: str = Field("", description="Affected hosts")
    solutions: Optional[str] = Field("", description="Solution details") 