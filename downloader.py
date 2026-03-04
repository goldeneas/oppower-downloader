import os
import requests
from tqdm import tqdm
import argparse
from pathlib import Path

def get_bucket(episode):
    """Calculates the bucket range (e.g., 301_400) for a given episode."""
    start = ((episode - 1) // 100) * 100 + 1
    end = ((episode - 1) // 100 + 1) * 100
    return f"{start}_{end}"

def download_episode(episode, output_dir):
    bucket = get_bucket(episode)
    url = f"https://serverfile.club/anime/onepiece/subita/{bucket}/{episode}.mp4"
    filename = f"{episode}.mp4"
    filepath = output_dir / filename

    if filepath.exists():
        print(f"Episode {episode} already exists. Skipping.")
        return True

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(url, stream=True, headers=headers)
        if response.status_code == 404:
            print(f"Episode {episode} not found (404) at {url}")
            return False
        
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(filepath, 'wb') as f, tqdm(
            desc=f"Episode {episode}",
            total=total_size,
            unit='iB',
            unit_scale=True,
            unit_divisor=1024,
        ) as bar:
            for data in response.iter_content(chunk_size=1024):
                size = f.write(data)
                bar.update(size)
        return True
    except Exception as e:
        print(f"Error downloading episode {episode}: {e}")
        if filepath.exists():
            filepath.unlink()
        return False

def main():
    parser = argparse.ArgumentParser(description="One Piece Downloader")
    parser.add_argument("start", type=int, nargs="?", help="Start episode number")
    parser.add_argument("end", type=int, nargs="?", help="End episode number")
    parser.add_argument("--output", "-o", default="downloads", help="Output directory")

    args = parser.parse_args()

    start = args.start
    end = args.end

    if start is None:
        try:
            start = int(input("Enter start episode: "))
        except ValueError:
            print("Invalid input for start episode.")
            return

    if end is None:
        try:
            end = int(input("Enter end episode: "))
        except ValueError:
            print("Invalid input for end episode.")
            return

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    if start > end:
        print("Start episode must be less than or equal to end episode.")
        return

    print(f"Downloading episodes from {start} to {end}...")
    for ep in range(start, end + 1):
        success = download_episode(ep, output_dir)
        if not success:
            print(f"Failed to download episode {ep}. Continuing with next...")

if __name__ == "__main__":
    main()
