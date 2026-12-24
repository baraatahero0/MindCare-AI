from safe_predictor import safe_predict
from rag_pipeline import retrieve_advice
from trusted_web_retrieval import retrieve_trusted_web_advice
from llm_generator import generate_direct_reply, generate_rag_response


IMPORTANT_ADVICE_LABELS = {
    "academic_stress",
    "anxiety",
    "depression"
}

MIN_LOCAL_SIMILARITY = 0.05


def user_is_asking_for_advice(user_text):
    text = user_text.lower().strip()
    advice_keywords = [
        "advice",
        "advise",
        "help me",
        "what should i do",
        "what can i do",
        "how can i",
        "how do i",
        "tips",
        "suggest",
        "recommend",
        "recommendation",
        "ways to",
        "steps to",
        "cope",
        "manage"
    ]
    return any(keyword in text for keyword in advice_keywords)


def message_has_dashboard_distress(user_text):
    text = user_text.lower().strip()
    distress_keywords = [
        "very sad",
        "depressed",
        "empty",
        "hopeless",
        "worthless",
        "anxious",
        "anxiety",
        "panic",
        "worried all the time",
        "cannot relax",
        "can't relax",
        "overwhelmed",
        "burnout",
        "lost interest",
        "no motivation",
    ]
    return any(keyword in text for keyword in distress_keywords)


def infer_direct_emotion(user_text):
    text = user_text.lower().strip()
    positive_keywords = [
        "love",
        "like",
        "nice",
        "good",
        "great",
        "happy",
        "thanks",
        "thank you",
        "haha",
        "lol",
    ]

    if any(keyword in text for keyword in positive_keywords):
        return "Positive"

    return "Neutral"


def infer_retrieval_category(user_text, final_label):
    """
    Infer the retrieval category from the user's actual advice request.
    This is intentionally separate from BERT's final_label, which remains
    dashboard metadata in the API response.
    """

    text = user_text.lower().strip()

    academic_keywords = [
        "assignment",
        "assignments",
        "deadline",
        "deadlines",
        "exam",
        "exams",
        "quiz",
        "quizzes",
        "presentation",
        "presentations",
        "project",
        "projects",
        "fyp",
        "gpa",
        "coursework",
        "lab",
        "labs",
        "semester pressure",
        "study",
        "studying",
        "revision",
        "revise",
    ]

    anxiety_keywords = [
        "anxiety",
        "anxious",
        "panic",
        "worry",
        "worried",
        "nervous",
        "nervousness",
        "overthinking",
        "fear",
        "unable to relax",
        "cannot relax",
        "can't relax",
    ]

    depression_keywords = [
        "sadness",
        "sad",
        "empty",
        "emptiness",
        "hopeless",
        "hopelessness",
        "worthless",
        "worthlessness",
        "loss of interest",
        "lost interest",
        "no motivation",
        "low mood",
    ]

    wellbeing_keywords = [
        "sleep",
        "insomnia",
        "tired",
        "tiredness",
        "waking up",
        "wake up",
        "routine",
        "self-care",
        "self care",
        "wellbeing",
        "wellness",
        "rest",
    ]

    if any(keyword in text for keyword in anxiety_keywords):
        return "anxiety"

    if any(keyword in text for keyword in depression_keywords):
        return "depression"

    if any(keyword in text for keyword in academic_keywords):
        return "academic_stress"

    if any(keyword in text for keyword in wellbeing_keywords):
        return "normal"

    if final_label in IMPORTANT_ADVICE_LABELS:
        return final_label

    return "normal"


def local_advice_is_useful(advice_items):
    if not advice_items:
        return False

    best_score = max(
        float(item.get("similarity_score", 0.0) or 0.0)
        for item in advice_items
    )

    return best_score >= MIN_LOCAL_SIMILARITY


def retrieve_best_advice(user_text, retrieval_category, top_k):
    local_items = retrieve_advice(
        user_text=user_text,
        predicted_label=retrieval_category,
        top_k=top_k
    )

    if local_advice_is_useful(local_items):
        return local_items, "local_csv"

    web_items = retrieve_trusted_web_advice(
        user_text=user_text,
        predicted_label=retrieval_category,
        top_k=top_k
    )

    if web_items:
        return web_items, "trusted_web"

    if local_items:
        return local_items, "local_csv_low_similarity_fallback"

    return [], "no_advice_found"


def format_sources(advice_items):
    sources = []

    for item in advice_items:
        source = {
            "source_name": item.get("source_name", "Unknown source"),
            "source_url": item.get("source_url", "")
        }

        if source not in sources:
            sources.append(source)

    return sources


