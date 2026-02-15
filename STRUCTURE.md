# Code Structure & Architecture

This document explains how the Viral Content SaaS codebase is organized and how different components work together.

## Project Overview

The application is split into two main parts:
1. **Backend**: Python FastAPI REST API with Celery background workers
2. **Frontend**: React + TypeScript SPA with Tailwind CSS

## Backend Architecture (`/backend`)

### Directory Structure

```
backend/
├── app/
│   ├── api/              # API routes and endpoints
│   │   ├── v1/
│   │   │   ├── endpoints/
│   │   │   │   ├── auth.py       # Authentication endpoints
│   │   │   │   ├── jobs.py       # Job management endpoints
│   │   │   │   ├── posts.py      # Post retrieval endpoints
│   │   │   │   └── content.py    # Content generation endpoints
│   │   │   └── api.py            # API router aggregator
│   │   └── deps.py       # Shared dependencies (auth, etc.)
│   ├── core/             # Core functionality
│   │   ├── config.py     # Application configuration
│   │   ├── security.py   # Security utilities (JWT, hashing)
│   │   └── database.py   # Supabase client and DB operations
│   ├── schemas/          # Pydantic schemas for validation
│   │   ├── job.py        # Job schemas
│   │   └── post.py       # Post and content schemas
│   ├── scrapers/         # Web scraping implementations
│   │   ├── base.py       # Base scraper class
│   │   ├── instagram.py  # Instagram scraper
│   │   ├── twitter.py    # Twitter scraper
│   │   └── linkedin.py   # LinkedIn scraper
│   ├── services/         # Business logic services
│   │   ├── sentiment.py  # Sentiment analysis
│   │   ├── ai_content.py # AI content generation
│   │   ├── duplicates.py # Duplicate detection
│   │   └── google_sheets.py # Google Sheets export
│   ├── tasks/            # Celery background tasks
│   │   └── scraping.py   # Scraping tasks
│   └── main.py           # FastAPI application entry point
├── requirements.txt      # Python dependencies
├── Dockerfile           # Docker configuration
└── .env.example         # Environment variables template
```

### Key Components

#### 1. Configuration (`app/core/config.py`)

Central configuration using Pydantic Settings:
- Reads from environment variables
- Validates configuration
- Provides platform-specific configs (Instagram, Twitter, LinkedIn)
- Defines constants (job statuses, platforms, etc.)

```python
settings = Settings()  # Global settings instance
```

#### 2. Security (`app/core/security.py`)

Handles authentication and security:
- **Password Hashing**: Uses bcrypt with salt
- **JWT Tokens**: Creates and validates tokens
- **Input Sanitization**: Prevents XSS and injection attacks
- **Password Validation**: Enforces strong password rules

Key functions:
- `create_access_token()`: Generate JWT
- `decode_access_token()`: Verify JWT
- `get_password_hash()`: Hash passwords
- `verify_password()`: Check password against hash

#### 3. Database (`app/core/database.py`)

Supabase integration:
- Wraps Supabase client for easier use
- Provides async database operations
- Handles user authentication
- Manages jobs, posts, and generated content

Key methods:
- `create_user()`: Register new user
- `create_job()`: Create scraping job
- `create_post()`: Save scraped post
- `check_duplicate_post()`: Detect duplicates

#### 4. API Endpoints

**Authentication (`app/api/v1/endpoints/auth.py`)**
- `POST /api/v1/auth/register`: Create account
- `POST /api/v1/auth/login`: Login user

**Jobs (`app/api/v1/endpoints/jobs.py`)**
- `POST /api/v1/jobs/`: Create scraping job
- `GET /api/v1/jobs/`: List all jobs
- `GET /api/v1/jobs/{id}`: Get job details
- `DELETE /api/v1/jobs/{id}`: Cancel job

**Posts (`app/api/v1/endpoints/posts.py`)**
- `GET /api/v1/posts/`: List scraped posts
- `GET /api/v1/posts/{id}`: Get post details

**Content (`app/api/v1/endpoints/content.py`)**
- `POST /api/v1/content/generate`: Generate viral content
- `GET /api/v1/content/`: List generated content

#### 5. Scrapers (`app/scrapers/`)

**Base Scraper (`base.py`)**
- Abstract base class for all scrapers
- Provides common functionality:
  - Browser initialization (Playwright)
  - Page navigation and scrolling
  - HTML parsing (BeautifulSoup)
  - Number extraction (1.2K → 1200)
  - Hashtag extraction
  - Engagement score calculation

**Platform Scrapers**
Each platform scraper inherits from `BaseScraper` and implements:
- `scrape_profile()`: Scrape user profile posts
- `scrape_hashtag()`: Scrape hashtag posts
- `scrape()`: Main entry point

**Instagram Scraper (`instagram.py`)**
- Navigates to profile/hashtag page
- Extracts post links
- Scrapes individual posts
- Extracts: text, likes, comments, media URLs, hashtags

