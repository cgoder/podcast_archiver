import os
import subprocess
import sys
import os

# Set stdout/stderr to utf-8 for Windows console
sys.stdout.reconfigure(encoding='utf-8')

STEPS = [
    ("Scraping Episodes", "scraper.py"),
    ("Processing Audio (Download & Split)", "processor.py"),
    ("Generating HTML", "generator.py")
]

def run_step(name, script):
    print(f"--- {name} ---")
    try:
        # Run python script in the same directory
        script_path = os.path.join(os.path.dirname(__file__), script)
        subprocess.run([sys.executable, script_path], check=True)
        print(f"--- {name} Completed ---\n")
    except subprocess.CalledProcessError as e:
        print(f"!!! {name} FAILED !!!")
        sys.exit(1)

if __name__ == "__main__":
    for name, script in STEPS:
        run_step(name, script)
