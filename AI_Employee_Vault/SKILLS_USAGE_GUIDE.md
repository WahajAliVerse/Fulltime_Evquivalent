# 📘 AI Employee Skills Usage Guide

> **Complete guide to using Agent Skills with your Personal AI Employee**

---

## 🚀 Quick Start

### List All Skills
```bash
cd AI_Employee_Vault
python3 scripts/ai_skills.py list
```

### Test All Skills
```bash
python3 scripts/ai_skills.py test --all
```

### Run a Specific Skill
```bash
python3 scripts/ai_skills.py run generate_plan --params task="Process all invoices"
```

---

## 📚 Skills by Category

### 1. Perception Skills (Watchers)

These skills monitor external systems for new information.

#### `watch_gmail` - Monitor Gmail
```bash
# Start Gmail watcher
python3 scripts/gmail_watcher.py .

# First time setup (OAuth)
# 1. Get credentials from Google Cloud Console
# 2. Place in credentials/credentials.json
# 3. Run watcher to authenticate
```

**What it does:**
- Checks Gmail every 2 minutes
- Filters for unread, important emails
- Creates action files in `Needs_Action/`
- Tracks processed emails to avoid duplicates

**Action file created:**
```markdown
---
type: email
from: client@example.com
subject: Invoice Request
priority: high
---

## Email Content
[Email body here]

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
```

---

#### `watch_whatsapp` - Monitor WhatsApp
```bash
# Start WhatsApp watcher
python3 scripts/whatsapp_watcher.py .

# First time: Browser opens, scan QR code
# Session saved for future runs
```

**What it does:**
- Monitors WhatsApp Web
- Detects keywords: urgent, asap, invoice, payment, help
- Creates action files for important messages
- Saves session for persistent login

---

#### `watch_filesystem` - Monitor File Drops
```bash
# Start file watcher
python3 scripts/filesystem_watcher.py .

# Drop a file in the Drop/ folder
echo "Process this document" > Drop/document.txt
```

**What it does:**
- Watches `Drop/` folder for new files
- Creates action files with file metadata
- Supports watchdog for real-time detection

---

### 2. Communication Skills

#### `send_email` - Send Email
```bash
# Via MCP Server (recommended)
# Configure in .claude/mcp.json

# Or directly via Python
python3 mcp_servers/email_mcp_server.py --test
```

**Parameters:**
- `to`: Recipient email
- `subject`: Email subject
- `body`: Email content
- `html`: true/false
- `attachment_path`: Optional file path

**Requires Approval:** ✅ Yes (for new recipients or bulk sends)

---

#### `create_email_draft` - Create Draft
```bash
# Creates draft in Gmail (no send)
# Use via MCP tool call
```

**Parameters:**
- `to`: Recipient email
- `subject`: Email subject  
- `body`: Email content

**Requires Approval:** ❌ No (draft only)

---

#### `post_to_linkedin` - Post to LinkedIn
```bash
# Create draft post
python3 scripts/linkedin_poster.py . --draft --type weekly_update

# Post with approval
python3 scripts/linkedin_poster.py . --post --type milestone

# Schedule post
python3 scripts/linkedin_poster.py . --schedule "2026-03-10 09:00"
```

**Post Types:**
- `milestone` - Business achievements
- `announcement` - News and updates
- `weekly_update` - Weekly business summary
- `thought_leadership` - Industry insights
- `client_win` - Client success stories

**Requires Approval:** ✅ Yes

---

#### `draft_linkedin_post` - Create LinkedIn Draft
```bash
# Generate draft for review
python3 scripts/linkedin_poster.py . --draft

# Draft saved in Posts/ folder
```

**What it does:**
- Generates post content using Claude
- Uses templates for different post types
- Saves draft for human review

---

### 3. Planning Skills

#### `generate_plan` - Create Task Plan
```bash
# Generate plan for specific task
python3 scripts/plan_generator.py . --task "Process all pending invoices"

# Generate plans for all pending items
python3 scripts/plan_generator.py . --auto

# List existing plans
python3 scripts/plan_generator.py . --list
```

**Plan Output:**
```markdown
---
type: plan
status: pending
created: 2026-03-02T10:30:00Z
---

# 📋 Plan: Process All Pending Invoices

## Objective
Review and process all pending invoices.

## Steps
- [ ] Review invoice details
- [ ] Verify against POs
- [ ] Create approval requests
- [ ] Schedule payments
```

---