**Twitter Scraper (`twitter.py`)**
- Similar structure to Instagram
- Handles tweets, retweets, replies
- Extracts metrics: likes, retweets, replies

**LinkedIn Scraper (`linkedin.py`)**
- Scrapes professional posts
- Extracts reactions, comments
- Handles LinkedIn's feed structure

#### 6. Services (`app/services/`)

**Sentiment Analysis (`sentiment.py`)**
Uses TextBlob for NLP:
```python
analyzer = SentimentAnalyzer()
result = analyzer.analyze("This is amazing!")
# Returns: {"sentiment": "positive", "polarity": 0.85, "subjectivity": 0.75}
```

**AI Content Generation (`ai_content.py`)**
Generates viral content using OpenAI or Anthropic:
```python
generator = AIContentGenerator()
result = await generator.generate_content(
    posts=posts,
    tone="professional",
    length="medium"
)
```

Features:
- Analyzes sentiment of input posts
- Extracts common hashtags
- Creates optimized prompt
- Generates engaging content
- Predicts engagement

#### 7. Background Tasks (`app/tasks/scraping.py`)

Celery tasks for async processing:
```python
@celery_app.task
def scrape_social_media(job_id, user_id, channel, content_type, target, num_posts):
    # 1. Update job status to "running"
    # 2. Initialize appropriate scraper
    # 3. Scrape posts
    # 4. Perform sentiment analysis
    # 5. Check for duplicates
    # 6. Save posts to database
    # 7. Update job status to "completed"
```

### Data Flow

#### Creating a Scraping Job

```
User Request (Frontend)
    ↓
POST /api/v1/jobs/ (API Endpoint)
    ↓
Create Job in Database
    ↓
Queue Celery Task
    ↓
Return Job ID to User
    ↓
[Background Processing]
    ↓
Celery Worker picks up task
    ↓
Initialize Scraper (Playwright)
    ↓
Navigate to Target (Profile/Hashtag)
    ↓
Extract Post Links
    ↓
Scrape Individual Posts
    ↓
For each post:
    - Extract text, metrics
    - Analyze sentiment
    - Check duplicates
    - Save to database
    ↓
Update Job Status
    ↓
User sees completed job in dashboard
```

#### Authentication Flow

```
User enters email/password
    ↓
POST /api/v1/auth/login
    ↓
Verify credentials in database
    ↓
Generate JWT token
    ↓
Return token to frontend
    ↓
Frontend stores token in localStorage
    ↓
All subsequent requests include:
    Header: Authorization: Bearer <token>
    ↓
API validates token
    ↓
Extract user ID from token
    ↓
Fetch user from database
    ↓
Process request
```

### Database Schema

**Users Table**
```sql
id: UUID (primary key)
email: VARCHAR (unique)
password_hash: VARCHAR
full_name: VARCHAR
is_active: BOOLEAN
created_at: TIMESTAMP
updated_at: TIMESTAMP
```

**Jobs Table**
```sql
id: UUID (primary key)
user_id: UUID (foreign key → users.id)
channel: VARCHAR (Instagram/Twitter/LinkedIn)
content_type: VARCHAR (profile/hashtag)
target: VARCHAR (username or hashtag)
num_posts: INTEGER
status: VARCHAR (pending/running/completed/failed)
error_message: TEXT
total_posts_scraped: INTEGER
created_at: TIMESTAMP
completed_at: TIMESTAMP
```

**Posts Table**
```sql
id: UUID (primary key)
job_id: UUID (foreign key → jobs.id)
user_id: UUID (foreign key → users.id)
channel: VARCHAR
post_url: TEXT
text: TEXT
author: VARCHAR
likes: INTEGER
comments: INTEGER
shares: INTEGER
views: INTEGER
engagement_score: DECIMAL
sentiment: VARCHAR (positive/negative/neutral)
sentiment_score: DECIMAL
media_urls: TEXT[]
hashtags: TEXT[]
is_duplicate: BOOLEAN
published_at: TIMESTAMP
created_at: TIMESTAMP
```

**Generated Content Table**
```sql
id: UUID (primary key)
user_id: UUID (foreign key → users.id)
original_post_ids: UUID[]
generated_text: TEXT
tone: VARCHAR
length: VARCHAR
engagement_prediction: DECIMAL
sentiment: VARCHAR
hashtags: TEXT[]
created_at: TIMESTAMP
```

### Security Features

1. **JWT Authentication**
   - Tokens expire after 30 minutes (configurable)
   - Secure secret key (min 32 characters)
   - Bearer token in Authorization header

2. **Password Security**
   - Bcrypt hashing with salt
   - Minimum 8 characters
   - Must contain: uppercase, lowercase, number, special char

3. **Row Level Security (RLS)**
   - Supabase RLS policies ensure users only access their own data
   - Service key used for admin operations

4. **Input Validation**
   - Pydantic schemas validate all inputs
   - Sanitization prevents XSS attacks
   - URL validation prevents malicious links

