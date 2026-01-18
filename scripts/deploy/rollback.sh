#!/bin/bash
# =============================================================================
# TeaBot - Rollback Script
# =============================================================================
# Rollback to previous deployment
#
# Usage:
#   ./rollback.sh <vm-ip> [backup-dir-name]
# =============================================================================

set -e

VM_USER="ubuntu"
BOT_DIR="/home/${VM_USER}/teabot"

VM_IP=$1
BACKUP_NAME=$2

if [ -z "$VM_IP" ]; then
    echo "Error: VM IP address required"
    echo "Usage: $0 <vm-ip> [backup-dir-name]"
    exit 1
fi

SSH_CMD="ssh ${VM_USER}@${VM_IP}"

echo "=============================================="
echo "TeaBot Rollback"
echo "=============================================="

# List available backups if no backup specified
if [ -z "$BACKUP_NAME" ]; then
    echo "Available backups:"
    ${SSH_CMD} "ls -la ~ | grep teabot_backup || echo 'No backups found'"
    echo ""
    echo "Usage: $0 <vm-ip> <backup-dir-name>"
    exit 1
fi

echo "Rolling back to: ${BACKUP_NAME}"

# Perform rollback
${SSH_CMD} << REMOTE_SCRIPT
set -e

BACKUP_PATH=~/${BACKUP_NAME}

if [ ! -d "\${BACKUP_PATH}" ]; then
    echo "Backup not found: \${BACKUP_PATH}"
    exit 1
fi

# Stop service
sudo systemctl stop teabot

# Replace current bot with backup
rm -rf ${BOT_DIR}/bot
cp -r \${BACKUP_PATH} ${BOT_DIR}/bot

# Restart service
sudo systemctl start teabot
sleep 2

echo "Rollback complete!"
sudo systemctl status teabot --no-pager | head -10
REMOTE_SCRIPT

echo ""
echo "✅ Rollback complete!"
