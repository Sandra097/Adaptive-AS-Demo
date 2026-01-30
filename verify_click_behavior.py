"""Verify the click-stop behavior and full query completion in the dataset"""
import csv
from collections import defaultdict

# Read dataset
with open('autosuggest_dummy_dataset.csv', 'r') as f:
    reader = csv.DictReader(f)
    rows = list(reader)

# Group by CVID
cvids = defaultdict(list)
for row in rows:
    cvids[row['CVID']].append(row)

# Find a CVID with a click
print('=== Example CVID WITH a click (should stop after click) ===')
for cvid, cvid_rows in cvids.items():
    has_click = any(r['SuggestionClick'] == 'true' for r in cvid_rows)
    if has_click:
        prefixes = []
        for r in cvid_rows:
            if r['Prefix'] not in prefixes:
                prefixes.append(r['Prefix'])
        
        user = cvid_rows[0]['UserId']
        print(f'User: {user}')
        print(f'CVID: {cvid}')
        print(f'Prefixes typed: {prefixes[:5]}... (total: {len(prefixes)})')
        
        # Find the click row
        for r in cvid_rows:
            if r['SuggestionClick'] == 'true':
                print(f'Click at prefix: "{r["Prefix"]}" -> Suggestion: "{r["Suggestion"]}"')
        print(f'Last prefix: "{prefixes[-1]}"')
        print()
        break

print('=== Example CVID WITHOUT a click (should end with full query) ===')
for cvid, cvid_rows in cvids.items():
    has_click = any(r['SuggestionClick'] == 'true' for r in cvid_rows)
    user = cvid_rows[0]['UserId']
    if not has_click and user == 'USER_001_SANDRA':
        prefixes = []
        for r in cvid_rows:
            if r['Prefix'] not in prefixes:
                prefixes.append(r['Prefix'])
        
        print(f'User: {user}')
        print(f'CVID: {cvid}')
        print(f'First 3 prefixes: {prefixes[:3]}')
        print(f'Last prefix (full query): "{prefixes[-1]}"')
        print(f'Total prefixes typed: {len(prefixes)}')
        break

print('\n=== User CTR Summary ===')
user_stats = defaultdict(lambda: {'total': 0, 'with_clicks': 0})
for cvid, cvid_rows in cvids.items():
    user = cvid_rows[0]['UserId']
    user_stats[user]['total'] += 1
    if any(r['SuggestionClick'] == 'true' for r in cvid_rows):
        user_stats[user]['with_clicks'] += 1

for user in sorted(user_stats.keys()):
    stats = user_stats[user]
    ctr = (stats['with_clicks'] / stats['total'] * 100) if stats['total'] > 0 else 0
    print(f'{user}: {stats["with_clicks"]}/{stats["total"]} CVIDs with clicks ({ctr:.1f}% CTR)')
