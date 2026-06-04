#!/bin/bash
# HK Watch Hunter — Netlify Deploy Script
# Usage: ./deploy.sh

set -e

echo "🇭🇰 HK Watch Hunter — Netlify Deploy"
echo "===================================="

# Check for netlify CLI
if ! command -v netlify &> /dev/null; then
    echo "Installing Netlify CLI..."
    npm install -g netlify-cli
fi

# Check login
if ! netlify status &> /dev/null; then
    echo "Please login to Netlify first:"
    netlify login
fi

# Build
echo ""
echo "🔨 Building..."
npm run build

# Deploy
echo ""
echo "🚀 Deploying to Netlify..."
if [ ! -f "./netlify.toml" ]; then
    echo "Error: netlify.toml not found"
    exit 1
fi

# If site not linked, init
if [ ! -d ".netlify" ]; then
    echo ""
    echo "First time deploy — linking site..."
    netlify init --manual
fi

# Deploy
netlify deploy --prod --dir=.next

echo ""
echo "✅ Deploy complete!"
echo ""
