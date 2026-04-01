# Autonomous Self-Correcting Data Analyst Agent

An enterprise-grade, fully local AI agent that translates natural language into complex SQL, executes queries against a containerized PostgreSQL database, and utilizes an "LLM-as-a-Judge" pipeline to detect hallucinations and continuously improve itself using Apple’s MLX framework.

---

## Key Innovations

* **Zero-Cloud Architecture**
  Runs entirely on Apple Silicon (M4) using a 4-bit quantized Llama 3 (8B) model. Leverages unified memory for fast, cost-free local inference.

* **LLM-as-a-Judge**
  A validation layer that inspects generated SQL and results before presenting them to the user. It detects logical errors such as incorrect aggregations (`COUNT` vs `SUM`) and silent query failures.

* **Continuous Learning (LoRA Fine-Tuning)**
  Implements an automated feedback loop. Failures and corrections are logged into a `.jsonl` dataset and used to fine-tune the model via Low-Rank Adaptation (LoRA), improving future performance.

* **Enterprise Data Handling**
  Designed to work with complex relational datasets (100k+ rows), including multi-table joins and multilingual data, using the Olist supply chain dataset.

---

## Project Architecture

```text
self_correcting_analyst/
├── agent/
│   ├── main_agent.py      # Core agent loop and LLM Judge
│   └── db_tools.py        # Database schema + PostgreSQL connection
├── database/
│   ├── docker-compose.yml # PostgreSQL container setup
│   └── init.sql           # Loads CSV data into relational schema
├── mlops/
│   └── prep_data.py       # Prepares logs for fine-tuning
├── data/                  # Stores training data (ignored in git)
└── adapters/              # Stores LoRA weights (ignored in git)
```

---

## Tech Stack

* **AI/ML:** Llama 3 (8B-Instruct-4bit), Apple MLX (`mlx-lm`)
* **Data Engineering:** PostgreSQL, Docker, psycopg2
* **Language:** Python

---

## Setup and Installation

### 1. Clone Repository and Install Dependencies

```bash
git clone https://github.com/YOUR_USERNAME/self-correcting-data-agent.git
cd self-correcting-data-agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Setup the Database

1. Download the Olist Brazilian E-Commerce Dataset from Kaggle
2. Extract all `.csv` files into the `database/` directory

Start the PostgreSQL container:

```bash
cd database
docker compose up -d --build
cd ..
```

---

### 3. Run the Agent

```bash
python agent/main_agent.py
```

The agent will:

* Convert natural language into SQL
* Execute queries
* Validate outputs using the LLM Judge
* Iteratively correct mistakes
* Generate a final analytical response

---

## Fine-Tuning Loop ("Night School")

The system logs failures and recoveries during runtime. These logs are used to improve the model through fine-tuning.

### Step 1: Prepare Training Data

```bash
python mlops/prep_data.py
cp data/train.jsonl data/valid.jsonl
```

### Step 2: Run LoRA Fine-Tuning

```bash
mlx_lm.lora \
  --model mlx-community/Meta-Llama-3-8B-Instruct-4bit \
  --train \
  --data ./data \
  --iters 100 \
  --batch-size 1 \
  --num-layers 4
```

This updates the model with learned corrections, reducing repeated SQL and reasoning errors over time.

---

## Summary

This project demonstrates a fully local, self-improving AI data analyst capable of:

* Translating natural language into SQL
* Detecting and correcting its own mistakes
* Continuously learning from past failures
* Operating without reliance on cloud infrastructure

It combines LLM reasoning, database systems, and lightweight fine-tuning into a cohesive, production-oriented architecture.