#### `generate_strategy` - Business Strategy
```bash
# Generate strategy for a goal
python3 scripts/plan_generator.py . --task "Strategy: Increase revenue by 50% in Q2"
```

---

### 4. Business Skills

#### `generate_daily_briefing` - Daily CEO Briefing
```bash
# Generate today's briefing
python3 scripts/briefing_generator.py . --type daily

# Generate for specific date
python3 scripts/briefing_generator.py . --type daily --date 2026-03-02

# Briefing saved in Briefings/ folder
```

**Briefing Contents:**
- Executive Summary
- Completed Tasks
- Financial Summary
- Pending Items
- Proactive Suggestions
- Key Metrics

---

#### `generate_weekly_briefing` - Weekly CEO Briefing
```bash
# Generate weekly briefing
python3 scripts/briefing_generator.py . --type weekly

# Schedule with cron (every Monday 7 AM)
python3 scripts/setup_cron.py . --install
```

**Additional Contents:**
- Weekly trends
- Bottleneck analysis
- Subscription audit
- Week-ahead planning

---

#### `analyze_transactions` - Financial Analysis
```bash
# Analyzed via briefing generator
python3 scripts/briefing_generator.py . --type weekly

# Or access via BriefingGenerator class
```

**Analysis Includes:**
- Revenue vs expenses
- Subscription detection
- Unusual transaction flagging
- Cash flow trends

---

#### `audit_subscriptions` - Subscription Review
```bash
# Automatic in weekly briefings
# Flags subscriptions if:
# - No login in 30 days
# - Cost increased > 20%
# - Duplicate functionality
```

---

### 5. Workflow Skills

#### `request_approval` - Create Approval Request
```bash
# Creates file in Pending_Approval/
# Format:
```

**Approval Request Format:**
```markdown
---
type: approval_request
action: payment
amount: 500.00
created: 2026-03-02T10:30:00Z
---

# Payment Approval Required

## Details
- Amount: $500.00
- To: Client A
- For: Invoice #1234

Move to /Approved to proceed.
```

---

#### `process_approval` - Handle Approvals
```bash
# List pending approvals
python3 scripts/approval_manager.py . --list

# Approve item #1
python3 scripts/approval_manager.py . --approve 1

# Reject item #2 with reason
python3 scripts/approval_manager.py . --reject 2 --reason "Not budgeted"

# Auto-approve safe items
python3 scripts/approval_manager.py . --approve-all

# View statistics
python3 scripts/approval_manager.py . --stats
```

---

#### `list_approvals` - View Pending
```bash
python3 scripts/approval_manager.py . --list
```

**Output:**
```
📋 Pending Approvals (3 items):

  🟡 #1: EMAIL_invoice_client_a.md
      Type: approval_request, Action: send_email
      Created: 2026-03-02T10:30:00Z

  🔴 #2: PAYMENT_vendor_payment.md
      Type: approval_request, Action: payment
      Created: 2026-03-02T09:15:00Z
```

---

#### `manage_files` - File Operations
```bash
# Handled by orchestrator
# Files moved between:
# Inbox → Needs_Action → Approved → Done
```

**Workflow Folders:**
- `Inbox/` - Raw incoming items
- `Needs_Action/` - Requires action
- `Plans/` - Task plans
- `Pending_Approval/` - Awaiting decision
- `Approved/` - Ready for execution
- `Rejected/` - Declined items
- `Done/` - Completed archive

---

#### `orchestrate_workflow` - Run Orchestrator
```bash
# Start main orchestration loop
python3 scripts/orchestrator.py .

# Orchestrator:
# - Checks Needs_Action folder
# - Triggers Claude for processing
# - Moves files through workflow
# - Updates Dashboard
# - Logs all actions
```

---

## 🔧 Using Skills with Claude Code

### Method 1: Direct Prompt
```bash
cd AI_Employee_Vault

claude --prompt "Generate a plan for processing all pending invoices"
claude --prompt "Create today's CEO briefing"
claude --prompt "List all pending approvals"
```

### Method 2: MCP Tools
Configure in `.claude/mcp.json`:
```json
{
  "mcpServers": {
    "email": {
      "command": "python3",
      "args": ["mcp_servers/email_mcp_server.py"]
    }
  }
}
```

Then in Claude Code conversation:
```
Use the send_email tool to send an update to the team.
```

