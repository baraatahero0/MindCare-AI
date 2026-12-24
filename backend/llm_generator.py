import os
import re

# Load .env so the OpenAI key is available when running this file directly.
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    truststore = None

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
OPENAI_TIMEOUT_SECONDS = float(os.getenv("OPENAI_TIMEOUT_SECONDS", "25"))


class GeneratedText(str):
    """String response with lightweight generation metadata attached."""

    def __new__(cls, value, generation_source):
        obj = str.__new__(cls, value)
        obj.generation_source = generation_source
        return obj


def is_openai_available():
    return OpenAI is not None and bool(os.getenv("OPENAI_API_KEY"))


def generate_with_gpt(prompt, system_instruction, max_output_tokens=700, temperature=0.4):
    if not is_openai_available():
        return None

    try:
        client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            timeout=OPENAI_TIMEOUT_SECONDS,
        )

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt},
            ],
            temperature=temperature,
            max_tokens=max_output_tokens,
        )

        message = response.choices[0].message
        text = getattr(message, "content", None)

        if text:
            return text.strip()

        return None

    except Exception as error:
        print("OpenAI GPT generation failed:", error)
        return None


def normalize_text(text):
    text = str(text or "").lower().strip()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_name(normalized):
    match = re.search(r"\bmy name is\s+([a-z]+)", normalized)

    if not match:
        return None

    return match.group(1).capitalize()


def direct_fallback(user_text):
    normalized = normalize_text(user_text)
    name = extract_name(normalized)

    if not normalized or normalized in {"hi", "hello", "hey"}:
        return "Hi, I am MindCare. Nice to meet you."

    if "what is yours" in normalized or "your name" in normalized or "are you mindcare" in normalized:
        if name:
            return f"Nice to meet you, {name}. I am MindCare."
        return "I am MindCare. Nice to meet you."

    if name:
        return f"Nice to meet you, {name}. I am MindCare."

    if normalized.startswith("i love"):
        return "That sounds lovely. I am glad you shared that with me."

    if normalized.startswith("i like"):
        return "Nice, that sounds like something you enjoy."

    if "what do you think about boxing" in normalized:
        return "Boxing can be a fun and disciplined sport. It takes focus, fitness, and a lot of practice."

    if "tell me about mo salah" in normalized or "tell me about mohamed salah" in normalized:
        return "Mohamed Salah is an Egyptian footballer known for his speed, finishing, and successful career with Liverpool and the Egypt national team."

    if normalized.startswith("tell me about"):
        topic = normalized.replace("tell me about", "", 1).strip()
        if topic:
            return f"I can talk about {topic}. What part are you most interested in?"

    if "lost my phone" in normalized:
        return "That is frustrating. I hope you find it soon. You could try retracing where you last had it."

    if "very sad about" in normalized:
        return "I am sorry that happened. I hope things work out and you find what you are looking for."

    if normalized == "nice":
        return "Nice."

    if normalized in {"thanks", "thank you"}:
        return "You are welcome."

    if normalized in {"haha", "lol"}:
        return "Haha, glad we can keep it light."

    if normalized.startswith("i watched"):
        return "Nice. What did you watch?"

    return "I am here with you. Tell me more."


def extract_advice_sentences(advice_items, limit=3):
    sentences = []

    for item in advice_items:
        content = str(item.get("content", "")).strip()

        if not content:
            continue

        parts = re.split(r"(?<=[.!?])\s+", content)

        for part in parts:
            clean = part.strip()

            if clean and clean not in sentences:
                sentences.append(clean)

            if len(sentences) >= limit:
                return sentences

    return sentences


