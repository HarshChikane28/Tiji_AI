# Deployment Guide

This guide covers deploying the Viral Content SaaS platform to various hosting providers.

## Single-Project Vercel MVP

For the current MVP, deploy the repository root as one Vercel project. This
uses `api/index.py` for the FastAPI serverless function and `frontend` for the
Vite app. It intentionally uses in-memory storage and simulated posts so the
core workflow works without Supabase, Redis, Celery, or Playwright.

1. Import the GitHub repository into Vercel.
2. Keep the project Root Directory set to the repository root.
3. Add `GEMINI_API_KEY` in Vercel Project Settings → Environment Variables.
4. Add `GEMINI_MODEL=gemini-2.5-flash-lite`.
5. Deploy. Vercel uses the root `vercel.json` automatically.

The MVP supports registration, login, job creation, demo post generation,
post selection, and Gemini content generation. Its in-memory data can reset
when Vercel recycles a function instance, so this is suitable for demos and
testing rather than production data.

## Prerequisites

Before deploying, ensure you have:

1. **Supabase Account**
   - Sign up at https://supabase.com
   - Create a new project
   - Note down your Project URL and API keys

   Supabase is currently disabled by default. Keep `SUPABASE_ENABLED=false`
   while the integration is paused; set it to `true` only after adding all
   three Supabase credentials.

2. **Required API Keys**
   - Gemini API key (for content generation)
   - Google Cloud Console credentials (optional, for Sheets export)

3. **Git Repository**
   - Push your code to GitHub/GitLab/Bitbucket

## Option 1: Railway (Recommended for Backend)

Railway offers the easiest deployment for Python apps with automatic PostgreSQL and Redis.

### Backend Deployment

1. **Install Railway CLI**
```bash
npm install -g @railway/cli
railway login
```

2. **Initialize Project**
```bash
cd backend
railway init
```

3. **Add Services**
```bash
railway add # Select Redis
```

4. **Set Environment Variables**
```bash
railway variables set SUPABASE_URL=https://your-project.supabase.co
railway variables set SUPABASE_KEY=your-anon-key
railway variables set SUPABASE_SERVICE_KEY=your-service-key
railway variables set SECRET_KEY=your-secret-key-32-chars
railway variables set GEMINI_API_KEY=your-google-ai-studio-key
railway variables set AI_PROVIDER=gemini
railway variables set REDIS_URL=${{Redis.REDIS_URL}}
railway variables set CELERY_BROKER_URL=${{Redis.REDIS_URL}}/0
railway variables set CELERY_RESULT_BACKEND=${{Redis.REDIS_URL}}/0
```

5. **Deploy**
```bash
railway up
```

6. **Deploy Celery Worker**
Create a new Railway service for the Celery worker:
- Same code repository
- Different start command: `celery -A app.tasks.scraping worker --loglevel=info`
- Same environment variables

### Frontend Deployment on Vercel

1. **Install Vercel CLI**
```bash
npm install -g vercel
```

2. **Deploy**
```bash
cd frontend
vercel --prod
```

3. **Set Environment Variables in Vercel Dashboard**
- VITE_SUPABASE_URL
- VITE_SUPABASE_ANON_KEY
- VITE_API_URL (Your Railway backend URL)

The repository's `frontend/vercel.json` is already configured for Vite's
client-side routes. In Vercel, set the project Root Directory to `frontend`,
Framework Preset to `Vite`, and Build Output Directory to `dist`.

### Required Vercel environment variables

```env
VITE_API_URL=https://your-backend.up.railway.app
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key
```

Keep `GEMINI_API_KEY` and `SUPABASE_SERVICE_KEY` on the backend only. Never
expose them as `VITE_*` variables because Vite embeds those values in browser
code.

## Option 2: Render

### Backend on Render

1. **Create Web Service**
   - Go to https://render.com
   - Click "New" → "Web Service"
   - Connect your GitHub repository
   - Root Directory: `backend`

2. **Configure Build**
   - Build Command: `pip install -r requirements.txt && playwright install --with-deps chromium`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

3. **Add Services**
   - Add Redis instance
   - Note the Internal Redis URL

4. **Set Environment Variables**
   - Add all variables from `.env.example`
   - Use Render's internal Redis URL

5. **Create Background Worker**
   - New "Background Worker"
   - Same repository
   - Command: `celery -A app.tasks.scraping worker --loglevel=info`

### Frontend on Vercel

Same as Railway option above.

## Option 3: Docker Deployment (VPS/Cloud)

### Prerequisites
- Docker & Docker Compose installed
- VPS with SSH access (DigitalOcean, AWS EC2, etc.)

### Steps

1. **Prepare Server**
```bash
ssh user@your-server-ip
sudo apt update && sudo apt install docker.io docker-compose git
```

2. **Clone Repository**
```bash
git clone https://github.com/yourusername/viral-content-saas.git
cd viral-content-saas
```

