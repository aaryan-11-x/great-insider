from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class Run(BaseModel):
    id: Optional[int] = Field(None, description="Primary key")
    run_id: str = Field(..., description="Unique identifier for the run")
    instance_id: str = Field(..., description="ID of the parent instance")
    scan_date: datetime = Field(default_factory=datetime.now, description="When the scan was performed")
    status: str = Field(default="active", description="Status of the run")
    created_at: datetime = Field(default_factory=datetime.now, description="When the run was created") 