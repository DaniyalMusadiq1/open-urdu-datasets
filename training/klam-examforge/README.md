# Klam ExamForge pilot

100 modern Urdu passages extracted from Urdu Wikipedia records in a pinned Klam release. Each passage is 80–160 whitespace-delimited units and ends in an Urdu full stop. The screening checks for common copyright notices and placeholders, a high share of ASCII letters, and exact duplicates within the selection. Punctuation spacing was corrected and Unicode NFC applied. Source revision URLs, attribution, and CC BY-SA license fields are retained. The original record is identified by `original_record_id` and `input_revision`.

This is a training-only, automatically screened pilot from one shard. Passages may still contain non-Pakistani regional vocabulary, near-duplicates, or factual errors. An educator should review suitability before generating assessments.

```python
from datasets import load_dataset

passages = load_dataset("Daniyal643/open-urdu-datasets", "klam-examforge", split="train")
```
