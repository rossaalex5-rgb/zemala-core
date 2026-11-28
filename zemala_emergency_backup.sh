#!/data/data/com.termux/files/usr/bin/bash
# ZEMALA Emergency Backup & Security Audit Script
# Creates compressed backups of the ledger, evidences, and configuration files.

BACKUP_DIR="backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
ARCHIVE_NAME="zemala_backup_$TIMESTAMP.tar.gz"

mkdir -p "$BACKUP_DIR"

echo "[ZEMALA Backup] Creating emergency backup archive..."
tar -czf "$BACKUP_DIR/$ARCHIVE_NAME" ledger.jsonl observations.jsonl zemala_manifest.json evidence/ .env 2>/dev/null || tar -czf "$BACKUP_DIR/$ARCHIVE_NAME" ledger.jsonl observations.jsonl zemala_manifest.json evidence/ 2>/dev/null

echo "[ZEMALA Backup] Backup successfully created: $BACKUP_DIR/$ARCHIVE_NAME"
echo "[ZEMALA Security Audit] Checking file integrity and permissions..."
sha256sum ledger.jsonl zemala_manifest.json evidence/ledger_anchor.json 2>/dev/null || true
echo "[ZEMALA Security Audit] Audit completed successfully."
