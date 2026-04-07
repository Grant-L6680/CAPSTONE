import csv

# Update this path to your CSV
input_csv = "riddle_results_no_enrichment.csv"



total_rows = 0
total_correct = 0

with open(input_csv, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        total_rows += 1
        # Convert result to int safely, default 0
        result = int(row.get("result", 0))
        total_correct += result

print(f"Total riddles processed: {total_rows}")
print(f"Total correct answers (1s): {total_correct}")
print(f"Score percentage: {total_correct / total_rows * 100:.2f}%")