# 📁 AI Employee - Complete Folder Structure

> **Organized by Tier for Clarity**

---

## 🎯 Overview

The AI Employee project is organized into **clearly labeled tier folders**:

```
AI_Employee_Vault/
├── 01_Bronze_Foundation/     # Core functionality (Bronze Tier)
├── 02_Silver_Functional/     # Enhanced features (Silver Tier)
├── 03_Gold_Autonomous/       # Full integration (Gold Tier)
├── 04_Platinum_Cloud/        # Cloud deployment (Platinum Tier)
│
├── scripts/                  # Active scripts (all tiers)
├── mcp_servers/              # Active MCP servers
├── credentials/              # API credentials (auto-created)
├── social_media/             # Social media content (auto-created)
├── odoo/                     # Odoo setup guide
│
└── [Workflow Folders]
    ├── Inbox/
    ├── Needs_Action/
    ├── Plans/
    ├── Pending_Approval/
    ├── Approved/
    ├── Rejected/
    ├── Done/
    ├── Logs/
    └── ...
```

---

## 📋 Tier Folders (Source Code by Tier)

### `01_Bronze_Foundation/`
**Purpose:** Minimum Viable AI Employee

**Contents:**
```
01_Bronze_Foundation/
├── README.md                  # Tier documentation
├── scripts/
│   ├── base_watcher.py        # Base watcher class
│   ├── filesystem_watcher.py  # File system monitor
│   ├── orchestrator.py        # Main orchestrator
│   └── ralph_wiggum.py        # Basic auto-completion
└── docs/
    └── BRONZE_TIER_COMPLETE.md
```

**When to use:** Start here for basic AI Employee functionality.

---

### `02_Silver_Functional/`
**Purpose:** Enhanced AI Employee with Multi-Channel Monitoring

**Contents:**
```
02_Silver_Functional/
├── README.md                  # Tier documentation
├── scripts/
│   ├── gmail_watcher.py       # Gmail monitor
│   ├── whatsapp_watcher.py    # WhatsApp monitor
│   ├── briefing_generator.py  # CEO briefings
│   ├── linkedin_poster.py     # LinkedIn automation
│   ├── approval_manager.py    # Approval workflow
│   ├── plan_generator.py      # Task planning
│   └── setup_cron.py          # Cron job setup
├── mcp_servers/
│   └── email_mcp_server.py    # Email MCP
└── docs/
    └── SILVER_TIER_COMPLETE.md
```

**When to use:** Add Gmail, WhatsApp, LinkedIn, and scheduling.

---

### `03_Gold_Autonomous/`
**Purpose:** Fully Autonomous AI Employee

**Contents:**
```
03_Gold_Autonomous/
├── README.md                  # Tier documentation
├── scripts/
│   ├── weekly_business_audit.py    # Weekly analysis
│   ├── error_recovery.py           # Error handling
│   ├── audit_logger.py             # Audit logging
│   ├── ralph_wiggum_enhanced.py    # Enhanced auto-tasks
│   ├── ai_skills.py                # Skills interface
│   └── qwen_skills.py              # Qwen integration
├── mcp_servers/
│   ├── odoo_mcp_server.py          # Odoo ERP
│   ├── facebook_mcp_server.py      # Facebook
│   ├── instagram_mcp_server.py     # Instagram
│   └── twitter_mcp_server.py       # Twitter/X
└── docs/
    ├── ODOO_SETUP_GUIDE.md         # Odoo setup
    └── GOLD_TIER_COMPLETE.md       # Gold Tier guide
```

**When to use:** Add accounting, social media, and advanced systems.

---

### `04_Platinum_Cloud/`
**Purpose:** Cloud Deployment + Multi-Agent System

**Contents:**
```
04_Platinum_Cloud/
├── README.md                  # Tier documentation
├── scripts/                   # (Coming soon)
├── mcp_servers/               # (Coming soon)
└── docs/                      # (Coming soon)
```

**When to use:** Deploy to cloud for 24/7 operation.

---

## 🔄 Active Folders (Runtime)

### `scripts/`
**Purpose:** Currently active Python scripts (all tiers)

**Contains:** All scripts from all tiers for easy access.

---

### `mcp_servers/`
**Purpose:** Currently active MCP servers

**Structure:**
```
mcp_servers/
├── email_mcp_server.py        # Silver Tier
└── integrations/
    ├── odoo_mcp_server.py     # Gold Tier
    ├── facebook_mcp_server.py # Gold Tier
    ├── instagram_mcp_server.py# Gold Tier
    └── twitter_mcp_server.py  # Gold Tier
```

---

### `credentials/`
**Purpose:** API credentials and sessions (auto-created)

**Created When:**
- After Gmail OAuth
- After WhatsApp QR scan
- After LinkedIn login

**Security:** Listed in `.gitignore` - never committed!

---

### `social_media/`
**Purpose:** Social media content storage (auto-created)

**Created When:** Posts are created via LinkedIn/Facebook/Instagram

---

### `odoo/`
**Purpose:** Odoo setup documentation

