import re
import time
from pathlib import Path
import requests
import pandas as pd
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE = Path(__file__).resolve().parent
INPUT_FILE = BASE / 'flipkart_310_mix.csv'
OUTPUT_FILE = BASE / 'flipkart_310_mix_with_image_urls.csv'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}
EXCLUDE_RE = re.compile(r'\b(case|cover|charger|screen guard|tempered glass|earbuds|headset|adapter|back cover|cable|protector|watch band|strap|stand|holder|watch strap|screen protector|accessory|earphones|power bank)\b', re.I)
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2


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


def make_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)
    retries = Retry(total=5, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504), allowed_methods=frozenset(['GET', 'POST']))
    adapter = HTTPAdapter(max_retries=retries)
    session.mount('https://', adapter)
    session.mount('http://', adapter)
    return session


def main() -> None:
    df = pd.read_csv(INPUT_FILE, encoding='utf-8')
    session = make_session()

    # determine already-processed items to allow resume
    processed_keys = set()
    if OUTPUT_FILE.exists():
        try:
            existing = pd.read_csv(OUTPUT_FILE, encoding='utf-8')
            for _, r in existing.iterrows():
                processed_keys.add((str(r.get('Name', '')).strip(), str(r.get('type', '')).strip()))
            print(f'Resuming: found {len(processed_keys)} already processed rows')
        except Exception:
            processed_keys = set()

    total = len(df)
    found_count = 0
    for idx, row in df.iterrows():
        key = (str(row.get('Name', '')).strip(), str(row.get('type', '')).strip())
        if key in processed_keys:
            continue

        query = build_search_query(row)
        print(f'[{idx+1}/{total}] Querying: {query}')

        response = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                # use connect/read timeout tuple to avoid long read stalls
                response = session.get('https://www.flipkart.com/search', params={'q': query}, timeout=(5, 15))
                if response.status_code == 200:
                    break
                print('  Search failed', response.status_code, 'attempt', attempt)
            except requests.RequestException as exc:
                print('  Request error', exc, 'attempt', attempt)
            # exponential-ish backoff
            time.sleep(RETRY_DELAY_SECONDS * attempt)

        if response is None or response.status_code != 200:
            print('  Skipping after failures')
            time.sleep(1.0)
            continue

        image_url = find_image_url(response.text, query)
        if image_url:
            print('  Found image URL')
            out_row = row.to_dict()
            out_row['image_url'] = image_url
            # append to CSV immediately to persist progress
            try:
                pd.DataFrame([out_row]).to_csv(OUTPUT_FILE, mode='a', header=not OUTPUT_FILE.exists(), index=False, encoding='utf-8')
                processed_keys.add(key)
                found_count += 1
            except Exception as e:
                print('  Failed to write CSV row:', e)
        else:
            print('  No image URL found')

        # polite delay
        time.sleep(1.0)

    print('Done. Found and saved', found_count, 'new image URLs to', OUTPUT_FILE)


if __name__ == '__main__':
    main()
