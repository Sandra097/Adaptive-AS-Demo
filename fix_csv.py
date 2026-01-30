import csv

# Read the TSV file and convert to proper CSV
input_file = r"c:\Users\sandraanil\AIProjects\Adaptive AS Demo\Engagement logs Kusto overlap.csv"
output_file = r"c:\Users\sandraanil\AIProjects\Adaptive AS Demo\Engagement_logs_Kusto_overlap_fixed.csv"

# Define column headers based on the data structure
headers = [
    "PageType",
    "Column2",
    "QueryPrefix",
    "Locale",
    "Language",
    "Country",
    "Flags",
    "Timestamp",
    "SessionID",
    "Value1",
    "ID1",
    "ID2",
    "TurnNumber",
    "Query",
    "Flag1",
    "Flag2",
    "Type",
    "Column18",
    "Value2",
    "Latitude",
    "Longitude",
    "Value3",
    "Value4",
    "Date"
]

# Read TSV and write as CSV
with open(input_file, 'r', encoding='utf-8') as infile:
    # Read as tab-separated
    reader = csv.reader(infile, delimiter='\t')
    rows = list(reader)

# Write to CSV with proper comma separation
with open(output_file, 'w', encoding='utf-8', newline='') as outfile:
    writer = csv.writer(outfile, delimiter=',', quoting=csv.QUOTE_MINIMAL)
    # Write header
    writer.writerow(headers)
    # Write data rows
    for row in rows:
        # Pad row if it has fewer columns than headers
        while len(row) < len(headers):
            row.append('')
        # Trim row if it has more columns than headers
        row = row[:len(headers)]
        writer.writerow(row)

print(f"Converted {len(rows)} rows to CSV format")
print(f"Output saved to: {output_file}")
