# 🤖 AI Employee Agent Skills

> **Complete Skills Registry for Personal AI Employee**

This document defines all Agent Skills available to your AI Employee. Each skill is a reusable capability that Claude Code can invoke to perform specific tasks.

---

## 📋 Skills Overview

| Category | Skills Count | Description |
|----------|-------------|-------------|
| **Perception** | 3 | Gmail, WhatsApp, File System monitoring |
| **Communication** | 4 | Email, LinkedIn, WhatsApp, Draft replies |
| **Planning** | 2 | Task planning, Strategy generation |
| **Business** | 3 | Briefings, Accounting, Audit |
| **Workflow** | 3 | Approvals, File management, Orchestration |
| **Total** | **15** | Complete AI Employee capabilities |

---

## 🧠 Skill Categories

### 1. Perception Skills (Watchers)

These skills monitor external systems for new information.

#### Skill: `watch_gmail`
**Description**: Monitor Gmail for new important emails

**Parameters**:
```json
{
  "vault_path": "string (required)",
  "check_interval": "number (default: 120)",
  "priority_keywords": "array (optional)"
}
```

**Returns**: List of new emails with action files created

**Usage**:
```bash
python3 scripts/gmail_watcher.py /path/to/vault
```

**Example Action File**:
```markdown
---
type: email
from: client@example.com
subject: Invoice Request
received: 2026-03-02T10:30:00Z
priority: high
---
```

---

#### Skill: `watch_whatsapp`
**Description**: Monitor WhatsApp for messages with important keywords

**Parameters**:
```json
{
  "vault_path": "string (required)",
  "check_interval": "number (default: 60)",
  "keywords": "array (optional)"
}
```

**Keywords**: urgent, asap, invoice, payment, help, meeting

**Returns**: List of important WhatsApp messages

**Usage**:
```bash
python3 scripts/whatsapp_watcher.py /path/to/vault
```

---

#### Skill: `watch_filesystem`
**Description**: Monitor drop folder for new files

**Parameters**:
```json
{
  "vault_path": "string (required)",
  "drop_folder": "string (default: Drop/)",
  "check_interval": "number (default: 30)"
}
```

**Returns**: List of new files with metadata

**Usage**:
```bash
python3 scripts/filesystem_watcher.py /path/to/vault
```

---

### 2. Communication Skills

These skills enable outbound communication.

#### Skill: `send_email`
**Description**: Send an email via Gmail API

**Parameters**:
```json
{
  "to": "string (required)",
  "subject": "string (required)",
  "body": "string (required)",
  "html": "boolean (default: false)",
  "attachment_path": "string (optional)"
}
```

**Returns**:
```json
{
  "status": "success|error",
  "message_id": "string",
  "thread_id": "string"
}
```

**Usage**:
```bash
python3 mcp_servers/email_mcp_server.py --test
# Or via MCP in Claude Code
```

**Example**:
```python
# Via Email MCP Server
await email_mcp.send_email({
  "to": "client@example.com",
  "subject": "Invoice #1234",
  "body": "Please find attached...",
  "attachment_path": "/path/to/invoice.pdf"
})
```

---

#### Skill: `create_email_draft`
**Description**: Create a draft email in Gmail (requires approval to send)

**Parameters**:
```json
{
  "to": "string (required)",
  "subject": "string (required)",
  "body": "string (required)",
  "html": "boolean (default: false)"
}
```

**Returns**: Draft ID for later approval

**Usage**:
```bash
python3 mcp_servers/email_mcp_server.py
# Call create_draft tool
```

---

#### Skill: `post_to_linkedin`
**Description**: Post content to LinkedIn

**Parameters**:
```json
{
  "content": "string (required)",
  "post_type": "string (default: general)",
  "image_path": "string (optional)",
  "schedule_time": "string (optional, ISO format)"
}
```

**Post Types**: milestone, announcement, weekly_update, thought_leadership, client_win

