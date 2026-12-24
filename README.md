
# MindCare — AI-Powered Student Mental Wellness Assistant

MindCare is a full-stack AI application developed as a Final Year Project at Multimedia University (MMU), Malaysia. It combines natural language processing, deep learning, retrieval-augmented generation (RAG), and a safety-focused response system to support student mental wellness.

## Key Features

- **Emotion Classification:** Hybrid BERT-BiLSTM model classifying text into five categories: normal, academic stress, anxiety, depression, and crisis.
- **Safety Gate:** Rule-based detection of crisis-related language, designed to prioritize safety responses.
- **AI Chat:** GPT-powered conversational support with retrieval-based advice.
- **Daily Check-ins:** Emotion tracking and personalized wellness suggestions.
- **Dashboard:** Visualizations of emotional trends and user history.
- **Authentication:** User registration, login, and profile management.

## AI Model Performance

The hybrid BERT-BiLSTM classifier achieved the following results during academic evaluation:

| Metric | Result |
|---|---|
| Test Accuracy | 87.02% |
| Macro F1-score | 0.8698 |
| Dataset Size | 7,500 balanced samples |
| Emotion Categories | 5 |

These results reflect academic test-set performance, not clinical validation.

## Technology Stack

**Machine Learning:** Python, PyTorch, Hugging Face Transformers, scikit-learn, BERT, BiLSTM

**Backend:** FastAPI, SQLite, SQLAlchemy

**Frontend:** React, Vite, Tailwind CSS

**AI Integration:** OpenAI API, RAG, rule-based crisis detection

## Project Structure

```text
MindCare/
├── backend/           # API, inference, and application logic
├── frontend/          # React user interface
├── training/          # Model training and preprocessing notebooks
├── requirements.txt
├── START_MINDCARE.bat
└── USER_MANUAL.md
```

## Installation and Usage

For installation, configuration, and instructions on running MindCare locally, see the **[User Manual](USER_MANUAL.md)**.

The trained model weights and original datasets are not included in the public source-code repository. A fresh clone therefore requires the necessary model artifacts for full inference functionality.

## Disclaimer

MindCare is an academic prototype intended for educational and research purposes. It is not a medical device or a substitute for professional mental healthcare.

## Author

**Elbraa Elshanhaby**

Bachelor of Computer Science (Honours) (Artificial Intelligence)

Multimedia University (MMU), Malaysia
