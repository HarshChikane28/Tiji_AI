# Viral Content SaaS Platform

A comprehensive social media content scraping and viral content generation platform that replicates n8n workflow functionality with Instagram, Twitter, and LinkedIn support.

## 🎯 Features

- **Multi-Platform Scraping**: Instagram, Twitter (X), and LinkedIn
- **Profile & Hashtag Scraping**: Collect posts from specific profiles or hashtags
- **Sentiment Analysis**: Automatic sentiment detection on scraped content
- **Duplicate Detection**: Smart duplicate filtering based on previous executions
- **AI Content Generation**: Generate viral content using sentiment analysis
- **Google Sheets Integration**: Export data to Google Sheets
- **Job Queue System**: Background processing with Celery + Redis
- **Secure Authentication**: JWT-based auth with Supabase
- **Rate Limiting**: Protection against abuse
- **Real-time Updates**: Live status updates during scraping

## 📋 Architecture Overview

```
Frontend (React + Vite + TypeScript)
    ↓
Supabase (Auth + PostgreSQL Database)
    ↓
Backend (FastAPI + Python)
    ↓
Celery Workers → Redis Queue → Scrapers (Playwright)
    ↓
AI Processing (Gemini)
    ↓
Google Sheets API (Export)
```

## 🛠 Tech Stack

### Backend
- **FastAPI** - Modern async web framework
- **Python 3.11+** - Core language
- **Supabase (PostgreSQL)** - Database + Auth
- **Redis** - Job queue and caching
- **Celery** - Background task processing
- **Playwright** - Web scraping
- **BeautifulSoup4** - HTML parsing
- **TextBlob** - Sentiment analysis
- **Pydantic** - Data validation
- **python-jose** - JWT handling
- **httpx** - Async HTTP client

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Supabase JS** - Database client
- **React Query** - Server state
- **Zustand** - Client state
- **React Router v6** - Routing

## 📁 Project Structure