**Returns**:
```json
{
  "status": "draft|posted|scheduled",
  "post_id": "string",
  "file_path": "string"
}
```

**Usage**:
```bash
# Create draft
python3 scripts/linkedin_poster.py /vault --draft --type weekly_update

# Post with approval
python3 scripts/linkedin_poster.py /vault --post --type milestone
```

---

#### Skill: `draft_reply`
**Description**: Draft a reply to an email or message

**Parameters**:
```json
{
  "original_message": "string (required)",
  "reply_type": "string (email|whatsapp)",
  "tone": "string (professional|friendly|formal)",
  "key_points": "array (optional)"
}
```

**Returns**: Draft reply text

**Example**:
```markdown
## Reply Draft

Hi [Name],

Thank you for your message regarding [topic].

[Response to their point]

Please let me know if you have any questions.

Best regards,
[Your Name]
```

---

### 3. Planning Skills

These skills generate structured plans and strategies.

#### Skill: `generate_plan`
**Description**: Create a detailed step-by-step plan for a task

**Parameters**:
```json
{
  "task_description": "string (required)",
  "priority": "string (high|medium|low)",
  "context_files": "array (optional)",
  "estimated_time": "string (optional)"
}
```

**Returns**: Plan.md file with:
- Objective
- Priority with justification
- Numbered steps with checkboxes
- Dependencies
- Approval requirements
- Success criteria
- Estimated time

**Usage**:
```bash
python3 scripts/plan_generator.py /vault --task "Process all pending invoices"
```

**Example Output**:
```markdown
---
type: plan
status: pending
created: 2026-03-02T10:30:00Z
estimated_completion: 2 hours
---

# 📋 Plan: Process All Pending Invoices

## Objective
Review, verify, and process all pending invoices in the Needs_Action folder.

## Priority
**Level**: High
**Justification**: Payment deadlines approaching

## Steps
- [ ] Review invoice details (vendor, amount, due date)
- [ ] Verify against purchase orders
- [ ] Check for duplicates
- [ ] Create approval request for payments
- [ ] Schedule payments for approved invoices
- [ ] Update accounting records
- [ ] File processed invoices

## Approval Required
- All payments require human approval

## Success Criteria
- All invoices processed
- No duplicates paid
- Payments scheduled before due dates
```

---

#### Skill: `generate_strategy`
**Description**: Generate a business strategy for a goal

**Parameters**:
```json
{
  "goal": "string (required)",
  "current_state": "string (optional)",
  "timeframe": "string (optional)",
  "constraints": "array (optional)"
}
```

**Returns**: Strategy document with milestones and action items

---

### 4. Business Skills

These skills handle business operations and reporting.

#### Skill: `generate_briefing`
**Description**: Generate a CEO briefing (daily or weekly)

**Parameters**:
```json
{
  "briefing_type": "string (daily|weekly) (required)",
  "date": "string (optional, ISO format)",
  "include_financials": "boolean (default: true)",
  "include_metrics": "boolean (default: true)"
}
```

**Returns**: Briefing.md file in Briefings/ folder

**Usage**:
```bash
# Daily briefing
python3 scripts/briefing_generator.py /vault --type daily

# Weekly briefing
python3 scripts/briefing_generator.py /vault --type weekly

# Specific date
python3 scripts/briefing_generator.py /vault --type daily --date 2026-03-02
```

**Briefing Sections**:
- Executive Summary
- Completed Tasks
- Financial Summary
- Pending Items
- Bottlenecks
- Proactive Suggestions
- Key Metrics

---

#### Skill: `analyze_transactions`
**Description**: Analyze accounting transactions for insights

**Parameters**:
```json
{
  "start_date": "string (required, ISO format)",
  "end_date": "string (required, ISO format)",
  "categories": "array (optional)"
}
```

**Returns**:
```json
{
  "total_revenue": "number",
  "total_expenses": "number",
  "subscriptions": "array",
  "unusual_transactions": "array",
  "trends": "array"
}
```

