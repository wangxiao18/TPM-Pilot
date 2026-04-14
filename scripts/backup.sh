#!/bin/bash
# TPM-Pilot Database Backup Script

set -e

BACKUP_DIR="${BACKUP_DIR:-./backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/tpm_pilot_${TIMESTAMP}.sql.gz"

mkdir -p "$BACKUP_DIR"

echo "Backing up database..."
docker exec tpm-pilot-postgres-1 pg_dump -U tpm tpm_pilot | gzip > "$BACKUP_FILE"

echo "Backup saved to: $BACKUP_FILE"
echo "Size: $(du -h "$BACKUP_FILE" | cut -f1)"

# Keep only last 30 backups
ls -t "${BACKUP_DIR}"/tpm_pilot_*.sql.gz 2>/dev/null | tail -n +31 | xargs rm -f 2>/dev/null || true
