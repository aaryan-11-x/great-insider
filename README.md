# 🛡️ Insight Shield - Advanced Vulnerability Analysis Platform

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![React](https://img.shields.io/badge/React-18.3+-61dafb.svg)](https://reactjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5+-3178c6.svg)](https://typescriptlang.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![Supabase](https://img.shields.io/badge/Supabase-2.15+-3ecf8e.svg)](https://supabase.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **A comprehensive cybersecurity platform that transforms raw vulnerability scan data into actionable intelligence through advanced analysis, threat intelligence integration, and intuitive visualization.**

## 🌟 Overview

Insight Shield is an enterprise-grade vulnerability analysis platform designed for security teams who need to quickly identify, prioritize, and remediate security vulnerabilities. The platform combines powerful Python-based analysis engines with a modern React frontend to deliver comprehensive vulnerability insights.

### Key Features

- 🔍 **Advanced Vulnerability Analysis** - Multi-dimensional analysis using CVSS, EPSS, VPR, and CISA KEV data
- 🎯 **Intelligent Prioritization** - AI-driven risk scoring and vulnerability clustering
- 📊 **Interactive Dashboards** - Real-time visualization of security posture and trends
- 🔄 **Automated Workflows** - Streamlined vulnerability management from scan to remediation
- 🏢 **Enterprise Ready** - Multi-tenant architecture with role-based access control
- 📈 **Comprehensive Reporting** - Detailed Excel reports with charts and executive summaries
- 🔐 **Secure by Design** - Built with security best practices and data protection in mind

## 🏗️ Architecture

```
Insight Shield Platform
├── 🖥️  Frontend (React + TypeScript)
│   ├── Modern UI with shadcn/ui components
│   ├── Real-time data visualization with Recharts
│   ├── Secure authentication with Supabase Auth
│   └── Responsive design for all devices
├── ⚡ Backend API (FastAPI + Python)
│   ├── RESTful API for vulnerability analysis
│   ├── Real-time processing with async/await
│   ├── Comprehensive data validation
│   └── Automated report generation
├── 🗄️  Database (Supabase PostgreSQL)
│   ├── Structured vulnerability data storage
│   ├── User management and authentication
│   ├── File storage for reports and assets
│   └── Real-time data synchronization
└── 🔧 Analysis Engine (Python)
    ├── CVE enrichment from NVD API
    ├── KEV integration for threat intelligence
    ├── Risk scoring and prioritization
    └── Advanced vulnerability clustering
```

## 🎥 Demo

Watch our comprehensive demo to see Insight Shield in action:

[![Insight Shield Demo](https://img.shields.io/badge/🎥-Watch%20Demo-red?style=for-the-badge&logo=youtube)](https://drive.google.com/file/d/12SJiNiCh-1s1zZA5rPKGaEdJIMCY3lbq/view?usp=drive_link)

*Click the image above to watch the full demo video*

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** with pip
- **Node.js 18+** with npm
- **Supabase account** (for database and authentication)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/insight-shield.git
   cd insight-shield
   ```

2. **Backend Setup**
   ```bash
   # Install Python dependencies
   pip install -r requirements.txt
   
   # Set up environment variables
   cp .env.example .env
   # Edit .env with your Supabase credentials
   ```

3. **Frontend Setup**
   ```bash
   cd client
   npm install
   
   # Set up environment variables
   cp .env.example .env.local
   # Edit .env.local with your Supabase credentials
   ```

4. **Database Setup**
   ```bash
   # Run database migrations
   python -m db_operations.setup
   ```

5. **Start the Application**
   ```bash
   # Terminal 1: Start the API server
   python api_server.py
   
   # Terminal 2: Start the frontend
   cd client
   npm run dev
   ```

6. **Access the Application**
   - Frontend: http://localhost:5173
   - API Documentation: http://localhost:8000/docs

## 📊 Features in Detail

### Vulnerability Analysis Engine

- **Multi-Source Data Integration**: Combines vulnerability scan data with NVD, CISA KEV, and threat intelligence feeds
- **Advanced Scoring**: Implements CVSS v3.1, EPSS, VPR, and custom risk algorithms
- **Intelligent Categorization**: Automatically categorizes vulnerabilities by type, severity, and exploitability
- **Patch Management**: Tracks patch availability and remediation status
- **Asset Prioritization**: Identifies critical assets and high-risk vulnerabilities

### Interactive Dashboard

- **Real-time Analytics**: Live vulnerability metrics and trends
- **Customizable Views**: Configurable dashboards for different user roles
- **Export Capabilities**: Download reports in Excel, PDF, and JSON formats
- **Collaborative Features**: Share insights and collaborate on remediation efforts

### Enterprise Features

- **Multi-tenant Architecture**: Isolated data and configurations per organization
- **Role-based Access Control**: Granular permissions for different user types
- **Audit Logging**: Comprehensive activity tracking and compliance reporting
- **API Integration**: RESTful APIs for third-party tool integration

## 🔧 API Documentation

### Core Endpoints

- `POST /api/v1/analyze` - Upload and analyze vulnerability data
- `GET /api/v1/download/{instance_id}/{run_id}` - Download analysis reports
- `GET /api/v1/insights/{instance_id}` - Retrieve vulnerability insights
- `POST /api/v1/instances` - Create new analysis instances

### Authentication

All API endpoints require authentication via Supabase JWT tokens. Include the token in the Authorization header:

```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -H "X-Current-Instance-Id: instance_id" \
     -H "X-Current-Run-Id: run_id" \
     -F "file=@vulnerabilities.xlsx" \
     http://localhost:8000/api/v1/analyze
```

## 🛠️ Development

### Project Structure

```
insight-shield/
├── 📁 client/                 # React frontend application
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/            # Application pages
│   │   ├── contexts/         # React contexts
│   │   ├── hooks/            # Custom React hooks
│   │   └── integrations/     # External service integrations
│   └── public/               # Static assets
├── 📁 va_tool/               # Core analysis engine
│   ├── data/                 # Data loading and enrichment
│   ├── processing/           # Analysis and scoring logic
│   ├── reporting/            # Report generation
│   └── utils/                # Utilities and helpers
├── 📁 db_operations/         # Database operations
│   ├── models/               # Database models
│   └── operations/           # CRUD operations
├── 📁 output/                # Generated reports and cache
├── api_server.py             # FastAPI application
├── main.py                   # CLI entry point
└── requirements.txt          # Python dependencies
```

### Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Quality

- **Python**: Black formatting, flake8 linting, pytest testing
- **TypeScript**: ESLint, Prettier, TypeScript strict mode
- **Testing**: Comprehensive unit and integration tests
- **Documentation**: Inline code documentation and API docs

## 📈 Performance

- **Scalable Architecture**: Handles large vulnerability datasets efficiently
- **Caching Strategy**: Intelligent caching reduces API calls and improves performance
- **Async Processing**: Non-blocking operations for better user experience
- **Optimized Queries**: Database queries optimized for speed and efficiency

## 🔒 Security

- **Data Protection**: All data encrypted in transit and at rest
- **Authentication**: Secure JWT-based authentication with Supabase
- **Input Validation**: Comprehensive input sanitization and validation
- **Audit Trail**: Complete audit logging for compliance requirements

## 📋 Requirements

### System Requirements

- **Python**: 3.8 or higher
- **Node.js**: 18.0 or higher
- **Memory**: 4GB RAM minimum, 8GB recommended
- **Storage**: 2GB free space for reports and cache

### Supported File Formats

- **Input**: Excel (.xlsx), CSV (.csv)
- **Output**: Excel (.xlsx), JSON (.json), PDF (.pdf)

## 🤝 Support

- **Documentation**: [Full Documentation](docs/)
- **Issues**: [GitHub Issues](https://github.com/yourusername/insight-shield/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/insight-shield/discussions)
- **Email**: support@insightshield.com

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **CISA** for the Known Exploited Vulnerabilities catalog
- **NIST** for the National Vulnerability Database
- **Supabase** for the backend infrastructure
- **shadcn/ui** for the beautiful UI components
- **Open source community** for the amazing tools and libraries

---

<div align="center">
  <strong>Built with ❤️ for the cybersecurity community</strong>
  <br>
  <a href="https://github.com/yourusername/insight-shield">⭐ Star us on GitHub</a>
  <span>•</span>
  <a href="https://insightshield.com">🌐 Visit our website</a>
  <span>•</span>
  <a href="https://twitter.com/insightshield">🐦 Follow us on Twitter</a>
</div>