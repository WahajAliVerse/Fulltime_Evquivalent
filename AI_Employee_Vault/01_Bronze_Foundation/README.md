# 🥉 Bronze Tier - Foundation

> **Minimum Viable AI Employee**

---

## 📁 What's In This Folder

| Subfolder | Contents |
|-----------|----------|
| `scripts/` | Core watcher and orchestration scripts |
| `docs/` | Bronze Tier completion documentation |

---

## 📋 Scripts Included

### `base_watcher.py`
Base class for all watcher implementations.

**Purpose:** Provides common functionality for monitoring systems.

**Key Features:**
- Logging setup
- Processed item caching
- Action file creation
- State persistence

---

### `filesystem_watcher.py`
Monitors a drop folder for new files.

**Purpose:** Detect when files are added for processing.

**Usage:**
```bash
python3 filesystem_watcher.py /path/to/vault
```

---

### `orchestrator.py`
Main orchestration loop for the AI Employee.

**Purpose:** Coordinates watchers, Claude Code, and workflow.

**Usage:**
```bash
python3 orchestrator.py /path/to/vault
```

**Features:**
- Monitors Needs_Action folder
- Triggers Claude Code
- Updates Dashboard
- Logs all actions

---

### `ralph_wiggum.py`
Basic Ralph Wiggum loop for task completion.

**Purpose:** Keep Claude working until task is done.

**Usage:**
```bash
python3 ralph_wiggum.py "Task description" --vault /path/to/vault
```

---

## 📖 Documentation

See `docs/BRONZE_TIER_COMPLETE.md` for complete Bronze Tier guide.

---

## ✅ Bronze Tier Checklist

- [x] Obsidian vault with Dashboard, Company Handbook, Business Goals
- [x] File System Watcher
- [x] Basic Orchestrator
- [x] Folder Structure
- [x] Claude Code Integration
- [x] Human-in-the-loop approval system

---

## 🚀 Quick Start

```bash
# Start the orchestrator
python3 orchestrator.py /path/to/vault

# Or drop a file to test
echo "Process this" > Drop/test.txt
```

---

**Tier Level:** Foundation  
**Estimated Time:** 8-12 hours  
**Status:** ✅ Complete
