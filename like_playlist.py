import os
import time
from ytmusicapi import YTMusic

PLAYLIST_ID = "PLAMWb2FMRDcc"
PROGRESS_FILE = "liked_progress.txt"
DELAY_SECONDS = 0.4

yt = YTMusic("browser.json")

# Load already-processed video IDs if resuming
done_ids = set()
if os.path.exists(PROGRESS_FILE):
    with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
        done_ids = {line.strip() for line in f if line.strip()}

print("Fetching playlist tracks...")
playlist = yt.get_playlist(PLAYLIST_ID, limit=None)
tracks = playlist.get("tracks", [])
print(f"Found {len(tracks)} total tracks. ({len(done_ids)} already in progress file)")

liked_count = 0
skipped_count = 0

with open(PROGRESS_FILE, "a", encoding="utf-8") as log:
    for i, track in enumerate(tracks, 1):
        video_id = track.get("videoId")
        title = track.get("title", "Unknown")

        if not video_id or video_id in done_ids or track.get("likeStatus") == "LIKE":
            skipped_count += 1
            continue

        try:
            yt.rate_song(video_id, "LIKE")
            log.write(f"{video_id}\n")
            log.flush()
            done_ids.add(video_id)
            liked_count += 1

            if liked_count % 25 == 0:
                print(f"[{i}/{len(tracks)}] Liked {liked_count} new tracks (Skipped {skipped_count})")

            time.sleep(DELAY_SECONDS)

        except Exception as e:
            print(f"[{i}/{len(tracks)}] Error on '{title}' ({video_id}): {e}")
            print("Pausing 10 seconds before continuing...")
            time.sleep(10.0)

print(f"Done. Liked: {liked_count}, Skipped: {skipped_count}")