#!/bin/sh
set -e

if [ -n "$DB_HOST" ]; then
  DB_PORT_VAL="${DB_PORT:-5432}"
  echo "Waiting for PostgreSQL at $DB_HOST:$DB_PORT_VAL..."
  python - << EOF
import time, socket
while True:
    try:
        with socket.create_connection(("$DB_HOST", int("$DB_PORT_VAL")), timeout=2):
            break
    except OSError:
        time.sleep(1)
EOF
  echo "PostgreSQL is up!"
fi

echo "Running database migrations..."
python manage.py migrate --noinput

exec "$@"
