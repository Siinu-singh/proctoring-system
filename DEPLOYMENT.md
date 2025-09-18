# ProctorTrack Deployment Guide

## Quick Start

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 main.py
```

### Frontend Setup
```bash
cd frontend
npx next@13.5.6 dev
```

## Production Deployment

### Backend (FastAPI)
```bash
# Install dependencies
pip install -r requirements.txt

# Run with Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
```

### Frontend (Next.js)
```bash
# Build for production
npm run build
npm start

# Or deploy to Vercel
npx vercel --prod
```

## Environment Variables

### Backend (.env)
```
DATABASE_URL=sqlite:///proctoring.db
CORS_ORIGINS=http://localhost:3000,https://your-frontend-domain.com
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Docker Deployment

### Backend Dockerfile
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./backend/proctoring.db:/app/proctoring.db
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Cloud Deployment Options

### Heroku
1. Backend: Deploy FastAPI app
2. Frontend: Deploy Next.js app
3. Database: Use Heroku Postgres

### AWS
1. Backend: AWS Lambda + API Gateway
2. Frontend: AWS Amplify
3. Database: RDS or DynamoDB

### Vercel + Railway
1. Frontend: Deploy to Vercel
2. Backend: Deploy to Railway
3. Database: Railway PostgreSQL