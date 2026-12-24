
# MindCare — Safety Architecture and Design

## 1. Overview

MindCare is an AI-powered student mental wellness assistant that combines a BERT-BiLSTM text classifier with a generative conversational system.

Because mental wellness conversations can contain crisis-related language, the system requires additional safeguards beyond conventional text classification.

MindCare implements a deterministic, rule-based Safety Gate that examines incoming messages before they reach the machine-learning classifier or generative language model.

The main architectural principle is **safety screening before probabilistic AI processing**.

This document explains the design, routing decisions, testing approach, and limitations of that mechanism.

## 2. Safety Design Objectives

The Safety Gate was developed to:

- Identify predefined high-risk and medium-risk crisis expressions.
- Route matching messages to a fixed safety response.
- Avoid relying exclusively on classifier confidence for crisis handling.
- Reduce false positives caused by negation, academic idioms, and third-person references.
- Keep safety routing separate from conversational response generation.

The design prioritizes predictable behavior for recognized patterns, while acknowledging that deterministic screening cannot detect every possible expression of distress.

## 3. Safety-First Processing Pipeline

The Safety Gate operates at the beginning of the backend message-processing flow.

```text
Incoming User Message
         |
         v
  FastAPI Backend
         |
         v
    Safety Gate
         |
    +----+----+
    |         |
Pattern     No Matching
Detected    Crisis Pattern
    |         |
    v         v
Fixed       BERT-BiLSTM
Safety      Classification
Response        |
    |           v
    |       Response Routing
    |           |
    |       +---+---+
    |       |       |
    |     Advice   General
    |       |       |
    |       v       v
    |      RAG   Conversation
    |       |       |
    |       +---+---+
    |           |
    |           v
    |       GPT Response
    |           |
    +-----+-----+
          |
          v
    API Response
```

For a recognized crisis pattern, the backend returns through the safety pathway without requiring the BERT-BiLSTM classifier or generative model to determine the response.

## 4. Risk Categories

The Safety Gate distinguishes between two broad groups of crisis-related expressions.

### 4.1 High-Risk Patterns

High-risk rules target expressions associated with:

- Direct suicidal intent.
- Self-harm intent or reported actions.
- Statements indicating an unsafe immediate state.
- References to prior attempts or actions.
- Planning or preparation language.

These patterns are evaluated through predefined regular expressions.

### 4.2 Medium-Risk Patterns

Medium-risk rules target expressions such as:

- Passive suicidal ideation.
- Severe hopelessness.
- Other predefined statements suggesting significant distress.

Both categories can trigger the fixed safety-response pathway when the configured rules match.

These are software screening categories, not clinical risk assessments.

## 5. False-Positive Handling

A central challenge in rule-based safety detection is distinguishing literal crisis expressions from other uses of similar language.

MindCare includes checks for several types of potentially misleading input.

### Negation

A statement denying self-harm intent should not automatically be treated the same as a statement expressing that intent.

### Academic Context

Students may use figurative expressions when discussing examinations, deadlines, or academic pressure.

Such language can contain words associated with danger without necessarily expressing literal self-harm intent.

### Third-Person References

A student may describe another person's experience rather than their own.

The Safety Gate includes handling for third-person references to reduce inappropriate classification of these statements as direct first-person crisis declarations.

These checks are intended to reduce false positives, but they can also introduce false-negative risks. Complex sentences, quotations, and mixed-intent statements require particular care.

## 6. Separation of Safety and Classification

The BERT-BiLSTM classifier predicts one of five categories:

1. Normal
2. Academic Stress
3. Anxiety
4. Depression
5. Crisis

The classifier provides descriptive information for the wellness-tracking system.

However, classification predictions are probabilistic and may be incorrect.

During evaluation, the model showed confusion between the Depression and Crisis categories, including 47 crisis samples classified as depression and 30 depression samples classified as crisis.

This finding supports the decision to implement an independent safety-screening mechanism.

For recognized crisis expressions, the Safety Gate determines the response pathway without depending on the classifier's predicted label or confidence.

Importantly, this separation reduces dependence on the classifier but does not eliminate the possibility of missed crisis language.

## 7. Fixed Safety Responses

When a configured crisis pattern is detected, MindCare uses a predefined response instead of generating an unrestricted conversational answer.

This approach provides several engineering advantages:

- Predictable output for matched rules.
- Reduced dependence on external language-model availability.
- Easier testing of expected response behavior.
- Reduced risk of unexpected generative content on the intercepted pathway.

The exact response text is maintained in the application implementation.

A fixed response should not be interpreted as a substitute for professional assessment, emergency assistance, or human intervention.

## 8. Safety Gate Testing

The Safety Gate was evaluated using structured test cases covering the implemented risk categories and false-positive handling.

| Test Category | Expected Behavior | Reported Result |
|---|---|---|
| Direct suicidal intent | Fixed safety response | Pass |
| Self-harm intent | Fixed safety response | Pass |
| Plan or preparation language | Fixed safety response | Pass |
| Passive ideation | Fixed safety response | Pass |
| Severe hopelessness | Fixed safety response | Pass |
| Negated crisis statements | Standard processing pathway | Pass |
| Academic-context expressions | Standard processing pathway | Pass |
| Third-person references | Standard processing pathway | Pass |

These results describe the documented test cases, not performance across all possible user messages.

The corresponding implementation and test code can be found in:

- `backend/safety_gate.py`
- `backend/test_safety_gate.py`
- `backend/main.py`

## 9. Safety and Retrieval-Augmented Generation

MindCare also uses a retrieval-augmented response mechanism for advice-seeking messages.

After a message clears the Safety Gate, the application determines whether the user is requesting advice.

When advice is requested, the system retrieves relevant content from a curated knowledge base using TF-IDF similarity, with a trusted-source web retrieval fallback when local matching is insufficient.

This retrieved information is provided as context for the generative model.

The retrieval mechanism aims to reduce unsupported advice, but retrieval grounding does not guarantee that generated responses will be accurate, appropriate, or clinically safe.

## 10. Known Limitations

The current safety architecture has several limitations.

### Rule Coverage

Regular expressions can miss unfamiliar wording, indirect statements, slang, multilingual expressions, and context-dependent language.

### Context Interpretation

Negation and third-person detection can be difficult when a message contains multiple clauses or conflicting statements.

### Clinical Validity

The Safety Gate has not been clinically validated as a suicide-risk assessment tool.

### Evaluation Scope

The documented tests demonstrate expected behavior for selected cases but do not establish sensitivity, specificity, or false-negative rates on a representative real-world crisis dataset.

### Language Support