### Method 3: Skills Interface
```bash
# List skills
python3 scripts/ai_skills.py list

# Get skill info
python3 scripts/ai_skills.py info generate_plan

# Run skill
python3 scripts/ai_skills.py run generate_plan -p task="Process emails"

# Test all skills
python3 scripts/ai_skills.py test --all
```

---

## 📋 Skill Execution Examples

### Example 1: Process Email Flow
```bash
# 1. Gmail watcher detects new email
python3 scripts/gmail_watcher.py .

# 2. Orchestrator triggers Claude
python3 scripts/orchestrator.py .

# 3. Claude creates plan
python3 scripts/plan_generator.py . --auto

# 4. Claude drafts reply
# (Creates draft in Needs_Action)

# 5. Human approves
python3 scripts/approval_manager.py . --approve 1

# 6. Email sent via MCP
# (Logged in Done/)
```

### Example 2: Weekly Briefing Flow
```bash
# 1. Cron triggers on Monday 7 AM
# 2. Briefing generator runs
python3 scripts/briefing_generator.py . --type weekly

# 3. Analyzes:
#    - Completed tasks in Done/
#    - Transactions in Accounting/
#    - Pending items
#    - Business goals

# 4. Generates Briefings/Week_XX_Briefing.md

# 5. Dashboard updated
```

### Example 3: LinkedIn Post Flow
```bash
# 1. Generate post content
python3 scripts/linkedin_poster.py . --draft --type weekly_update

# 2. Review draft in Posts/

# 3. Create approval request
python3 scripts/linkedin_poster.py . --post

# 4. Human approves (move file to Approved)

# 5. Post published to LinkedIn
```

---

## 🔐 Security & Approval Rules

### Auto-Approval Settings

| Action | Auto-Approve | Require Approval |
|--------|-------------|------------------|
| Email to known contact | ✅ Yes (1 recipient) | ❌ New contacts, bulk |
| Payment | ❌ Never | ✅ Always |
| LinkedIn post | ❌ Draft only | ✅ Actual post |
| File delete | ❌ Never | ✅ Always |
| File move within vault | ✅ Yes | ❌ No |

### Configure Rules
Edit `.claude/skills.json`:
```json
{
  "auto_approval_rules": {
    "email_replies": {
      "enabled": true,
      "max_recipients": 1,
      "known_contacts_only": true
    },
    "payments": {
      "enabled": false,
      "max_amount": 0
    }
  }
}
```

---

## 🧪 Testing Skills

### Test Individual Skill
```bash
python3 scripts/ai_skills.py test watch_gmail
python3 scripts/ai_skills.py test send_email
python3 scripts/ai_skills.py test generate_plan
```

### Test All Skills
```bash
python3 scripts/ai_skills.py test --all
```

### Expected Output
```
============================================================
  Test Results: 15/15 passed
============================================================

  ✅ watch_gmail: gmail_watcher.py is available
  ✅ watch_whatsapp: whatsapp_watcher.py is available
  ✅ send_email: email_mcp_server.py is available
  ...
```

---

## 📊 Skills Summary

| Category | Skills | Key Capabilities |
|----------|--------|------------------|
| Perception | 3 | Gmail, WhatsApp, File monitoring |
| Communication | 5 | Email, LinkedIn, Drafts |
| Planning | 2 | Task plans, Strategy |
| Business | 4 | Briefings, Analysis, Audit |
| Workflow | 5 | Approvals, Files, Orchestration |
| **Total** | **19** | Complete AI Employee |

---

## 🎯 Best Practices

1. **Start with watchers** - Enable perception skills first
2. **Review plans** - Let Claude create plans before acting
3. **Use approvals** - Keep human-in-the-loop for sensitive actions
4. **Schedule briefings** - Automated daily/weekly insights
5. **Monitor logs** - Check `Logs/` folder for audit trail
6. **Test regularly** - Run `test --all` after updates

---

## 🛠️ Troubleshooting

### Skill Not Found
```bash
# Ensure script exists
ls -la scripts/[skill_script].py

# Check script is importable
python3 -c "import script_name"
```

### Permission Errors
```bash
# Ensure vault is writable
chmod -R 755 AI_Employee_Vault/
```

### Gmail/LinkedIn Auth Issues
```bash
# Re-authenticate
python3 scripts/gmail_watcher.py .  # For Gmail
python3 scripts/linkedin_poster.py . --login  # For LinkedIn
```

---

**AI Employee Skills Usage Guide v0.2.0**
*Silver Tier - 19 Skills Available*
