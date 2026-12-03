#!/usr/bin/env bash
# ============================================================================
# Jarvis One-Command Deploy
# ============================================================================
# Usage (on fresh Ubuntu/Debian VPS as root or sudo user):
#   curl -fsSL https://raw.githubusercontent.com/yourusername/jarvis/main/deploy.sh | bash -s -- jarvis.yourdomain.com your@email.com
# Or locally:
#   ./deploy.sh jarvis.yourdomain.com your@email.com
# ============================================================================

set -euo pipefail

DOMAIN="${1:-}"
EMAIL="${2:-}"

if [[ -z "$DOMAIN" || -z "$EMAIL" ]]; then
  echo "Usage: $0 <domain> <email>"
  echo "Example: $0 jarvis.example.com admin@example.com"
  exit 1
fi

# ---------------------------------------------------------------------------
# Colors
# ---------------------------------------------------------------------------
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log()   { echo -e "${BLUE}[deploy]${NC} $*"; }
ok()    { echo -e "${GREEN}[✓]${NC} $*"; }
warn()  { echo -e "${YELLOW}[!]${NC} $*"; }
err()   { echo -e "${RED}[✗]${NC} $*"; exit 1; }

# ---------------------------------------------------------------------------
# Detect OS
# ---------------------------------------------------------------------------
if [[ ! -f /etc/os-release ]]; then
  err "Cannot detect OS. Supported: Ubuntu 22.04+/24.04, Debian 12+"
fi
source /etc/os-release
if [[ "$ID" != "ubuntu" && "$ID" != "debian" ]]; then
  err "Unsupported OS: $ID. Use Ubuntu or Debian."
fi
log "Detected: $PRETTY_NAME"

# ---------------------------------------------------------------------------
# Install system packages
# ---------------------------------------------------------------------------
log "Installing system packages..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq \
  curl git ca-certificates gnupg lsb-release \
  python3 python3-venv python3-dev \
  build-essential libssl-dev libffi-dev \
  sqlite3 libsqlite3-dev \
  2>/dev/null | tail -5
ok "System packages installed"

# ---------------------------------------------------------------------------
# Install uv (Python package manager)
# ---------------------------------------------------------------------------
if ! command -v uv &>/dev/null; then
  log "Installing uv..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
ok "uv ready: $(uv --version)"

# ---------------------------------------------------------------------------
# Install Node.js 22 (for web build)
# ---------------------------------------------------------------------------
if ! command -v node &>/dev/null || [[ $(node -v | cut -d. -f1 | tr -d v) -lt 22 ]]; then
  log "Installing Node.js 22..."
  curl -fsSL https://deb.nodesource.com/setup_22.x | bash -
  apt-get install -y -qq nodejs
fi
ok "Node.js ready: $(node -v)"

# ---------------------------------------------------------------------------
# Install Caddy
# ---------------------------------------------------------------------------
if ! command -v caddy &>/dev/null; then
  log "Installing Caddy..."
  apt-get install -y -qq debian-keyring debian-archive-keyring apt-transport-https
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -qq
  apt-get install -y -qq caddy
fi
ok "Caddy ready"

# ---------------------------------------------------------------------------
# Clone / Update repo
# ---------------------------------------------------------------------------
REPO_DIR="/opt/jarvis"
REPO_URL="https://github.com/yourusername/jarvis.git"  # CHANGE THIS

if [[ -d "$REPO_DIR/.git" ]]; then
  log "Updating existing repo..."
  cd "$REPO_DIR"
  git fetch origin
  git reset --hard origin/main
else
  log "Cloning repo..."
  git clone "$REPO_URL" "$REPO_DIR"
  cd "$REPO_DIR"
fi
ok "Repo at $REPO_DIR"

# ---------------------------------------------------------------------------
# Create jarvis user
# ---------------------------------------------------------------------------
if ! id "jarvis" &>/dev/null; then
  log "Creating jarvis user..."
  useradd -r -m -d /home/jarvis -s /bin/bash jarvis
  usermod -aG docker jarvis 2>/dev/null || true
fi
ok "User 'jarvis' ready"

