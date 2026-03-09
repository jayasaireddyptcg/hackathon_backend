#!/bin/bash
set -e

echo "=== Starting PostgreSQL ==="
sudo service postgresql start
sleep 2

echo "=== Setting postgres password ==="
sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD 'postgres';"

echo "=== Creating database ==="
sudo -u postgres psql -c "SELECT 1 FROM pg_database WHERE datname='medai_db';" | grep -q 1 || sudo -u postgres createdb medai_db
echo "Database medai_db ready"

echo "=== Starting Redis ==="
sudo service redis-server start 2>/dev/null || sudo redis-server --daemonize yes 2>/dev/null || true
sleep 1
redis-cli ping && echo "Redis is up" || echo "Redis may already be running"

echo "=== Done ==="
