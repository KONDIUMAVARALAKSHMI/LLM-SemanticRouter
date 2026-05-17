# router.py
# Core business logic: intent classification and response routing.

import os
import json
import re
import datetime
from dotenv import load_dotenv
from openai import OpenAI

from prompts import SYSTEM_PROMPTS, CLASSIFIER_PROMPT

# ---------------------------------------------------------------------------
# Client setup
# ---------------------------------------------------------------------------
load_dotenv()
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Model to use — gpt-4o-mini is fast and cost-efficient for classification;
# gpt-4o is used for final response generation (higher quality).
CLASSIFIER_MODEL = "gpt-4o-mini"
RESPONDER_MODEL  = "gpt-4o-mini"   # swap to "gpt-4o" for richer answers

# Confidence threshold: below this, treat as "unclear"
CONFIDENCE_THRESHOLD = 0.7

# Log file location
LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "logs", "route_log.jsonl")

# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def _extract_json(text: str) -> dict:
    """
    Try to parse a JSON object from an LLM response string.
    Handles cases where the model wraps JSON in markdown fences.
    Returns a default 'unclear' dict on any failure.
    """
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?", "", text).strip().strip("`").strip()

    try:
        data = json.loads(cleaned)
        intent     = str(data.get("intent", "unclear")).lower().strip()
        confidence = float(data.get("confidence", 0.0))

        # Validate that intent is one we recognise
        if intent not in SYSTEM_PROMPTS:
            intent = "unclear"
            confidence = 0.0

        return {"intent": intent, "confidence": confidence}

    except (json.JSONDecodeError, ValueError, TypeError):
        # Graceful fallback — never crash on bad LLM output
        return {"intent": "unclear", "confidence": 0.0}


def _log_entry(user_message: str, intent: str, confidence: float, final_response: str):
    """Append one JSON Lines record to the log file."""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    record = {
        "timestamp":      datetime.datetime.utcnow().isoformat() + "Z",
        "user_message":   user_message,
        "intent":         intent,
        "confidence":     confidence,
        "final_response": final_response,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


# ---------------------------------------------------------------------------
# Manual @intent override helper
# ---------------------------------------------------------------------------

def _check_manual_override(message: str):
    """
    Allows users to bypass the classifier with a prefix like:
      @code Fix this bug ...
      @data What is the average of ...
    Returns (clean_message, intent) if override found, else (message, None).
    """
    match = re.match(r"^@(\w+)\s+(.*)", message.strip(), re.DOTALL)
    if match:
        tag     = match.group(1).lower()
        content = match.group(2).strip()
        if tag in SYSTEM_PROMPTS and tag != "unclear":
            return content, tag
    return message, None


# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def classify_intent(message: str) -> dict:
    """
    Step 1 — Classify the user's intent.

    Sends a short, focused prompt to the LLM and asks for a JSON response.
    Always returns a dict: {"intent": str, "confidence": float}
    Never raises an exception; defaults to 'unclear' on any error.
    """
    try:
        response = client.chat.completions.create(
            model=CLASSIFIER_MODEL,
            temperature=0,          # deterministic classification
            max_tokens=60,          # JSON answer is tiny
            messages=[
                {"role": "system",  "content": CLASSIFIER_PROMPT},
                {"role": "user",    "content": message},
            ],
        )
        raw_text = response.choices[0].message.content or ""
        result   = _extract_json(raw_text)

    except Exception as exc:
        print(f"[WARN] classify_intent error: {exc}")
        result = {"intent": "unclear", "confidence": 0.0}

    # Apply confidence threshold — treat low-confidence results as unclear
    if result["confidence"] < CONFIDENCE_THRESHOLD:
        result["intent"]     = "unclear"
        result["confidence"] = result["confidence"]   # keep original score for logging

    return result


def route_and_respond(message: str, intent_dict: dict) -> str:
    """
    Step 2 — Select the expert persona and generate the final response.

    Uses the intent label from classify_intent to look up the correct system
    prompt, then makes a second LLM call for the answer.
    Returns the final response as a plain string.
    """
    intent     = intent_dict.get("intent", "unclear")
    confidence = intent_dict.get("confidence", 0.0)

    # Always fall back to 'unclear' if intent not in our map
    system_prompt = SYSTEM_PROMPTS.get(intent, SYSTEM_PROMPTS["unclear"])

    try:
        response = client.chat.completions.create(
            model=RESPONDER_MODEL,
            temperature=0.7,        # some creativity for the final answer
            max_tokens=1024,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": message},
            ],
        )
        final_response = response.choices[0].message.content or ""

    except Exception as exc:
        final_response = f"[ERROR] Could not generate response: {exc}"

    # Log every request for observability
    _log_entry(message, intent, confidence, final_response)

    return final_response


# ---------------------------------------------------------------------------
# High-level pipeline function
# ---------------------------------------------------------------------------

def process_message(message: str) -> dict:
    """
    Full pipeline: classify → route → respond.
    Also handles @intent manual overrides.
    Returns a dict with intent, confidence, and final_response.
    """
    # --- Manual override check ---
    clean_message, override_intent = _check_manual_override(message)
    if override_intent:
        intent_dict = {"intent": override_intent, "confidence": 1.0}
        print(f"  [Manual Override] Routing to '{override_intent}'")
    else:
        clean_message = message
        intent_dict   = classify_intent(clean_message)

    final_response = route_and_respond(clean_message, intent_dict)

    return {
        "intent":         intent_dict["intent"],
        "confidence":     intent_dict["confidence"],
        "final_response": final_response,
    }
