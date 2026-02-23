#!/bin/bash
echo "🚂 Deploying backend to Railway..."

# Install Railway CLI if not exists
if ! command -v railway &> /dev/null; then
    npm install -g @railway/cli
fi

# Initialize Railway project
railway login
railway init
railway up

echo "✅ Backend deployed to Railway"
echo "🔗 Your API: https://your-project.railway.app"