**Usage**:
```python
# Via briefing generator or directly
python3 scripts/briefing_generator.py /vault --type weekly
```

---

#### Skill: `audit_subscriptions`
**Description**: Review and flag subscriptions for cancellation

**Parameters**:
```json
{
  "threshold_days": "number (default: 30)",
  "threshold_increase": "number (default: 20)"
}
```

**Rules**:
- Flag if no login in 30 days
- Flag if cost increased > 20%
- Flag if duplicate functionality

**Returns**: List of subscriptions to review

---

### 5. Workflow Skills

These skills manage workflows and approvals.

#### Skill: `request_approval`
**Description**: Create an approval request for human review

**Parameters**:
```json
{
  "action_type": "string (required)",
  "action_details": "object (required)",
  "reason": "string (required)",
  "deadline": "string (optional)"
}
```

**Action Types**: payment, email_send, social_post, file_delete, subscription_cancel

**Returns**: Approval request file in Pending_Approval/

**Example**:
```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
created: 2026-03-02T10:30:00Z
---

# Payment Approval Required

## Details
- Amount: $500.00
- To: Client A
- For: Invoice #1234

## To Approve
Move this file to /Approved folder.
```

---

#### Skill: `process_approval`
**Description**: Process approved items (move to execution)

**Parameters**:
```json
{
  "approval_file": "string (required)",
  "action": "string (approve|reject)",
  "reason": "string (for reject)"
}
```

**Returns**: Status of approval processing

**Usage**:
```bash
python3 scripts/approval_manager.py /vault --approve 1
python3 scripts/approval_manager.py /vault --reject 2 --reason "Not needed"
```

---

#### Skill: `manage_files`
**Description**: Move files between workflow folders

**Parameters**:
```json
{
  "source_file": "string (required)",
  "source_folder": "string (required)",
  "destination_folder": "string (required)"
}
```

**Valid Folders**: Inbox, Needs_Action, Plans, Pending_Approval, Approved, Rejected, Done

**Returns**: New file path

---

#### Skill: `orchestrate_workflow`
**Description**: Run the main orchestration loop

**Parameters**:
```json
{
  "vault_path": "string (required)",
  "check_interval": "number (default: 60)",
  "enable_watchers": "boolean (default: true)",
  "enable_claude": "boolean (default: true)"
}
```

**Returns**: Orchestration status and processed items count

**Usage**:
```bash
python3 scripts/orchestrator.py /vault
```

---

## 🔧 Skill Implementation Files

| Skill | Implementation File |
|-------|---------------------|
| `watch_gmail` | `scripts/gmail_watcher.py` |
| `watch_whatsapp` | `scripts/whatsapp_watcher.py` |
| `watch_filesystem` | `scripts/filesystem_watcher.py` |
| `send_email` | `mcp_servers/email_mcp_server.py` |
| `create_email_draft` | `mcp_servers/email_mcp_server.py` |
| `post_to_linkedin` | `scripts/linkedin_poster.py` |
| `draft_reply` | `scripts/linkedin_poster.py` |
| `generate_plan` | `scripts/plan_generator.py` |
| `generate_strategy` | `scripts/plan_generator.py` |
| `generate_briefing` | `scripts/briefing_generator.py` |
| `analyze_transactions` | `scripts/briefing_generator.py` |
| `audit_subscriptions` | `scripts/briefing_generator.py` |
| `request_approval` | `scripts/approval_manager.py` |
| `process_approval` | `scripts/approval_manager.py` |
| `manage_files` | `scripts/orchestrator.py` |
| `orchestrate_workflow` | `scripts/orchestrator.py` |

---

## 📋 Skills Configuration for Claude Code

Add to `.claude/skills.json`:

