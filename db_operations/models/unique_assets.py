from pydantic import BaseModel, Field
from typing import Optional

class UniqueAsset(BaseModel):
    instance_id: str = Field(..., description="The ID of the instance")
    run_id: str = Field(..., description="The Run ID of the instance")
    assets_type: str = Field(..., description="Type of the asset")
    count: int = Field(..., description="Number of unique assets") 