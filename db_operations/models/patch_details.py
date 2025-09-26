from pydantic import BaseModel, Field
from typing import Optional

class PatchDetail(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    cve: str = Field("", description="CVE identifier")
    patch_status: str = Field("", description="Patch availability status")
    source: Optional[str] = Field("", description="Source of patch information")
    url: Optional[str] = Field("", description="URL for patch details")
    tags: Optional[str] = Field("", description="Additional tags") 