# 🚀 How to Run Watcher Scripts

> **Complete guide for running all watcher scripts**

---

## 📋 Quick Start

### Easiest Way - Use the Start Script
```bash
cd AI_Employee_Vault
./start_ai_employee.sh
```

This starts the Filesystem Watcher automatically.

---

## 🔍 Watcher Scripts by Tier

### 🥉 Bronze Tier - Filesystem Watcher

**What it does:** Monitors the `Drop/` folder for new files.

**Run Command:**
```bash
cd AI_Employee_Vault/scripts
python3 filesystem_watcher.py ../
```

**Or from root:**
```bash
cd AI_Employee_Vault
python3 scripts/filesystem_watcher.py .
```

**Test it:**
```bash
# In one terminal, start the watcher
python3 scripts/filesystem_watcher.py .

# In another terminal, drop a file
echo "Process this document" > Drop/test.txt

# Watcher will detect it and create action file in Needs_Action/
```

**Options:**
```bash
# Custom check interval (default: 30 seconds)
python3 scripts/filesystem_watcher.py . --interval 60

# Custom drop folder
python3 scripts/filesystem_watcher.py . --drop-folder /path/to/drop
```

---

### 🥈 Silver Tier - Gmail Watcher

**What it does:** Monitors Gmail for important unread emails.

**Setup Required:**
1. Get Gmail credentials from Google Cloud Console
2. Place `credentials.json` in `credentials/` folder
3. First run will create OAuth token

**Run Command:**
```bash
cd AI_Employee_Vault/scripts
python3 gmail_watcher.py ../
```

**First Time Setup:**
```bash
# This will guide you through OAuth
python3 scripts/gmail_watcher.py .

# Follow the link, authenticate, copy code back
```

**Test it:**
```bash
# Send yourself an email with subject "Test - Invoice"
# Wait 2 minutes (default check interval)
# Check Needs_Action/ folder for action file
```

**Options:**
```bash
# Custom check interval (default: 120 seconds)
python3 scripts/gmail_watcher.py . --interval 60

# Custom credentials path
python3 scripts/gmail_watcher.py . --credentials /path/to/credentials.json
```

**Troubleshooting:**
```bash
# If authentication fails, delete token and re-authenticate
rm credentials/gmail_token.json
python3 scripts/gmail_watcher.py .
```

---

### 🥈 Silver Tier - WhatsApp Watcher

**What it does:** Monitors WhatsApp Web for keyword messages.

**Setup Required:**
- First run will open browser for QR code scan
- Session saved for future runs

**Run Command:**
```bash
cd AI_Employee_Vault/scripts
python3 whatsapp_watcher.py ../
```

**First Time Setup:**
```bash
# Browser will open, scan QR code with WhatsApp mobile
python3 scripts/whatsapp_watcher.py .
```

**Test it:**
```bash
# Send yourself a WhatsApp with keyword "urgent"
# Wait 1 minute (default check interval)
# Check Needs_Action/ folder for action file
```

**Options:**
```bash
# Custom check interval (default: 60 seconds)
python3 scripts/whatsapp_watcher.py . --interval 30

# Custom session path
python3 scripts/whatsapp_watcher.py . --session /path/to/session

# Run with visible browser (for debugging)
python3 scripts/whatsapp_watcher.py . --headless false
```

**Troubleshooting:**
```bash
# If session expires, delete and re-scan
rm -rf credentials/whatsapp_session
python3 scripts/whatsapp_watcher.py .
```

---

## 🎯 Running Multiple Watchers

### Option 1: Multiple Terminals
```bash
# Terminal 1 - Filesystem Watcher
python3 scripts/filesystem_watcher.py .

# Terminal 2 - Gmail Watcher
python3 scripts/gmail_watcher.py .

# Terminal 3 - WhatsApp Watcher
python3 scripts/whatsapp_watcher.py .
```

### Option 2: Background Processes
```bash
# Start watchers in background
python3 scripts/filesystem_watcher.py . &
python3 scripts/gmail_watcher.py . &
python3 scripts/whatsapp_watcher.py . &

# To stop all background watchers
pkill -f watcher.py
```

### Option 3: Use Orchestrator (Recommended)
```bash
# Orchestrator manages all watchers
python3 scripts/orchestrator.py .
```

---

## 📊 Orchestrator - Master Controller

**What it does:** Runs all watchers and processes tasks.

**Run Command:**
```bash
cd AI_Employee_Vault/scripts
python3 orchestrator.py ../
```

**Options:**
```bash
# Custom check interval (default: 60 seconds)
python3 scripts/orchestrator.py . --interval 30

# Disable watchers
python3 scripts/orchestrator.py . --no-watchers

# Disable Claude (just monitor)
python3 scripts/orchestrator.py . --no-claude
```

---

## 🛠️ Common Issues

### "Module not found: watchdog"
```bash
# Install dependency
pip3 install watchdog --break-system-packages
```

### "Gmail API not available"
```bash
# Install Gmail dependencies
pip3 install google-api-python-client google-auth-httplib2 google-auth-oauthlib --break-system-packages
```

### "WhatsApp browser won't open"
```bash
# Install Playwright browsers
playwright install chromium
```

### "Permission denied"
```bash
# Make scripts executable
chmod +x scripts/*.py
chmod +x start_ai_employee.sh
```

---

## 📝 Monitoring Watchers

### Check if watchers are running
```bash
# List Python processes
ps aux | grep watcher

# Check logs
tail -f Logs/watcher_*.log
tail -f Logs/orchestrator_*.log
```

### View created action files
```bash
# Check Needs_Action folder
ls -la Needs_Action/

# View latest action file
cat Needs_Action/*.md | tail -50
```

---

## 🔄 Running as a Service (Linux)

### Using systemd

**Create service file:**
```bash
sudo nano /etc/systemd/system/ai-employee.service
```

**Content:**
```ini
[Unit]
Description=AI Employee Watcher
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/AI_Employee_Vault
ExecStart=/usr/bin/python3 /path/to/AI_Employee_Vault/scripts/orchestrator.py /path/to/AI_Employee_Vault
Restart=always

[Install]
WantedBy=multi-user.target
```

**Enable and start:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable ai-employee
sudo systemctl start ai-employee

# Check status
sudo systemctl status ai-employee

# View logs
journalctl -u ai-employee -f
```

---

## 📋 Quick Reference

| Watcher | Command | Interval | Credentials |
|---------|---------|----------|-------------|
| Filesystem | `python3 filesystem_watcher.py .` | 30s | None |
| Gmail | `python3 gmail_watcher.py .` | 120s | OAuth |
| WhatsApp | `python3 whatsapp_watcher.py .` | 60s | QR Scan |
| Orchestrator | `python3 orchestrator.py .` | 60s | All |

---

## 🚀 Quick Start Commands

```bash
# Navigate to vault
cd /path/to/AI_Employee_Vault

# Start all watchers (easiest)
./start_ai_employee.sh

# Or start orchestrator
python3 scripts/orchestrator.py .

# Or start individual watcher
python3 scripts/filesystem_watcher.py .
python3 scripts/gmail_watcher.py .
python3 scripts/whatsapp_watcher.py .
```

---

**Last Updated:** 2026-03-07  
**Version:** 0.3.0 (Gold Tier)
