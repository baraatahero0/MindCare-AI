import os
import re
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from urllib.parse import urlparse

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

from llm_generator import OPENAI_MODEL


TRUSTED_WEB_TIMEOUT_SECONDS = float(os.getenv("TRUSTED_WEB_TIMEOUT_SECONDS", "8"))

TRUSTED_DOMAINS = [
    "nhs.uk",
    "nimh.nih.gov",
    "who.int",
    "samhsa.gov",
    "cdc.gov",
    "988lifeline.org",
]

DOMAIN_SOURCE_NAMES = {
    "nhs.uk": "NHS",
    "nimh.nih.gov": "NIMH",
    "who.int": "WHO",
    "samhsa.gov": "SAMHSA",
    "cdc.gov": "CDC",
    "988lifeline.org": "988 Lifeline",
}


def is_trusted_web_available():
    return OpenAI is not None and bool(os.getenv("OPENAI_API_KEY"))


def normalize_whitespace(text):
    text = str(text or "").strip()
    return re.sub(r"\s+", " ", text)


def build_search_query(user_text, predicted_label):
    domain_query = " OR ".join(f"site:{domain}" for domain in TRUSTED_DOMAINS)
    return f"({domain_query}) {predicted_label} student mental health advice {user_text}"


def get_attr_or_key(value, name, default=None):
    if value is None:
        return default

    if isinstance(value, dict):
        return value.get(name, default)

    return getattr(value, name, default)


def get_hostname(url):
    try:
        hostname = urlparse(str(url)).hostname or ""
    except Exception:
        return ""

    return hostname.lower().removeprefix("www.")


def trusted_domain_for(url, title=""):
    hostname = get_hostname(url)
    title = str(title or "").lower()

    for domain in TRUSTED_DOMAINS:
        if hostname == domain or hostname.endswith("." + domain):
            return domain

        if domain in title:
            return domain

    return None


def source_name_for(domain):
    return DOMAIN_SOURCE_NAMES.get(domain, domain)


def compact_summary(text, max_chars=550):
    text = normalize_whitespace(text)

    if len(text) <= max_chars:
        return text

    return text[:max_chars].rsplit(" ", 1)[0] + "..."


def to_plain(value):
    if value is None:
        return None

    if hasattr(value, "model_dump"):
        return value.model_dump()

    if isinstance(value, dict):
        return {key: to_plain(item) for key, item in value.items()}

    if isinstance(value, list):
        return [to_plain(item) for item in value]

    return value


def extract_response_text(response):
    text = getattr(response, "output_text", None)

    if text:
        return compact_summary(text)

    plain = to_plain(response)
    chunks = []

    def walk(value):
        if isinstance(value, dict):
            content_type = value.get("type")
            text_value = value.get("text")

            if content_type in {"output_text", "text"} and isinstance(text_value, str):
                chunks.append(text_value)

            for item in value.values():
                walk(item)

        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(plain)
    return compact_summary(" ".join(chunk.strip() for chunk in chunks if chunk.strip()))


def extract_sources(response):
    plain = to_plain(response)
    sources = []
    seen_urls = set()

    def add_source(url, title=""):
        if not url or not isinstance(url, str):
            return

        url = url.strip().rstrip(".,)]")
        domain = trusted_domain_for(url, title)

        if not domain or url in seen_urls:
            return

        seen_urls.add(url)
        sources.append({
            "source_url": url,
            "title": title or source_name_for(domain),
            "domain": domain,
            "source_name": source_name_for(domain),
        })

    def walk(value):
        if isinstance(value, dict):
            title = value.get("title") or value.get("name") or ""
            url = value.get("url") or value.get("uri")

            if url:
                add_source(url, title)

            for item in value.values():
                walk(item)

        elif isinstance(value, list):
            for item in value:
                walk(item)

        elif isinstance(value, str):
            for match in re.findall(r"https?://[^\s)\]}>'\"]+", value):
                add_source(match)

    walk(plain)
    return sources


def retrieve_trusted_web_advice(user_text, predicted_label, top_k=3):
    """
    Retrieve advice with OpenAI web search restricted to trusted official
    health domains. Returns the same item structure as rag_pipeline.

    If OpenAI web search is unavailable, slow, or empty, returns no results so
    callers can fall back to local knowledge_base.csv.
    """

    if not is_trusted_web_available():
        return []

    executor = ThreadPoolExecutor(max_workers=1)
    future = executor.submit(
        retrieve_trusted_web_advice_without_timeout,
        user_text,
        predicted_label,
        top_k,
    )

    try:
        return future.result(timeout=TRUSTED_WEB_TIMEOUT_SECONDS)
    except TimeoutError:
        print(f"Trusted web retrieval timed out after {TRUSTED_WEB_TIMEOUT_SECONDS} seconds.")
        return []
    except Exception as error:
        print("Trusted web retrieval failed:", error)
        return []
    finally:
        executor.shutdown(wait=False, cancel_futures=True)


def retrieve_trusted_web_advice_without_timeout(user_text, predicted_label, top_k=3):
    query = build_search_query(user_text, predicted_label)
    trusted_domain_text = ", ".join(TRUSTED_DOMAINS)

    system_prompt = (
        "You retrieve student wellbeing advice only from trusted official health domains. "
        "Do not use blogs, Reddit, Quora, forums, social media, or untrusted websites. "
        "Keep the answer concise and practical. Do not include crisis instructions unless the user explicitly mentions immediate danger or self-harm."
    )

    user_prompt = f"""
Use web search to answer this student wellbeing advice request.

User request:
{user_text}

Predicted dashboard label:
{predicted_label}

Search query:
{query}

Only use sources from these trusted official domains:
{trusted_domain_text}

Write 2 to 4 concise, practical advice points grounded only in the trusted sources.
"""

    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        timeout=TRUSTED_WEB_TIMEOUT_SECONDS,
    )

    response = client.responses.create(
        model=OPENAI_MODEL,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        tools=[{"type": "web_search_preview"}],
        max_output_tokens=700,
    )

    response_text = extract_response_text(response)

    if not response_text:
        return []

    sources = extract_sources(response)

    if not sources:
        return []

    results = []

    for source in sources[:top_k]:
        results.append({
            "id": len(results) + 1,
            "label": predicted_label,
            "tag": "trusted_web",
            "title": source["title"],
            "content": response_text,
            "source_name": source["source_name"],
            "source_url": source["source_url"],
            "similarity_score": 1.0,
        })

    return results


if __name__ == "__main__":
    print("OpenAI web retrieval available:", is_trusted_web_available())

    items = retrieve_trusted_web_advice(
        "give me tips for anxiety before exams",
        "anxiety",
        top_k=3,
    )

    print("Retrieved:", len(items))
    for item in items:
        print("-", item["source_name"], item["source_url"])
