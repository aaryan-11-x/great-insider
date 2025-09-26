# Installation Guide

This guide will walk you through installing Insight Shield on various platforms and environments.

## 📋 Prerequisites

### System Requirements

**Minimum Requirements:**
- **CPU**: 2 cores, 2.0 GHz
- **RAM**: 4 GB
- **Storage**: 10 GB free space
- **OS**: Windows 10+, macOS 10.15+, or Ubuntu 18.04+

**Recommended Requirements:**
- **CPU**: 4+ cores, 3.0+ GHz
- **RAM**: 8+ GB
- **Storage**: 50+ GB free space
- **OS**: Windows 11, macOS 12+, or Ubuntu 20.04+

### Software Dependencies

- **Python**: 3.8 or higher
- **Node.js**: 18.0 or higher
- **npm**: 8.0 or higher
- **Git**: 2.0 or higher
- **Docker**: 20.0+ (optional, for containerized deployment)

### External Services

- **Supabase Account**: For database and authentication
- **NVD API Access**: For CVE data enrichment (free)
- **CISA KEV Data**: For threat intelligence (free)

## 🚀 Installation Methods

### Method 1: Docker Compose (Recommended)

The easiest way to get started with Insight Shield is using Docker Compose.

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/insight-shield.git
   cd insight-shield
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

3. **Configure environment variables**
   Edit `.env` with your Supabase credentials:
   ```env
   SUPABASE_URL=your_supabase_url
   SUPABASE_ANON_KEY=your_supabase_anon_key
   SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
   ```

4. **Start the application**
   ```bash
   docker-compose up -d
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Method 2: Manual Installation

#### Backend Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/insight-shield.git
   cd insight-shield
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize the database**
   ```bash
   python -m db_operations.setup
   ```

6. **Start the API server**
   ```bash
   python api_server.py
   ```

#### Frontend Installation

1. **Navigate to client directory**
   ```bash
   cd client
   ```

2. **Install Node.js dependencies**
   ```bash
   npm install
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env.local
   # Edit .env.local with your configuration
   ```

4. **Start the development server**
   ```bash
   npm run dev
   ```

### Method 3: Cloud Deployment

#### Heroku Deployment

1. **Install Heroku CLI**
   ```bash
   # macOS
   brew install heroku/brew/heroku
   
   # Windows
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Login to Heroku**
   ```bash
   heroku login
   ```

3. **Create Heroku app**
   ```bash
   heroku create your-app-name
   ```

4. **Set environment variables**
   ```bash
   heroku config:set SUPABASE_URL=your_supabase_url
   heroku config:set SUPABASE_ANON_KEY=your_supabase_anon_key
   ```

5. **Deploy**
   ```bash
   git push heroku main
   ```

#### AWS Deployment

1. **Install AWS CLI**
   ```bash
   pip install awscli
   ```

2. **Configure AWS credentials**
   ```bash
   aws configure
   ```

3. **Deploy using AWS CDK**
   ```bash
   npm install -g aws-cdk
   cdk deploy
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory with the following variables:

```env
# Supabase Configuration
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/insight_shield

# Security
SECRET_KEY=your_secret_key
JWT_SECRET=your_jwt_secret

# External APIs
NVD_API_KEY=your_nvd_api_key
KEV_DATA_URL=https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/insight_shield.log

# File Storage
UPLOAD_DIR=uploads
MAX_FILE_SIZE=100MB
ALLOWED_EXTENSIONS=xlsx,csv

# Cache Configuration
CACHE_TTL=3600
CACHE_SIZE=1000
```

### Supabase Setup

1. **Create a Supabase project**
   - Go to [supabase.com](https://supabase.com)
   - Create a new project
   - Note down your project URL and API keys

2. **Set up the database schema**
   ```bash
   python -m db_operations.setup
   ```

3. **Configure authentication**
   - Enable email authentication in Supabase
   - Set up OAuth providers if needed
   - Configure user roles and permissions

### NVD API Setup

1. **Get an API key**
   - Visit [NVD API](https://nvd.nist.gov/developers/request-an-api-key)
   - Request a free API key
   - Add it to your environment variables

2. **Configure rate limiting**
   - Free tier: 5 requests per 30 seconds
   - Paid tier: Higher limits available

## ✅ Verification

### Test the Installation

1. **Check API health**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Test frontend**
   - Open http://localhost:3000
   - Verify the application loads correctly

3. **Run tests**
   ```bash
   # Backend tests
   pytest
   
   # Frontend tests
   cd client && npm test
   ```

### Verify Database Connection

1. **Check database tables**
   ```bash
   python -c "from db_operations.base import get_connection; print('Database connected successfully')"
   ```

2. **Test API endpoints**
   ```bash
   curl -X GET http://localhost:8000/api/v1/health
   ```

## 🐛 Troubleshooting

### Common Issues

**Port already in use**
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>
```

**Python dependencies issues**
```bash
# Clear pip cache
pip cache purge

# Reinstall dependencies
pip install --no-cache-dir -r requirements.txt
```

**Node.js dependencies issues**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Database connection issues**
- Verify Supabase credentials
- Check network connectivity
- Ensure database is accessible

### Getting Help

If you encounter issues:

1. **Check the logs**
   ```bash
   # Backend logs
   tail -f logs/insight_shield.log
   
   # Frontend logs
   cd client && npm run dev
   ```

2. **Search existing issues**
   - [GitHub Issues](https://github.com/yourusername/insight-shield/issues)
   - [Community Forum](https://community.insightshield.com)

3. **Create a new issue**
   - Include error messages
   - Provide system information
   - Attach relevant logs

## 📚 Next Steps

After successful installation:

1. **Read the [Quick Start Guide](quick-start.md)**
2. **Explore the [User Interface Guide](user-interface.md)**
3. **Upload your first vulnerability scan**
4. **Configure user accounts and permissions**

## 🔄 Updates

To update Insight Shield:

1. **Pull latest changes**
   ```bash
   git pull origin main
   ```

2. **Update dependencies**
   ```bash
   # Backend
   pip install -r requirements.txt
   
   # Frontend
   cd client && npm install
   ```

3. **Run database migrations**
   ```bash
   python -m db_operations.migrate
   ```

4. **Restart services**
   ```bash
   # Docker
   docker-compose restart
   
   # Manual
   # Restart your API and frontend servers
   ```

---

**Need help?** Contact us at [support@insightshield.com](mailto:support@insightshield.com) or join our [Community Forum](https://community.insightshield.com).
