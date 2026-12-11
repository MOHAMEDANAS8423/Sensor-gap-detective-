"""Generates data.sql: two simulated wearable-band sessions with realistic ESP32 faults
(WiFi dropouts + duplicate timestamps with invalid sensor values after reconnect)."""
import random
random.seed(42)
rows, rid = [], 0

def phase(minute):
    if minute < 10:  return "rest", 72, 36.6, 0.05
    if minute < 15:  return "walk", 102, 36.7, 0.55
    if minute < 25:  return "stress", 96, 36.1, 0.07
    return "recovery", 78, 36.4, 0.06

sessions = [(1, "S01", 1767000000, [(720, 780), (1200, 1380)]),
            (2, "S02", 1767100000, [(910, 955)])]
for sid, label, start, drops in sessions:
    for i in range(360):
        off = i * 5
        if any(a <= off < b for a, b in drops):
            continue
        # reconnect glitch: just after a dropout, band resends 2 readings with hr=0
        if any(off == b for a, b in drops):
            for _ in range(2):
                rid += 1
                rows.append((rid, sid, start + off, 0, 0.0, 0.0))
        _, hr, t, m = phase(off // 60)
        rid += 1
        rows.append((rid, sid, start + off,
                     round(hr + random.gauss(0, 3)),
                     round(t + random.gauss(0, 0.05), 2),
                     round(max(0, m + random.gauss(0, 0.03)), 2)))

with open("data.sql", "w") as f:
    f.write("INSERT INTO sessions VALUES (1,'S01',1767000000),(2,'S02',1767100000);\n")
    f.write("INSERT INTO readings VALUES\n")
    f.write(",\n".join(f"({a},{b},{c},{d},{e},{g})" for a, b, c, d, e, g in rows) + ";\n")
print(len(rows), "rows")
