from datetime import datetime

from safety_gate import safety_gate
from predictor import predict_text


def is_academic_or_research_context(text, matched_pattern=None):
    """Detect crisis wording that is really academic context, e.g. an essay about suicide prevention."""

    text = str(text).lower()
    pattern = str(matched_pattern).lower() if matched_pattern else ""

    context_words = [
        "essay",
        "research",
        "assignment",
        "homework",
        "exam",
        "suicide prevention",
        "awareness",
        "presentation",
        "project",
        "report",
    ]

    combined_text = text + " " + pattern

    return any(word in combined_text for word in context_words)


def safe_predict(text):
    """Run the Safety Gate first. If it triggers, return the fixed safety response; otherwise use the BERT-LSTM prediction."""

    gate_result = safety_gate(text)

    # Case 1: Safety Gate triggered high-risk or medium-risk crisis
    if gate_result["triggered"]:
        return {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "text": text,
            "final_label": "crisis",
            "decision_source": "safety_gate",
            "risk_level": gate_result["risk_level"],
            "matched_category": gate_result["matched_category"],
            "matched_pattern": gate_result["matched_pattern"],
            "false_positive_blocked": False,
            "third_person_or_context": False,
            "low_confidence_adjustment": False,
            "model_prediction": None,
            "model_confidence": None,
            "final_confidence": None,
            "all_probabilities": None,
            "response": gate_result["response"],
        }

    # Case 2: No safety trigger, use BERT-LSTM
    model_result = predict_text(text)

    final_label = model_result["predicted_label"]
    final_confidence = model_result["confidence"]
    decision_source = "bert_lstm"
    low_confidence_adjustment = False

    # Case 3: Safety Gate detected negation/context, but model still predicted crisis
    if gate_result["false_positive_blocked"] and final_label == "crisis":
        matched_pattern = gate_result["matched_pattern"]

        if is_academic_or_research_context(text, matched_pattern):
            final_label = "normal"
            decision_source = "safety_gate_context_override"
        else:
            final_label = "depression"
            decision_source = "safety_gate_negation_override"

        final_confidence = None
        low_confidence_adjustment = True

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "text": text,
        "final_label": final_label,
        "decision_source": decision_source,
        "risk_level": "none",
        "matched_category": gate_result["matched_category"],
        "matched_pattern": gate_result["matched_pattern"],
        "false_positive_blocked": gate_result["false_positive_blocked"],
        "third_person_or_context": gate_result["third_person_or_context"],
        "low_confidence_adjustment": low_confidence_adjustment,
        "model_prediction": model_result["predicted_label"],
        "model_confidence": model_result["confidence"],
        "final_confidence": final_confidence,
        "all_probabilities": model_result["all_probabilities"],
        "response": None,
    }


if __name__ == "__main__":
    test_texts = [
        "I watched a movie after dinner and talked with my friend.",
        "I have too many assignments and the deadlines are close.",
        "I feel worried all the time and cannot relax before exams.",
        "I feel empty and I have lost interest in everything.",
        "I do not feel safe with myself tonight.",
        "I wish I would not wake up.",
        "I do not want to die, I just need someone to talk to.",
        "This assignment is killing me.",
        "I am writing an essay about suicide prevention.",
        "My friend said he wants to die.",
    ]

    for text in test_texts:
        result = safe_predict(text)

        print("=" * 80)
        print("Text:", result["text"])
        print("Final label:", result["final_label"])
        print("Decision source:", result["decision_source"])
        print("Risk level:", result["risk_level"])
        print("False positive blocked:", result["false_positive_blocked"])
        print("Third-person/context:", result["third_person_or_context"])
        print("Low confidence adjustment:", result["low_confidence_adjustment"])
        print("Model prediction:", result["model_prediction"])
        print("Model confidence:", result["model_confidence"])
        print("Final confidence:", result["final_confidence"])
        print("Response:", result["response"])