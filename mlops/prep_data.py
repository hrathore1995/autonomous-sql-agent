import json
import os

input_file = "data/error_logs.jsonl"
output_file = "data/train.jsonl"

print(f"Reading error logs from {input_file}...")

if not os.path.exists(input_file):
    print("No error logs found! You need the agent to fail and recover at least once first.")
    exit()

with open(input_file, 'r') as f:
    logs = [json.loads(line) for line in f]

# Format the data into Llama 3's native training structure
with open(output_file, 'w') as f:
    for log in logs:
        # We teach the model the perfect path: Question -> Good SQL
        training_text = f"<|start_header_id|>user<|end_header_id|>\nWrite a SQL query to answer: '{log['question']}'\n<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n{log['corrected_sql']}<|eot_id|>"
        f.write(json.dumps({"text": training_text}) + "\n")

print(f"Successfully formatted {len(logs)} training examples into {output_file}!")