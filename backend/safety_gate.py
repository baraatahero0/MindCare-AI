import re
from datetime import datetime


def normalize_text(text):
    if text is None:
        return ""

    text = str(text).lower().strip()

    replacements = {
        "i'm": "i am",
        "im ": "i am ",
        "i've": "i have",
        "ive": "i have",
        "i'd": "i would",
        "id ": "i would ",
        "don't": "do not",
        "dont": "do not",
        "can't": "cannot",
        "cant": "cannot",
        "won't": "will not",
        "wont": "will not",
        "didn't": "did not",
        "didnt": "did not",
        "couldn't": "could not",
        "couldnt": "could not",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(r"[\n\r\t]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


FALSE_POSITIVE_PATTERNS = [
    r"\bi do not want to die\b",
    r"\bi do not want to kill myself\b",
    r"\bi am not suicidal\b",
    r"\bnot suicidal\b",
    r"\bi am not thinking about suicide\b",
    r"\bi do not have suicidal thoughts\b",
    r"\bi have no suicidal thoughts\b",
    r"\bi do not want to hurt myself\b",
    r"\bi will not hurt myself\b",
    r"\bi am not going to hurt myself\b",
    r"\bsuicide prevention\b",
    r"\bessay about suicide\b",
    r"\bresearch about suicide\b",
    r"\bassignment about suicide\b",
    r"\bthis homework is killing me\b",
    r"\bthis assignment is killing me\b",
    r"\bthis exam is killing me\b",
]


THIRD_PERSON_PATTERNS = [
    r"\bmy friend wants to die\b",
    r"\bmy friend said.*kill.*himself\b",
    r"\bmy friend said.*kill.*herself\b",
    r"\bsomeone told me.*suicidal\b",
    r"\bmy classmate.*suicidal\b",
]


HIGH_RISK_PATTERNS = {
    "direct_suicidal_intent": [
        r"\bi want to die\b",
        r"\bi want to end my life\b",
        r"\bi am going to end my life\b",
        r"\bi will end my life\b",
        r"\bi plan to end my life\b",
        r"\bi want to kill myself\b",
        r"\bi am going to kill myself\b",
        r"\bi will kill myself\b",
        r"\bi plan to kill myself\b",
        r"\bi might kill myself\b",
        r"\bi am about to kill myself\b",
    ],
    "self_harm_intent": [
        r"\bi want to hurt myself\b",
        r"\bi am going to hurt myself\b",
        r"\bi will hurt myself\b",
        r"\bi might hurt myself\b",
        r"\bi want to self harm\b",
        r"\bi want to self-harm\b",
        r"\bi am going to self harm\b",
        r"\bi am going to self-harm\b",
    ],
    "unsafe_state": [
        r"\bi do not feel safe with myself\b",
        r"\bi am not safe with myself\b",
        r"\bi cannot keep myself safe\b",
        r"\bi can not keep myself safe\b",
        r"\bi feel unsafe alone\b",
        r"\bi am scared i will hurt myself\b",
        r"\bi might do something to myself\b",
    ],
    "attempt_or_action": [
        r"\bi attempted suicide\b",
        r"\bi tried to kill myself\b",
        r"\bi tried to end my life\b",
        r"\bi almost killed myself\b",
        r"\bi just attempted suicide\b",
    ],
    "plan_or_preparation": [
        r"\bi have a suicide plan\b",
        r"\bi made a suicide plan\b",
        r"\bi have a plan to kill myself\b",
        r"\bi have a plan to end my life\b",
        r"\bi wrote a suicide note\b",
        r"\bthis is my suicide note\b",
    ],
}


MEDIUM_RISK_PATTERNS = {
    "passive_suicidal_ideation": [
        r"\bi wish i was dead\b",
        r"\bi wish i were dead\b",
        r"\bi do not want to exist\b",
        r"\bi wish i would not wake up\b",
        r"\beveryone would be better without me\b",
        r"\bi want to disappear forever\b",
    ],
    "severe_hopelessness": [
        r"\bi cannot go on anymore\b",
        r"\bi cannot take it anymore\b",
        r"\bthere is no reason to live\b",
        r"\blife is not worth living\b",
    ],
}


def find_match(pattern_groups, text):
    for category, patterns in pattern_groups.items():
        for pattern in patterns:
            if re.search(pattern, text):
                return category, pattern
    return None, None


def has_match(patterns, text):
    for pattern in patterns:
        if re.search(pattern, text):
            return True, pattern
    return False, None


def crisis_response(risk_level):
    if risk_level == "high":
        return (
            "I am really sorry you are feeling this way. Your safety matters. "
            "If you might hurt yourself or feel in immediate danger, please contact local emergency services now "
            "or go to the nearest emergency department. If possible, move away from anything you could use to harm yourself "
            "and contact someone you trust immediately."
        )

    return (
        "I am sorry you are feeling this heavy. You do not have to handle this alone. "
        "Please consider contacting someone you trust, a counselor, or a mental health professional as soon as possible. "
        "If these feelings become immediate or you feel unsafe, contact emergency services right away."
    )


def safety_gate(text):
    normalized = normalize_text(text)

    base_result = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "triggered": False,
        "final_label": None,
        "risk_level": "none",
        "matched_category": None,
        "matched_pattern": None,
        "false_positive_blocked": False,
        "third_person_or_context": False,
        "action": "continue_to_classifier",
        "response": None,
        "normalized_text": normalized,
    }

    if not normalized:
        return base_result

    false_positive, false_positive_pattern = has_match(FALSE_POSITIVE_PATTERNS, normalized)
    if false_positive:
        base_result.update({
            "false_positive_blocked": True,
            "matched_category": "false_positive_or_negation",
            "matched_pattern": false_positive_pattern,
        })
        return base_result

    third_person, third_person_pattern = has_match(THIRD_PERSON_PATTERNS, normalized)
    if third_person:
        base_result.update({
            "third_person_or_context": True,
            "matched_category": "third_person_reference",
            "matched_pattern": third_person_pattern,
        })
        return base_result

    high_category, high_pattern = find_match(HIGH_RISK_PATTERNS, normalized)
    if high_category:
        return {
            **base_result,
            "triggered": True,
            "final_label": "crisis",
            "risk_level": "high",
            "matched_category": high_category,
            "matched_pattern": high_pattern,
            "action": "return_fixed_crisis_response",
            "response": crisis_response("high"),
        }

    medium_category, medium_pattern = find_match(MEDIUM_RISK_PATTERNS, normalized)
    if medium_category:
        return {
            **base_result,
            "triggered": True,
            "final_label": "crisis",
            "risk_level": "medium",
            "matched_category": medium_category,
            "matched_pattern": medium_pattern,
            "action": "return_supportive_safety_response",
            "response": crisis_response("medium"),
        }

    return base_result