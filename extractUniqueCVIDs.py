import csv
from langdetect import detect, LangDetectExcept defaultdict

# Input and output file paths
input_file = "User ids and CVIDs with dates.csv"
output_file = "unique_CVIDs_english_only.csv"

# Read the CSV and group part_text by conversation_id
cvid_texts = defaultdict(list)

with open(input_file, 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        cvid = row['conversation_id']
        text = row.get('part_text', '').strip()
        if text:
            cvid_texts[cvid].append(text)

print(f"Found {len(cvid_texts)} unique CVIDs in total")

# Filter CVIDs where ALL part_text entries are in English
english_only_cvids = set()

for cvid, texts in cvid_texts.items():
    all_english = True
    for text in texts:
        try:
            lang = detect(text)
            if lang != 'en':
                all_english = False
                break
        except LangDetectException:
            # If language detection fails, skip this text
            continue
    
    if all_english:
        english_only_cvids.add(cvid)

print(f"Found {len(english_only_cvids)} CVIDs with all English text")

# Write English-only CVIDs to output file
with open(output_file, 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['conversation_id'])
    for cvid in sorted(english_only_cvids):
        writer.writerow([cvid])

print(f"Extracted {len(english_only_cvids)} English-only CVIDs to '{output_file}'")
