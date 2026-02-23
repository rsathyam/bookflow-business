#!/bin/bash
echo "📦 Deploying frontend to Netlify..."

# Install Netlify CLI if not exists
if ! command -v netlify &> /dev/null; then
    npm install -g netlify-cli
fi

# Deploy to Netlify
netlify deploy --prod --dir . --site bookflow-business

echo "✅ Frontend deployed to Netlify"
echo "🌐 Your site: https://bookflow-business.netlify.app"
