
# MindCare — System Architecture

## 1. System Overview

MindCare is a full-stack AI-powered student mental wellness assistant developed as a final-year Computer Science project at Multimedia University.

The application combines natural language processing, rule-based safety handling, retrieval-augmented generation, and wellness tracking within a web-based interface.

Its architecture addresses two main design challenges:

- **The Safety Gap:** Reducing the risk of inappropriate generative responses to crisis-related messages.
- **The Visual Void:** Helping users review their emotional patterns over time instead of relying exclusively on individual chatbot conversations.

MindCare follows a multi-tier architecture that separates the user interface, application orchestration, AI processing, and data persistence.

## 2. Technology Stack

| Layer | Technologies | Responsibilities |
|---|---|---|
| Frontend | React, JavaScript, Vite | User interface and interaction |
| Backend | Python, FastAPI | API endpoints and request orchestration |
| Classification | PyTorch, BERT, BiLSTM, Hugging Face Transformers | Mental wellness text classification |
| Safety | Python, regular expressions | Deterministic crisis-language screening |
| Retrieval | TF-IDF, curated knowledge base, trusted-source retrieval | Context retrieval for advice requests |
| Generation | GPT API | Conversational response generation |
| Persistence | SQLite, SQLAlchemy | User accounts, chat history, and wellness records |

## 3. High-Level Architecture

```text
                  USER
                    |
                    v
           REACT FRONTEND
      Chat | Check-ins | Dashboard
                    |
                    v
             FASTAPI BACKEND
                    |
                    v
               SAFETY GATE
                    |
             +------+------+
             |             |
        Risk detected   No rule match
             |             |
             v             v
       Fixed safety    BERT-BiLSTM
         response      classifier
                           |
                           v
                     Advice intent?
                       /       \
                     Yes        No
                      |          |
                      v          |
                  Retrieval      |
                      |          |
                      +-----+----+
                            |
                            v
                     GPT GENERATION
                            |
                            v
                      API RESPONSE

       SQLite / SQLAlchemy supports
       authentication, history, detections,
       check-ins, and dashboard records.
```

The Safety Gate is intentionally positioned before model inference and response generation. This separation is a core design decision.

## 4. Frontend — Presentation Layer

The frontend is implemented using React and provides the main user-facing features.

### Chat Interface

The chat interface allows students to interact with the assistant through natural-language messages.

The frontend sends requests to the FastAPI backend and displays the returned responses.

### Daily Check-ins

Students can record daily reflections, which contribute to their personal wellness history.

### Wellness Dashboard

The dashboard presents summaries and trends derived from stored wellness records.

### Authentication and Profile

The application includes account registration, login, profile management, and access to personal records.

**Relevant source files:**

- `frontend/src/App.jsx`
- `frontend/src/pages/ChatPage.jsx`
- `frontend/src/pages/DashboardPage.jsx`
- `frontend/src/context/AuthContext.jsx`
- `frontend/src/services/api.js`

## 5. Backend — Orchestration Layer

FastAPI coordinates the application's main operations.

The backend is responsible for:

- Processing incoming chat and check-in requests.
- Applying safety checks before AI processing.
- Invoking the text classification model.
- Coordinating retrieval and response generation.
- Managing authentication and user-specific data.
- Providing data for the dashboard and history pages.

The orchestration layer separates the frontend from the underlying machine-learning implementation.

**Relevant source files:**

- `backend/main.py`
- `backend/auth_utils.py`
- `backend/database.py`

## 6. Hybrid BERT-BiLSTM Classification Engine

MindCare uses a hybrid architecture combining BERT and a bidirectional Long Short-Term Memory network.

### BERT

BERT generates contextual representations of the input text, capturing relationships between words within the surrounding sentence.

### BiLSTM

The bidirectional LSTM processes the sequence representations in both forward and backward directions.

### Classification

The resulting representation is used to predict one of five categories:

1. Normal
2. Academic Stress
3. Anxiety
4. Depression
5. Crisis

The classification results support the application's wellness-tracking functionality.

The reported held-out test accuracy is **87.02%**, with a macro F1-score of **0.8698**.

See [Model Evaluation](MODEL_EVALUATION.md) for the evaluation methodology, baseline comparison, and error analysis.

