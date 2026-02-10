import json
import os
import glob
import re

EPISODES_FILE = os.path.join("podcast_archiver", "episodes.json")
DOWNLOAD_DIR = os.path.join("podcast_archiver", "downloads")
INDEX_FILE = os.path.join("podcast_archiver", "index.html")

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>张小珺播客归档</title>
    <style>
        :root {{
            --bg-color: #f9fafb;
            --card-bg: #ffffff;
            --text-main: #111827;
            --text-secondary: #6b7280;
            --accent: #8b5cf6; /* Podwise purple-ish */
            --border: #e5e7eb;
            --hover: #f3f4f6;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            line-height: 1.5;
            margin: 0;
            padding: 40px 20px;
        }}
        
        .container {{
            max-width: 900px;
            margin: 0 auto;
        }}
        
        .header {{
            margin-bottom: 40px;
            text-align: left;
            border-bottom: 2px solid var(--border);
            padding-bottom: 20px;
        }}
        
        .header h1 {{
            font-size: 2.5rem;
            font-weight: 800;
            margin: 0 0 10px 0;
            letter-spacing: -0.02em;
        }}
        
        .header p {{
            color: var(--text-secondary);
            margin: 0;
            font-size: 1.1rem;
        }}
        
        .episode-card {{
            background: var(--card-bg);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 24px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05), 0 1px 2px rgba(0,0,0,0.06);
            border: 1px solid var(--border);
            display: flex;
            gap: 24px;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }}
        
        .episode-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        }}
        
        .cover-wrapper {{
            flex-shrink: 0;
            width: 160px;
            height: 160px;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            background: #f3f4f6;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        
        .cover-img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
        }}
        
        .cover-placeholder {{
            font-size: 2rem;
            color: #d1d5db;
        }}
        
        .content {{
            flex: 1;
            min-width: 0;
            display: flex;
            flex-direction: column;
        }}
        
        .meta-row {{
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 0.875rem;
            color: var(--text-secondary);
            margin-bottom: 12px;
            font-weight: 500;
        }}
        
        .date-badge {{
            background: #f3f4f6;
            padding: 2px 8px;
            border-radius: 4px;
            color: #4b5563;
        }}
        
        h2 {{
            font-size: 1.25rem;
            font-weight: 700;
            margin: 0 0 16px 0;
            color: var(--text-main);
            line-height: 1.4;
        }}
        
        .player-wrapper {{
            margin-top: auto;
            background: #f9fafb;
            padding: 12px;
            border-radius: 12px;
            border: 1px solid var(--border);
        }}
        
        audio {{
            width: 100%;
            height: 36px;
        }}
        
        .actions {{
            margin-top: 16px;
            display: flex;
            gap: 12px;
        }}
        
        .btn {{
            display: inline-flex;
            align-items: center;
            padding: 6px 12px;
            background: white;
            border: 1px solid var(--border);
            border-radius: 6px;
            color: var(--text-secondary);
            text-decoration: none;
            font-size: 0.875rem;
            font-weight: 500;
            transition: all 0.2s;
        }}
        
        .btn:hover {{
            background: var(--hover);
            color: var(--text-main);
            border-color: #d1d5db;
        }}
        
        @media (max-width: 640px) {{
            .episode-card {{
                flex-direction: column;
            }}
            .cover-wrapper {{
                width: 100%;
                height: auto;
                aspect-ratio: 1/1;
                max-width: 200px;
                margin: 0 auto;
            }}
            .header h1 {{
                font-size: 2rem;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>张小珺商业访谈录</h1>
            <p>Archive • {count} Episodes</p>
        </div>
        
        <div id="content">
            {content}
        </div>
    </div>
</body>
</html>
"""

def sanitize_filename(name):
    return "".join([c for c in name if c.isalnum() or c in (' ', '-', '_')]).strip()

def generate_site():
    print("Generating HTML (Podwise Style)...")
    if not os.path.exists(EPISODES_FILE):
        print("Episodes file missing.")
        return

    with open(EPISODES_FILE, 'r', encoding='utf-8') as f:
        episodes = json.load(f)

    html_content = ""
    img_dir = os.path.join(DOWNLOAD_DIR, "images")
    
    for ep in episodes:
        title = ep['title']
        eid = ep['id']
        pub_date = ep.get('pubDate', 'Unknown Date')
        orig_url = ep.get('url', '#')
        audio_url = ep.get('audio_url', '')
        
        # 1. Image
        img_src = '<div class="cover-wrapper"><div class="cover-placeholder">🎙️</div></div>'
        for ext in ['.jpg', '.png', '.jpeg', '.webp']:
             possible_path = os.path.join(img_dir, f"{eid}{ext}")
             if os.path.exists(possible_path):
                 local_img_path = f"downloads/images/{eid}{ext}"
                 img_src = f'<div class="cover-wrapper"><img src="{local_img_path}" alt="{title}" class="cover-img" loading="lazy"></div>'
                 break

        # 2. Audio (Force Original)
        ext = ".m4a"
        if ".mp3" in audio_url: ext = ".mp3"
        if ".wav" in audio_url: ext = ".wav"
        
        base_filename = f"{sanitize_filename(title)}{ext}"
        base_filepath = os.path.join(DOWNLOAD_DIR, base_filename)
        rel_audio_path = f"downloads/{base_filename}"
        
        # Verify file exists (optional, maybe display warning)
        player_html = ""
        if os.path.exists(base_filepath):
             player_html = f'''
             <div class="player-wrapper">
                <audio controls preload="none">
                    <source src="{rel_audio_path}" type="audio/mp4">
                    Your browser does not support the audio element.
                </audio>
             </div>
             '''
        else:
             player_html = f'<div class="player-wrapper" style="color:#ef4444;text-align:center;">⚠️ 音频文件未下载或丢失</div>'
            
        html_content += f"""
        <div class="episode-card">
            {img_src}
            <div class="content">
                <div class="meta-row">
                    <span class="date-badge">{pub_date}</span>
                    <span>• ID: {eid}</span>
                </div>
                <h2>{title}</h2>
                {player_html}
                <div class="actions">
                    <a href="{orig_url}" target="_blank" class="btn">
                        <span>🔗 小宇宙原网页</span>
                    </a>
                    <!-- Placeholder for future features like transcript -->
                    <a href="#" class="btn" style="pointer-events:none; opacity:0.5;">
                        <span>📝 Show Notes</span>
                    </a>
                </div>
            </div>
        </div>
        """

    full_html = HTML_TEMPLATE.format(content=html_content, count=len(episodes))
    
    with open(INDEX_FILE, 'w', encoding='utf-8') as f:
        f.write(full_html)
    
    print(f"Generated index.html at {INDEX_FILE}")

if __name__ == "__main__":
    generate_site()
