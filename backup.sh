#!/usr/bin/env bash
# Daily database copy, keeps 7 days (same server only)
set -e
mkdir -p "$HOME/backups"
sudo docker exec fraud python -c "import sqlite3;s=sqlite3.connect('data/fraud.db');d=sqlite3.connect('data/backup.db');s.backup(d);d.close()"
sudo docker cp fraud:/srv/data/backup.db "$HOME/backups/fraud-$(date +%u).db"
