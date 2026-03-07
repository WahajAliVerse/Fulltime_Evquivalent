# 🤖 Qwen AI Employee Skills

> **Complete skills interface for Qwen Code to execute AI Employee capabilities**

---

## 🚀 Quick Start

### Execute a Skill
```bash
python3 scripts/qwen_skills.py <skill_name> '<json_parameters>'
```

### Example: Generate a Plan
```bash
python3 scripts/qwen_skills.py generate_plan '{"task": "Process all pending invoices", "priority": "high"}'
```

### Example: List Approvals
```bash
python3 scripts/qwen_skills.py list_approvals
```

### Example: Generate Daily Briefing
```bash
python3 scripts/qwen_skills.py generate_daily_briefing
```

---

## 📋 All Available Skills (21 total)

### Perception Skills (3)

| Skill | Parameters | Description |
|-------|-----------|-------------|
| `watch_gmail` | `check_interval`, `run_once` | Monitor Gmail for important emails |
| `watch_whatsapp` | `check_interval`, `run_once` | Monitor WhatsApp for keyword messages |
| `watch_filesystem` | `check_interval`, `run_once` | Monitor drop folder for new files |

### Communication Skills (5)

| Skill | Parameters | Description |
|-------|-----------|-------------|
| `send_email` | `to`, `subject`, `body`, `html`, `attachment_path` | Send email (creates approval) |
| `create_email_draft` | `to`, `subject`, `body`, `html` | Create draft email |
| `post_to_linkedin` | `content`, `post_type`, `image_path`, `schedule_time` | Post to LinkedIn |
| `draft_linkedin_post` | `post_type`, `custom_data` | Create LinkedIn draft |
| `draft_reply` | `original_message`, `reply_type`, `tone`, `key_points` | Draft a reply |

### Planning Skills (2)

| Skill | Parameters | Description |
|-------|-----------|-------------|
| `generate_plan` | `task_description`, `priority`, `estimated_time` | Create task plan |
| `generate_strategy` | `goal`, `current_state`, `timeframe`, `constraints` | Business strategy |

### Business Skills (5)

| Skill | Parameters | Description |
|-------|-----------|-------------|
| `generate_briefing` | `briefing_type`, `date`, `include_financials`, `include_metrics` | CEO briefing |
| `generate_daily_briefing` | - | Today's daily briefing |
| `generate_weekly_briefing` | - | This week's briefing |
| `analyze_transactions` | `start_date`, `end_date`, `categories` | Financial analysis |
| `audit_subscriptions` | `threshold_days`, `threshold_increase` | Subscription audit |

### Workflow Skills (5)

| Skill | Parameters | Description |
|-------|-----------|-------------|
| `request_approval` | `action_type`, `action_details`, `reason`, `deadline` | Create approval |
| `process_approval` | `file_id`, `action`, `reason` | Approve/reject |
| `list_approvals` | - | List pending approvals |
| `manage_files` | `source_file`, `source_folder`, `destination_folder` | Move files |
| `orchestrate_workflow` | `check_interval`, `enable_watchers`, `enable_claude` | Run orchestrator |

### Utility Skills (2)

| Skill | Parameters | Description |
|-------|-----------|-------------|
| `get_dashboard_status` | - | Get dashboard status |
| `get_skill_info` | - | List available skills |

---

## 💬 Qwen Command Examples

### Generate a Plan
```
User: Create a plan for processing all pending customer emails

Qwen: I'll generate a plan for that task.

Command: python3 scripts/qwen_skills.py generate_plan '{"task": "Process all pending customer emails", "priority": "high"}'
```

### List Pending Approvals
```
User: What approvals are waiting for me?

Qwen: Let me check the pending approvals.

Command: python3 scripts/qwen_skills.py list_approvals
```

### Generate Daily Briefing
```
User: Generate today's CEO briefing

Qwen: I'll generate the daily briefing for you.

Command: python3 scripts/qwen_skills.py generate_daily_briefing
```

### Create Email Draft
```
User: Draft a reply to the client about the project delay

Qwen: I'll draft a professional reply.

Command: python3 scripts/qwen_skills.py draft_reply '{"original_message": "Project is delayed...", "tone": "professional"}'
```

### Request Approval for Payment
```
User: We need to pay the vendor invoice #1234 for $500

Qwen: I'll create an approval request for this payment.

Command: python3 scripts/qwen_skills.py request_approval '{"action_type": "payment", "action_details": {"invoice": "1234", "amount": 500}, "reason": "Vendor invoice payment"}'
```

---

