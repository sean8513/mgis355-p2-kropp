"""Build data/fourth_down_attempts.csv from the nflverse play-by-play files.

Run once: python prepare_data.py
Downloads the 2016-2025 season files (about 18 MB each) into raw/ if they are missing,
applies the grain, and writes one row per genuine fourth-down attempt.
The play description (desc) is used to find fake punts and fake field goals and is then
dropped, because it names real players.
"""
import os
import glob
import urllib.request

import pandas as pd

RAW = "raw"
OUT = os.path.join("data", "fourth_down_attempts.csv")
os.makedirs(RAW, exist_ok=True)
os.makedirs("data", exist_ok=True)

for year in range(2016, 2026):
    file = os.path.join(RAW, f"play_by_play_{year}.csv.gz")
    if not os.path.exists(file):
        url = f"https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{year}.csv.gz"
        print("downloading", url)
        urllib.request.urlretrieve(url, file)

cols = ["game_id", "play_id", "season", "season_type", "down", "ydstogo", "yardline_100", "qtr",
        "game_seconds_remaining", "score_differential", "posteam_timeouts_remaining", "play_type",
        "shotgun", "no_huddle", "posteam_type", "roof", "surface", "temp", "wind", "spread_line",
        "total_line", "penalty", "aborted_play", "fourth_down_converted", "fourth_down_failed",
        "touchdown", "epa", "pass", "qb_scramble", "desc"]

files = sorted(glob.glob(os.path.join(RAW, "play_by_play_*.csv.gz")))
pbp = pd.concat([pd.read_csv(f, usecols=cols, low_memory=False) for f in files], ignore_index=True)
print("all plays:", pbp.shape)

a = pbp[(pbp["down"] == 4) & pbp["play_type"].isin(["run", "pass"])].copy()
print("fourth-down run or pass:", len(a))
fake = a["desc"].str.contains("Punt formation|Field Goal formation", case=False, na=False)
a = a[~fake]
a = a[a["penalty"] != 1]
a = a[a["aborted_play"] != 1]
a = a.drop_duplicates(subset=["game_id", "play_id"])
print("genuine attempts:", len(a))

a = a.drop(columns=["desc", "penalty", "aborted_play", "down"])
a.to_csv(OUT, index=False)
print("wrote", OUT, a.shape)

# Fourth-down punts and field goals: used only to price the cost of each mistake (never as features)
k = pbp[(pbp["down"] == 4) & pbp["play_type"].isin(["punt", "field_goal"])
        & (pbp["penalty"] != 1) & (pbp["aborted_play"] != 1)]
k[["season", "play_type", "yardline_100", "epa"]].to_csv(os.path.join("data", "fourth_down_kicks.csv"), index=False)
print("wrote data/fourth_down_kicks.csv", len(k))
