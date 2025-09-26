from pydantic import BaseModel, Field
from typing import Optional

class MTTMBySeverity(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    risk_severity: str = Field(..., description="Risk severity level")
    vulnerability_count: int = Field(..., description="Number of vulnerabilities")
    average_mttm_days: float = Field(..., description="Average mean time to mitigate in days") 