5. **Rate Limiting**
   - SlowAPI limits requests: 100/hour per IP
   - Prevents abuse and DDoS

6. **CORS Protection**
   - Configurable allowed origins
   - Credentials allowed only from trusted domains

## Frontend Architecture (`/frontend`)

### Directory Structure

```
frontend/
├── src/
│   ├── components/       # Reusable React components
│   ├── pages/           # Page components
│   ├── hooks/           # Custom React hooks
│   ├── lib/             # Utilities and helpers
│   ├── types/           # TypeScript type definitions
│   ├── App.tsx          # Main application component
│   ├── main.tsx         # Entry point
│   └── index.css        # Global styles (Tailwind)
├── public/              # Static assets
├── index.html           # HTML template
├── package.json         # Node dependencies
├── tsconfig.json        # TypeScript config
├── vite.config.ts       # Vite configuration
├── tailwind.config.js   # Tailwind CSS config
└── Dockerfile           # Docker config
```

### Main Application (`App.tsx`)

The frontend is a single-page application with three main views:

1. **Authentication View**
   - Login/Register forms
   - JWT token management
   - Stores token in localStorage

2. **Jobs View**
   - Create job form (channel, type, target, num_posts)
   - List of jobs with status badges
   - Real-time status updates

3. **Posts View**
   - Grid of scraped posts
   - Shows engagement metrics
   - Sentiment badges
   - Post preview with line clamping

4. **Content Generation View** (placeholder)
   - Will show generated content
   - Allow customization (tone, length)

### Key Features

**State Management**
- Uses React useState for local state
- Token stored in localStorage
- API calls with fetch()

**Styling**
- Tailwind CSS utility classes
- Minimalistic, clean design
- Responsive grid layouts
- Status badges with colors
- Loading spinners

**Components**
- `StatusBadge`: Shows job status with icon
- `SentimentBadge`: Shows post sentiment
- Loading states with Lucide icons
- Form validation

### API Integration

```typescript
// Authentication
const response = await fetch(`${API_URL}/api/v1/auth/login`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email, password })
});

// Authenticated requests
const response = await fetch(`${API_URL}/api/v1/jobs/`, {
  headers: { Authorization: `Bearer ${token}` }
});
```

## Development Workflow

### Local Development

1. **Start Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
uvicorn app.main:app --reload
```

2. **Start Celery Worker**
```bash
redis-server  # In separate terminal
celery -A app.tasks.scraping worker --loglevel=info
```

3. **Start Frontend**
```bash
cd frontend
npm install
npm run dev
```

### Testing

**Backend Tests**
```bash
pytest tests/ -v --cov=app
```

**Frontend Tests**
```bash
npm run test
```

### Code Quality

**Python**
- Black for formatting
- Flake8 for linting
- mypy for type checking

**TypeScript**
- ESLint for linting
- Prettier for formatting

## Performance Considerations

1. **Database Indexing**
   - Indexes on user_id, job_id, engagement_score
   - Fast lookups for common queries

2. **Caching**
   - Redis caches API responses
   - Scraped posts cached for 24 hours

3. **Async Operations**
   - FastAPI's async/await for non-blocking I/O
   - Concurrent scraping with asyncio

4. **Background Processing**
   - Celery offloads heavy tasks
   - User gets immediate response

5. **Frontend Optimization**
   - Code splitting with Vite
   - Lazy loading of routes
   - Optimized bundle size

## Monitoring & Logging

**Application Logs**
```python
logger.info(f"Scraping job {job_id} started")
logger.error(f"Scraping failed: {error}")
```

**Celery Monitoring**
```bash
celery -A app.tasks.scraping flower
# Access at http://localhost:5555
```

**Error Tracking**
- Sentry integration for production
- Captures exceptions and stack traces
- Performance monitoring

## Common Workflows

### Adding a New Platform Scraper

1. Create new file in `app/scrapers/`
2. Inherit from `BaseScraper`
3. Implement `scrape_profile()` and `scrape_hashtag()`
4. Add platform config to `PLATFORM_CONFIGS`
5. Update `scrape_social_media` task to handle new platform
6. Add to frontend channel options

### Adding a New API Endpoint

1. Create function in appropriate endpoint file
2. Add Pydantic schemas for request/response
3. Implement authentication with `Depends(get_current_user)`
4. Add to API router
5. Document in README
6. Update frontend to call new endpoint

### Adding New Features

Follow the existing patterns:
- Backend: Schemas → Services → Endpoints → Tasks
- Frontend: Types → Components → Pages → Integration
- Always validate inputs
- Always handle errors
- Always add tests

## Troubleshooting

See DEPLOYMENT.md for common issues and solutions.

## Contributing

1. Fork the repository
2. Create feature branch
3. Follow code style guidelines
4. Add tests for new features
5. Submit pull request

## License

MIT License - see LICENSE file
