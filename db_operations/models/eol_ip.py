from pydantic import BaseModel, Field
from typing import Optional

class EOLIP(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    ip_address: str = Field(..., description="IP address")
    unique_eol_vulnerabilities: int = Field(0, description="Number of unique EOL vulnerabilities")
    risk_level: str = Field(..., description="Risk level") 