# ---------------------------------------------------------------------------
# Install Python deps (as jarvis user)
# ---------------------------------------------------------------------------
log "Installing Python dependencies..."
sudo -u jarvis -H bash -c "
  cd $REPO_DIR
  export PATH=\"\$HOME/.local/bin:\$PATH\"
  uv sync --frozen
"
ok "Python deps installed"

# ---------------------------------------------------------------------------
# Build web UI (as jarvis user)
# ---------------------------------------------------------------------------
log "Building web dashboard..."
sudo -u jarvis -H bash -c "
  cd $REPO_DIR/apps/desktop
  export PATH=\"\$HOME/.local/bin:\$PATH\"
  npm ci --legacy-peer-deps
  npm run build
"
ok "Web dashboard built"

# ---------------------------------------------------------------------------
# Configure Caddy
# ---------------------------------------------------------------------------
log "Configuring Caddy..."
cat > /etc/caddy/Caddyfile <<EOF
$DOMAIN {
    reverse_proxy localhost:9119
    header {
        Connection upgrade
        Upgrade websocket
    }
    # Optional: increase limits for large uploads
    max_request_body 100MB
}
EOF

systemctl reload caddy
ok "Caddy configured for $DOMAIN (auto-HTTPS via Let's Encrypt)"

# ---------------------------------------------------------------------------
# Create systemd service
# ---------------------------------------------------------------------------
log "Creating systemd service..."
cat > /etc/systemd/system/jarvis.service <<'EOF'
[Unit]
Description=Jarvis AI Agent Dashboard
After=network.target caddy.service
Wants=caddy.service

[Service]
Type=simple
User=jarvis
Group=jarvis
WorkingDirectory=/opt/jarvis
Environment=HERMES_HOME=/home/jarvis/.hermes
Environment=PATH=/home/jarvis/.local/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=/home/jarvis/.local/bin/uv run hermes dashboard --host 0.0.0.0 --port 9119
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal

# Resource limits
LimitNOFILE=65536
MemoryMax=4G

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now jarvis
sleep 3
systemctl status jarvis --no-pager || true
ok "Systemd service installed and started"

# ---------------------------------------------------------------------------
# First-run setup (if needed)
# ---------------------------------------------------------------------------
if [[ ! -f /home/jarvis/.hermes/config.yaml ]]; then
  log "Running first-time setup..."
  sudo -u jarvis -H bash -c "
    cd $REPO_DIR
    export PATH=\"\$HOME/.local/bin:\$PATH\"
    uv run hermes setup --non-interactive || true
  "
  warn "First-run setup attempted. You may need to run 'hermes setup' manually to configure API keys."
fi

# ---------------------------------------------------------------------------
# Verify deployment
# ---------------------------------------------------------------------------
log "Verifying deployment..."
sleep 2

if curl -sf "https://$DOMAIN/api/status" >/dev/null; then
  ok "Backend responding at https://$DOMAIN"
else
  warn "Backend not yet responding. Check logs: journalctl -u jarvis -f"
fi

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
cat <<EOF

${GREEN}═══════════════════════════════════════════════════════════════════${NC}
${GREEN}  JARVIS DEPLOYED SUCCESSFULLY${NC}
${GREEN}═══════════════════════════════════════════════════════════════════${NC}

🌐  Dashboard:  https://$DOMAIN
🔌  API:        https://$DOMAIN/api
🔌  WebSocket:  wss://$DOMAIN/api/pty

📱  Mobile Apps:
    cd /opt/jarvis/web
    npm run build && npx cap sync
    npx cap run ios      # (on Mac)
    npx cap run android

🔧  Management:
    journalctl -u jarvis -f      # Live logs
    systemctl restart jarvis     # Restart backend
    systemctl status jarvis      # Service status
    caddy reload                 # Reload Caddy config

🔐  First-time config (if not done):
    ssh to server, then:
    sudo -u jarvis -H /opt/jarvis/.venv/bin/hermes setup

📝  Next steps:
    1. Open https://$DOMAIN in browser
    2. Complete setup wizard (admin user, API keys)
    3. Build mobile apps (see above)
    4. Configure push notifications (optional)

EOF