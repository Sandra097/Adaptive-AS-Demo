"""Verify the generated autosuggest dataset"""
import pandas as pd

df = pd.read_csv('autosuggest_dummy_dataset.csv')

print('=== Dataset Summary ===')
print(f'Total rows: {len(df)}')

print(f'\n=== Unique Users ({df["UserId"].nunique()}) ===')
print(df['UserId'].unique())

print(f'\n=== CVIDs per User ===')
print(df.groupby('UserId')['CVID'].nunique())

print(f'\n=== Rows per EventId (should all be 4) ===')
print(df.groupby('EventId').size().value_counts())

print(f'\n=== Clicks per EventId (should be 0 or 1) ===')
clicks = df[df['SuggestionClick'] == True].groupby('EventId').size()
print(f'EventIds with clicks: {len(clicks)}')
print(f'Max clicks per EventId: {clicks.max() if len(clicks) > 0 else 0}')

print(f'\n=== Markets used ===')
print(df['Market'].unique())

print(f'\n=== Sample of first 12 rows ===')
print(df.head(12).to_string())
