# 🔐 Credentials Quick Reference

> **Where to get all API credentials for AI Employee**

---

## ⚠️ Security Reminders

- **NEVER** commit `.env` or credentials to version control
- **ALWAYS** use environment variables
- Rotate credentials regularly (every 90 days)
- Use separate API users for AI Employee
- Enable two-factor authentication where available

---

## 📧 Gmail (Silver Tier)

### Where to Get
1. Go to: https://console.cloud.google.com/
2. Create new project or select existing
3. Enable **Gmail API**
4. Go to **Credentials** → **Create Credentials** → **OAuth 2.0 Client ID**
5. Application type: **Desktop app**
6. Download `credentials.json`

### Required Fields
```bash
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
GMAIL_CREDENTIALS=/path/to/credentials.json
GMAIL_TOKEN=/path/to/token.json  # Auto-generated
```

### Documentation
- [Gmail API Quickstart](https://developers.google.com/gmail/api/quickstart)

---

## 💬 WhatsApp (Silver Tier)

### Setup
- No API credentials needed for WhatsApp Web automation
- Session saved locally after QR code scan

### Required Fields
```bash
WHATSAPP_SESSION_PATH=/path/to/whatsapp_session  # Auto-generated
WHATSAPP_KEYWORDS=urgent,asap,invoice,payment,help
```

### Note
⚠️ Be aware of WhatsApp's Terms of Service when using automation

---

## 💼 LinkedIn (Silver Tier)

### Where to Get
1. Go to: https://www.linkedin.com/developers/
2. Create app or use personal account
3. Get access token

### Required Fields
```bash
LINKEDIN_CLIENT_ID=your_client_id
LINKEDIN_CLIENT_SECRET=your_client_secret
LINKEDIN_ACCESS_TOKEN=your_access_token
LINKEDIN_SESSION_PATH=/path/to/linkedin_session  # Auto-generated
```

### Documentation
- [LinkedIn API Docs](https://learn.microsoft.com/en-us/linkedin/)

---

## 🏦 Odoo (Gold Tier)

### Where to Get
1. Install Odoo (see `odoo/ODOO_SETUP_GUIDE.md`)
2. Go to **Settings** → **Users & Companies** → **Users**
3. Create API user with limited permissions
4. Set password for API user

### Required Fields
```bash
ODOO_URL=http://localhost:8069
ODOO_DATABASE=odoo_db
ODOO_USERNAME=api@yourcompany.com
ODOO_PASSWORD=your_api_password
ODOO_COMPANY_ID=1
```

### Documentation
- [Odoo JSON-RPC API](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)

---

## 📘 Facebook (Gold Tier)

### Where to Get
1. Go to: https://developers.facebook.com/
2. Create App → **Business** type
3. Add **Pages** product
4. Get Page Access Token with permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `publish_to_groups` (optional)

### Required Fields
```bash
FACEBOOK_PAGE_ID=your_page_id
FACEBOOK_ACCESS_TOKEN=your_page_access_token
FACEBOOK_GRAPH_VERSION=v19.0
```

### Documentation
- [Graph API Reference](https://developers.facebook.com/docs/graph-api)

---

## 📸 Instagram (Gold Tier)

### Prerequisites
1. Convert to **Instagram Business Account**
2. Connect to Facebook Page
3. Get Instagram Business Account ID from Graph API

### Where to Get
1. Use Graph API Explorer: https://developers.facebook.com/tools/explorer/
2. Query: `me?fields=instagram_business_account`
3. Get Account ID
4. Get Access Token with permissions:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_read_engagement`

### Required Fields
```bash
INSTAGRAM_ACCOUNT_ID=your_business_account_id
INSTAGRAM_ACCESS_TOKEN=your_access_token
```

### Documentation
- [Instagram Graph API](https://developers.facebook.com/docs/instagram-api)

---

## 🐦 Twitter/X (Gold Tier)

### Where to Get
1. Go to: https://developer.twitter.com/
2. **Apply for Developer Account** (requires approval)
3. Create **Project** → Create **App**
4. Get API Key and Secret
5. Generate Access Token and Secret
6. Enable **Tweet Read/Write** permissions

### Required Fields
```bash
TWITTER_API_KEY=your_api_key
TWITTER_API_SECRET=your_api_secret
TWITTER_ACCESS_TOKEN=your_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret
TWITTER_BEARER_TOKEN=your_bearer_token  # Optional
```

### Documentation
- [Twitter API v2 Docs](https://developer.twitter.com/en/docs/twitter-api)

---

## 🔑 General Tips

### Credential Storage
- Use `.env` file (never commit)
- Use secrets manager in production (AWS Secrets Manager, etc.)
- Use OS keychain when possible

### Credential Rotation
1. Generate new credentials
2. Update `.env` file
3. Test new credentials
4. Revoke old credentials
5. Document rotation date

### Troubleshooting

| Error | Solution |
|-------|----------|
| 401 Unauthorized | Check credentials, regenerate token |
| 403 Forbidden | Check permissions/scopes |
| 429 Rate Limit | Wait and retry, increase limits |
| Token Expired | Refresh or regenerate token |

---

## 📋 Credential Checklist

Before going live, verify:

- [ ] All credentials stored in environment variables
- [ ] `.env` file in `.gitignore`
- [ ] API users have minimum required permissions
- [ ] Two-factor authentication enabled
- [ ] Credentials documented with expiry dates
- [ ] Rotation schedule established
- [ ] Backup credentials stored securely

---

## 🔐 Security Best Practices

1. **Least Privilege**: Only request necessary permissions
2. **Separate Accounts**: Use dedicated API users for AI Employee
3. **Regular Rotation**: Change credentials every 90 days
4. **Monitor Usage**: Check API usage logs regularly
5. **Immediate Revocation**: Revoke compromised credentials immediately

---

**Last Updated**: 2026-03-02
**Version**: 0.3.0 (Gold Tier)
