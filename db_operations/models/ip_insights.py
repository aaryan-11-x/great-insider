from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class IPInsight(BaseModel):
    instance_id: str = Field(..., description="Instance ID")
    run_id: str = Field(..., description="Run ID")
    ip_address: str = Field(..., description="IP address")
    hostname: Optional[str] = Field(..., description="Hostname")
    total_vulnerabilities: int = Field(..., description="Total number of vulnerabilities")
    critical: int = Field(..., description="Number of critical vulnerabilities")
    high: int = Field(..., description="Number of high vulnerabilities")
    medium: int = Field(..., description="Number of medium vulnerabilities")
    low: int = Field(..., description="Number of low vulnerabilities")
    kev_count: int = Field(..., description="Number of KEV vulnerabilities")
    exploitability_score: float = Field(..., description="Exploitability score")
    most_common_category: Optional[str] = Field(..., description="Most common vulnerability category")
    last_scan_date: str = Field(..., description="Last scan date")
    
    class Config:
        json_schema_extra = {
            "example": {
                "instance_id": "123e4567-e89b-12d3-a456-426614174000",
                "run_id": "456e7890-e89b-12d3-a456-426614174000",
                "ip_address": "192.168.1.1",
                "hostname": "example.com",
                "total_vulnerabilities": 5,
                "critical": 1,
                "high": 2,
                "medium": 1,
                "low": 1,
                "kev_count": 1,
                "exploitability_score": 7.5,
                "most_common_category": "Network",
                "last_scan_date": "2024-03-20T10:00:00Z"
            }
        } 