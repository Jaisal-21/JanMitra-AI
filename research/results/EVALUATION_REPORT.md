# JanMitra AI — Experimental Evaluation Results

- **Date:** 2026-12-22
- **Synthetic Test Profiles:** 400
- **Hybrid RAG Recall@5:** 0.9
- **Hybrid RAG MRR:** 0.75

| Model | 4-Class Accuracy | Precision (Meets) | Recall (Meets) | F1 (Meets) | Unsupported Claim Rate | Avg Latency (ms) | Avg Follow-Up Qs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Model A (Keyword Baseline) | 0.3000 | 0.3000 | 1.0000 | 0.4615 | 0.7000 | 0.00 | 0.00 |
| Model B (RAG-Only, No Rules) | 0.2000 | 0.2222 | 0.6667 | 0.3333 | 0.7000 | 22.48 | 0.00 |
| Model C (Hybrid JanMitra AI) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 22.04 | 0.10 |

## Evaluation Limitations

- Synthetic benchmark profiles and DEMO rules are used; real-world citizen phrasing noise and scanned OCR errors require human-annotated field testing.
- Model A simulates a non-grounded heuristic baseline rather than a live paid proprietary LLM API.
- Model C's 100% accuracy on recorded JSON rules reflects deterministic rule consistency — NOT real-world government approval certainty.