"""Check the actual time sequences in the generated dataset"""
import csv
from collections import defaultdict

with open('autosuggest_dataset_output.csv', 'r') as f:
    reader = csv.DictReader(f)
    rows = list(reader)

# Group by CVID and get unique events with times
cvid_data = defaultdict(list)
seen = set()
for row in rows:
    key = (row['CVID'], row['EventId'])
    if key not in seen:
        seen.add(key)
        cvid_data[(row['UserId'], row['CVID'])].append({
            'time': row['Time'],
            'prefix': row['Prefix']
        })

print('Sample time sequences by user (first CVID per user):')
shown_users = set()
for (user_id, cvid), events in cvid_data.items():
    if user_id in shown_users:
        continue
    shown_users.add(user_id)
    
    print(f'\n  {user_id} (CVID: {cvid[:10]}...):')
    for i, e in enumerate(events[:8]):
        print(f'    {e["time"]} - "{e["prefix"]}"')
    if len(events) > 8:
        print(f'    ... ({len(events)} total prefixes)')