```
viral-content-saas/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   │   ├── endpoints/
│   │   │   │   │   ├── auth.py
│   │   │   │   │   ├── jobs.py
│   │   │   │   │   ├── posts.py
│   │   │   │   │   └── content.py
│   │   │   │   └── api.py
│   │   │   └── deps.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── database.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── job.py
│   │   │   └── post.py
│   │   ├── schemas/
│   │   │   ├── job.py
│   │   │   ├── post.py
│   │   │   └── content.py
│   │   ├── scrapers/
│   │   │   ├── base.py
│   │   │   ├── instagram.py
│   │   │   ├── twitter.py
│   │   │   └── linkedin.py
│   │   ├── services/
│   │   │   ├── sentiment.py
│   │   │   ├── duplicates.py
│   │   │   ├── ai_content.py
│   │   │   └── google_sheets.py
│   │   ├── tasks/
│   │   │   └── scraping.py
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── types/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── Dockerfile
├── database/
│   └── schema.sql
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 🚀 Quick Start

## Vercel MVP Deployment

This repository includes a single-project Vercel MVP. It runs the React app
and a lightweight FastAPI serverless function together. The MVP uses in-memory
data and simulated social posts so registration, jobs, posts, and Gemini
content generation work without Supabase, Redis, Celery, or Playwright.

In Vercel, import the repository with the repository root as the project root.
The root `vercel.json` installs the frontend dependencies, builds `frontend`,
and routes `/api/*` to the FastAPI function. Add these environment variables:

```env
GEMINI_API_KEY=your-google-ai-studio-api-key
GEMINI_MODEL=gemini-2.5-flash-lite
```

Do not add `GEMINI_API_KEY` as a `VITE_*` variable. Vercel may recycle the
serverless function, so MVP data is temporary and can reset between sessions.

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Supabase account (free tier works)
- Google Cloud Console account (for Sheets API)

### 1. Clone & Setup

```bash
# Clone the repository
git clone <your-repo>
cd viral-content-saas

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 2. Configure Environment Variables

#### Backend (.env)
```env
# Supabase
SUPABASE_ENABLED=false
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key

# Security
SECRET_KEY=your-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379

# AI Services
GEMINI_API_KEY=your-google-ai-studio-key

# Google Sheets (Optional)
GOOGLE_SHEETS_CREDENTIALS_PATH=./credentials.json

# App Settings
ENVIRONMENT=development
DEBUG=true
```

#### Frontend (.env)
```env
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key
VITE_API_URL=http://localhost:8000
```

### 3. Setup Supabase Database

1. Create a new Supabase project at https://supabase.com
2. Run the SQL script in `database/schema.sql` in Supabase SQL Editor
3. Enable Row Level Security (RLS) policies as defined in schema

### 4. Start with Docker (Recommended)

```bash
# Build and start all services
docker-compose up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

### 5. Manual Setup (Alternative)

#### Backend
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Redis (in separate terminal)
redis-server

# Start Celery worker (in separate terminal)
celery -A app.tasks.scraping worker --loglevel=info

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 📖 Usage Guide

### 1. User Registration & Login
- Navigate to http://localhost:3000
- Create an account or sign in
- Get authenticated with JWT token

### 2. Create Scraping Job

**Instagram:**
- Select "Instagram" channel
- Choose type: Profile or Hashtag
- Enter username (without @) or hashtag (without #)
- Set number of posts to scrape (default: 10)
- Click "Start Scraping"

**Twitter:**
- Select "Twitter" channel
- Choose type: Profile or Hashtag
- Enter username or hashtag
- Set number of posts
- Click "Start Scraping"

**LinkedIn:**
- Select "LinkedIn" channel
- Enter profile URL or search query
- Set number of posts
- Click "Start Scraping"

### 3. Monitor Progress
- View real-time status in Jobs dashboard
- Check logs for detailed information
- See scraped posts as they arrive

### 4. Generate Viral Content
- Select scraped posts with high engagement
- Click "Generate Content"
- AI analyzes sentiment and creates optimized content
- Export to Google Sheets or download as CSV

## 🔒 Security Features

### Backend Security
- **JWT Authentication**: Secure token-based auth
- **Password Hashing**: bcrypt with salt
- **CORS Protection**: Configurable origins
- **Rate Limiting**: 100 requests/hour per IP
- **Input Validation**: Pydantic schemas
- **SQL Injection Prevention**: Parameterized queries
- **XSS Protection**: Content sanitization
- **CSRF Tokens**: For state-changing operations
- **Environment Variables**: Secrets not in code
- **HTTPS Enforcement**: In production

### Supabase RLS Policies
- Row-level security enabled
- Users can only access their own data
- Service key for admin operations
- Secure API key management

## 🎨 API Documentation

Interactive API docs available at: `http://localhost:8000/docs`

### Main Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/logout` - Logout user

#### Jobs
- `POST /api/v1/jobs/create` - Create scraping job
- `GET /api/v1/jobs/` - List all jobs
- `GET /api/v1/jobs/{job_id}` - Get job details
- `DELETE /api/v1/jobs/{job_id}` - Cancel job

#### Posts
- `GET /api/v1/posts/` - List scraped posts
- `GET /api/v1/posts/{post_id}` - Get post details
- `GET /api/v1/posts/duplicates` - Check duplicates

#### Content
- `POST /api/v1/content/generate` - Generate viral content
- `GET /api/v1/content/` - List generated content
- `POST /api/v1/content/export` - Export to Google Sheets

## 🚢 Deployment

### Railway (Backend)

1. **Install Railway CLI**
```bash
npm install -g @railway/cli
railway login
```

2. **Deploy Backend**
```bash
cd backend
railway init
railway add # Add PostgreSQL and Redis
railway up
```

3. **Set Environment Variables**
```bash
railway variables set SUPABASE_URL=...
railway variables set SUPABASE_KEY=...
# Set all other env vars
```

### Render (Backend Alternative)

1. Create new Web Service on Render
2. Connect GitHub repository
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables in dashboard
6. Add Redis and PostgreSQL as add-ons

### Vercel (Frontend)

1. **Install Vercel CLI**
```bash
npm install -g vercel
```

2. **Deploy Frontend**
```bash
cd frontend
vercel --prod
```

3. **Environment Variables**
- Add in Vercel dashboard under Project Settings
- Include VITE_SUPABASE_URL, VITE_SUPABASE_ANON_KEY, VITE_API_URL

### Docker Production Deployment

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Push to registry
docker tag viral-backend:latest your-registry/viral-backend:latest
docker push your-registry/viral-backend:latest

# Deploy to server
ssh your-server
docker-compose -f docker-compose.prod.yml up -d
```

## 🔧 Configuration

### Scraping Configuration

Edit `backend/app/core/config.py`:
```python
# Scraping limits
MAX_POSTS_PER_JOB = 100
SCRAPE_TIMEOUT = 300  # seconds
CONCURRENT_SCRAPERS = 3

# Rate limiting
RATE_LIMIT_REQUESTS = 100
RATE_LIMIT_PERIOD = 3600  # 1 hour
```

### AI Model Configuration

Gemini is the only configured AI provider:
```python
# In .env
AI_PROVIDER=gemini
GEMINI_API_KEY=your-google-ai-studio-key
GEMINI_MODEL=gemini-2.5-flash-lite
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v --cov=app
```

### Frontend Tests
```bash
cd frontend
npm run test
```

## 🐛 Troubleshooting

### Common Issues

**1. Scraping Fails**
- Check if Playwright browsers are installed: `playwright install`
- Verify internet connection
- Check if target platform has rate limits

**2. Redis Connection Error**
- Ensure Redis is running: `redis-cli ping`
- Check REDIS_URL in .env

**3. Supabase Auth Issues**
- Verify SUPABASE_URL and keys
- Check if RLS policies are enabled
- Ensure user is authenticated

**4. Google Sheets Export Fails**
- Verify credentials.json file exists
- Check Google Cloud Console API is enabled
- Ensure service account has Sheet access

## 📊 Monitoring

### Health Check
```bash
curl http://localhost:8000/health
```

### Celery Monitoring
```bash
celery -A app.tasks.scraping flower
# Access at http://localhost:5555
```

### Logs
```bash
# Docker logs
docker-compose logs -f backend

# Application logs
tail -f backend/logs/app.log
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Submit pull request

## 📄 License

MIT License - See LICENSE file for details

## 🆘 Support

- Documentation: https://docs.yourplatform.com
- Issues: GitHub Issues
- Email: support@yourplatform.com
- Discord: https://discord.gg/yourserver

## ⚠️ Legal Notice

This tool is for educational and research purposes. Users must:
- Comply with platform Terms of Service
- Respect rate limits and robots.txt
- Not scrape private/copyrighted content
- Follow data protection regulations (GDPR, CCPA)
- Obtain necessary permissions

## 🗺️ Roadmap

- [ ] Facebook scraping support
- [ ] TikTok scraping support
- [ ] Advanced sentiment analysis
- [ ] Multi-language support
- [ ] Content scheduling
- [ ] Team collaboration features
- [ ] Analytics dashboard
- [ ] Mobile app (React Native)

## 📝 Changelog

### Version 1.0.0 (2024)
- Initial release
- Instagram, Twitter, LinkedIn scraping
- Basic sentiment analysis
- Google Sheets integration
- User authentication
- Job queue system

---

**Made with ❤️ for content creators and marketers**
