#!/bin/bash
# TPM-Pilot Upgrade Script
# Usage: ./upgrade.sh [version]

set -e

VERSION=${1:-"latest"}
echo "=========================================="
echo "  TPM-Pilot Upgrade"
echo "  Target: ${VERSION}"
echo "=========================================="

# 1. Backup
echo "[1/5] Backing up database..."
./scripts/backup.sh

# 2. Pull new images
echo "[2/5] Pulling new images..."
docker compose -f docker/docker-compose.yml pull 2>/dev/null || true

# 3. Rebuild local services
echo "[3/5] Rebuilding services..."
docker compose -f docker/docker-compose.yml build

# 4. Rolling update
echo "[4/5] Rolling update..."
for service in knowledge agent scheduler plugin auth; do
  echo "  Updating $service..."
  docker compose -f docker/docker-compose.yml up -d --no-deps $service
  sleep 3
done

# 5. Update gateway
echo "[5/5] Updating gateway..."
docker compose -f docker/docker-compose.yml up -d --no-deps gateway

# Cleanup
docker image prune -f 2>/dev/null || true

echo ""
echo "Upgrade complete!"
echo ""
