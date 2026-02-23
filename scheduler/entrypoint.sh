#!/usr/bin/env bash
set -e

: "${RUN_TIME:?RUN_TIME is required (HH:MM)}"
: "${DUMP_TIME:?DUMP_TIME is required (HH:MM)}"
: "${POSTGRES_HOST:?POSTGRES_HOST is required}"
: "${POSTGRES_PORT:?POSTGRES_PORT is required}"
: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${POSTGRES_PASSWORD:?POSTGRES_PASSWORD is required}"
: "${POSTGRESDB_NAME:?POSTGRESDB_NAME is required}"

RUN_HOUR="${RUN_TIME%:*}"
RUN_MIN="${RUN_TIME#*:}"

DUMP_HOUR="${DUMP_TIME%:*}"
DUMP_MIN="${DUMP_TIME#*:}"

CRON_FILE="/etc/cron.d/autoria-cron"

cat > "$CRON_FILE" <<EOF
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

# Run scraper
$RUN_MIN $RUN_HOUR * * * cd /app && python -m prog.main >> /app/dumps/scrape.log 2>&1

# Daily DB dump
$DUMP_MIN $DUMP_HOUR * * * PGPASSWORD="$POSTGRES_PASSWORD" pg_dump -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" "$POSTGRESDB_NAME" > /app/dumps/backup_\$(date +\%F).sql 2>> /app/dumps/dump.err
EOF

chmod 0644 "$CRON_FILE"
crontab "$CRON_FILE"


cron -f