def build_fixed_crisis_result(user_text, prediction_result):
    return {
        "user_text": user_text,
        "final_label": "crisis",
        "decision_source": prediction_result["decision_source"],
        "risk_level": prediction_result["risk_level"],
        "confidence": None,
        "response": prediction_result.get("response") or (
            "I am really sorry you are feeling this way. Your safety matters. "
            "If you might hurt yourself or feel in immediate danger, please contact local emergency services now "
            "or go to the nearest emergency department. If possible, contact someone you trust immediately."
        ),
        "retrieved_advice": [],
        "sources": [],
        "response_generation_source": "fixed_safety_response",
        "emotion_override": "High Risk",
        "distress_score_override": 0.98,
        "safety_status_override": "Crisis Support Activated",
        "recommended_action_override": "Immediate Safety Support",
    }


def build_direct_result(user_text, prediction_result):
    llm_reply = generate_direct_reply(user_text)
    has_dashboard_distress = message_has_dashboard_distress(user_text)

    result = {
        "user_text": user_text,
        "final_label": prediction_result["final_label"],
        "decision_source": prediction_result["decision_source"],
        "risk_level": prediction_result["risk_level"],
        "confidence": prediction_result.get("final_confidence"),
        "response": llm_reply or "Hi, I am MindCare. How can I help you today?",
        "retrieved_advice": [],
        "sources": [],
        "response_generation_source": getattr(llm_reply, "generation_source", "gpt_direct")
    }

    if not has_dashboard_distress:
        result.update({
            "emotion_override": infer_direct_emotion(user_text),
            "distress_score_override": 0.05 if infer_direct_emotion(user_text) == "Positive" else 0.10,
            "safety_status_override": "Stable",
            "recommended_action_override": "Normal Check-in",
            "display_label_override": "normal",
            "display_confidence_override": None,
        })

    return result


def build_rag_result(user_text, prediction_result, top_k):
    final_label = prediction_result["final_label"]
    retrieval_category = infer_retrieval_category(user_text, final_label)

    advice_items, retrieval_source = retrieve_best_advice(
        user_text=user_text,
        retrieval_category=retrieval_category,
        top_k=top_k
    )

    llm_response = generate_rag_response(
        user_text=user_text,
        final_label=retrieval_category,
        advice_items=advice_items
    )

    return {
        "user_text": user_text,
        "final_label": final_label,
        "retrieval_category": retrieval_category,
        "decision_source": prediction_result["decision_source"],
        "risk_level": prediction_result["risk_level"],
        "confidence": prediction_result.get("final_confidence"),
        "response": llm_response or "I am here with you. Could you tell me a little more about what is going on?",
        "retrieved_advice": advice_items,
        "sources": format_sources(advice_items),
        "response_generation_source": getattr(llm_response, "generation_source", "gpt_rag"),
        "retrieval_source": retrieval_source,
    }


def generate_response(user_text, top_k=3):
    """Build the final reply: crisis -> fixed safety response, advice request -> RAG, otherwise a direct GPT reply."""

    prediction_result = safe_predict(user_text)

    final_label = prediction_result["final_label"]
    decision_source = prediction_result["decision_source"]

    if final_label == "crisis" and decision_source == "safety_gate":
        return build_fixed_crisis_result(user_text, prediction_result)

    if user_is_asking_for_advice(user_text):
        return build_rag_result(
            user_text=user_text,
            prediction_result=prediction_result,
            top_k=top_k
        )

    return build_direct_result(
        user_text=user_text,
        prediction_result=prediction_result
    )


if __name__ == "__main__":
    test_texts = [
        "hi",
        "I lost my phone",
        "tell me about mo salah",
        "what should I do about too many assignments?",
        "give me tips for anxiety before exams",
        "give me advice to sleep better",
        "I do not feel safe with myself tonight"
    ]

    for text in test_texts:
        result = generate_response(text)

        print("=" * 80)
        print("User text:", result["user_text"])
        print("Final label:", result["final_label"])
        print("Retrieval category:", result.get("retrieval_category"))
        print("Decision source:", result["decision_source"])
        print("Risk level:", result["risk_level"])
        print("Confidence:", result["confidence"])
        print("Retrieved advice:", len(result["retrieved_advice"]))
        print("Sources:", len(result["sources"]))
        print("Retrieval source:", result.get("retrieval_source"))
        print("Response generation:", result["response_generation_source"])
        print("\nResponse:")
        print(result["response"])
