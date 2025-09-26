from pydantic import BaseModel, Field
from typing import Optional

class EOLVersion(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    software_type: str = Field(..., description="Type of software")
    version: str = Field("Unknown", description="Software version")
    unique_vulnerability_count: int = Field(0, description="Number of unique vulnerabilities") 