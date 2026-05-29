import re
import os
import urllib.parse
from difflib import get_close_matches

SEED_FILE = "backend/app/seed.py"
IMAGES_DIR = "frontend/images"

def main():
    images = os.listdir(IMAGES_DIR)
    images = [img for img in images if not img.startswith('.')]
    
    with open(SEED_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    def replace_image(match):
        title = match.group(1)
        between = match.group(2)
        
        # Clean title for matching
        clean_title = title.replace('"', '').strip()
        # Find closest match
        img_names = [os.path.splitext(i)[0].strip().lower() for i in images]
        
        # Exact match or fuzzy match
        close = get_close_matches(clean_title.lower(), img_names, n=1, cutoff=0.4)
        
        if close:
            best_match_idx = img_names.index(close[0])
            best_img = images[best_match_idx]
            # URL encode the filename, keeping it clean
            url = f"/images/{urllib.parse.quote(best_img)}"
            replacement = f'"image_url": "{url}"'
            return f'"title": "{title}",{between}{replacement}'
        
        # If no match, return original (but we don't know the original url so we have a problem here if we replace blindly)
        # We matched the image_url line in the regex, let's keep original if we can't find it.
        # But wait, we didn't capture the original url. Let's adjust regex to capture it.
        return match.group(0)

    # Captures: 1: title, 2: content between title and image_url, 3: original image_url
    pattern = r'"title":\s*"(.*?)",([\s\S]*?)"image_url":\s*("[^"]*")'
    
    new_content = re.sub(pattern, replace_image, content)
    
    with open(SEED_FILE, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("Seed file updated!")

if __name__ == "__main__":
    main()
