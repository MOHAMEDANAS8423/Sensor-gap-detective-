#!/usr/bin/env bash
rm -f stress.db
sqlite3 stress.db < sql/01_schema.sql
sqlite3 stress.db < data.sql
sqlite3 stress.db < sql/03_clean_views.sql
sqlite3 stress.db < sql/05_stress_windows.sql
for f in sql/02_data_quality.sql sql/04_gap_report.sql sql/06_naive_vs_clean.sql; do
  echo "== $f"; sqlite3 -header -column stress.db < $f
done
echo "== stress windows"; sqlite3 -header -column stress.db "SELECT * FROM stress_windows ORDER BY label, minute;"