def rag_fallback(user_text, advice_items):
    normalized = normalize_text(user_text)
    advice_sentences = extract_advice_sentences(advice_items, limit=3)

    if not advice_sentences:
        return "A helpful first step is to pause, choose one small action you can do now, and ask someone you trust for support if this keeps affecting your day."

    if any(word in normalized for word in ["assignment", "assignments", "deadline", "deadlines", "coursework", "project", "fyp"]):
        return (
            "That sounds like a lot to hold at once. Start by putting your assignments and deadlines in one place, "
            "then choose the most urgent task. Break it into a small first step, like outlining, reading one source, "
            "or drafting a short section. After that, work in a focused block and take a proper break before moving on."
        )

    if any(word in normalized for word in ["exam", "exams", "quiz", "quizzes", "presentation"]):
        return (
            "Before the exam, try making a simple plan for what to revise and when to stop. "
            "If anxiety rises, pause and ground yourself with your breathing or your senses, then return to one manageable revision step. "
            "Keeping the next step small can make the situation feel less overwhelming."
        )

    if any(word in normalized for word in ["sleep", "insomnia", "tired", "waking", "rest"]):
        return (
            "For sleep, start with a steady routine rather than trying to fix everything at once. "
            "Aim for a consistent sleep schedule, reduce late-night study pressure when you can, and give yourself a short wind-down period before bed. "
            "If sleep problems keep affecting your day, it would be reasonable to speak with a counselor, doctor, or trusted support person."
        )

    if any(word in normalized for word in ["anxiety", "anxious", "panic", "worried", "worry", "nervous", "overthinking"]):
        return (
            "That sounds uncomfortable. Try bringing your attention back to the present first, using slow breathing or grounding through what you can see, hear, and feel. "
            "Then choose one small next step instead of trying to solve everything at once. "
            "If the anxiety keeps disrupting sleep, study, or daily life, consider talking with a counselor or another trusted support person."
        )

    if any(word in normalized for word in ["sad", "empty", "hopeless", "worthless", "motivation", "interest"]):
        return (
            "I am sorry you are feeling this way. A gentle first step is to keep the task small and reachable, like doing one short activity or talking to one trusted person. "
            "You do not have to carry it alone, especially if the feeling keeps affecting your sleep, study, or daily routine."
        )

    if len(advice_sentences) == 1:
        return advice_sentences[0]

    return (
        "A practical way to start is this: "
        + " ".join(advice_sentences[:2])
        + (" " + advice_sentences[2] if len(advice_sentences) > 2 else "")
    )


def generate_direct_reply(user_text):
    """
    GPT answers normal, casual, and general conversation directly.
    """

    system_instruction = (
        "You are MindCare, a friendly student assistant and natural conversation partner. "
        "Answer the user's actual message directly and conversationally. "
        "Do not assume the user is sad, stressed, anxious, or struggling unless they clearly say so. "
        "Casual messages, hobbies, opinions, greetings, names, and everyday problems should receive normal casual replies. "
        "If the user asks your name, say your name is MindCare. "
        "Do not diagnose. "
        "Do not mention internal labels, BERT, RAG, GPT, OpenAI, classifiers, dashboard, routing, or system logic."
    )

    prompt = f"""
User message:
{user_text}

Write a natural conversational reply to the user's message.
Use as much detail as is useful, but do not force a mental-health support tone unless the user asks for support.
"""

    reply = generate_with_gpt(
        prompt=prompt,
        system_instruction=system_instruction,
        max_output_tokens=700,
    )

    if reply:
        return GeneratedText(reply, "gpt_direct")

    return GeneratedText(direct_fallback(user_text), "gpt_failed_fallback")


def generate_rag_response(user_text, final_label, advice_items):
    """
    GPT writes the final response using trusted RAG advice.
    """

    advice_text = ""

    for index, item in enumerate(advice_items, start=1):
        advice_text += (
            f"{index}. Title: {item.get('title')}\n"
            f"Advice: {item.get('content')}\n"
            f"Source: {item.get('source_name')}\n\n"
        )

    system_instruction = (
        "You are MindCare, a supportive student assistant. "
        "Transform the trusted advice content into a natural, human-sounding answer. "
        "Do not copy advice titles directly. "
        "Do not list each retrieved item as a separate database chunk. "
        "Combine the useful points into one conversational response, or one short paragraph plus 2 to 3 short bullets when helpful. "
        "Make the answer specific to the user's question. "
        "Use only the trusted advice content as the factual basis for mental-health or wellbeing advice. "
        "Do not invent clinical advice. Do not diagnose. "
        "Do not mention internal labels, BERT, RAG, GPT, OpenAI, retrieval, retrieved chunks, classifiers, dashboard, routing, or system logic. "
        "If the label is crisis, do not generate a response."
    )

    prompt = f"""
User message:
{user_text}

Advice category:
{final_label}

Trusted advice content:
{advice_text or 'No trusted advice content was retrieved.'}

Write a natural answer to the user's advice request.
Avoid sounding like a database or copying section titles.
Use the retrieved advice as your source material, then explain it in a warm, practical way.
If there is no trusted advice content, say you do not have enough trusted guidance for a detailed answer and offer one small, general next step.
"""

    reply = generate_with_gpt(
        prompt=prompt,
        system_instruction=system_instruction,
        max_output_tokens=700,
    )

    if reply:
        return GeneratedText(reply, "gpt_rag")

    return GeneratedText(rag_fallback(user_text, advice_items), "gpt_failed_fallback")


if __name__ == "__main__":
    print("OpenAI SDK available:", OpenAI is not None)
    print("OpenAI API key available:", bool(os.getenv("OPENAI_API_KEY")))
    print("OpenAI model:", OPENAI_MODEL)

    test_reply = generate_direct_reply("hi my name is Baraa")
    print("Generation source:", getattr(test_reply, "generation_source", "unknown"))
    print("Test reply:")
    print(test_reply)
