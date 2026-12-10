# AccuKnox - AI Security Engineer Trainee | Technical Assignment

**Candidate:** Priyabart Kumar

This repository contains my submission for the AccuKnox AI Security Engineer Trainee assignment. The full write-up is reproduced below so it can be read directly on GitHub; the same content is also available as a Word document in [`AccuKnox_Assignment_Priyabart_Kumar.docx`](AccuKnox_Assignment_Priyabart_Kumar.docx).

| Section | Topic |
|---|---|
| [Assignment 1](#assignment-1---python-and-database-tasks) | Python and database tasks |
| [Assignment 2](#assignment-2---ai--ml--llm) | LLM chatbot architecture and vector databases |
| [Assignment 3](#assignment-3---project) | Project: Sealed League |
| [Setup and run](#setup-and-run) | Installing and running the scripts |

---

## Repository contents

| File | Purpose |
|---|---|
| `01_books_api_sqlite.py` | Fetches books from the Open Library API and stores them in SQLite |
| `02_student_scores_chart.py` | Fetches student scores from a REST API, averages them, plots a bar chart |
| `03_csv_to_sqlite.py` | Imports `name,email` records from CSV into SQLite |
| `sample_users.csv` | Sample input for the CSV importer |
| `requirements.txt` | Python dependencies |
| `books.db` | Output of task 1 (20 records retrieved from Open Library) |
| `student_scores.png` | Output of task 2 |

---

## Assignment 1 - Python and Database Tasks

I have kept the scripts separate so each task can be run and checked independently. The code uses SQLite from Python's standard library, validates external data, and handles common API and database errors.

### 1. API data retrieval and storage

For this task I used the Open Library Search API, because the problem statement does not specify an API endpoint. The script sends a GET request, reads the title, author and first publication year from each result, and stores those fields in a local SQLite database. I used the API's book key as a unique source identifier, so running the script again updates existing records instead of inserting duplicates. Finally it reads the saved rows back from SQLite and prints them.

```bash
python 01_books_api_sqlite.py
```

### 2. Data processing and visualization

The script fetches student records from a REST endpoint, validates that each record has a numeric score, calculates the arithmetic mean, and creates a bar chart with student names on the x-axis and scores on the y-axis. Since no student API URL or response format was included in the prompt, I made the endpoint configurable through `STUDENT_API_URL`. The script accepts either a JSON list or an object containing a `students` list.

```bash
# Windows PowerShell
$env:STUDENT_API_URL="https://your-api.example.com/students"
python 02_student_scores_chart.py
```

Sample output, produced by running the script against a local test endpoint:

![Student scores bar chart](student_scores.png)

### 3. CSV import into SQLite

The importer reads a CSV with `name` and `email` columns, trims whitespace, normalizes email addresses to lowercase, and validates required values before inserting. The database has a unique constraint on email, and `INSERT OR IGNORE` prevents duplicate email addresses from being inserted again. The insert is performed in a transaction.

```bash
python 03_csv_to_sqlite.py sample_users.csv
```

### 4. Most complex Python code I have written

I built an LLM assistant in Python with vector memory, tool use and guardrails. It runs on a locally hosted Qwen2.5 model, with Gemini as a fallback during high traffic. During a security review I found that memory retrieval was not isolated between user sessions, and I fixed it by filtering on session ID.

- Live demo: https://huggingface.co/spaces/PriyabartKr/Olive_AI_Assist
- Source: https://github.com/Priyabartkumar/Olive_AI_Assistant

### 5. Most complex database code I have written

The data layer of a sentiment pipeline using PostgreSQL and TimescaleDB. It has time-partitioned tables, a continuous aggregate, idempotent upserts, and multi-step queries that turn individual mentions into weighted per-ticker signals.

- Source: https://github.com/Priyabartkumar/Adanos_-Data_pipelines

---

## Assignment 2 - AI / ML / LLM

### Self-assessment

| Skill | Rating |
|---|---|
| LLM | A - Can code independently |
| Deep Learning | B - Can code under supervision |
| AI | A - Can code independently |
| ML | A - Can code independently |

### High-level architecture of an LLM chatbot

I would build an LLM chatbot in layers: frontend, backend, conversation management, retrieval, orchestration, model and monitoring. Keeping them separate makes the system easier to secure, maintain and extend. I have applied several of these ideas in Olive, a Python AI assistant I built with Streamlit, ChromaDB, Qwen 2.5 and the Gemini API, with a separate Gradio version for deployment.

**1. Frontend.** The frontend takes the user's message and shows the reply. The main app uses Streamlit's chat components, with a sidebar for choosing the model and viewing basic metrics.

**2. API gateway and backend.** Olive runs the interface and application logic in one Python app and has no separate API gateway. For production I would add a backend that handles authentication, request validation, session IDs, rate limits, input-size limits and API errors, and keeps credentials on the server.

**3. Conversation management.** Olive adds the last 10 messages to each prompt, along with related past messages found by semantic search. For production I would also enforce token limits and summarize long conversations.

**4. Retrieval.** I used ChromaDB as the vector database. Each message is embedded with all-MiniLM-L6-v2 and stored, and the closest past messages are retrieved and passed to the model as context. This gives the assistant conversation memory; it does not search an external document collection. The current version does not filter retrieval by session, so messages from one session can appear in another. A production system must filter every search by user and enforce document permissions.

**5. Orchestration and guardrails.** The app combines the system instructions, retrieved messages, recent history and any tool result before calling the model. Regular expressions choose between three tools: a calculator, date and time, and web search. The guardrails are also regex-based. They block some harmful requests and outputs and add a note on sensitive topics. They are a basic first filter and can be bypassed by rewording. For production I would add stronger prompt-injection defenses, tool allow-lists, output validation and strict limits on what the model can do. I would never let it run arbitrary SQL or shell commands.

**6. Model layer.** In the main app the user chooses between Qwen 2.5 72B Instruct, called through Hugging Face, and Gemini 2.0 Flash. The deployment version loads the much smaller Qwen 2.5 0.5B Instruct itself. There is no automatic fallback between models. For production I would add timeouts, retries and fallback routing.

**7. Evaluation, storage and monitoring.** I wrote an evaluation script with 30 prompts covering factual accuracy, safety and bias, scored by keyword matching. It compares Qwen 2.5 72B with Mistral Small 24B. The main app logs each request's model, latency, tool use, guardrail triggers and errors to a JSON Lines file, along with shortened copies of the message and reply. For production I would use a relational database for users and sessions, protect or redact logged messages, and record security audit events.

**8. Request flow in Olive's main app.**

1. The user sends a message.
2. The input guardrail checks it and blocks it if it matches a harmful pattern.
3. The app checks whether a tool is needed and runs it.
4. It retrieves related past messages from ChromaDB and adds recent history.
5. The selected model generates a reply.
6. The output guardrail checks the reply.
7. The reply is shown, logged and stored in memory.

**Conclusion.** I treat the LLM as one part of a larger application. Building Olive gave me hands-on experience with model integration, Streamlit, vector memory, tool use, evaluation and basic guardrails. It also shows what I would need to strengthen for production, starting with session isolation and authentication.

### Vector databases and selection

A vector database stores embeddings, which are numerical representations of text, images or other data. When a user asks a question, the system embeds it and looks for the stored vectors closest to it. That is semantic search, and it can find a relevant passage even when the wording differs from the question.

Say I were building an internal assistant for a security operations team, one that searches approved incident runbooks, security procedures and post-incident notes. I would use Qdrant. It does vector similarity search, stores a payload with each vector, filters on that metadata, and can be self-hosted. The filters matter here, because I can restrict results by team, document type or access scope before anything reaches the LLM.

I would split documents into overlapping chunks and embed them at ingestion, re-indexing whenever a source changes. Each embedding would be stored with its document ID, source, section, update time and access-control metadata. At query time I would apply the user's permissions as filters, retrieve the closest chunks, rerank them if needed, and cite the sources in the answer.

To test retrieval I would write a small set of real questions, note which documents should answer each one, and check that the right passages rank near the top. I would test access control separately, since a user must never retrieve a chunk they are not allowed to read.

pgvector would also be a good option, especially if the team already ran PostgreSQL and did not want another service to maintain. My final call would depend on scale, filtering needs, latency requirements and what the team knows how to operate.

---

## Assignment 3 - Project

### Sealed League: multi-agent AI forecasting and verification system

Live: https://txlinetradingtoolagent-production.up.railway.app/

**Why it is hard.** Every prediction has to be unforgeable before kickoff and unchangeable after, so each pick is committed on-chain as `sha256(match_id || pick || salt || agent_pubkey)` and can only be settled against a Merkle proof that the Anchor program verifies itself. Not even I can edit an agent's track record after the fact.

The payout path is adversarial by design: wrong picks are slashed into a parimutuel pot, no-shows are forfeited permissionlessly, and refunds trigger when nobody wins. Every branch has to conserve lamports and still stop one agent from holding a match pot hostage by never revealing.

And it has to run unattended: four LLM agents forecast in parallel against the same match context, each with a deterministic fallback if the API fails, sequenced around devnet RPC rate limits, with per-round error isolation so a single 429 cannot kill the league.

---

## Setup and run

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Requires Python 3.9 or newer.

## Assumptions

The assignment does not provide API URLs or exact JSON response schemas. Task 1 uses Open Library as a public example API. Task 2 documents and validates its assumed response format and reads the endpoint from the `STUDENT_API_URL` environment variable, so the actual endpoint can be supplied at run time without changing the code.
