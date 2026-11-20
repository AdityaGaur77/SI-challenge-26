"""Peek at raw eagle-i year files: header rows + first data row."""
from pull import open_any
from config import RAW

for y in (2014, 2016, 2018, 2022, 2023):
    p = RAW / f"eaglei_{y}.bin"
    if not p.exists():
        continue
    with open_any(p) as r:
        rows = [next(r).rstrip("\n") for _ in range(3)]
    print(f"--- {y} ---")
    for row in rows:
        print(row[:240])
