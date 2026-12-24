
# MindCare — Model Evaluation

## 1. Overview

MindCare uses a hybrid BERT-BiLSTM architecture to classify student-written text into five mental wellness categories. This evaluation examines the model's classification performance, compares it against a BERT-only baseline, and discusses errors and limitations.

The classifier is one component of MindCare's broader architecture, which also includes a deterministic Safety Gate and a retrieval-augmented response pipeline.

## 2. Dataset and Evaluation Setup

The model was evaluated using Dataset V4, comprising 7,500 balanced text samples across five categories:

- Normal
- Academic Stress
- Anxiety
- Depression
- Crisis

A stratified held-out test set of 1,125 samples was used, with 225 examples per class.

Performance was assessed using accuracy, precision, recall, F1-score, macro F1-score, test loss, and a confusion matrix.

## 3. Overall Performance

| Metric | BERT-BiLSTM |
|---|---:|
| Test accuracy | 87.02% |
| Macro F1-score | 0.8698 |
| Test loss | 0.3979 |
| Test samples | 1,125 |

The hybrid model achieved 87.02% accuracy on the held-out test set. Macro F1 was included to evaluate performance across all five classes rather than relying solely on overall accuracy.

## 4. Baseline Comparison

To assess the contribution of the BiLSTM component, the hybrid model was compared against a BERT-only classifier trained using the same dataset and hyperparameter settings.

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| BERT baseline | 86.84% | 0.8672 |
| BERT-BiLSTM | **87.02%** | **0.8698** |

The hybrid architecture improved accuracy by 0.18 percentage points and macro F1 by 0.0026.

Although the improvement was modest, the experiment provided evidence of a small performance benefit from incorporating the BiLSTM layer. Further testing would be needed to determine whether that benefit consistently justifies the additional complexity.

## 5. Per-Class Performance

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Normal | 0.9614 | 0.9956 | 0.9782 | 225 |
| Academic Stress | 0.9956 | 1.0000 | 0.9978 | 225 |
| Anxiety | 0.8596 | 0.8711 | 0.8653 | 225 |
| Depression | 0.6983 | 0.7511 | 0.7238 | 225 |
| Crisis | 0.8418 | 0.7333 | 0.7838 | 225 |

The strongest results were obtained for Normal and Academic Stress.

Performance was lower for Depression and Crisis, where overlapping language patterns made classification more challenging.

## 6. Error Analysis

### Confusion Matrix

![BERT-BiLSTM Confusion Matrix](../training/confusion_matrix_bert_lstm_masked_mean.png)
The confusion matrix revealed meaningful classification errors between Depression and Crisis.

In particular, 47 crisis samples were classified as depression, while 30 depression samples were classified as crisis.

These errors are important because classification accuracy alone is not sufficient for evaluating a mental wellness application.

MindCare therefore uses a separate deterministic Safety Gate to check for predefined crisis-related language before relying on the classifier for subsequent processing.

This design separates crisis-response routing from the classifier's predicted category. However, rule-based detection also has limitations and cannot guarantee that every crisis expression will be identified.

## 7. Limitations

Several limitations should be considered:

- The evaluation used a constructed dataset combining public, scripted, and synthetic examples rather than a representative sample collected from the target student population.
- The classifier currently supports English text only.
- Depression and Crisis remain challenging categories.
- The reported baseline improvement is small and does not establish statistical significance.
- The prototype has not undergone clinical validation or comprehensive production-level security and load testing.

MindCare is an academic wellness-support prototype, not a diagnostic system or replacement for professional mental health services.

## 8. Conclusion

The evaluation demonstrates that a hybrid BERT-BiLSTM architecture can classify the five defined text categories with encouraging performance on the project's held-out dataset.

The baseline comparison, per-class evaluation, and confusion matrix also highlight the importance of examining model behavior beyond overall accuracy.

Future work could include evaluation on more representative student data, multilingual support, improved crisis-language detection, and more extensive robustness testing.
