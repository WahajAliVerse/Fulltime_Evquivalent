# 🤖 Personal AI Employee - Gold Tier

> **Tagline**: Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

A comprehensive architectural blueprint and implementation for building a "Digital FTE" (Full-Time Equivalent) - an AI agent that proactively manages your personal and business affairs 24/7 using Claude Code and Obsidian.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Folder Structure](#folder-structure)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Tier Progress](#tier-progress)

---

## 🎯 Overview

This **Gold Tier** implementation provides a **Fully Autonomous AI Employee**:

### All Features (Bronze + Silver + Gold)
- ✅ Obsidian vault with Dashboard, Company Handbook, and Business Goals
- ✅ File System Watcher for monitoring drop folders
- ✅ **Gmail Watcher** for email monitoring
- ✅ **WhatsApp Watcher** for message monitoring
- ✅ Claude Code integration for reasoning and task processing
- ✅ **Email MCP Server** for sending emails
- ✅ **LinkedIn Auto-Poster** for business updates
- ✅ **Odoo Accounting Integration** - Self-hosted ERP (NEW)
- ✅ **Facebook Integration** - Page posting & insights (NEW)
- ✅ **Instagram Integration** - Posts & Reels (NEW)
- ✅ **Twitter/X Integration** - Tweet posting & summaries (NEW)
- ✅ **Weekly Business Audit** - Enhanced CEO briefings (NEW)
- ✅ **Error Recovery System** - Graceful degradation (NEW)
- ✅ **Audit Logging** - Comprehensive compliance (NEW)
- ✅ **Ralph Wiggum Loop** - Autonomous task completion (NEW)
- ✅ Orchestrator for automating workflows
- ✅ Basic folder structure for task management
- ✅ Approval Manager with auto-approval rules
- ✅ Plan Generator with Claude reasoning
- ✅ CEO Briefing Generator - Daily/Weekly
- ✅ Human-in-the-loop approval system

**Estimated Setup Time**: 40+ hours

---

## ✨ Features

### Core Features
- **Local-First Architecture**: All data stored locally in Obsidian Markdown files
- **Multi-Channel Watchers**: Gmail + WhatsApp + File System monitoring
- **Claude Code Integration**: AI reasoning engine for task processing
- **Approval Workflow**: Human-in-the-loop for sensitive actions with auto-approval rules
- **CEO Briefings**: Automated daily and weekly business summaries
- **Social Media Automation**: LinkedIn, Facebook, Instagram, Twitter posting
- **Accounting Integration**: Odoo ERP for invoices, payments, financial reports
- **Plan Generation**: Claude-powered step-by-step task plans
- **Error Recovery**: Automatic retry, circuit breakers, graceful degradation
- **Audit Logging**: Complete trail of all AI actions for compliance
- **Autonomous Tasks**: Ralph Wiggum loop for multi-step completion

### Gold Tier Deliverables
| Component | Status |
|-----------|--------|
| Dashboard.md | ✅ Created |
| Company_Handbook.md | ✅ Created |
| Business_Goals.md | ✅ Created |
| File System Watcher | ✅ Implemented |
| Gmail Watcher | ✅ Implemented |
| WhatsApp Watcher | ✅ Implemented |
| Email MCP Server | ✅ Implemented |
| LinkedIn Auto-Poster | ✅ Implemented |
| Odoo MCP Server | ✅ Implemented |
| Facebook MCP Server | ✅ Implemented |
| Instagram MCP Server | ✅ Implemented |
| Twitter MCP Server | ✅ Implemented |
| Claude Code Integration | ✅ Configured |
| Basic Folder Structure | ✅ Created |
| Orchestrator | ✅ Implemented |
| Briefing Generator | ✅ Implemented |
| Approval Manager | ✅ Implemented |
| Plan Generator | ✅ Implemented |
| Cron Job Setup | ✅ Implemented |
| Weekly Business Audit | ✅ Implemented |
| Error Recovery | ✅ Implemented |
| Audit Logging | ✅ Implemented |
| Ralph Wiggum Enhanced | ✅ Implemented |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    EXTERNAL TRIGGERS                        │
│         (File Drops, Scheduled Tasks, Manual Input)         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   PERCEPTION LAYER                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Filesystem Watcher (Python Script)                 │   │
│  │  - Monitors /Drop folder                            │   │
│  │  - Creates action files in /Needs_Action            │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Dashboard.md | Company_Handbook.md | Business_Goals │  │
│  │  /Needs_Action | /Pending_Approval | /Done          │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   REASONING LAYER                           │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Claude Code (AI Engine)                            │   │
│  │  - Reads pending tasks                              │   │
│  │  - Creates plans                                    │   │
│  │  - Requests approvals                               │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   ORCHESTRATION                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Orchestrator.py                                    │   │
│  │  - Manages workflow                                 │   │
│  │  - Updates Dashboard                                │   │
│  │  - Logs all actions                                 │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 Prerequisites

### Required Software

| Component | Version | Purpose | Install Command |
|-----------|---------|---------|-----------------|
| **Claude Code** | Latest | AI reasoning engine | `npm install -g @anthropic/claude-code` |
| **Obsidian** | v1.10.6+ | Knowledge base & dashboard | [Download](https://obsidian.md) |
| **Python** | 3.13+ | Watcher scripts | `python --version` |
| **Node.js** | v24+ LTS | MCP servers | [Download](https://nodejs.org) |

### Hardware Requirements

- **Minimum**: 8GB RAM, 4-core CPU, 20GB free disk space
- **Recommended**: 16GB RAM, 8-core CPU, SSD storage
- **Internet**: Stable connection for API calls (10+ Mbps)

### Skill Requirements

- Comfortable with command-line interfaces (terminal/bash)
- Understanding of file systems and folder structures
- Familiarity with APIs and environment variables
- No prior AI/ML experience required

---

## 🚀 Quick Start

### Step 1: Install Dependencies

```bash
# Install Claude Code
npm install -g @anthropic/claude-code

# Verify installation
claude --version

# Install Python dependencies
cd AI_Employee_Vault/scripts
pip install watchdog
```

### Step 2: Verify Claude Code Setup

```bash
# Test Claude Code
claude --version

# You should see version information
```

### Step 3: Configure the Vault

The vault is already set up at: `AI_Employee_Vault/`

Key files created:
- `Dashboard.md` - Your main control panel
- `Company_Handbook.md` - Rules of engagement
- `Business_Goals.md` - Your objectives

### Step 4: Start the Orchestrator

```bash
cd AI_Employee_Vault

# Start the orchestrator (monitors and processes tasks)
python scripts/orchestrator.py
```

### Step 5: Test with a File Drop

```bash
# Create a test file
echo "Please review this document and summarize the key points." > AI_Employee_Vault/Drop/test_document.txt

# The Filesystem Watcher will detect it and create an action file
# The Orchestrator will trigger Claude to process it
```

---

## 📖 Usage

### Starting Components

#### Option 1: Run Orchestrator (Recommended)
```bash
cd AI_Employee_Vault
python scripts/orchestrator.py
```

#### Option 2: Run Filesystem Watcher
```bash
cd AI_Employee_Vault/scripts
python filesystem_watcher.py ../
```

#### Option 3: Run Claude Code Directly
```bash
cd AI_Employee_Vault
claude --prompt "Check the Needs_Action folder and process any pending items"
```

### Common Workflows

#### Processing a File Drop
1. Drop a file in `AI_Employee_Vault/Drop/`
2. Watcher creates action file in `Needs_Action/`
3. Orchestrator triggers Claude
4. Claude processes and creates plan/approval request
5. Human approves (if needed)
6. Action executed, file moved to `Done/`

#### Manual Task Creation
1. Create a `.md` file directly in `Needs_Action/`
2. Use the template format from existing files
3. Orchestrator will pick it up automatically

#### Reviewing Pending Approvals
1. Check `Pending_Approval/` folder
2. Review the details in each file
3. Move to `Approved/` to execute
4. Move to `Rejected/` to decline

---

## 📁 Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md              # Main control panel
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Objectives and metrics
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Items requiring action
├── Plans/                    # Task plans created by Claude
├── Pending_Approval/         # Awaiting human decision
├── Approved/                 # Approved, ready for execution
├── Rejected/                 # Declined actions
├── Done/                     # Completed tasks archive
├── Logs/                     # Audit logs
├── Accounting/               # Financial records
├── Briefings/                # CEO briefings
├── In_Progress/              # Currently being processed
├── Drop/                     # File drop folder (for watcher)
├── scripts/                  # Python scripts
│   ├── base_watcher.py       # Base watcher class
│   ├── filesystem_watcher.py # File system monitor
│   ├── orchestrator.py       # Main orchestrator
│   ├── ralph_wiggum.py       # Auto-completion loop
│   └── AGENT_SKILLS.md       # Agent skills documentation
└── .claude/                  # Claude configuration
    └── mcp.json              # MCP server config
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file (never commit this):

```bash
# .env
CLAUDE_MODEL=claude-3-5-sonnet-20241022
MAX_CLAUDE_ITERATIONS=10
DRY_RUN=false
```

### MCP Configuration

The MCP configuration is at `.claude/mcp.json`:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem"]
    }
  }
}
```

### Watcher Configuration

Edit `scripts/filesystem_watcher.py` to customize:

```python
# Check interval (seconds)
check_interval = 30

