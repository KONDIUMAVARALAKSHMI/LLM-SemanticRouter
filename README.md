# 🤖 LLM-Powered Prompt Router

A Python service that intelligently routes user messages to specialized AI expert personas using a two-step **classify → respond** pipeline.

---

## 🗂 Project Structure

```
llm-prompt-router/
├── src/
│   ├── prompts.py        ← All expert system prompts (configurable)
│   └── router.py         ← Core logic: classify_intent + route_and_respond
├── tests/
│   └── test_router.py    ← 15+ test messages
├── logs/
│   └── route_log.jsonl   ← Auto-created; one JSON line per request
├── main.py               ← CLI entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## ⚡ Quick Start (Local)

### 1. Clone / unzip the project

```bash
cd llm-prompt-router
```

### 2. Create your environment file

```bash
cp .env.example .env
# Now edit .env and paste your real OpenAI API key
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your API key (alternative to .env)

```bash
export OPENAI_API_KEY="sk-..."
```

### 5. Run the interactive CLI

```bash
python main.py
```

### 6. Or pass a single message directly

```bash
python main.py "how do I sort a list in Python?"
```

### 7. Run the full test suite

```bash
python tests/test_router.py
```

### 8. View the log

```bash
python main.py --show-log
# or
cat logs/route_log.jsonl
```

---

## 🐳 Docker Usage

```bash
# Build and run interactively
docker-compose run --rm router

# Run a single message
docker-compose run --rm router python main.py "explain a pivot table"

# Run the test suite
docker-compose run --rm router python tests/test_router.py
```

---

## 🎯 Supported Intents

| Prefix Tag | Intent | Expert Persona |
|------------|--------|----------------|
| `@code`    | code   | Expert Programmer |
| `@data`    | data   | Data Analyst |
| `@writing` | writing| Writing Coach |
| `@career`  | career | Career Advisor |
| —          | unclear| Asks clarifying question |

### Manual Override
Prefix your message with `@intent` to bypass the classifier:
```
@code Fix this bug: for i in range(10) print(i)
@data What's the median of 5, 10, 15, 20?
```

---

## 📋 Log Format (route_log.jsonl)

Each line is a valid JSON object:
```json
{
  "timestamp":      "2025-03-01T12:34:56Z",
  "user_message":   "how do I sort a list in python?",
  "intent":         "code",
  "confidence":     0.97,
  "final_response": "..."
}
```

---

## ⚙️ Configuration

- **Classifier model**: change `CLASSIFIER_MODEL` in `src/router.py`
- **Responder model**: change `RESPONDER_MODEL` in `src/router.py`
- **Confidence threshold**: change `CONFIDENCE_THRESHOLD` (default 0.7)
- **System prompts**: edit `src/prompts.py` — no logic changes needed
