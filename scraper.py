import urllib.request
import urllib.request
import xml.etree.ElementTree as ET
import json
import time
import os
import sys

# RSS Feed URL for "张小珺Jùn｜商业访谈录"
# Found via research: https://feed.xyzfm.space/dk4yh3pkpjp3
# Found via research: https://feed.xyzfm.space/dk4yh3pkpjp3
RSS_URL = "https://feed.xyzfm.space/dk4yh3pkpjp3"
EPISODES_FILE = os.path.join("podcast_archiver", "episodes.json")

def fetch_rss():
    print(f"Fetching RSS feed: {RSS_URL}")
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        req = urllib.request.Request(RSS_URL, headers=headers)
        with urllib.request.urlopen(req) as response:
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"Failed to fetch RSS: {e}")
        return None

def parse_rss(xml_content):
    print("Parsing RSS feed...")
    try:
        root = ET.fromstring(xml_content)
        channel = root.find('channel')
        items = channel.findall('item')
        
        episodes = []
        for item in items:
            title = item.find('title').text
            # Extract ID from GUID or Link if possible, or just generate one
            guid = item.find('guid').text if item.find('guid') is not None else ""
            link = item.find('link').text if item.find('link') is not None else ""
            pubDate = item.find('pubDate').text if item.find('pubDate') is not None else ""
            
            # Enclosure for audio
            enclosure = item.find('enclosure')
            audio_url = enclosure.get('url') if enclosure is not None else None
            
            # Extract Image (itunes:image)
            image_url = None
            # Check for itunes:image (often namespaced)
            # define namespace dict if needed, or iterate
            for child in item:
                if 'image' in child.tag and 'href' in child.attrib:
                    image_url = child.attrib.get('href')
                    break
            
            # Fallback
            if not image_url:
                 description = item.find('description').text if item.find('description') is not None else ""
                 # Simple regex for src in description
                 import re
                 img_match = re.search(r'src="([^"]+)"', description)
                 if img_match:
                     image_url = img_match.group(1)

            # Simple ID generation or extraction
            eid = None
            if 'episode/' in guid:
                eid = guid.split('episode/')[-1]
            elif 'episode/' in link:
                eid = link.split('episode/')[-1]
            
            # Sanitize ID (remove query params)
            if eid and '?' in eid:
                eid = eid.split('?')[0]
            
            if not eid:
                print(f"Warning: Could not extract EID for {title}")
                continue

            episodes.append({
                "id": eid,
                "title": title,
                "url": link,
                "audio_url": audio_url,
                "image_url": image_url,
                "pubDate": pubDate
            })
            
        print(f"Parsed {len(episodes)} episodes.")
        return episodes
    except Exception as e:
        print(f"Error parsing RSS: {e}")
        return []

def save_episodes(episodes):
    with open(EPISODES_FILE, 'w', encoding='utf-8') as f:
        json.dump(episodes, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(episodes)} episodes to {EPISODES_FILE}")

def main():
    xml = fetch_rss()
    if xml:
        episodes = parse_rss(xml)
        if episodes:
            save_episodes(episodes)

if __name__ == "__main__":
    main()
