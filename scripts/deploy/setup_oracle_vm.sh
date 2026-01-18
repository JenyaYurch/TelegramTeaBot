#!/bin/bash
# =============================================================================
# TeaBot - Oracle Cloud VM Setup Script
# =============================================================================
# Run this script on a fresh Oracle Cloud Free Tier VM (Ubuntu 22.04)
#
# Usage:
#   curl -sSL https://raw.githubusercontent.com/.../setup_oracle_vm.sh | bash
#   OR
#   scp setup_oracle_vm.sh ubuntu@<vm-ip>:~ && ssh ubuntu@<vm-ip> "./setup_oracle_vm.sh"
# =============================================================================

set -e  # Exit on error

echo "=============================================="
echo "TeaBot - Oracle Cloud VM Setup"
echo "=============================================="

# Configuration
BOT_DIR="$HOME/teabot"
PYTHON_VERSION="3.11"
SERVICE_NAME="teabot"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# =============================================================================
# 1. System Update
# =============================================================================

log_info "Updating system packages..."
sudo apt update && sudo apt upgrade -y

# =============================================================================
# 2. Install Python 3.11
# =============================================================================

log_info "Installing Python ${PYTHON_VERSION}..."
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python${PYTHON_VERSION} python${PYTHON_VERSION}-venv python${PYTHON_VERSION}-dev

# Verify Python
python${PYTHON_VERSION} --version
log_info "Python ${PYTHON_VERSION} installed successfully"

# =============================================================================
# 3. Install System Dependencies
# =============================================================================

log_info "Installing system dependencies..."
sudo apt install -y \
    git \
    curl \
    wget \
    htop \
    vim \
    jq

# =============================================================================
# 4. Create Bot Directory
# =============================================================================

log_info "Creating bot directory at ${BOT_DIR}..."
mkdir -p ${BOT_DIR}
cd ${BOT_DIR}

# =============================================================================
# 5. Create Virtual Environment
# =============================================================================

log_info "Creating Python virtual environment..."
python${PYTHON_VERSION} -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# =============================================================================
# 6. Install Bot Dependencies
# =============================================================================

log_info "Installing bot dependencies..."

# Create requirements file with minimal dependencies (NO heavy ML libraries)
cat > requirements.txt << 'EOF'
# TeaBot Dependencies (Thin Client)
# NO torch, transformers, or heavy ML libraries!

# Telegram
python-telegram-bot==20.7

# HTTP client for Databricks API
httpx==0.25.2

# Async SQLite (for fallback cache)
aiosqlite==0.19.0

# Environment variables
python-dotenv==1.0.0

# Retry logic
tenacity==8.2.3

# Database (if using PostgreSQL locally)
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.0
EOF

pip install -r requirements.txt

log_info "Dependencies installed. Total size:"
du -sh venv/

# =============================================================================
# 7. Create Environment File Template
# =============================================================================

log_info "Creating environment file template..."

cat > .env.example << 'EOF'
# =============================================================================
# TeaBot Configuration
# =============================================================================

# Telegram Bot Token (required)
# Get from @BotFather on Telegram
TELEGRAM_TOKEN=your_bot_token_here

# Admin Telegram ID (optional, for alerts)
ADMIN_TELEGRAM_ID=

# =============================================================================
# Databricks Configuration
# =============================================================================

# Databricks Workspace URL
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com

# Databricks Personal Access Token
DATABRICKS_TOKEN=your_databricks_pat_token

# SQL Warehouse ID (for SQL queries)
DATABRICKS_WAREHOUSE_ID=your_warehouse_id

# =============================================================================
# Databricks Endpoints
# =============================================================================

# Model Serving endpoint for embeddings
DATABRICKS_EMBED_ENDPOINT=teabot-embed-endpoint

# Vector Search endpoint
DATABRICKS_VS_ENDPOINT=teabot-vs-endpoint

# Vector Search index name
DATABRICKS_VS_INDEX=teabot.main.tea_embeddings_index

# Foundation Model endpoint for LLM
DATABRICKS_LLM_ENDPOINT=databricks-dbrx-instruct

