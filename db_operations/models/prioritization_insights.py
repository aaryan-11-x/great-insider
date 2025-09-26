from pydantic import BaseModel, Field
from typing import Optional

class PrioritizationInsight(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    metric: str = Field(..., description="Metric type")
    critical_count: int = Field(..., description="Number of critical vulnerabilities")
    high_count: int = Field(..., description="Number of high vulnerabilities")
    medium_count: int = Field(..., description="Number of medium vulnerabilities")
    low_count: int = Field(..., description="Number of low vulnerabilities") 