**Contains:**
- `ODOO_SETUP_GUIDE.md` - Complete Odoo installation guide

---

## 📊 Workflow Folders (Obsidian Structure)

These folders are used for task workflow:

| Folder | Purpose |
|--------|---------|
| `Inbox/` | Raw incoming items |
| `Needs_Action/` | Items requiring action |
| `Plans/` | Task plans created by AI |
| `Pending_Approval/` | Awaiting human decision |
| `Approved/` | Ready for execution |
| `Rejected/` | Declined items |
| `Done/` | Completed tasks archive |
| `Logs/` | System audit logs |
| `Accounting/` | Financial records |
| `Briefings/` | CEO briefings |
| `Posts/` | Social media drafts |
| `Scheduled_Posts/` | Scheduled content |
| `In_Progress/` | Currently being processed |
| `Updates/` | Agent communication (Platinum) |
| `Signals/` | Agent signals (Platinum) |

---

## 📁 Complete File Tree

```
AI_Employee_Vault/
│
├── 📁 01_Bronze_Foundation/       # Source: Bronze Tier
│   ├── README.md
│   ├── scripts/
│   └── docs/
│
├── 📁 02_Silver_Functional/       # Source: Silver Tier
│   ├── README.md
│   ├── scripts/
│   ├── mcp_servers/
│   └── docs/
│
├── 📁 03_Gold_Autonomous/         # Source: Gold Tier
│   ├── README.md
│   ├── scripts/
│   ├── mcp_servers/
│   └── docs/
│
├── 📁 04_Platinum_Cloud/          # Source: Platinum Tier
│   ├── README.md
│   └── (In Development)
│
├── 📁 scripts/                    # Active Scripts
│   ├── ai_skills.py
│   ├── qwen_skills.py
│   ├── base_watcher.py
│   ├── filesystem_watcher.py
│   ├── gmail_watcher.py
│   ├── whatsapp_watcher.py
│   ├── orchestrator.py
│   ├── briefing_generator.py
│   ├── linkedin_poster.py
│   ├── approval_manager.py
│   ├── plan_generator.py
│   ├── setup_cron.py
│   ├── weekly_business_audit.py
│   ├── error_recovery.py
│   ├── audit_logger.py
│   ├── ralph_wiggum.py
│   ├── ralph_wiggum_enhanced.py
│   └── requirements.txt
│
├── 📁 mcp_servers/                # Active MCP
│   ├── email_mcp_server.py
│   └── integrations/
│       ├── odoo_mcp_server.py
│       ├── facebook_mcp_server.py
│       ├── instagram_mcp_server.py
│       └── twitter_mcp_server.py
│
├── 📁 credentials/                # Auto-created
│
├── 📁 social_media/               # Auto-created
│
├── 📁 odoo/
│   └── ODOO_SETUP_GUIDE.md
│
├── 📄 .env.example                # Environment template
├── 📄 .gitignore                  # Git ignore rules
├── 📄 CREDENTIALS_GUIDE.md        # Where to get credentials
├── 📄 FOLDER_STRUCTURE.md         # This file
├── 📄 README.md                   # Main documentation
├── 📄 BRONZE_TIER_COMPLETE.md     # Bronze guide
├── 📄 SILVER_TIER_COMPLETE.md     # Silver guide
├── 📄 GOLD_TIER_COMPLETE.md       # Gold guide
├── 📄 AGENT_SKILLS_REGISTRY.md    # Skills reference
├── 📄 QWEN_SKILLS.md              # Qwen integration
├── 📄 QWEN_SKILLS_MIGRATION_COMPLETE.md
├── 📄 SKILLS_USAGE_GUIDE.md       # Skills usage
├── 📄 setup_env.sh                # Environment setup
├── 📄 start_ai_employee.sh        # Quick start
├── 📄 test_bronze_tier.py         # Bronze tests
└── 📄 test_silver_tier.py         # Silver tests
```

---

## 🚀 Quick Navigation

### By Tier
- **Bronze:** `01_Bronze_Foundation/README.md`
- **Silver:** `02_Silver_Functional/README.md`
- **Gold:** `03_Gold_Autonomous/README.md`
- **Platinum:** `04_Platinum_Cloud/README.md`

### By Task
- **Setup Environment:** `.env.example` + `setup_env.sh`
- **Get Credentials:** `CREDENTIALS_GUIDE.md`
- **Start System:** `start_ai_employee.sh`
- **Test Installation:** `test_bronze_tier.py`, `test_silver_tier.py`

---

## 📝 Naming Convention

All files follow clear naming:

- **Tier folders:** `01_Bronze_Foundation`, `02_Silver_Functional`, etc.
- **Scripts:** `snake_case.py` (e.g., `gmail_watcher.py`)
- **Documentation:** `UPPER_CASE.md` (e.g., `GOLD_TIER_COMPLETE.md`)
- **Workflow folders:** `PascalCase` (e.g., `Needs_Action/`)

---

**Last Updated:** 2026-03-02  
**Version:** 0.3.0 (Gold Tier)
