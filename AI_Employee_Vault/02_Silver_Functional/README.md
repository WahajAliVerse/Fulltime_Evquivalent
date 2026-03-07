# 🥈 Silver Tier - Functional Assistant

> **Enhanced AI Employee with Multi-Channel Monitoring**

---

## 📁 What's In This Folder

| Subfolder | Contents |
|-----------|----------|
| `scripts/` | Enhanced watchers and automation scripts |
| `mcp_servers/` | Email MCP server for sending emails |
| `docs/` | Silver Tier completion documentation |

---

## 📋 Scripts Included

### Communication Watchers

#### `gmail_watcher.py`
Monitors Gmail for important unread emails.

**Purpose:** Automatically detect and process important emails.

**Setup Required:**
- Google Cloud Console credentials
- OAuth 2.0 setup

**Usage:**
```bash
python3 gmail_watcher.py /path/to/vault
```

---

#### `whatsapp_watcher.py`
Monitors WhatsApp Web for keyword messages.

**Purpose:** Detect urgent WhatsApp messages.

**Setup Required:**
- QR code scan (session saved)

**Usage:**
```bash
python3 whatsapp_watcher.py /path/to/vault
```

---

### Automation Scripts

#### `briefing_generator.py`
Generates daily and weekly CEO briefings.

**Purpose:** Automated business summaries.

**Usage:**
```bash
# Daily briefing
python3 briefing_generator.py /path/to/vault --type daily

# Weekly briefing
python3 briefing_generator.py /path/to/vault --type weekly
```

---

#### `linkedin_poster.py`
Creates and posts to LinkedIn.

**Purpose:** Automated social media posting.

**Usage:**
```bash
# Create draft
python3 linkedin_poster.py /path/to/vault --draft

# Post with approval
python3 linkedin_poster.py /path/to/vault --post
```

---

#### `approval_manager.py`
Manages human-in-the-loop approvals.

**Purpose:** Track and process approval requests.

**Usage:**
```bash
# List pending
python3 approval_manager.py /path/to/vault --list

# Approve item
python3 approval_manager.py /path/to/vault --approve 1
```

---

#### `plan_generator.py`
Generates step-by-step task plans.

**Purpose:** Claude-powered task decomposition.

**Usage:**
```bash
python3 plan_generator.py /path/to/vault --task "Process invoices"
```

---

#### `setup_cron.py`
Sets up scheduled tasks.

**Purpose:** Automate briefings and health checks.

**Usage:**
```bash
python3 setup_cron.py /path/to/vault --install
```

---

### MCP Servers

#### `email_mcp_server.py`
Email MCP server for Claude Code integration.

**Purpose:** Enable Claude to send emails.

**Setup Required:**
- Gmail OAuth credentials

**Configure in `.claude/mcp.json`:**
```json
{
  "mcpServers": {
    "email": {
      "command": "python3",
      "args": ["mcp_servers/email_mcp_server.py"],
      "env": {
        "GMAIL_CREDENTIALS": "/path/to/credentials.json"
      }
    }
  }
}
```

---

## 📖 Documentation

See `docs/SILVER_TIER_COMPLETE.md` for complete Silver Tier guide.

---

## ✅ Silver Tier Checklist

- [x] All Bronze features
- [x] Gmail Watcher
- [x] WhatsApp Watcher
- [x] Email MCP Server
- [x] CEO Briefing Generator
- [x] LinkedIn Auto-Poster
- [x] Approval Manager
- [x] Plan Generator
- [x] Cron Job Setup

---

## 🚀 Quick Start

```bash
# Setup Gmail (optional)
python3 gmail_watcher.py /path/to/vault

# Setup LinkedIn
python3 linkedin_poster.py /path/to/vault --login

# Generate daily briefing
python3 briefing_generator.py /path/to/vault --type daily

# Install cron jobs
python3 setup_cron.py /path/to/vault --install
```

---

**Tier Level:** Functional Assistant  
**Estimated Time:** 20-30 hours  
**Status:** ✅ Complete
