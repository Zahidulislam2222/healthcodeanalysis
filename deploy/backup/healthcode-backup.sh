#!/usr/bin/env bash
# Daily backup of the native HealthCode runtime on the shared VPS.
# Database: mysqldump as the container's root account (newer mysqldump reads masking policies the app
# user cannot); the credential stays inside the container environment and never reaches the host.
# Content: wp-content archive from the content volume, excluding the release-owned plugin.
# Retention: 7 daily, 4 weekly (Sunday), 3 monthly (1st). Hard links keep promotion cheap.
set -euo pipefail
umask 027

: "${HC_RELEASE_DIR:?set HC_RELEASE_DIR to the active release directory}"
PROJECT="${HC_COMPOSE_PROJECT:-healthcode-native}"
BACKUP_ROOT="${HC_BACKUP_ROOT:-/srv/backups/healthcodeanalysis}"
KEEP_DAILY="${HC_KEEP_DAILY:-7}"
KEEP_WEEKLY="${HC_KEEP_WEEKLY:-4}"
KEEP_MONTHLY="${HC_KEEP_MONTHLY:-3}"

compose=(docker compose -p "$PROJECT" --env-file "$HC_RELEASE_DIR/production.env" -f "$HC_RELEASE_DIR/compose.yaml")
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
work="$BACKUP_ROOT/.incomplete-$stamp"
mkdir -p "$work" "$BACKUP_ROOT/daily" "$BACKUP_ROOT/weekly" "$BACKUP_ROOT/monthly"
trap 'rm -rf "$work"' ERR

started=$(date +%s)
"${compose[@]}" exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysqldump --protocol=TCP -h127.0.0.1 -uroot --single-transaction --set-gtid-purged=OFF --no-tablespaces "$MYSQL_DATABASE"' \
  | gzip -6 > "$work/database.sql.gz"
"${compose[@]}" run --rm -T --no-deps --user 0:0 --entrypoint tar cli \
  --exclude=wp-content/plugins/healthcode-native -C /var/www/html -cf - wp-content \
  | gzip -6 > "$work/wp-content.tar.gz"

# Integrity: both archives decompress, the dump finished, and checksums are recorded.
gzip -t "$work/database.sql.gz" "$work/wp-content.tar.gz"
zcat "$work/database.sql.gz" | tail -n 1 | grep -q "Dump completed"
(cd "$work" && sha256sum database.sql.gz wp-content.tar.gz > SHA256SUMS)
printf '{"created_utc":"%s","seconds":%s,"release":"%s"}\n' "$stamp" "$(( $(date +%s) - started ))" "$(basename "$HC_RELEASE_DIR")" > "$work/backup.json"
mv "$work" "$BACKUP_ROOT/daily/$stamp"
trap - ERR

if [ "$(date -u +%u)" = 7 ]; then cp -al "$BACKUP_ROOT/daily/$stamp" "$BACKUP_ROOT/weekly/$stamp"; fi
if [ "$(date -u +%d)" = 01 ]; then cp -al "$BACKUP_ROOT/daily/$stamp" "$BACKUP_ROOT/monthly/$stamp"; fi
prune() { find "$1" -mindepth 1 -maxdepth 1 -type d | sort -r | tail -n +"$(( $2 + 1 ))" | xargs -r rm -rf --; }
prune "$BACKUP_ROOT/daily" "$KEEP_DAILY"
prune "$BACKUP_ROOT/weekly" "$KEEP_WEEKLY"
prune "$BACKUP_ROOT/monthly" "$KEEP_MONTHLY"
echo "backup $stamp complete"
