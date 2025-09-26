from pydantic import BaseModel, Field
from typing import Optional

class RemediationToUniqueVulnerability(BaseModel):
    instance_id: str = Field(..., description="The ID of the instance")
    run_id: str = Field(..., description="The ID of the run")
    remediation: str = Field(..., description="The remediation action")
    unique_vulnerability: str = Field(..., description="The unique vulnerability identifier")
    risk_rating: str = Field(..., description="The risk rating of the vulnerability")