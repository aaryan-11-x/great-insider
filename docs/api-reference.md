# API Reference

This document provides comprehensive information about the Insight Shield API endpoints, request/response formats, and authentication.

## 🔗 Base URL

```
Production: https://api.insightshield.com
Development: http://localhost:8000
```

## 🔐 Authentication

All API endpoints require authentication using Supabase JWT tokens. Include the token in the Authorization header:

```http
Authorization: Bearer <your_jwt_token>
```

### Getting a Token

1. **User Login**
   ```http
   POST /auth/v1/token
   Content-Type: application/json
   
   {
     "email": "user@example.com",
     "password": "password"
   }
   ```

2. **Service Account**
   Use the service role key for server-to-server communication.

## 📊 Core Endpoints

### Health Check

**GET** `/health`

Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0"
}
```

### Vulnerability Analysis

**POST** `/api/v1/analyze`

Upload and analyze vulnerability data.

**Headers:**
```http
Authorization: Bearer <token>
X-Current-Instance-Id: <instance_id>
X-Current-Run-Id: <run_id>
Content-Type: multipart/form-data
```

**Request Body:**
- `file` (file): Excel file containing vulnerability data

**Response:**
```json
{
  "status": "success",
  "redirect": true,
  "instance_id": "uuid",
  "run_id": "uuid",
  "output_files": {
    "standard_report": "path/to/standard.xlsx",
    "enhanced_workbook": "path/to/enhanced.xlsx",
    "json_results": "path/to/results.json"
  }
}
```

**Error Response:**
```json
{
  "detail": "Error message",
  "status_code": 400
}
```

### Download Reports

**GET** `/api/v1/download/{instance_id}/{run_id}`

Download the complete analysis report.

**Parameters:**
- `instance_id` (string): Instance identifier
- `run_id` (string): Run identifier

**Response:**
Redirects to the file download URL.

### Download Specific Sheet

**GET** `/api/v1/download-sheet/{instance_id}/{run_id}/{sheet_name}`

Download a specific sheet from the enhanced Excel report.

**Parameters:**
- `instance_id` (string): Instance identifier
- `run_id` (string): Run identifier
- `sheet_name` (string): Base64 URL-safe encoded sheet name

**Response:**
Excel file containing only the requested sheet.

## 📈 Analytics Endpoints

### Get Instance Insights

**GET** `/api/v1/insights/{instance_id}`

Retrieve vulnerability insights for an instance.

**Parameters:**
- `instance_id` (string): Instance identifier

**Query Parameters:**
- `limit` (integer, optional): Number of results to return (default: 100)
- `offset` (integer, optional): Number of results to skip (default: 0)
- `severity` (string, optional): Filter by severity (Critical, High, Medium, Low)
- `status` (string, optional): Filter by status (Open, Fixed, Mitigated)

**Response:**
```json
{
  "instance_id": "uuid",
  "total_vulnerabilities": 150,
  "critical_count": 25,
  "high_count": 45,
  "medium_count": 60,
  "low_count": 20,
  "insights": [
    {
      "vulnerability_id": "CVE-2023-1234",
      "severity": "Critical",
      "cvss_score": 9.8,
      "epss_score": 0.95,
      "kev_status": true,
      "hosts_affected": 15,
      "remediation_status": "Open"
    }
  ],
  "pagination": {
    "limit": 100,
    "offset": 0,
    "total": 150
  }
}
```

### Get Risk Summary

**GET** `/api/v1/risk-summary/{instance_id}`

Get risk summary statistics for an instance.

**Response:**
```json
{
  "instance_id": "uuid",
  "risk_distribution": {
    "Critical": 25,
    "High": 45,
    "Medium": 60,
    "Low": 20
  },
  "trends": {
    "week_over_week": 0.15,
    "month_over_month": -0.05
  },
  "top_vulnerabilities": [
    {
      "cve_id": "CVE-2023-1234",
      "count": 15,
      "severity": "Critical"
    }
  ]
}
```

### Get Host Summary

**GET** `/api/v1/host-summary/{instance_id}`

Get host-level vulnerability summary.

**Response:**
```json
{
  "instance_id": "uuid",
  "total_hosts": 50,
  "hosts_with_critical": 15,
  "hosts_with_high": 25,
  "hosts_with_medium": 35,
  "hosts_with_low": 40,
  "host_details": [
    {
      "host": "192.168.1.100",
      "critical_count": 5,
      "high_count": 8,
      "medium_count": 12,
      "low_count": 3,
      "last_scan": "2024-01-15T10:30:00Z"
    }
  ]
}
```

## 🔍 Search and Filtering

### Search Vulnerabilities

**GET** `/api/v1/search`

Search vulnerabilities across all instances.

**Query Parameters:**
- `q` (string): Search query
- `instance_id` (string, optional): Filter by instance
- `severity` (string, optional): Filter by severity
- `cve_id` (string, optional): Filter by CVE ID
- `host` (string, optional): Filter by host
- `limit` (integer, optional): Number of results (default: 50)
- `offset` (integer, optional): Number to skip (default: 0)

**Response:**
```json
{
  "query": "search_term",
  "total_results": 25,
  "results": [
    {
      "instance_id": "uuid",
      "run_id": "uuid",
      "vulnerability_id": "CVE-2023-1234",
      "severity": "Critical",
      "host": "192.168.1.100",
      "description": "Vulnerability description",
      "cvss_score": 9.8
    }
  ],
  "pagination": {
    "limit": 50,
    "offset": 0,
    "total": 25
  }
}
```

## 📊 Reporting Endpoints

### Generate Custom Report

**POST** `/api/v1/reports/generate`

Generate a custom vulnerability report.

**Request Body:**
```json
{
  "instance_id": "uuid",
  "report_type": "executive",
  "filters": {
    "severity": ["Critical", "High"],
    "date_range": {
      "start": "2024-01-01",
      "end": "2024-01-31"
    }
  },
  "format": "excel"
}
```

**Response:**
```json
{
  "report_id": "uuid",
  "status": "generating",
  "download_url": "https://api.insightshield.com/reports/uuid/download"
}
```

### Get Report Status

**GET** `/api/v1/reports/{report_id}/status`

Check the status of a report generation.

**Response:**
```json
{
  "report_id": "uuid",
  "status": "completed",
  "progress": 100,
  "download_url": "https://api.insightshield.com/reports/uuid/download"
}
```

## 🔧 Management Endpoints

### Create Instance

**POST** `/api/v1/instances`

Create a new analysis instance.

**Request Body:**
```json
{
  "name": "Production Environment",
  "description": "Main production environment",
  "tags": ["production", "critical"]
}
```

**Response:**
```json
{
  "instance_id": "uuid",
  "name": "Production Environment",
  "created_at": "2024-01-15T10:30:00Z",
  "status": "active"
}
```

### List Instances

**GET** `/api/v1/instances`

List all instances for the authenticated user.

**Query Parameters:**
- `limit` (integer, optional): Number of results (default: 50)
- `offset` (integer, optional): Number to skip (default: 0)
- `status` (string, optional): Filter by status

**Response:**
```json
{
  "instances": [
    {
      "instance_id": "uuid",
      "name": "Production Environment",
      "description": "Main production environment",
      "status": "active",
      "created_at": "2024-01-15T10:30:00Z",
      "last_analysis": "2024-01-15T10:30:00Z"
    }
  ],
  "pagination": {
    "limit": 50,
    "offset": 0,
    "total": 1
  }
}
```

### Get Instance Details

**GET** `/api/v1/instances/{instance_id}`

Get detailed information about a specific instance.

**Response:**
```json
{
  "instance_id": "uuid",
  "name": "Production Environment",
  "description": "Main production environment",
  "status": "active",
  "created_at": "2024-01-15T10:30:00Z",
  "last_analysis": "2024-01-15T10:30:00Z",
  "total_vulnerabilities": 150,
  "critical_count": 25,
  "high_count": 45,
  "medium_count": 60,
  "low_count": 20
}
```

## 📝 Data Models

### Vulnerability

```json
{
  "vulnerability_id": "string",
  "cve_id": "string",
  "severity": "Critical|High|Medium|Low",
  "cvss_score": "number",
  "epss_score": "number",
  "vpr_score": "number",
  "kev_status": "boolean",
  "host": "string",
  "port": "number",
  "service": "string",
  "description": "string",
  "solution": "string",
  "first_seen": "datetime",
  "last_seen": "datetime",
  "status": "Open|Fixed|Mitigated|False Positive"
}
```

### Instance

```json
{
  "instance_id": "string",
  "name": "string",
  "description": "string",
  "status": "active|inactive|archived",
  "created_at": "datetime",
  "updated_at": "datetime",
  "last_analysis": "datetime",
  "tags": ["string"]
}
```

### Run

```json
{
  "run_id": "string",
  "instance_id": "string",
  "status": "running|completed|failed",
  "started_at": "datetime",
  "completed_at": "datetime",
  "total_vulnerabilities": "number",
  "critical_count": "number",
  "high_count": "number",
  "medium_count": "number",
  "low_count": "number"
}
```

## 🚨 Error Handling

### Error Response Format

```json
{
  "detail": "Error message",
  "status_code": 400,
  "error_code": "VALIDATION_ERROR",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common Error Codes

- `VALIDATION_ERROR` (400): Invalid request data
- `UNAUTHORIZED` (401): Authentication required
- `FORBIDDEN` (403): Insufficient permissions
- `NOT_FOUND` (404): Resource not found
- `RATE_LIMITED` (429): Too many requests
- `INTERNAL_ERROR` (500): Server error

### Rate Limiting

- **Free Tier**: 100 requests per hour
- **Pro Tier**: 1000 requests per hour
- **Enterprise**: Custom limits

Rate limit headers:
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642248600
```

## 📚 SDKs and Libraries

### Python SDK

```python
from insight_shield import InsightShieldClient

client = InsightShieldClient(
    api_key="your_api_key",
    base_url="https://api.insightshield.com"
)

# Analyze vulnerabilities
result = client.analyze_vulnerabilities(
    file_path="vulnerabilities.xlsx",
    instance_id="uuid"
)
```

### JavaScript SDK

```javascript
import { InsightShieldClient } from '@insightshield/client';

const client = new InsightShieldClient({
  apiKey: 'your_api_key',
  baseUrl: 'https://api.insightshield.com'
});

// Analyze vulnerabilities
const result = await client.analyzeVulnerabilities({
  file: file,
  instanceId: 'uuid'
});
```

## 🔗 Webhooks

### Vulnerability Alert Webhook

**URL**: `https://your-domain.com/webhooks/vulnerability-alert`

**Payload:**
```json
{
  "event": "vulnerability.alert",
  "instance_id": "uuid",
  "vulnerability": {
    "vulnerability_id": "CVE-2023-1234",
    "severity": "Critical",
    "host": "192.168.1.100"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Analysis Complete Webhook

**URL**: `https://your-domain.com/webhooks/analysis-complete`

**Payload:**
```json
{
  "event": "analysis.complete",
  "instance_id": "uuid",
  "run_id": "uuid",
  "status": "completed",
  "total_vulnerabilities": 150,
  "critical_count": 25,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

**Need help?** Contact us at [support@insightshield.com](mailto:support@insightshield.com) or join our [Community Forum](https://community.insightshield.com).
