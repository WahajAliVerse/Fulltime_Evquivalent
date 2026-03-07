#!/usr/bin/env bash
# start_ai_employee.sh - Quick start script for AI Employee Bronze Tier

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VAULT_DIR="$SCRIPT_DIR"

echo "=============================================="
echo "  🤖 Personal AI Employee - Bronze Tier"
echo "=============================================="
echo ""
echo "Vault Directory: $VAULT_DIR"
echo ""

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "❌ Error: Python not found. Please install Python 3.13+"
    exit 1
fi

echo "✅ Python found: $($PYTHON_CMD --version)"

# Check Claude Code
if command -v claude &> /dev/null; then
    echo "✅ Claude Code found: $(claude --version 2>&1 | head -1)"
else
    echo "⚠️  Claude Code not found"
    echo "   Install with: npm install -g @anthropic/claude-code"
fi

# Create Drop folder if it doesn't exist
mkdir -p "$VAULT_DIR/Drop"

echo ""
echo "=============================================="
echo "  Starting Filesystem Watcher..."
echo "=============================================="
echo ""
echo "📁 Drop folder: $VAULT_DIR/Drop"
echo "📝 Action files will be created in: $VAULT_DIR/Needs_Action"
echo ""
echo "💡 To test: Drop a file in the Drop folder"
echo "💡 Press Ctrl+C to stop"
echo ""

# Start the watcher
cd "$VAULT_DIR/scripts"
$PYTHON_CMD filesystem_watcher.py "$VAULT_DIR"
