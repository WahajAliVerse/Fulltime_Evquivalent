# 🥇 Gold Tier - Autonomous Employee

> **Full Integration: Accounting + Social Media + Advanced Systems**

---

## 📁 What's In This Folder

| Subfolder | Contents |
|-----------|----------|
| `scripts/` | Advanced automation and recovery systems |
| `mcp_servers/` | Odoo, Facebook, Instagram, Twitter integrations |
| `docs/` | Odoo setup guide and Gold Tier documentation |

---

## 📋 Scripts Included

### Advanced Systems

#### `weekly_business_audit.py`
Comprehensive weekly business analysis.

**Purpose:** Multi-platform performance review with recommendations.

**Features:**
- Task performance analysis
- Financial summary
- Social media performance
- Bottleneck identification
- Actionable recommendations

**Usage:**
```bash
python3 weekly_business_audit.py /path/to/vault --generate

# Schedule (every Monday 7 AM)
0 7 * * 1 python3 weekly_business_audit.py /path/to/vault --generate
```

---

#### `error_recovery.py`
Error handling and graceful degradation.

**Purpose:** Automatic retry, circuit breakers, recovery.

**Features:**
- Exponential backoff retry
- Circuit breaker pattern
- Error categorization
- Graceful degradation
- Service health monitoring

**Usage:**
```python
from error_recovery import ErrorHandler, CircuitBreaker

# Use circuit breaker
cb = CircuitBreaker(failure_threshold=5)
result = cb.call(my_function, arg1)

# Use error handler
handler = ErrorHandler(vault_path)
handler.handle_error(exception, context="API call")
```

---

#### `audit_logger.py`
Comprehensive audit logging system.

**Purpose:** Compliance-ready action logging.

**Features:**
- Structured JSON logging
- Search and filtering
- Compliance reporting
- Retention policies

**Usage:**
```python
from audit_logger import AuditLogger

logger = AuditLogger(vault_path)

# Log action
logger.log_action('email_send', {'to': 'client@example.com'})

# Search logs
results = logger.search_logs(action_type='email_send')

# Generate report
report = logger.get_compliance_report(period='weekly')
```

---

#### `ralph_wiggum_enhanced.py`
Enhanced autonomous task completion.

**Purpose:** Multi-step task completion with persistence.

**Features:**
- Task decomposition
- State persistence
- Progress tracking
- Error recovery within loop
- Audit logging integration

**Usage:**
```bash
python3 ralph_wiggum_enhanced.py "Process all invoices" \
  --vault /path/to/vault \
  --max-iterations 15
```

---

#### `ai_skills.py`
Unified AI skills interface.

**Purpose:** Centralized skill execution.

**Usage:**
```bash
# List skills
python3 ai_skills.py list

# Run skill
python3 ai_skills.py run generate_plan -p task="Process emails"

# Test all
python3 ai_skills.py test --all
```

---

#### `qwen_skills.py`
Qwen Code skills interface.

**Purpose:** Enable Qwen to execute AI Employee skills.

**Usage:**
```bash
python3 qwen_skills.py get_dashboard_status
python3 qwen_skills.py generate_daily_briefing
python3 qwen_skills.py list_approvals
```

---

### MCP Servers (Integrations)

#### `odoo_mcp_server.py`
Odoo ERP integration via JSON-RPC.

**Purpose:** Accounting, invoices, payments, customers.

**Tools:**
- `odoo_create_invoice` - Create invoice
- `odoo_search_invoices` - Search invoices
- `odoo_register_payment` - Register payment
- `odoo_create_partner` - Create customer/vendor
- `odoo_search_partners` - Search partners
- `odoo_get_account_summary` - Financial summary

**Setup Required:**
- Odoo instance (Docker or native)
- API user credentials

**Usage:**
```bash
python3 odoo_mcp_server.py --test
```

---

#### `facebook_mcp_server.py`
Facebook Page integration.

**Purpose:** Post to Facebook, get insights.

**Tools:**
- `facebook_create_post` - Create page post
- `facebook_get_posts` - Get recent posts
- `facebook_get_insights` - Get analytics
- `facebook_create_comment` - Comment on post

