#!/bin/bash
echo "🌊 Deploying to Heroku..."

# Install Heroku CLI if not exists
if ! command -v heroku &> /dev/null; then
    echo "Please install Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli"
    exit 1
fi

# Create Heroku app
heroku create bookflow-business

# Set environment variables
heroku config:set NODE_ENV=production
heroku config:set EMAIL_SERVICE=gmail
# Add other environment variables as needed

# Deploy
git init
git add .
git commit -m "Initial BookFlow deployment"
heroku git:remote -a bookflow-business
git push heroku main

echo "✅ Deployed to Heroku"  
echo "🌐 Your app: https://bookflow-business.herokuapp.com"
