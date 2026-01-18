#!/bin/bash
# =============================================================================
# TeaBot - Deployment Script
# =============================================================================
# Deploy TeaBot to Oracle Cloud VM
#
# Usage:
#   ./deploy_bot.sh <vm-ip> [ssh-key-path]
#
# Example:
#   ./deploy_bot.sh 140.238.123.45
#   ./deploy_bot.sh 140.238.123.45 ~/.ssh/oracle_vm_key
# =============================================================================

set -e

# Configuration
VM_USER="ubuntu"
BOT_DIR="/home/${VM_USER}/teabot"
SERVICE_NAME="teabot"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Parse arguments
VM_IP=$1
SSH_KEY=${2:-""}

if [ -z "$VM_IP" ]; then
    echo -e "${RED}Error: VM IP address required${NC}"
    echo "Usage: $0 <vm-ip> [ssh-key-path]"
    exit 1
fi

# Build SSH command
if [ -n "$SSH_KEY" ]; then
    SSH_CMD="ssh -i $SSH_KEY ${VM_USER}@${VM_IP}"
    SCP_CMD="scp -i $SSH_KEY"
else
    SSH_CMD="ssh ${VM_USER}@${VM_IP}"
    SCP_CMD="scp"
fi

echo -e "${GREEN}=============================================="
echo "TeaBot Deployment"
echo "=============================================="
echo -e "${NC}"
echo "Target: ${VM_USER}@${VM_IP}:${BOT_DIR}"
echo ""

# =============================================================================
# 1. Test Connection
# =============================================================================

echo -e "${YELLOW}[1/5] Testing SSH connection...${NC}"
${SSH_CMD} "echo 'Connection successful'" || {
    echo -e "${RED}Failed to connect to VM${NC}"
    exit 1
}

# =============================================================================
# 2. Create Backup
# =============================================================================

echo -e "${YELLOW}[2/5] Creating backup on VM...${NC}"
BACKUP_DIR="${BOT_DIR}_backup_$(date +%Y%m%d_%H%M%S)"
${SSH_CMD} "if [ -d ${BOT_DIR}/bot ]; then cp -r ${BOT_DIR}/bot ${BACKUP_DIR}; echo 'Backup created: ${BACKUP_DIR}'; else echo 'No existing bot to backup'; fi"

# =============================================================================
# 3. Upload Bot Code
# =============================================================================

echo -e "${YELLOW}[3/5] Uploading bot code...${NC}"

# Create directory if not exists
${SSH_CMD} "mkdir -p ${BOT_DIR}"

# Upload bot directory
${SCP_CMD} -r bot/ ${VM_USER}@${VM_IP}:${BOT_DIR}/

# Upload core directory (if needed for DB models)
if [ -d "core" ]; then
    ${SCP_CMD} -r core/ ${VM_USER}@${VM_IP}:${BOT_DIR}/
fi

# Upload requirements
${SCP_CMD} requirements-bot.txt ${VM_USER}@${VM_IP}:${BOT_DIR}/requirements.txt

echo "Files uploaded successfully"

# =============================================================================
# 4. Install Dependencies
# =============================================================================

echo -e "${YELLOW}[4/5] Installing dependencies...${NC}"
${SSH_CMD} << 'REMOTE_SCRIPT'
cd ~/teabot
source venv/bin/activate
pip install -r requirements.txt --quiet
echo "Dependencies installed"
REMOTE_SCRIPT

# =============================================================================
# 5. Restart Service
# =============================================================================

echo -e "${YELLOW}[5/5] Restarting bot service...${NC}"
${SSH_CMD} << 'REMOTE_SCRIPT'
sudo systemctl restart teabot
sleep 2
sudo systemctl status teabot --no-pager | head -20
REMOTE_SCRIPT

# =============================================================================
# Summary
# =============================================================================

echo ""
echo -e "${GREEN}=============================================="
echo "Deployment Complete!"
echo "=============================================="
echo -e "${NC}"
echo "📋 Useful commands (run on VM):"
echo "   Check status:  sudo systemctl status teabot"
echo "   View logs:     sudo journalctl -u teabot -f"
echo "   Restart:       sudo systemctl restart teabot"
echo ""
echo "🔧 To SSH into VM:"
echo "   ${SSH_CMD}"