# Drop folder location
drop_folder = vault_path / 'Drop'
```

---

## 🔧 Troubleshooting

### Claude Code Not Found
```bash
npm install -g @anthropic/claude-code
# Restart terminal after installation
```

### Watcher Not Detecting Files
```bash
# Check if watchdog is installed
pip install watchdog

# Verify drop folder exists
ls -la AI_Employee_Vault/Drop/
```

### Orchestrator Not Processing
```bash
# Check logs
cat AI_Employee_Vault/Logs/orchestrator_*.log

# Verify Needs_Action folder has files
ls -la AI_Employee_Vault/Needs_Action/
```

### Permission Issues
```bash
# Ensure read/write access
chmod -R 755 AI_Employee_Vault/
```

---

## 🎓 Next Steps (Silver Tier)

After mastering Bronze Tier, add:

---

## 📊 Tier Progress

### 🥉 Bronze Tier (Foundation) - COMPLETE
- ✅ Dashboard, Company Handbook, Business Goals
- ✅ File System Watcher
- ✅ Basic Orchestrator
- ✅ Folder Structure
- ✅ Claude Code Integration

### 🥈 Silver Tier (Functional Assistant) - COMPLETE
- ✅ All Bronze features
- ✅ Gmail Watcher
- ✅ WhatsApp Watcher
- ✅ Email MCP Server
- ✅ CEO Briefing Generator (Daily/Weekly)
- ✅ LinkedIn Auto-Poster
- ✅ Approval Manager
- ✅ Plan Generator
- ✅ Cron Job Setup

### 🥇 Gold Tier (Autonomous Employee) - COMPLETE
- ✅ All Silver features
- ✅ Odoo Accounting Integration
- ✅ Facebook Integration
- ✅ Instagram Integration
- ✅ Twitter (X) Integration
- ✅ Weekly Business Audit
- ✅ Error Recovery Systems
- ✅ Comprehensive Audit Logging
- ✅ Ralph Wiggum Loop (Enhanced)

### 💎 Platinum Tier (Always-On Executive) - Future
- ⏳ Cloud Deployment (24/7)
- ⏳ Work-Zone Specialization
- ⏳ Multi-Agent Delegation
- ⏳ Vault Sync System
- ⏳ A2A Communication

---

## 📚 Resources

- [Full Hackathon Document](../test.md)
- [Claude Code Documentation](https://agentfactory.panaversity.org/docs/AI-Tool-Landscape/claude-code-features-and-workflows)
- [Obsidian Help](https://help.obsidian.md)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [Python Watchdog](https://pypi.org/project/watchdog/)
- [Gmail API Setup](https://developers.google.com/gmail/api/quickstart)
- [Playwright Docs](https://playwright.dev/python/docs/intro)
- [Wednesday Research Meeting](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)

---

## 🤝 Contributing

This is a hackathon project. Feel free to:
- Fork and enhance
- Add new watchers
- Improve agent skills
- Share your implementations

---

## 📄 License

This project is part of the Personal AI Employee Hackathon 2026.

---

**Built with ❤️ for the AI Employee Hackathon**

*Version: 0.3.0 (Gold Tier)*
*Last Updated: 2026-03-02*
