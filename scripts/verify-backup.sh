#!/usr/bin/env bash
# Контроль пригодности резервной копии (ЛР 45).
# Использование: verify-backup.sh <каталог_проверки>
# Каталог должен содержать: cloudapp_reference.dump, SHA256SUMS,
# expected_records.csv, expected_count.txt, expected_structure.csv.
# Коды завершения: 0 - успех; 2 - SHA-256; 3 - список объектов архива;
# 4 - восстановление; 5 - количество записей; 6 - содержимое;
# 7 - структура; 8 - ограничения; 1 - ошибка вызова.
set -u
CHECK_DIR="${1:-}"
[ -n "$CHECK_DIR" ] && [ -d "$CHECK_DIR" ] || { echo "Usage: $0 <check_dir>" >&2; exit 1; }
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PGHOST="${PGHOST:-127.0.0.1}" PGPORT="${PGPORT:-5432}" PGUSER="${PGUSER:-postgres}"
DUMP="$CHECK_DIR/cloudapp_reference.dump"
TEST_DB="cloudapp_verify_$(date +%Y%m%d_%H%M%S)_$$"
REPORT="$CHECK_DIR/verify-report.txt"
: > "$REPORT"
log() { echo "$*" | tee -a "$REPORT"; }
cleanup() { psql -X -q -d postgres -c "DROP DATABASE IF EXISTS \"$TEST_DB\";" >/dev/null 2>&1 || true; }
trap cleanup EXIT

log "Verification started: $(date --iso-8601=seconds)"
if ( cd "$CHECK_DIR" && sha256sum -c SHA256SUMS ) >>"$REPORT" 2>&1; then
  log "SHA-256: PASS"
else
  log "SHA-256: FAIL"; exit 2
fi
if pg_restore --list "$DUMP" > "$CHECK_DIR/archive_contents.txt" 2>>"$REPORT"; then
  log "Archive listing: PASS ($(wc -l < "$CHECK_DIR/archive_contents.txt") lines)"
else
  log "Archive listing: FAIL"; exit 3
fi
if psql -X -q -d postgres -c "CREATE DATABASE \"$TEST_DB\" TEMPLATE template0;" >>"$REPORT" 2>&1 \
   && pg_restore --no-owner --no-privileges --exit-on-error --single-transaction \
        -d "$TEST_DB" "$DUMP" >>"$REPORT" 2>&1; then
  log "Control restore into $TEST_DB: PASS"
else
  log "Control restore: FAIL"; exit 4
fi
psql -X -At -v ON_ERROR_STOP=1 -d "$TEST_DB" -c "SELECT COUNT(*) FROM lr44_lab.backup_test;" > "$CHECK_DIR/.actual_count.txt" 2>>"$REPORT"
if diff -q "$CHECK_DIR/expected_count.txt" "$CHECK_DIR/.actual_count.txt" >/dev/null; then
  log "Record count: PASS ($(cat "$CHECK_DIR/.actual_count.txt"))"
else
  log "Record count: FAIL (expected $(cat "$CHECK_DIR/expected_count.txt"), actual $(cat "$CHECK_DIR/.actual_count.txt"))"; exit 5
fi
psql -X -v ON_ERROR_STOP=1 -d "$TEST_DB" -c "COPY (SELECT id, description, created_at AT TIME ZONE 'UTC' AS created_at_utc FROM lr44_lab.backup_test ORDER BY id) TO STDOUT WITH (FORMAT CSV, HEADER TRUE);" > "$CHECK_DIR/.actual_records.csv" 2>>"$REPORT"
if cmp -s "$CHECK_DIR/expected_records.csv" "$CHECK_DIR/.actual_records.csv"; then
  log "Record content: PASS"
else
  log "Record content: FAIL"; exit 6
fi
psql -X -v ON_ERROR_STOP=1 -d "$TEST_DB" -c "COPY (SELECT ordinal_position, column_name, data_type, is_nullable, is_identity, identity_generation, character_maximum_length, column_default FROM information_schema.columns WHERE table_schema='lr44_lab' AND table_name='backup_test' ORDER BY ordinal_position) TO STDOUT WITH (FORMAT CSV, HEADER TRUE);" > "$CHECK_DIR/.actual_structure.csv" 2>>"$REPORT"
if cmp -s "$CHECK_DIR/expected_structure.csv" "$CHECK_DIR/.actual_structure.csv"; then
  log "Table structure: PASS"
else
  log "Table structure: FAIL"; exit 7
fi
if psql -X -v ON_ERROR_STOP=1 -d "$TEST_DB" -f "$SCRIPT_DIR/verify-constraints.sql" >>"$REPORT" 2>&1; then
  log "Constraints: PASS"
else
  log "Constraints: FAIL"; exit 8
fi
rm -f "$CHECK_DIR/.actual_"*
log "Verification result: PASS"
exit 0
