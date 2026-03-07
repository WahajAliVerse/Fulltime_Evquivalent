# Claude Code Agent Skills Configuration

This directory contains the configuration for Claude Code Agent Skills that power the AI Employee.

## Setup Instructions

### 1. Install Claude Code

```bash
npm install -g @anthropic/claude-code
```

### 2. Configure MCP Servers

Create or edit the MCP configuration file at `~/.config/claude-code/mcp.json`:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/home/wahaj-ali/Desktop/Full-Time-Equialent/AI_Employee_Vault"]
    }
  }
}
```

### 3. Agent Skills

The AI Employee uses the following Agent Skills:

#### File Management Skill
- Read files from the vault
- Write new files (plans, approvals, logs)
- Move files between folders
- Create directory structures

#### Analysis Skill
- Analyze email content
- Categorize tasks by priority
- Extract action items from messages
- Summarize business metrics

#### Planning Skill
- Create step-by-step plans
- Track task progress
- Identify bottlenecks
- Generate CEO briefings

#### Communication Skill
- Draft email replies
- Create approval requests
- Write status updates
- Generate reports

## Usage

### Running Claude Code Directly

```bash
cd /home/wahaj-ali/Desktop/Full-Time-Equialent/AI_Employee_Vault

# Process pending tasks
claude --prompt "Check the Needs_Action folder and process any pending items"

# Generate weekly briefing
claude --prompt "Review the Business_Goals.md and this week's completed tasks. Generate a CEO Briefing in the Briefings folder."
```

### Using with Orchestrator

The orchestrator automatically triggers Claude Code when there are pending items:

```bash
python scripts/orchestrator.py
```

## Agent Skills Implementation

### Skill 1: Triage Inbox

```
Skill Name: triage_inbox
Description: Review items in /Inbox and categorize them
Input: None
Output: Files moved to appropriate folders
```

### Skill 2: Process Needs Action

```
Skill Name: process_needs_action
Description: Handle items in /Needs_Action folder
Input: None
Output: Action files created, approvals requested, tasks completed
```

### Skill 3: Generate Briefing

```
Skill Name: generate_briefing
Description: Create daily/weekly CEO briefings
Input: Date range (optional)
Output: Briefing file in /Briefings folder
```

### Skill 4: Audit Subscriptions

```
Skill Name: audit_subscriptions
Description: Review transactions for subscription services
Input: None
Output: List of subscriptions flagged for review
```

## Best Practices

1. **Always read Company_Handbook.md** before making decisions
2. **Check Business_Goals.md** for current priorities
3. **Request approval** when uncertain
4. **Log all actions** in the appropriate log file
5. **Update Dashboard.md** after significant actions
6. **Move files** to appropriate folders after processing

## Troubleshooting

### Claude Code Not Found
```bash
npm install -g @anthropic/claude-code
```

### MCP Server Errors
Check that the filesystem path in mcp.json is absolute and correct.

### Permission Issues
Ensure Claude Code has read/write access to the vault directory.
