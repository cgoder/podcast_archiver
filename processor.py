import json
import os
import subprocess
import urllib.request
import time

EPISODES_FILE = os.path.join("podcast_archiver", "episodes.json")
DOWNLOAD_DIR = os.path.join("podcast_archiver", "downloads")
MAX_SIZE_BYTES = 100 * 1024 * 1024  # 100MB
SEGMENT_TIME = 2700  # 45 minutes in seconds

def download_file(url, filepath):
    if os.path.exists(filepath):
        # Check if file size > 0 to confirm it's not a failed empty file
        if os.path.getsize(filepath) > 0:
            print(f"File already exists: {filepath}")
            return True
        
    print(f"Downloading {url} to {filepath}...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        # Use a large timeout for big files
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=300) as response, open(filepath, 'wb') as out_file:
            block_size = 1024 * 1024 # 1MB chunks
            while True:
                buffer = response.read(block_size)
                if not buffer:
                    break
                out_file.write(buffer)
        return True
    except Exception as e:
        print(f"Download error: {e}")
        if os.path.exists(filepath):
            os.remove(filepath)
        return False


def process_episodes():
    if not os.path.exists(EPISODES_FILE):
        print("Episodes file not found. Run scraper first.")
        return

    with open(EPISODES_FILE, 'r', encoding='utf-8') as f:
        episodes = json.load(f)

    if not os.path.exists(DOWNLOAD_DIR):
        os.makedirs(DOWNLOAD_DIR)
        
    img_dir = os.path.join(DOWNLOAD_DIR, "images")
    if not os.path.exists(img_dir):
        os.makedirs(img_dir)

    # Process ALL episodes (no limit)
    for i, ep in enumerate(episodes):
        title = ep['title']
        eid = ep['id']
        audio_url = ep.get('audio_url')
        image_url = ep.get('image_url')
        
        print(f"[{i+1}/{len(episodes)}] Processing: {title}")

        # 1. Download Image
        if image_url:
            # Determine extension
            ext = os.path.splitext(image_url)[1]
            if not ext or len(ext) > 5: ext = ".jpg"
            img_path = os.path.join(img_dir, f"{eid}{ext}")
            download_file(image_url, img_path)

        # 2. Download Audio
        if audio_url:
            # Determine extension from URL
            ext = ".m4a"
            if ".mp3" in audio_url: ext = ".mp3"
            if ".wav" in audio_url: ext = ".wav"
            
            # Safe filename
            safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip()
            filename = f"{safe_title}{ext}"
            filepath = os.path.join(DOWNLOAD_DIR, filename)
            
            downloaded = download_file(audio_url, filepath)
            
            if downloaded:
                size = os.path.getsize(filepath)
                print(f"File size {size/1024/1024:.2f}MB OK.")
        
        print("-" * 40)

if __name__ == "__main__":
    process_episodes()