3. **Configure Environment**
```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Edit with your credentials
nano backend/.env
nano frontend/.env
```

4. **Start Services**
```bash
docker-compose up -d
```

5. **Setup Nginx (Optional)**
```bash
sudo apt install nginx
```

Create `/etc/nginx/sites-available/viral-content`:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/viral-content /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

6. **Setup SSL with Let's Encrypt**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

## Option 4: AWS Deployment

### Backend on AWS Elastic Beanstalk

1. **Install EB CLI**
```bash
pip install awsebcli
```

2. **Initialize**
```bash
cd backend
eb init -p python-3.11 viral-content-backend
```

3. **Create Environment**
```bash
eb create viral-content-prod
```

4. **Configure Environment Variables**
```bash
eb setenv SUPABASE_URL=... SUPABASE_KEY=... SECRET_KEY=...
```

5. **Deploy**
```bash
eb deploy
```

### Frontend on AWS Amplify

1. Connect GitHub repository in AWS Amplify console
2. Select frontend directory
3. Build settings:
```yaml
version: 1
frontend:
  phases:
    preBuild:
      commands:
        - npm ci
    build:
      commands:
        - npm run build
  artifacts:
    baseDirectory: dist
    files:
      - '**/*'
  cache:
    paths:
      - node_modules/**/*
```
4. Add environment variables
5. Deploy

## Post-Deployment

### 1. Database Setup
Run the Supabase SQL schema:
- Go to Supabase SQL Editor
- Copy contents of `database/schema.sql`
- Execute

### 2. Health Check
```bash
curl https://your-backend-url/health
```

Should return:
```json
{"status": "healthy", "environment": "production", "version": "1.0.0"}
```

### 3. Test API
```bash
# Register user
curl -X POST https://your-backend-url/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!@#"}'

# Create job
curl -X POST https://your-backend-url/api/v1/jobs/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"channel":"Instagram","content_type":"profile","target":"natgeo","num_posts":10}'
```

### 4. Monitoring Setup

**Sentry for Error Tracking:**
```bash
# Add to backend/.env
SENTRY_DSN=your-sentry-dsn
```

**Uptime Monitoring:**
- Use UptimeRobot (free)
- Monitor: https://your-backend-url/health

**Celery Monitoring:**
```bash
# Install flower
pip install flower

# Run
celery -A app.tasks.scraping flower
# Access at http://localhost:5555
```

## Scaling Considerations

### 1. Increase Celery Workers
```bash
# Railway/Render: Scale replicas in dashboard
# Docker: docker-compose scale celery-worker=3
```

### 2. Add Caching
- Enable Redis caching for API responses
- Cache scraped posts for 24 hours

### 3. Database Optimization
- Add indexes on frequently queried columns
- Enable connection pooling in Supabase

### 4. CDN for Frontend
- Use Vercel's built-in CDN
- Or CloudFlare for custom domains

## Troubleshooting

### Issue: Celery worker not starting
```bash
# Check Redis connection
redis-cli ping

# Check Celery logs
railway logs # Railway
docker-compose logs celery-worker # Docker
```

### Issue: Playwright browser errors
```bash
# Ensure browsers are installed
playwright install --with-deps chromium
```

### Issue: CORS errors
- Verify CORS_ORIGINS in backend/.env includes frontend URL
- Check if frontend is using correct API URL

### Issue: Database connection errors
- Verify Supabase credentials
- Check if RLS policies are enabled
- Ensure service key is used in backend

## Security Checklist

- [ ] Change SECRET_KEY in production
- [ ] Use strong passwords (8+ chars, mixed case, numbers, symbols)
- [ ] Enable HTTPS (SSL certificate)
- [ ] Set DEBUG=false in production
- [ ] Restrict CORS to specific domains
- [ ] Enable Supabase RLS policies
- [ ] Use environment variables for all secrets
- [ ] Enable rate limiting
- [ ] Regular security updates
- [ ] Backup database regularly

## Maintenance

### Update Application
```bash
# Railway
railway up

# Render
git push origin main # Auto-deploys

# Docker
git pull
docker-compose down
docker-compose up -d --build
```

### Database Backups
- Supabase has automatic backups
- Download manual backup:
  - Supabase Dashboard → Database → Backups

### Monitor Logs
```bash
# Railway
railway logs

# Render
render logs

# Docker
docker-compose logs -f
```

## Cost Estimation

### Free Tier Setup
- Supabase: Free (up to 500MB database)
- Railway: $5/month credit (enough for small apps)
- Vercel: Free (hobby plan)
- **Total: ~$0-5/month**

### Production Setup
- Supabase Pro: $25/month
- Railway: ~$20/month (backend + worker)
- Vercel Pro: $20/month
- **Total: ~$65/month**

## Support

If you encounter issues:
1. Check logs first
2. Verify environment variables
3. Test API endpoints with curl
4. Check GitHub Issues
5. Contact support@yourplatform.com
