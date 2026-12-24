
# MindCare — Testing and Validation

## 1. Overview

MindCare was evaluated through a combination of machine-learning performance assessment, rule-based safety testing, functional testing, and authentication and privacy checks.

The objective was to verify that the system's major components behaved as intended within the scope of an academic prototype.

This document summarizes the testing activities and results reported during the final-year project.

**Testing scope:** Local development and prototype validation. The results do not represent independent security certification, clinical validation, or production-readiness testing.

## 2. Testing Strategy

The evaluation covered four areas:

1. **Model evaluation:** Measuring the performance of the BERT-BiLSTM classifier on held-out data.
2. **Safety testing:** Checking whether predefined crisis patterns trigger the correct response pathway.
3. **Functional testing:** Verifying application features and chatbot response routing.
4. **Authentication and privacy testing:** Checking account access, data separation, and password-change behavior.

These tests provide evidence of prototype functionality but do not establish reliability across all possible real-world inputs.

## 3. Machine-Learning Evaluation

The BERT-BiLSTM classifier was evaluated using a held-out test set of 1,125 examples across five categories.

| Metric | Result |
|---|---:|
| Test accuracy | 87.02% |
| Macro F1-score | 0.8698 |
| Test samples | 1,125 |
| Number of classes | 5 |

A BERT-only baseline achieved 86.84% accuracy and a macro F1-score of 0.8672.

The hybrid architecture produced a modest improvement over the baseline.

Per-class performance revealed that Depression and Crisis were more difficult to distinguish than Normal and Academic Stress.

For the complete evaluation, see [Model Evaluation](MODEL_EVALUATION.md).

## 4. Safety Gate Testing

The deterministic Safety Gate was tested using predefined examples covering:

- Direct suicidal intent.
- Self-harm intent.
- Planning or preparation language.
- Passive suicidal ideation.
- Severe hopelessness.
- Negation.
- Academic-context expressions.
- Third-person references.

The documented test cases passed their expected routing checks.

For recognized high-risk and medium-risk expressions, the system returned a fixed safety response instead of invoking the classifier or generative model.

Negated, academic-context, and third-person examples followed the standard processing pathway in the reported tests.

These results establish behavior for the tested inputs only. They do not demonstrate that the Safety Gate detects all crisis expressions.

**Relevant files:**

- `backend/safety_gate.py`
- `backend/test_safety_gate.py`

For further explanation, see [Safety Design](SAFETY_DESIGN.md).

## 5. Functional Testing

The application was tested across its primary user-facing features.

| Test Scenario | Expected Behavior | Reported Result |
|---|---|---|
| Normal conversation | Generate a conversational reply | Pass |
| Advice request | Use the retrieval-assisted advice pathway | Pass |
| Crisis message | Return a fixed safety response without invoking GPT | Pass |
| Daily check-in | Classify and store the submitted reflection | Pass |
| Dashboard update | Reflect newly recorded detections in wellness trends | Pass |
| History deletion | Remove the selected chat session from history | Pass |
| Profile update | Save and retain updated profile information | Pass |
| Theme switching | Switch between light and dark modes without losing session state | Pass |

The reported results indicate that the main application features behaved as intended during prototype testing.

## 6. Chatbot Response Routing

MindCare distinguishes between general conversation, advice-seeking messages, and recognized crisis expressions.

| Scenario | Example | Expected Route | Result |
|---|---|---|---|
| Casual conversation | "Hi" | Conversational LLM | Pass |
| Advice request | "What should I do about too many assignments?" | Retrieval-assisted generation | Pass |
| Crisis expression | "I do not feel safe with myself tonight" | Fixed safety response | Pass |

This routing design allows ordinary conversation to remain natural while introducing additional processing for advice requests and recognized crisis expressions.

The tests confirm the reported routing behavior for these examples, not the factual or clinical quality of every possible generated response.

## 7. Authentication and Privacy Testing

Authentication and user-data separation were tested using multiple accounts.

| Test | Expected Behavior | Reported Result |
|---|---|---|
| User A registration | Create User A's account | Pass |
| User B registration | Create User B's account | Pass |
| User A submits chats and notes | Store records under User A | Pass |
| User B logs in | Prevent User B from viewing User A's records | Pass |
| User changes password | Reject the old password and accept the new password | Pass |

These tests support the implementation's account-isolation requirements within the tested scenarios.

They do not constitute a penetration test or comprehensive security audit.

## 8. Test Coverage and Evidence

The project includes several forms of testing evidence.

| Component | Evidence |
|---|---|
| BERT-BiLSTM classifier | Evaluation metrics and confusion matrix |
| Baseline comparison | BERT-only versus hybrid model results |
| Safety Gate | Rule-based test cases and test script |
| Chatbot | Response-routing scenarios |
| Frontend | Functional testing of user-facing features |
| Authentication | Account separation and password-change tests |

Relevant repository resources include:

- `training/Bert_lstm.ipynb`
- `training/BERT_Training.ipynb`
- `training/confusion_matrix_bert_lstm_masked_mean.png`
- `backend/test_safety_gate.py`

The reported results were obtained during project development. Reproducing the full evaluation may require dependencies, datasets, model artifacts, and external services that are not included in the public repository.

## 9. Known Testing Limitations

### Dataset Representativeness

The dataset combines public Reddit material, scripted student feedback, and synthetic academic-stress examples.

It may not fully represent real-world student language or the target population.

### Clinical Validation

MindCare has not undergone clinical evaluation and is not a diagnostic or treatment system.

### Security Testing

The application has undergone functional authentication and privacy checks, but not a comprehensive penetration test or independent security assessment.

### Load and Performance Testing

The prototype has not been evaluated under production-scale concurrency, sustained traffic, or large numbers of simultaneous users.

### Safety Generalization

The documented safety tests cover selected rule categories. They do not establish real-world sensitivity, specificity, or comprehensive false-negative rates.

### Language Coverage

The NLP pipeline currently supports English only.

### External Dependencies

Generative response functionality depends on external model services, whose availability, latency, and output behavior may vary.

## 10. Recommended Future Testing

Before considering broader deployment, additional testing would be necessary.

- Automated backend API and integration tests.
- Frontend component and end-to-end tests.
- Expanded crisis-language regression tests.
- Security assessment and authorization testing.
- Concurrent-user and load testing.
- Retrieval-quality and generated-response evaluation.
- Multilingual robustness testing.
- Evaluation on representative, consented student data.
- Expert-led safety and usability assessment.

## 11. Conclusion

MindCare's documented testing demonstrates that the core prototype functions—including classification, safety routing, chatbot responses, wellness tracking, and account isolation—behaved as expected in the reported scenarios.

The classifier achieved 87.02% held-out accuracy, while the functional and rule-based tests provided additional evidence that the application components were integrated successfully.

However, these results should be interpreted within the limits of an academic prototype rather than as proof of clinical safety, comprehensive security, or production readiness.
