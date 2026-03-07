#!/usr/bin/env bash
# setup_env.sh - Quick Environment Setup Script

set -e

echo "=============================================="
echo "  AI Employee - Environment Setup"
echo "=============================================="
echo ""

# Check if .env already exists
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists!"
    echo "   Do you want to overwrite it? (y/n)"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        echo "   Keeping existing .env file"
        exit 0
    fi
fi

# Copy example to .env
echo "📄 Creating .env from template..."
cp .env.example .env
echo "   ✅ .env file created"
echo ""

# Get vault path
echo "📁 Enter your vault path (or press Enter for current directory):"
read -r vault_path
if [ -z "$vault_path" ]; then
    vault_path="$(pwd)"
fi

# Update VAULT_PATH in .env
sed -i.bak "s|VAULT_PATH=.*|VAULT_PATH=${vault_path}|g" .env
rm -f .env.bak

echo ""
echo "=============================================="
echo "  Configuration Guide"
echo "=============================================="
echo ""
echo "📋 Next Steps:"
echo ""
echo "1. Edit .env file with your actual credentials:"
echo "   nano .env  (or use your favorite editor)"
echo ""
echo "2. Required credentials for each tier:"
echo ""
echo "   Bronze Tier (Required):"
echo "   - None (all local)"
echo ""
echo "   Silver Tier (Optional):"
echo "   - GMAIL_CREDENTIALS (for Gmail watcher)"
echo "   - WHATSAPP_SESSION_PATH (auto-generated)"
echo "   - LINKEDIN_SESSION_PATH (auto-generated)"
echo ""
echo "   Gold Tier (Optional):"
echo "   - ODOO_* (for accounting integration)"
echo "   - FACEBOOK_* (for Facebook posting)"
echo "   - INSTAGRAM_* (for Instagram posting)"
echo "   - TWITTER_* (for Twitter/X posting)"
echo ""
echo "3. Setup instructions for each service:"
echo ""
echo "   Gmail:"
echo "   - Go to: https://console.cloud.google.com/"
echo "   - Create project, enable Gmail API"
echo "   - Create OAuth 2.0 credentials (Desktop app)"
echo "   - Download credentials.json"
echo ""
echo "   Odoo:"
echo "   - See odoo/ODOO_SETUP_GUIDE.md"
echo "   - Docker: docker-compose up -d"
echo ""
echo "   Facebook/Instagram:"
echo "   - Go to: https://developers.facebook.com/"
echo "   - Create app, get Page Access Token"
echo ""
echo "   Twitter:"
echo "   - Go to: https://developer.twitter.com/"
echo "   - Apply for developer account"
echo "   - Create project and app"
echo ""
echo "4. Test your configuration:"
echo ""
echo "   python3 test_bronze_tier.py"
echo "   python3 test_silver_tier.py"
echo ""
echo "=============================================="
echo ""
echo "✅ Environment setup complete!"
echo ""
