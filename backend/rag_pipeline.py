import os
import re
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE_BASE_PATH = os.path.join(BASE_DIR, "knowledge_base.csv")


class RAGPipeline:
    def __init__(self, knowledge_base_path=KNOWLEDGE_BASE_PATH):
        self.knowledge_base_path = knowledge_base_path
        self.knowledge_base = self.load_knowledge_base()

    def load_knowledge_base(self):
        if not os.path.exists(self.knowledge_base_path):
            raise FileNotFoundError(
                f"Knowledge base file not found: {self.knowledge_base_path}"
            )

        df = pd.read_csv(self.knowledge_base_path)

        required_columns = [
            "id",
            "label",
            "tag",
            "title",
            "content",
            "source_name",
            "source_url"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Knowledge base is missing columns: {missing_columns}"
            )

        df["search_text"] = (
            df["label"].astype(str) + " " +
            df["tag"].astype(str) + " " +
            df["title"].astype(str) + " " +
            df["content"].astype(str)
        )

        return df

    def normalize_text(self, text):
        text = str(text).lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def retrieve_advice(self, user_text, predicted_label, top_k=3):
        """
        Retrieve top-k advice chunks from the knowledge base.

        Steps:
        1. Filter knowledge base by predicted label.
        2. Compare user message with advice chunks using TF-IDF.
        3. Return the most relevant chunks.
        """

        user_text = self.normalize_text(user_text)
        predicted_label = str(predicted_label).strip().lower()

        label_df = self.knowledge_base[
            self.knowledge_base["label"].str.lower() == predicted_label
        ].copy()

        if label_df.empty:
            return []

        documents = label_df["search_text"].apply(self.normalize_text).tolist()

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        tfidf_matrix = vectorizer.fit_transform(documents + [user_text])

        advice_vectors = tfidf_matrix[:-1]
        query_vector = tfidf_matrix[-1]

        scores = cosine_similarity(query_vector, advice_vectors).flatten()

        label_df["similarity_score"] = scores

        top_results = label_df.sort_values(
            by="similarity_score",
            ascending=False
        ).head(top_k)

        results = []

        for _, row in top_results.iterrows():
            results.append({
                "id": int(row["id"]),
                "label": row["label"],
                "tag": row["tag"],
                "title": row["title"],
                "content": row["content"],
                "source_name": row["source_name"],
                "source_url": row["source_url"],
                "similarity_score": float(row["similarity_score"])
            })

        return results


rag = RAGPipeline()


def retrieve_advice(user_text, predicted_label, top_k=3):
    return rag.retrieve_advice(
        user_text=user_text,
        predicted_label=predicted_label,
        top_k=top_k
    )


if __name__ == "__main__":
    test_cases = [
        (
            "I have too many assignments and the deadlines are very close.",
            "academic_stress"
        ),
        (
            "I feel worried all the time and cannot relax before exams.",
            "anxiety"
        ),
        (
            "I feel empty and I have lost interest in everything.",
            "depression"
        ),
        (
            "I watched a movie after dinner and talked with my friend.",
            "normal"
        )
    ]

    for user_text, label in test_cases:
        print("=" * 80)
        print("User text:", user_text)
        print("Predicted label:", label)

        advice_items = retrieve_advice(
            user_text=user_text,
            predicted_label=label,
            top_k=3
        )

        for item in advice_items:
            print("-" * 80)
            print("Title:", item["title"])
            print("Tag:", item["tag"])
            print("Advice:", item["content"])
            print("Source:", item["source_name"])
            print("Score:", round(item["similarity_score"], 4))