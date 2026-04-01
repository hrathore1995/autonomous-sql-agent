from mlx_lm import load, generate

# This points to a pre-compressed model optimized specifically for Apple Silicon
model_id = "mlx-community/Meta-Llama-3-8B-Instruct-4bit"

print("Downloading and loading model into unified memory... (This will take a few minutes the first time)")
model, tokenizer = load(model_id)

test_prompt = "Write a one-sentence SQL query to select all customers from Canada from a table called 'customers'."

# Llama 3 requires a specific chat template format to understand it is acting as an assistant
messages = [{"role": "user", "content": test_prompt}]
formatted_prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

print("\nGenerating response...\n")
response = generate(model, tokenizer, prompt=formatted_prompt, verbose=True, max_tokens=100)

print("\nFinal Output:")
print(response)