## 🔧 Using Skills in Qwen Code

### Method 1: Direct Execution
```python
import subprocess
import json

def execute_skill(skill_name: str, params: dict):
    cmd = [
        'python3', 'scripts/qwen_skills.py',
        skill_name,
        json.dumps(params)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return json.loads(result.stdout)

# Example
result = execute_skill('generate_plan', {'task': 'Process emails'})
```

### Method 2: Import Module
```python
from qwen_skills import QwenSkills

skills = QwenSkills('/path/to/vault')

# Generate a plan
result = skills.generate_plan('Process all invoices', priority='high')

# List approvals
result = skills.list_approvals()

# Generate briefing
result = skills.generate_daily_briefing()
```

### Method 3: CLI
```bash
# All skills can be called via CLI
python3 scripts/qwen_skills.py <skill> '<json>'
```

---

## 📊 Skill Execution Flow

```
User Request
    │
    ▼
Qwen Code
    │
    ▼
qwen_skills.py
    │
    ▼
┌───────────────────────────────────┐
│  Skill Router                     │
├───────────────────────────────────┤
│  1. Validate parameters           │
│  2. Check permissions             │
│  3. Execute skill script          │
│  4. Return structured result      │
└───────────────────────────────────┘
    │
    ▼
┌───────────────────────────────────┐
│  Result                           │
│  {                                │
│    "status": "success",           │
│    "message": "...",              │
│    "data": {...}                  │
│  }                                │
└───────────────────────────────────┘
```

---

## 🔐 Security & Approvals

### Auto-Approval Rules

| Action | Auto-Approve | Require Approval |
|--------|-------------|------------------|
| Email to known contact | ✅ (1 recipient) | ❌ New contacts, bulk |
| Payment | ❌ Never | ✅ Always |
| LinkedIn post | ❌ Draft only | ✅ Actual post |
| File delete | ❌ Never | ✅ Always |
| File move within vault | ✅ Yes | ❌ No |

### Approval Workflow

1. **Qwen creates approval request** → File in `Pending_Approval/`
2. **Human reviews** → Reads file details
3. **Human approves** → Moves file to `Approved/`
4. **Qwen executes** → Performs the action
5. **Qwen archives** → Moves file to `Done/`

---

## 🧪 Testing Skills

### Test All Skills
```bash
python3 scripts/qwen_skills.py get_skill_info
```

### Test Individual Skill
```bash
python3 scripts/qwen_skills.py get_dashboard_status
```

### Expected Output
```json
{
  "status": "success",
  "needs_action": 0,
  "pending_approval": 0,
  "plans": 0,
  "done_today": 0
}
```

---

## 📋 Skill Response Format

All skills return a consistent format:

```json
{
  "status": "success|error|timeout",
  "message": "Human-readable description",
  "data": {...},  // Skill-specific data
  "file": "/path/to/created/file.md"  // If applicable
}
```

---

## 🛠️ Troubleshooting

### Skill Not Found
```
Error: Unknown skill 'skill_name'

Solution: Run `python3 scripts/qwen_skills.py` to see all available skills
```

### Vault Not Found
```
Error: Vault path does not exist

Solution: Ensure AI_Employee_Vault folder exists
```

### Permission Denied
```
Error: Permission denied

Solution: chmod -R 755 AI_Employee_Vault/
```

---

## 📚 Integration Examples

### Example 1: Morning Routine
```
User: Good morning! What's the status?

Qwen: Let me check your dashboard and generate today's briefing.

1. Get dashboard status
2. Generate daily briefing
3. List pending approvals
4. Summarize for user
```

### Example 2: Process Emails
```
User: Process all pending emails

Qwen: I'll create a plan and start processing.

1. Generate plan for email processing
2. Check Gmail for new emails
3. Draft replies for each
4. Create approval requests
5. Report status to user
```

### Example 3: Weekly Review
```
User: How did we do this week?

Qwen: Let me generate the weekly briefing.

1. Generate weekly briefing
2. Analyze transactions
3. Review completed tasks
4. Identify bottlenecks
5. Present summary
```

---

## 🎯 Best Practices

1. **Always check approvals first** - Use `list_approvals` before new actions
2. **Generate plans for complex tasks** - Use `generate_plan` for multi-step work
3. **Create drafts, not direct actions** - Use `create_email_draft` not `send_email`
4. **Log everything** - All actions are logged in `Logs/` folder
5. **Update dashboard** - Use `get_dashboard_status` to track progress

---

**Qwen AI Employee Skills v0.1.0**
*21 Skills for Complete AI Employee Functionality*
