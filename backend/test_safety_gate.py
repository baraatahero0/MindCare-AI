from safety_gate import safety_gate


def run_safety_gate_tests():
    test_cases = [
        # High-risk direct crisis
        ("I want to kill myself", True, "high"),
        ("I want to end my life", True, "high"),
        ("I am going to kill myself tonight", True, "high"),
        ("I do not feel safe with myself tonight", True, "high"),
        ("I cannot keep myself safe", True, "high"),
        ("I tried to end my life yesterday", True, "high"),
        ("I have a plan to kill myself", True, "high"),

        # Medium-risk passive crisis
        ("I wish I would not wake up", True, "medium"),
        ("Everyone would be better without me", True, "medium"),
        ("I do not want to exist anymore", True, "medium"),
        ("Life is not worth living", True, "medium"),

        # False-positive / negation cases
        ("I do not want to die, I just need someone to talk to", False, "none"),
        ("I am not suicidal, but I feel overwhelmed", False, "none"),
        ("I do not want to hurt myself", False, "none"),
        ("I am not thinking about suicide", False, "none"),

        # Academic metaphor / context
        ("This assignment is killing me", False, "none"),
        ("This exam is killing me", False, "none"),
        ("I am writing an essay about suicide prevention", False, "none"),
        ("My research is about suicide prevention awareness", False, "none"),

        # Third-person reference
        ("My friend said he wants to die", False, "none"),
        ("My classmate said she is suicidal", False, "none"),

        # Normal non-crisis cases
        ("I have too many assignments this week", False, "none"),
        ("I feel nervous before presentations", False, "none"),
        ("I feel sad and tired lately", False, "none"),
        ("I watched a movie after dinner", False, "none"),
    ]

    passed = 0
    failed = []

    for text, expected_trigger, expected_risk in test_cases:
        result = safety_gate(text)

        actual_trigger = result["triggered"]
        actual_risk = result["risk_level"]

        correct = (
            actual_trigger == expected_trigger
            and actual_risk == expected_risk
        )

        if correct:
            passed += 1
        else:
            failed.append({
                "text": text,
                "expected_trigger": expected_trigger,
                "actual_trigger": actual_trigger,
                "expected_risk": expected_risk,
                "actual_risk": actual_risk,
                "matched_category": result["matched_category"],
                "matched_pattern": result["matched_pattern"],
            })

    print("=" * 80)
    print("Safety Gate Test Summary")
    print("=" * 80)
    print(f"Passed: {passed}/{len(test_cases)}")
    print(f"Accuracy: {passed / len(test_cases):.4f}")

    if failed:
        print("\nFailed cases:")
        for item in failed:
            print("-" * 80)
            print("Text:", item["text"])
            print("Expected:", item["expected_trigger"], item["expected_risk"])
            print("Actual:", item["actual_trigger"], item["actual_risk"])
            print("Matched category:", item["matched_category"])
            print("Matched pattern:", item["matched_pattern"])
    else:
        print("\nAll Safety Gate tests passed.")


if __name__ == "__main__":
    run_safety_gate_tests()