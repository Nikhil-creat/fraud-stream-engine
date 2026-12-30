#!/usr/bin/env bash
# Usage: bash deploy.sh            (HTTP on the server IP)
#        bash deploy.sh my.domain  (HTTPS)
set -euo pipefail
DOMAIN="${1:-}"
if ! swapon --show | grep -q swapfile; then
  sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi
command -v docker >/dev/null || { sudo apt-get update && sudo apt-get install -y docker.io; }
if [ ! -f .env ]; then
  cp .env.example .env
  sed -i "s/^API_KEY=.*/API_KEY=$(openssl rand -hex 24)/" .env
  echo "ENV=production" >> .env
fi
if [ -n "$DOMAIN" ]; then URL="https://$DOMAIN"; BIND="127.0.0.1:8000"
else URL="http://$(curl -fsS https://checkip.amazonaws.com)"; BIND="80"; fi
sed -i "s|^SITE_URL=.*|SITE_URL=$URL|" .env
sudo docker build -t fraud .
sudo docker rm -f fraud caddy 2>/dev/null || true
sudo docker run -d --name fraud --restart unless-stopped --env-file .env -v fraud_data:/srv/data -p "$BIND:8000" fraud
if [ -n "$DOMAIN" ]; then
  sudo docker run -d --name caddy --restart unless-stopped --network host -v caddy_data:/data caddy caddy reverse-proxy --from "$DOMAIN" --to localhost:8000
fi
echo "Live at $URL  (your key: grep API_KEY .env)"
if command -v crontab >/dev/null; then
  { crontab -l 2>/dev/null | grep -v backup.sh || true; echo "0 2 * * * bash $PWD/backup.sh"; } | crontab -
fi
