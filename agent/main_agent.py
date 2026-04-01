import json
from mlx_lm import load, generate
from db_tools import execute_sql, get_database_schema

print("Loading model with custom trained adapters...")
model_id = "mlx-community/Meta-Llama-3-8B-Instruct-4bit"
# We add the adapter_path argument to inject your new training weights!
model, tokenizer = load(model_id, adapter_path="adapters")

user_question = "What is the total revenue (sum of price) from 'delivered' orders containing 'informatica_acessorios' products, purchased by customers in the state of 'SP'?"
schema = get_database_schema()
max_retries = 3

def ask_ai(prompt_text, max_tokens=200):
    """Formats the prompt and generates the raw response."""
    messages = [{"role": "user", "content": prompt_text}]
    formatted_prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    return generate(model, tokenizer, prompt=formatted_prompt, max_tokens=max_tokens, verbose=False)

def log_error_for_training(question, bad_sql, error_msg, good_sql):
    """LLMOps: Saves recovered errors to build our autonomous fine-tuning dataset."""
    log_entry = {
        "question": question,
        "failed_sql": bad_sql,
        "error": error_msg,
        "corrected_sql": good_sql
    }
    with open("data/error_logs.jsonl", "a") as f:
        f.write(json.dumps(log_entry) + "\n")
    print(f"\n💾 [LLMOps] Saved error recovery to data/error_logs.jsonl for future fine-tuning.")

def evaluate_output(question, sql, db_data, report):
    """The strict, non-conversational Senior Judge using Positive Verification."""
    eval_prompt = f"""You are an automated evaluation script.
    Question: {question}
    SQL Executed: {sql}
    Data Returned: {db_data}
    Final Report: {report}

    VERIFICATION CHECKLIST:
    1. Does the SQL Executed contain the word "SUM"?
    2. Does the Final Report contain the exact number "{db_data}"?

    If BOTH checks are true, output the word: PASS
    If ANY check is false, output the word: FAIL

    CRITICAL INSTRUCTION: DO NOT output any other words, conversational text, or explanations. Output ONLY PASS or FAIL.
    """
    # max_tokens set extremely low to physically prevent chatty behavior
    evaluation = ask_ai(eval_prompt, max_tokens=15).strip()
    if "<|eot_id|>" in evaluation:
        evaluation = evaluation.split("<|eot_id|>")[0].strip()
    return evaluation.upper()

print(f"\nUser Question: {user_question}")

attempt = 1
current_error = None
bad_sql_attempt = None

while attempt <= max_retries:
    print(f"\n--- Attempt {attempt} ---")
    
    prompt = f"You are a PostgreSQL expert. Write a SQL query to answer: '{user_question}'\nSchema: {schema}\n"
    
    if current_error:
        prompt += f"Your previous query failed with this feedback: {current_error}\nFix the SQL."
    
    # Aggressively restrict the agent from being conversational
    prompt += " IMPORTANT: RETURN ONLY THE RAW SQL CODE. NO MARKDOWN. NO CONVERSATIONAL TEXT. End with a semicolon (;)."

    print("Agent is writing SQL...")
    raw_output = ask_ai(prompt)
    
    # Parse and clean the SQL output
    clean_sql = raw_output.replace("```sql", "").replace("```", "").strip()
    if ";" in clean_sql:
        clean_sql = clean_sql.split(";")[0] + ";"
    
    print(f"Agent wrote: {clean_sql}")
    
    # Execute against the Docker PostgreSQL database
    result = execute_sql(clean_sql)
    
    if result["status"] == "success":
        # Clean the Python Tuple into a raw string/number to prevent AI confusion
        raw_data = result['data']
        clean_data = str(raw_data[0][0]) if raw_data and isinstance(raw_data, list) and isinstance(raw_data[0], tuple) else str(raw_data)
        
        print(f"Cleaned DB Data: {clean_data}")
        
        print("Translating data to a business report...")
        synthesis_prompt = f"A user asked: '{user_question}'. The database returned exactly this value: {clean_data}. Write a 1-sentence business report answering the user. Do not mention SQL."
        final_answer = ask_ai(synthesis_prompt, max_tokens=50)
        
        if "<|eot_id|>" in final_answer:
            final_answer = final_answer.split("<|eot_id|>")[0].strip()
            
        print(f"Draft Report: {final_answer}")
        
        # Trigger the LLM-as-a-Judge
        print("\n⚖️ Triggering LLM-as-a-Judge Evaluation...")
        judge_feedback = evaluate_output(user_question, clean_sql, clean_data, final_answer)
        
        if "PASS" in judge_feedback and "FAIL" not in judge_feedback:
            print("Evaluation Passed!")
            # If it failed previously but got it right this time, log it for fine-tuning!
            if attempt > 1 and bad_sql_attempt:
                log_error_for_training(user_question, bad_sql_attempt, current_error, clean_sql)
            
            print(f"\n📊 FINAL APPROVED REPORT:\n{final_answer}")
            break
        else:
            print(f"Evaluation Failed: {judge_feedback}")
            # Loop back and try again
            bad_sql_attempt = clean_sql 
            current_error = "The Judge failed this output. Ensure you are using SUM() and accurately reporting the data."
            attempt += 1
            
    else:
        print(f"\nDatabase ERROR: {result['message']}")
        # Loop back and try again
        bad_sql_attempt = clean_sql 
        current_error = result["message"]
        attempt += 1

if attempt > max_retries:
    print("\nAgent failed to fix the error after 3 attempts.")