# =============================================================================
# Bot Settings
# =============================================================================

# Default language (ru/en)
BOT_LANGUAGE=ru

# Enable fallback cache when Databricks is unavailable
FALLBACK_ENABLED=true

# Use mock mode (for testing without Databricks)
MOCK_MODE=false

# Log level (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL=INFO

# Log format (json/simple)
LOG_FORMAT=simple
EOF

# Check if .env exists
if [ ! -f .env ]; then
    cp .env.example .env
    log_warn "Created .env from template. Please edit with your credentials!"
else
    log_info ".env already exists, keeping existing configuration"
fi

# =============================================================================
# 8. Create Systemd Service
# =============================================================================

log_info "Creating systemd service..."

sudo tee /etc/systemd/system/${SERVICE_NAME}.service > /dev/null << EOF
[Unit]
Description=TeaBot Telegram Bot
After=network.target

[Service]
Type=simple
User=${USER}
WorkingDirectory=${BOT_DIR}
Environment=PATH=${BOT_DIR}/venv/bin
EnvironmentFile=${BOT_DIR}/.env
ExecStart=${BOT_DIR}/venv/bin/python -m bot.main
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

# Security hardening
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=read-only
ReadWritePaths=${BOT_DIR}
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
log_info "Systemd service created: ${SERVICE_NAME}"

# =============================================================================
# 9. Create Helper Scripts
# =============================================================================

log_info "Creating helper scripts..."

# Deploy script
cat > deploy.sh << 'DEPLOY_EOF'
#!/bin/bash
# Deploy latest code from git repository

set -e

BOT_DIR="$HOME/teabot"
cd ${BOT_DIR}

echo "📥 Pulling latest changes..."
git pull origin main

echo "🔄 Activating virtual environment..."
source venv/bin/activate

echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo "🔄 Restarting bot service..."
sudo systemctl restart teabot

echo "✅ Deployment complete!"
sudo systemctl status teabot --no-pager
DEPLOY_EOF
chmod +x deploy.sh

# Logs script
cat > logs.sh << 'LOGS_EOF'
#!/bin/bash
# View bot logs

sudo journalctl -u teabot -f --no-pager
LOGS_EOF
chmod +x logs.sh

# Status script
cat > status.sh << 'LOGS_EOF'
#!/bin/bash
# Check bot status

echo "=== Service Status ==="
sudo systemctl status teabot --no-pager

echo ""
echo "=== Recent Logs ==="
sudo journalctl -u teabot -n 20 --no-pager

echo ""
echo "=== Memory Usage ==="
free -h

echo ""
echo "=== Disk Usage ==="
df -h /
LOGS_EOF
chmod +x status.sh

# =============================================================================
# 10. Summary
# =============================================================================

echo ""
echo "=============================================="
echo "Setup Complete!"
echo "=============================================="
echo ""
echo "📁 Bot directory: ${BOT_DIR}"
echo "🐍 Python: $(python --version)"
echo "📦 Venv size: $(du -sh venv/ | cut -f1)"
echo ""
echo "📋 Next Steps:"
echo "   1. Edit .env with your credentials:"
echo "      nano ${BOT_DIR}/.env"
echo ""
echo "   2. Clone your bot code or copy files:"
echo "      git clone <your-repo> ${BOT_DIR}/bot"
echo "      OR"
echo "      scp -r bot/ ubuntu@<vm-ip>:${BOT_DIR}/"
echo ""
echo "   3. Start the bot:"
echo "      sudo systemctl start teabot"
echo "      sudo systemctl enable teabot  # Auto-start on boot"
echo ""
echo "📜 Helper commands:"
echo "   ./deploy.sh  - Deploy latest code"
echo "   ./logs.sh    - View live logs"
echo "   ./status.sh  - Check status"
echo ""
echo "🔧 Service commands:"
echo "   sudo systemctl start teabot"
echo "   sudo systemctl stop teabot"
echo "   sudo systemctl restart teabot"
echo "   sudo systemctl status teabot"
