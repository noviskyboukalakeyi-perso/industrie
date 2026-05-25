import math
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE / 'data' / 'flipkart_310_mix_with_image_urls.csv'
OUTPUT_FILE = BASE / 'data' / 'flipkart_310_mix_with_ids.csv'

TYPE_TO_COLUMN = {
    'laptop': '1',
    'phone': '2',
    'watch': '3',
}


def get_class_labels(n: int) -> list[str]:
    # distribute remainder to A then B then C for a balanced split
    sizes = [n // 3] * 3
    for i in range(n % 3):
        sizes[i] += 1
    labels = []
    labels.extend(['A'] * sizes[0])
    labels.extend(['B'] * sizes[1])
    labels.extend(['C'] * sizes[2])
    return labels


def main() -> None:
    df = pd.read_csv(INPUT_FILE, encoding='utf-8')
    if 'type' not in df.columns:
        raise ValueError('Input dataset must contain a type column')

    # product IDs: laptop_001, phone_042, watch_007
    df = df.reset_index(drop=True)
    df['product_id'] = df['type'].astype(str) + '_' + (df.index + 1).astype(str).str.zfill(3)

    case_ids = []
    for type_value, group in df.groupby('type', sort=False):
        labels = get_class_labels(len(group))
        # sort by popularity estimate if available
        if 'num_ratings' in group.columns and 'num_reviews' in group.columns:
            group_sorted = group.sort_values(['num_ratings', 'num_reviews'], ascending=[False, False])
        else:
            group_sorted = group

        label_map = {}
        for idx, label in zip(group_sorted.index, labels):
            label_map[idx] = label

        for idx in group.index:
            class_letter = label_map[idx]
            column = TYPE_TO_COLUMN.get(type_value, '?')
            case_ids.append(f'{class_letter}{column}')

    df['case_id'] = case_ids

    df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')
    print(f'Wrote {len(df)} rows to {OUTPUT_FILE}')


if __name__ == '__main__':
    main()
