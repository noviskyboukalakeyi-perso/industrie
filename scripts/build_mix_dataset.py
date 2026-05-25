import random
import re
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
INPUT_FILES = {
    'laptop': 'flipkart_laptops.csv',
    'phone': 'flipkart_mobiles.csv',
    'watch': 'flipkart_smart_watch.csv',
}
OUTPUT_FILE = BASE / 'flipkart_310_mix.csv'
SAMPLE_SIZE = 310

RATING_RE = re.compile(r'([0-9,]+)\s*Ratings?')
REVIEW_RE = re.compile(r'([0-9,]+)\s*Reviews?')


def parse_rating_review(value: str) -> tuple[int | None, int | None]:
    if not isinstance(value, str):
        return None, None
    value = value.replace('\xa0', ' ').replace('\u00a0', ' ').strip()
    ratings_match = RATING_RE.search(value)
    reviews_match = REVIEW_RE.search(value)
    def clean_number(text: str | None) -> int | None:
        if not text:
            return None
        return int(text.replace(',', '').strip())
    return clean_number(ratings_match.group(1) if ratings_match else None), clean_number(reviews_match.group(1) if reviews_match else None)


def main() -> None:
    frames = []
    for category, filename in INPUT_FILES.items():
        path = BASE / filename
        df = pd.read_csv(path, encoding='latin1')
        df['type'] = category
        ratings, reviews = zip(*(df['No_of_ratings'].apply(parse_rating_review)))
        df['num_ratings'] = ratings
        df['num_reviews'] = reviews
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True)
    combined = combined.sample(n=min(SAMPLE_SIZE, len(combined)), random_state=42).reset_index(drop=True)
    combined.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')
    print(f'Wrote {len(combined)} rows to {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
