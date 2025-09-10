import os
import requests
import hashlib
from urllib.parse import urlparse

# Directory to save images
SAVE_DIR = "Fetched_Images"
os.makedirs(SAVE_DIR, exist_ok=True)

# Track hashes to avoid duplicates
downloaded_hashes = set()

def get_file_hash(content):
    """Generate MD5 hash for file content."""
    return hashlib.md5(content).hexdigest()

def download_image(url):
    try:
        # Parse filename from URL
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)

        if not filename:  
            filename = "downloaded_image.jpg"

        save_path = os.path.join(SAVE_DIR, filename)

        # Send GET request
        print(f"Fetching: {url}")
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # Check important headers
        content_type = response.headers.get("Content-Type", "")
        content_length = response.headers.get("Content-Length", None)

        # Only allow image content
        if not content_type.startswith("image/"):
            print(f"⚠️ Skipped: {url} (Not an image, Content-Type: {content_type})")
            return

        # Optional: reject overly large files (e.g., >10MB)
        if content_length and int(content_length) > 10 * 1024 * 1024:
            print(f"⚠️ Skipped: {url} (File too large: {int(content_length)/1024/1024:.2f} MB)")
            return

        # Read content
        content = response.content

        # Prevent duplicates by hashing content
        file_hash = get_file_hash(content)
        if file_hash in downloaded_hashes:
            print(f"⚠️ Skipped: {url} (Duplicate image)")
            return
        downloaded_hashes.add(file_hash)

        # Avoid filename collision → add suffix if file exists
        base, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(save_path):
            save_path = os.path.join(SAVE_DIR, f"{base}_{counter}{ext}")
            counter += 1

        # Save image
        with open(save_path, "wb") as f:
            f.write(content)

        print(f"✅ Saved: {save_path}")

    except requests.exceptions.MissingSchema:
        print(f"❌ Invalid URL format: {url}")
    except requests.exceptions.ConnectionError:
        print(f"❌ Failed to connect: {url}")
    except requests.exceptions.Timeout:
        print(f"❌ Timeout while fetching: {url}")
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP error for {url}: {e}")
    except Exception as e:
        print(f"❌ Unexpected error for {url}: {e}")


if __name__ == "__main__":
    urls = input("Enter image URLs (separate with spaces): ").strip().split()

    for url in urls:
        download_image(url)
