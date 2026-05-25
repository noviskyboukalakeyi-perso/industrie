import re
import time
from pathlib import Path
import requests
import pandas as pd
from bs4 import BeautifulSoup

BASE = Path(__file__).resolve().parent
INPUT_FILE = BASE / 'flipkart_310_mix.csv'
OUTPUT_FILE = BASE / 'flipkart_310_mix_with_images.csv'
IMAGE_DIR = BASE / 'images'
IMAGE_DIR.mkdir(exist_ok=True)
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}
EXCLUDE_RE = re.compile(r'\b(case|cover|charger|screen guard|tempered glass|earbuds|headset|adapter|back cover|cable|protector|watch band|strap|stand|holder|watch strap|screen protector|accessory|earphones|power bank)\b', re.I)
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 3


def sanitize_filename(value: str) -> str:
    value = re.sub(r'[^A-Za-z0-9 _\-]', '', value)
    value = re.sub(r'\s+', '_', value).strip('_')
    return value[:120]


def build_search_query(row: pd.Series) -> str:
    parts = [str(row.get('Brand', '')).strip(), str(row.get('Name', '')).strip()]
    return ' '.join(p for p in parts if p)


def find_image_url(html: str, query: str) -> str | None:
    soup = BeautifulSoup(html, 'html.parser')
    query_tokens = {tok for tok in re.findall(r"\w+", query.lower()) if len(tok) > 2}
    candidates = []
    for img in soup.find_all('img'):
        src = img.get('src') or img.get('data-src') or img.get('data-image')
        alt = (img.get('alt') or '').strip()
        if not src:
            continue
        if src.startswith('//'):
            src = 'https:' + src
        if not src.startswith('http'):
            continue
        if EXCLUDE_RE.search(alt):
            continue
        alt_lower = alt.lower()
        if not query_tokens.intersection(set(re.findall(r"\w+", alt_lower))):
            continue
        score = len(query_tokens.intersection(set(re.findall(r"\w+", alt_lower))))
        candidates.append((score, src, alt))
    if not candidates:
        return None
    candidates.sort(key=lambda item: (item[0], len(item[2])), reverse=True)
    return candidates[0][1]


def download_image(session: requests.Session, url: str, destination: Path) -> bool:
    try:
        response = session.get(url, timeout=20)
        if response.status_code != 200:
            return False
        content_type = response.headers.get('Content-Type', '')
        if 'image' not in content_type:
            return False
        destination.write_bytes(response.content)
        return True
    except requests.RequestException:
        return False


def main() -> None:
    df = pd.read_csv(INPUT_FILE, encoding='utf-8')
    results = []
    total = len(df)
    session = requests.Session()
    session.headers.update(HEADERS)
    for index, row in df.iterrows():
        query = build_search_query(row)
        print(f'[{index + 1}/{total}] Searching Flipkart for: {query}')
        response = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = session.get('https://www.flipkart.com/search', params={'q': query}, timeout=20)
                if response.status_code == 200:
                    break
                print('  Search failed:', response.status_code, 'attempt', attempt)
            except requests.RequestException as exc:
                print('  Search request exception:', exc, 'attempt', attempt)
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY_SECONDS)
        if response is None or response.status_code != 200:
            print('  Skipping after search failures.')
            time.sleep(1.0)
            continue

        image_url = find_image_url(response.text, query)
        if not image_url:
            print('  No image found for query.')
            time.sleep(1.0)
            continue

        image_name = sanitize_filename(f"{row['type']}_{index}_{row['Brand']}_{row['Name']}")
        ext = Path(image_url.split('?')[0]).suffix or '.jpg'
        destination = IMAGE_DIR / f'{image_name}{ext}'
        if download_image(session, image_url, destination):
            row['image_url'] = image_url
            row['image_path'] = str(destination.relative_to(BASE))
            results.append(row)
            print('  Image saved:', destination.name)
        else:
            print('  Failed to download image URL:', image_url)
        time.sleep(1.0)

    if results:
        output_df = pd.DataFrame(results)
        output_df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')
        print(f'Wrote {len(output_df)} rows with images to {OUTPUT_FILE}')
    else:
        print('No rows with images were saved.')


if __name__ == '__main__':
    main()