**Relevant source files:**

- `backend/predictor.py`
- `backend/safe_predictor.py`
- `training/Bert_lstm.ipynb`
- `training/BERT_Training.ipynb`

## 7. Deterministic Safety Gate

The Safety Gate examines incoming text for predefined high-risk and medium-risk patterns before the classifier or generative model processes the message.

It uses rule-based pattern matching rather than relying exclusively on the neural network's predicted class.

When a configured crisis pattern is detected, the system follows a predefined safety-response pathway.

This design reduces dependence on probabilistic classification for known crisis expressions.

However, deterministic rules cannot recognize every possible expression of distress, and the system has not been clinically validated.

**Relevant source files:**

- `backend/safety_gate.py`
- `backend/test_safety_gate.py`

## 8. Retrieval-Augmented Advice Generation

MindCare separates general conversation from requests for advice.

### General Conversation

Messages without an explicit advice request can proceed through the conversational generation pathway after safety screening.

### Advice Requests

When a user requests help, suggestions, or guidance, the system can retrieve relevant information before generating a response.

The retrieval process uses:

1. A curated local knowledge base.
2. TF-IDF similarity to identify relevant entries.
3. A trusted-source web retrieval fallback when local matching is insufficient.

Retrieved information provides context for generating a more grounded response.

The retrieval pipeline is designed for advice requests rather than every conversational message.

**Relevant source files:**

- `backend/rag_pipeline.py`
- `backend/trusted_web_retrieval.py`
- `backend/llm_generator.py`
- `backend/response_generator.py`

## 9. Database and Persistence Layer

MindCare uses SQLite with SQLAlchemy for relational data management.

The database supports storage and retrieval of:

- User accounts and authentication information.
- Chat sessions and messages.
- Classification and detection metadata.
- Daily wellness check-ins.
- Records used to generate dashboard summaries.

The backend uses user-specific access controls to separate personal records between accounts.

The local wellness knowledge base is maintained separately from the relational application database.

**Relevant source file:** `backend/database.py`

## 10. Design Decisions and Tradeoffs

### Why separate safety screening from classification?

The classifier can make mistakes, especially when language overlaps between depression and crisis categories.

A separate rule-based Safety Gate provides an additional screening mechanism that does not depend on the classifier's confidence score.

### Why use BERT with BiLSTM?

The hybrid model combines contextual language representations with bidirectional sequence processing.

The evaluation showed a modest improvement over a BERT-only baseline, although further experiments would be required to establish whether the additional complexity is justified.

### Why use SQLite?

SQLite provides a lightweight persistence solution suitable for a locally executed academic prototype.

A production deployment with higher concurrency or operational requirements might benefit from a different database configuration.

### Why use retrieval only for advice requests?

Restricting retrieval to advice-oriented interactions avoids unnecessary retrieval operations during ordinary conversation while providing supporting context when guidance is requested.

## 11. Current Limitations

MindCare is an academic prototype with several important limitations:

- English-only NLP processing.
- No clinical validation.
- No production-scale load testing.
- Limited evaluation of generalization to real student populations.
- Dependence on configured model artifacts and external generation services.
- Potential failure cases in rule-based crisis-language detection.

The application is intended for experimental wellness support and is not a medical diagnosis or emergency-response system.

## 12. Repository Structure

```text
MindCare-AI/
├── backend/
│   ├── main.py
│   ├── predictor.py
│   ├── safe_predictor.py
│   ├── safety_gate.py
│   ├── rag_pipeline.py
│   ├── llm_generator.py
│   ├── database.py
│   └── auth_utils.py
├── frontend/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── context/
│       └── services/
├── training/
│   ├── BERT_Training.ipynb
│   └── Bert_lstm.ipynb
├── docs/
│   ├── ARCHITECTURE.md
│   └── MODEL_EVALUATION.md
├── README.md
└── requirements.txt
```

## 13. Summary

MindCare demonstrates the integration of deep learning, API development, retrieval-augmented generation, rule-based safety screening, and relational data persistence within a single application.

The architecture prioritizes modularity and separates safety-critical routing from probabilistic classification and language generation.

The project provides a foundation for further research into more reliable, explainable, and accessible student wellness support systems.