**Setup Required:**
- Facebook Developer App
- Page Access Token

**Usage:**
```bash
export FACEBOOK_PAGE_ID=your_id
export FACEBOOK_ACCESS_TOKEN=your_token
python3 facebook_mcp_server.py --test
```

---

#### `instagram_mcp_server.py`
Instagram Business integration.

**Purpose:** Post images/videos/Reels to Instagram.

**Tools:**
- `instagram_create_post` - Create post
- `instagram_create_reel` - Create Reel
- `instagram_get_media` - Get posts
- `instagram_get_insights` - Get analytics

**Setup Required:**
- Instagram Business Account
- Facebook Page connection
- Access Token

**Usage:**
```bash
export INSTAGRAM_ACCOUNT_ID=your_id
export INSTAGRAM_ACCESS_TOKEN=your_token
python3 instagram_mcp_server.py --test
```

---

#### `twitter_mcp_server.py`
Twitter/X integration.

**Purpose:** Post tweets, create threads, get metrics.

**Tools:**
- `twitter_create_tweet` - Create tweet
- `twitter_create_thread` - Create thread
- `twitter_get_tweets` - Get tweets
- `twitter_get_mentions` - Get mentions
- `twitter_search_tweets` - Search tweets

**Setup Required:**
- Twitter Developer Account
- API Key & Secret
- Access Token & Secret

**Usage:**
```bash
export TWITTER_API_KEY=your_key
export TWITTER_API_SECRET=your_secret
python3 twitter_mcp_server.py --test
```

---

## 📖 Documentation

### `docs/ODOO_SETUP_GUIDE.md`
Complete Odoo installation and configuration guide.

**Includes:**
- Docker setup (recommended)
- Native installation
- API configuration
- Security best practices

---

### `docs/GOLD_TIER_COMPLETE.md`
Complete Gold Tier implementation guide.

**Includes:**
- All Gold Tier features
- Setup instructions
- Testing procedures
- Troubleshooting

---

## ✅ Gold Tier Checklist

- [x] All Silver features
- [x] Odoo Accounting Integration
- [x] Facebook Integration
- [x] Instagram Integration
- [x] Twitter/X Integration
- [x] Weekly Business Audit
- [x] Error Recovery Systems
- [x] Comprehensive Audit Logging
- [x] Ralph Wiggum Enhanced

---

## 🚀 Quick Start

### 1. Setup Odoo (Optional)
```bash
# See docs/ODOO_SETUP_GUIDE.md
# Or use Docker:
docker-compose up -d
```

### 2. Setup Social Media (Optional)
```bash
# Get credentials from CREDENTIALS_GUIDE.md
export FACEBOOK_PAGE_ID=your_id
export INSTAGRAM_ACCOUNT_ID=your_id
export TWITTER_API_KEY=your_key

# Test connections
python3 mcp_servers/odoo_mcp_server.py --test
python3 mcp_servers/facebook_mcp_server.py --test
python3 mcp_servers/instagram_mcp_server.py --test
python3 mcp_servers/twitter_mcp_server.py --test
```

### 3. Generate Weekly Audit
```bash
python3 weekly_business_audit.py /path/to/vault --generate
```

### 4. Run Autonomous Task
```bash
python3 ralph_wiggum_enhanced.py "Process all pending invoices" \
  --vault /path/to/vault
```

---

## 📊 Integration Status

| Integration | Code Status | Connection Status |
|-------------|-------------|-------------------|
| Odoo | ✅ Complete | ⚠️ Needs Odoo instance |
| Facebook | ✅ Complete | ⚠️ Needs credentials |
| Instagram | ✅ Complete | ⚠️ Needs credentials |
| Twitter | ✅ Complete | ⚠️ Needs credentials |
| Error Recovery | ✅ Complete | ✅ Working |
| Audit Logging | ✅ Complete | ✅ Working |
| Weekly Audit | ✅ Complete | ✅ Working |
| Ralph Wiggum | ✅ Complete | ✅ Working |

---

**Tier Level:** Autonomous Employee  
**Estimated Time:** 40+ hours  
**Status:** ✅ Complete (Code) / ⚠️ Setup Required (Integrations)
