# Sensor Gap Detective 🔍
**A SQL mini project that cleans messy wearable-sensor data and detects stress windows using window functions.**

Built with plain SQL (SQLite) on simulated data from an ESP32-based stress-monitoring band
(heart rate, skin temperature, motion).

## Concepts used
`LAG()` · `SUM() OVER` · gaps-and-islands · CTEs · views · correlated subqueries · CASE · indexes

## Project structure
```
generate_data.py      -> creates data.sql (669 readings, 2 sessions, with real-world faults)
sql/01_schema.sql     -> tables + index
sql/02_data_quality.sql
sql/03_clean_views.sql   -> clean_readings, reading_segments
sql/04_gap_report.sql    -> where did the band disconnect?
sql/05_stress_windows.sql-> CALM / ACTIVITY / STRESS / LOW_COVERAGE per minute
sql/06_naive_vs_clean.sql-> proof that cleaning matters
run.sh                -> builds the DB and prints every report
```

## How to run
```bash
python3 generate_data.py   # optional, data.sql is already included
bash run.sh                # needs sqlite3 (3.25+ for window functions)
```

## The problem we faced
After every Wi-Fi dropout, the ESP32 reconnected and re-sent buffered packets with
**duplicate timestamps and heart-rate = 0** (sensor still warming up). Plain `AVG()` mixed
these in, dragging averages down, and walking (high HR, high motion) was being flagged as stress.

## Write-up (300 words)
Wearable health devices produce messy data, and this project tackles that mess using only SQL. I simulated two 30-minute sessions from an ESP32-based stress band that records heart rate, skin temperature and motion every five seconds.

The unique problem appeared when the band lost Wi-Fi. After each reconnection, the firmware resent buffered packets with duplicate timestamps and a heart rate of zero, because the pulse sensor was still warming up. A simple AVG() query treated these zeros as real readings, so averages dropped and baselines became wrong. Worse, the naive pipeline flagged walking as stress, since heart rate rises during exercise too. Our first version reported 23 stress minutes. The real figure was 16.

I solved it in layers. First, a data-quality query counted duplicate timestamps and impossible values. Second, a view called clean_readings discards invalid heart rates, then keeps only the latest reading per timestamp using a correlated subquery. Third, I used LAG() to measure the time between consecutive readings, and a running SUM() OVER to number continuous segments, the classic gaps-and-islands technique. This showed exactly where the band disconnected and for how long.

Finally, a stress_windows view groups readings into one-minute buckets, compares each against the person's resting baseline from the first five minutes, and labels it CALM, ACTIVITY, STRESS or LOW_COVERAGE. High heart rate with high motion becomes ACTIVITY, and windows with fewer than eight samples are marked unreliable instead of guessed.

The result is a transparent, reproducible pipeline where every decision is a readable SQL rule. It shows that data cleaning is not a preliminary chore but the core of trustworthy analytics, and the same approach applies to any IoT feed: factory sensors, smart meters or medical monitors, wherever real-world hardware sends imperfect data that must be trusted before anyone acts on it.
