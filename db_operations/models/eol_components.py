from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class EOLComponent(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    plugin_id: int = Field(..., description="Plugin ID")
    software: str = Field(..., description="Software name")
    risk: str = Field(..., description="Risk level")
    software_extraction_status: str = Field(..., description="Software extraction status")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Creation timestamp") 