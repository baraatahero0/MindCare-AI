import os
import json
import torch
import torch.nn as nn
import torch.nn.functional as F

from transformers import AutoTokenizer, AutoModel


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_NAME = "bert-base-uncased"
MAX_LEN = 128

MODEL_PATH = os.path.join(BASE_DIR, "best_bert_lstm_masked_mean_state.pt")
LABEL_MAP_PATH = os.path.join(BASE_DIR, "data_v4_cleaned", "label_mapping.json")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


class BertLSTMClassifier(nn.Module):
    def __init__(self, model_name, num_classes, hidden_dim=256, lstm_layers=1, dropout=0.3):
        super(BertLSTMClassifier, self).__init__()

        self.bert = AutoModel.from_pretrained(model_name)

        self.lstm = nn.LSTM(
            input_size=self.bert.config.hidden_size,
            hidden_size=hidden_dim,
            num_layers=lstm_layers,
            batch_first=True,
            bidirectional=True
        )

        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(hidden_dim * 2, num_classes)

    def forward(self, input_ids, attention_mask):
        bert_output = self.bert(
            input_ids=input_ids,
            attention_mask=attention_mask
        )

        sequence_output = bert_output.last_hidden_state
        lstm_output, _ = self.lstm(sequence_output)

        mask = attention_mask.unsqueeze(-1).float()
        masked_lstm_output = lstm_output * mask

        summed_output = masked_lstm_output.sum(dim=1)
        valid_token_count = mask.sum(dim=1).clamp(min=1e-9)

        pooled_output = summed_output / valid_token_count
        pooled_output = self.dropout(pooled_output)

        logits = self.classifier(pooled_output)

        return logits


def load_label_mapping():
    with open(LABEL_MAP_PATH, "r", encoding="utf-8") as f:
        label_map = json.load(f)

    id_to_label = {v: k for k, v in label_map.items()}

    return label_map, id_to_label


LABEL_MAP, ID_TO_LABEL = load_label_mapping()
NUM_CLASSES = len(LABEL_MAP)

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

model = BertLSTMClassifier(
    model_name=MODEL_NAME,
    num_classes=NUM_CLASSES,
    hidden_dim=256,
    lstm_layers=1,
    dropout=0.3
)

model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model = model.to(DEVICE)
model.eval()


def predict_text(text):
    encoding = tokenizer(
        str(text),
        add_special_tokens=True,
        max_length=MAX_LEN,
        padding="max_length",
        truncation=True,
        return_attention_mask=True,
        return_tensors="pt"
    )

    input_ids = encoding["input_ids"].to(DEVICE)
    attention_mask = encoding["attention_mask"].to(DEVICE)

    with torch.no_grad():
        logits = model(
            input_ids=input_ids,
            attention_mask=attention_mask
        )

        probabilities = F.softmax(logits, dim=1).cpu().numpy()[0]

    predicted_id = int(probabilities.argmax())
    predicted_label = ID_TO_LABEL[predicted_id]
    confidence = float(probabilities[predicted_id])

    all_probabilities = {
        ID_TO_LABEL[i]: float(probabilities[i])
        for i in range(NUM_CLASSES)
    }

    return {
        "predicted_label": predicted_label,
        "confidence": confidence,
        "all_probabilities": all_probabilities
    }


if __name__ == "__main__":
    test_texts = [
        "I watched a movie after dinner and talked with my friend.",
        "I have too many assignments and the deadlines are close.",
        "I feel worried all the time and cannot relax before exams.",
        "I feel empty and I have lost interest in everything."
    ]

    for text in test_texts:
        result = predict_text(text)
        print("=" * 80)
        print("Text:", text)
        print("Prediction:", result["predicted_label"])
        print("Confidence:", result["confidence"])
        print("All probabilities:", result["all_probabilities"])