#!/usr/bin/env bash
# ============================================================================
# Jarvis Docker Deploy (Alternative - simpler, containerized)
# ============================================================================
# Usage:
#   ./deploy.docker.sh jarvis.yourdomain.com your@email.com
# ============================================================================

set -euo pipefail

DOMAIN="${1:-}"
EMAIL="${2:-}"

if [[ -z "$DOMAIN" || -z "$EMAIL" ]]; then
  echo "Usage: $0 <domain> <email>"
  exit 1
fi

# ---------------------------------------------------------------------------
# Install Docker + Caddy
# ---------------------------------------------------------------------------
apt-get update -qq
apt-get install -y -qq curl ca-certificates gnupg lsb-release

# Docker
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
apt-get update -qq
apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Caddy
apt-get install -y -qq debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list
apt-get update -qq
apt-get install -y -qq caddy

# ---------------------------------------------------------------------------
# Build Jarvis image
# ---------------------------------------------------------------------------
cd /opt
git clone https://github.com/yourusername/jarvis.git 2>/dev/null || cd jarvis && git pull
cd jarvis

docker build -t jarvis-backend .

# ---------------------------------------------------------------------------
# Run container
# ---------------------------------------------------------------------------
docker run -d \
  --name jarvis \
  --restart unless-stopped \
  -p 127.0.0.1:9119:9119 \
  -v jarvis-data:/root/.hermes \
  -v jarvis-logs:/root/.hermes/logs \
  jarvis-backend hermes dashboard --host 0.0.0.0 --port 9119

# ---------------------------------------------------------------------------
# Caddy config
# ---------------------------------------------------------------------------
cat > /etc/caddy/Caddyfile <<EOF
$DOMAIN {
    reverse_proxy localhost:9119
    header { Connection upgrade; Upgrade websocket; }
}
EOF
systemctl reload caddy

echo "✅ Deployed! https://$DOMAIN"
echo "Logs: docker logs -f jarvis"
echo "Setup: docker exec -it jarvis hermes setup"