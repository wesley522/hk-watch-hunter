# Deploy HK Watch Hunter to Netlify

## Frontend (Next.js)

### Option 1: Netlify CLI (Recommended)

```bash
cd hk-watch-hunter/frontend

# 1. Install Netlify CLI (if not already)
npm install -g netlify-cli

# 2. Login to Netlify
netlify login

# 3. Initialize site (first time only)
netlify init

# 4. Deploy
netlify deploy --prod
```

### Option 2: Git Push (Continuous Deployment)

1. Push this repo to GitHub
2. Go to [netlify.com](https://netlify.com) → "Add new site" → "Import from Git"
3. Select your repo
4. Build settings are auto-detected from `netlify.toml`:
   - Build command: `npm run build`
   - Publish directory: `.next`
5. Click "Deploy"

### Option 3: Drag & Drop

```bash
cd hk-watch-hunter/frontend
npm run build

# Then go to https://app.netlify.com/drop
# Drag the `.next` folder to deploy instantly
```

## Backend (FastAPI)

The backend needs to be deployed separately. Recommended platforms:

| Platform | Free Tier | Deploy Command |
|----------|-----------|----------------|
| **Render** | Yes | Connect GitHub repo, auto-deploy |
| **Railway** | Yes | `railway up` |
| **Fly.io** | Yes | `fly deploy` |
| **Heroku** | Limited | `git push heroku main` |

### Render Deploy (Easiest)

1. Push repo to GitHub
2. Go to [render.com](https://render.com) → "New Web Service"
3. Select repo, choose Python
4. Settings:
   - Build Command: `pip install -r backend/requirements.txt`
   - Start Command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables from `.env.example`

### Update Frontend API URL

After deploying backend, update the frontend environment variable:

```bash
# In Netlify dashboard → Site Settings → Environment Variables
NEXT_PUBLIC_API_URL=https://your-backend-url.com
```

Or in `frontend/.env.local`:
```
NEXT_PUBLIC_API_URL=https://hk-watch-hunter-api.onrender.com
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Yes | Backend API base URL |
| `API_BASE_URL` | Yes | Server-side API base URL |
| `TELEGRAM_BOT_TOKEN` | For bot | From @BotFather |

## Full Stack Deploy Checklist

- [ ] Deploy backend to Render/Railway/Fly
- [ ] Copy backend URL
- [ ] Set `NEXT_PUBLIC_API_URL` in Netlify env vars
- [ ] Deploy frontend to Netlify
- [ ] Set `TELEGRAM_BOT_TOKEN` and run bot
- [ ] Test search, alerts, and watchlist
