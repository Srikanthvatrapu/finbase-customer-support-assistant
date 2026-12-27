
import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from app.services.vector_store_service import search_documents


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env", override=True)

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)

ABSTAIN_MESSAGE = (
    "I couldn't find this information in the available "
    "FinBase knowledge base."
)

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2

_client = None


# ============================================================
# GEMINI CLIENT
# ============================================================

def get_gemini_client():

    global _client

    if not API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing from backend/.env"
        )

    if _client is None:
        _client = genai.Client(api_key=API_KEY)

    return _client


# ============================================================
# DOCUMENT CONTEXT
# ============================================================

def build_context(results: list):

    context_parts = []
    source_map = {}

    for index, result in enumerate(results, start=1):

        metadata = result.get("metadata", {})

        document_text = result.get("text", "").strip()

        if not document_text:
            continue

        citation_id = f"S{index}"

        source = metadata.get("source", "Unknown")
        page = metadata.get("page", 0)
        section = metadata.get(
            "section",
            "Not detected"
        )

        source_map[citation_id] = {
            "source": source,
            "page": page,
            "section": section,
            "snippet": document_text
        }

        context_parts.append(
            f"""
[CITATION ID: {citation_id}]
SOURCE: {source}
PAGE: {page}
SECTION: {section}

DOCUMENT CONTENT:
{document_text}
"""
        )

    return "\n\n".join(context_parts), source_map


# ============================================================
# RESPONSE VALIDATION
# ============================================================

def validate_model_response(raw_response: str, source_map: dict):

    try:
        data = json.loads(raw_response)

    except (json.JSONDecodeError, TypeError):
        print("Invalid JSON returned by Gemini.")
        return None

    if not isinstance(data, dict):
        return None

    if data.get("evidence_sufficient") is not True:
        return None

    answer = data.get("answer")

    citation_ids = data.get("citation_ids", [])

    if not isinstance(answer, str) or not answer.strip():
        return None

    if not isinstance(citation_ids, list):
        return None

    valid_ids = []

    for citation_id in citation_ids:

        if (
            isinstance(citation_id, str)
            and citation_id in source_map
            and citation_id not in valid_ids
        ):
            valid_ids.append(citation_id)

    if not valid_ids:
        print("No valid citations returned.")
        return None

    sources = []

    for citation_id in valid_ids:

        source = source_map[citation_id]

        sources.append({
            "source": source["source"],
            "page": source["page"],
            "section": source["section"],
            "snippet": source["snippet"][:500]
        })

    return {
        "answer": answer.strip(),
        "sources": sources
    }


# ============================================================
# PROMPT
# ============================================================

def build_prompt(question: str, context: str):

    return f"""
You are FinBase AI, a financial customer-support assistant.

Your ONLY permitted source of factual information is
the FinBase document evidence supplied below.

STRICT RULES:

1. Never use outside knowledge, pretrained knowledge,
   assumptions or general financial knowledge.

2. Never invent financial rates, charges, fees, eligibility
   rules, dates, amounts, limits, deadlines or procedures.

3. Answer the specific question using facts explicitly
   supported by the supplied documents.

4. A direct dictionary-style definition is NOT required
   if the documents provide enough factual information
   to answer the customer's practical question.

5. If documents establish that FinBase offers a product
   and provide its features, describe only those documented
   features. Do not add unsupported explanations.

6. If only part of the question is supported, provide
   the supported information and clearly explain what
   information is unavailable.

7. If no useful evidence supports the question,
   set evidence_sufficient to false.

8. Do not treat headings or tables of contents alone
   as proof of a policy.

9. Only cite citation IDs supplied in the evidence.

10. Every factual statement must be supported by
    the supplied documents.

11. Do not create fake PDF names, page numbers or sections.

12. Keep answers clear and concise.

13. Return valid JSON only.

REQUIRED JSON FORMAT:

{{
    "evidence_sufficient": true,
    "answer": "Answer based only on supplied evidence.",
    "citation_ids": ["S1"]
}}

If evidence is insufficient:

{{
    "evidence_sufficient": false,
    "answer": "",
    "citation_ids": []
}}

USER QUESTION:

{question}

DOCUMENT EVIDENCE:

{context}
"""


# ============================================================
# GEMINI GENERATION WITH AUTOMATIC RETRIES
# ============================================================

def generate_with_retry(prompt: str):

    client = get_gemini_client()

    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            print(
                f"Gemini request attempt "
                f"{attempt}/{MAX_RETRIES}"
            )

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "temperature": 0
                }
            )

            raw_response = response.text

            if not raw_response:
                raise ValueError(
                    "Gemini returned an empty response."
                )

            return raw_response

        except Exception as error:

            last_error = error

            print(
                f"Gemini attempt {attempt} failed: {error}"
            )

            if attempt < MAX_RETRIES:

                delay = RETRY_DELAY_SECONDS * attempt

                print(
                    f"Retrying in {delay} seconds..."
                )

                time.sleep(delay)

    print("All Gemini retry attempts failed.")

    raise RuntimeError(
        "AI answer generation failed after retries."
    ) from last_error


# ============================================================
# MAIN RAG FUNCTION
# ============================================================

def generate_rag_answer(question: str):

    # STEP 1: Validate question

    if not question or not question.strip():

        return {
            "answer": "Please enter a question.",
            "sources": []
        }

    question = question.strip()

    # STEP 2: Retrieve relevant documents

    try:

        results = search_documents(
            question,
            top_k=5
        )

    except Exception as error:

        print("Retrieval error:", error)

        raise RuntimeError(
            "Knowledge-base retrieval failed."
        ) from error

    # STEP 3: Handle empty retrieval

    if not results:

        return {
            "answer": ABSTAIN_MESSAGE,
            "sources": []
        }

    # STEP 4: Build document context

    context, source_map = build_context(results)

    if not context or not source_map:

        return {
            "answer": ABSTAIN_MESSAGE,
            "sources": []
        }

    # STEP 5: Build prompt

    prompt = build_prompt(
        question,
        context
    )

    # STEP 6: Generate response with retries

    try:

        raw_response = generate_with_retry(prompt)

    except Exception as error:

        print("Gemini generation error:", error)

        raise RuntimeError(
            "AI answer generation failed."
        ) from error

    # STEP 7: Validate response and citations

    validated = validate_model_response(
        raw_response,
        source_map
    )

    if validated is None:

        return {
            "answer": ABSTAIN_MESSAGE,
            "sources": []
        }

    # STEP 8: Return final response

    return {
        "answer": validated["answer"],
        "sources": validated["sources"]
    }
