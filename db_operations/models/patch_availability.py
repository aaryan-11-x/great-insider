from pydantic import BaseModel, Field
from typing import Optional

class PatchAvailability(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    risk_severity: str = Field(..., description="Risk severity level")
    vulnerabilities_with_patch_available: int = Field(..., description="Number of vulnerabilities with patch available")
    total_patches_to_be_applied: int = Field(..., description="Total number of patches to be applied")
    vulnerabilities_with_patch_not_available: int = Field(..., description="Number of vulnerabilities without patch available") 