```json
{
  "skills": {
    "perception": [
      {
        "name": "watch_gmail",
        "enabled": true,
        "config": {
          "check_interval": 120,
          "priority_keywords": ["urgent", "invoice", "payment"]
        }
      },
      {
        "name": "watch_whatsapp",
        "enabled": true,
        "config": {
          "check_interval": 60,
          "keywords": ["urgent", "asap", "invoice", "payment"]
        }
      },
      {
        "name": "watch_filesystem",
        "enabled": true,
        "config": {
          "check_interval": 30
        }
      }
    ],
    "communication": [
      {
        "name": "send_email",
        "enabled": true,
        "require_approval": true
      },
      {
        "name": "post_to_linkedin",
        "enabled": true,
        "require_approval": true
      }
    ],
    "planning": [
      {
        "name": "generate_plan",
        "enabled": true,
        "auto_generate": true
      }
    ],
    "business": [
      {
        "name": "generate_briefing",
        "enabled": true,
        "schedule": {
          "daily": "07:00",
          "weekly": "Monday 07:00"
        }
      }
    ],
    "workflow": [
      {
        "name": "request_approval",
        "enabled": true,
        "thresholds": {
          "payment": 100,
          "email_recipients": 5
        }
      }
    ]
  }
}
```

---

## 🚀 Using Skills with Claude Code

### Direct Invocation

```bash
# Generate a plan
claude --prompt "Use generate_plan skill to create a plan for processing invoices"

# Create a briefing
claude --prompt "Use generate_briefing skill to create today's CEO briefing"

# Check approvals
claude --prompt "Use process_approval skill to list pending approvals"
```

### Via MCP Tools

```json
// In Claude Code conversation
{
  "tool": "send_email",
  "arguments": {
    "to": "client@example.com",
    "subject": "Update",
    "body": "Here's the update..."
  }
}
```

### Via Python Scripts

```bash
# Any skill can be invoked via its implementation script
python3 scripts/[skill_script].py [arguments]
```

---

## 📊 Skill Execution Flow

```
┌─────────────────┐
│  User Request   │
│  or Trigger     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Skill Router   │
│  (orchestrator) │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌───────┐ ┌───────┐
│Watch  │ │Action │
│Skills │ │Skills │
└───┬───┘ └───┬───┘
    │         │
    └────┬────┘
         │
         ▼
┌─────────────────┐
│  Approval       │
│  (if required)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Execute &      │
│  Log Result     │
└─────────────────┘
```

---

## 🔐 Skill Security & Permissions

### Auto-Approval Thresholds

| Skill | Auto-Approve If | Require Approval If |
|-------|-----------------|---------------------|
| `send_email` | To known contact, < 5 recipients | New contact, bulk send |
| `post_to_linkedin` | Draft only | Actual post |
| `request_approval` | Payment < $100, existing vendor | Payment ≥ $100, new vendor |
| `manage_files` | Create, read, move within vault | Delete, move outside vault |

### Audit Logging

All skill executions are logged:
```json
{
  "timestamp": "2026-03-02T10:30:00Z",
  "skill": "send_email",
  "actor": "claude_code",
  "parameters": {"to": "client@example.com"},
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success"
}
```

---

## 📚 Skill Development Guide

### Creating a New Skill

1. **Define the skill** in this document
2. **Create implementation** in `scripts/` folder
3. **Add to MCP server** if external action required
4. **Update skills config** in `.claude/skills.json`
5. **Test the skill** with test suite
6. **Document usage** with examples

### Skill Template

```python
#!/usr/bin/env python3
"""
skill_name.py - Skill description

Usage:
    python3 skill_name.py /path/to/vault [arguments]
"""

def execute_skill(parameters: dict) -> dict:
    """
    Execute the skill.
    
    Args:
        parameters: Skill parameters
        
    Returns:
        Result dict with status and data
    """
    # Implementation
    return {"status": "success", "data": {}}
```

---

**AI Employee Agent Skills v0.2.0 (Silver Tier)**
*Complete skills registry for Personal AI Employee*
