---
language:
- ur
pretty_name: Klam (کلام)
dataset_info:
- config_name: klam
  features:
  - name: id
    dtype: string
  - name: text
    dtype: string
  - name: language
    dtype: string
  - name: script
    dtype: string
  - name: task
    dtype: string
  - name: label
    dtype: string
  - name: split
    dtype: string
  - name: source_id
    dtype: string
  - name: source_version
    dtype: string
  - name: source_record_id
    dtype: string
  - name: source_locator
    dtype: string
  - name: rights_basis
    dtype: string
  - name: license
    dtype: string
  - name: license_url
    dtype: string
  - name: rights_evidence_url
    dtype: string
  - name: attribution
    dtype: string
  - name: review_status
    dtype: string
  - name: reviewer_id
    dtype: string
  - name: review_date
    dtype: string
  - name: review_scope
    dtype: string
  - name: title
    dtype: string
  - name: paired_text
    dtype: string
  - name: paired_script
    dtype: string
configs:
- config_name: klam
  default: true
  data_files:
  - split: train
    path: "klam-original/data/train/*.jsonl.gz"
  - split: validation
    path: "klam-original/data/validation/*.jsonl.gz"
  - split: test
    path: "klam-original/data/test/*.jsonl.gz"
- config_name: klam-chat
  data_files:
  - split: train
    path: "github-sync/training/klam-chat/train.jsonl"
  - split: validation
    path: "github-sync/training/klam-chat/validation.jsonl"
  - split: test
    path: "github-sync/training/klam-chat/test.jsonl"
- config_name: klam-examforge
  data_files:
  - split: train
    path: "github-sync/training/klam-examforge/train.jsonl"
---

# Klam (کلام)

Klam is one easy-to-use Urdu dataset in a single normalized JSONL.GZ format. It brings together the project's approved, pinned sources and removes duplicate records with the same normalized text, task, and label. Every row includes its source, source version, license, attribution, and review status.

The release combines pinned inputs with source-level rights evidence, including text from Dakshina (including word and sentence transliterations), Urdu Wikisource works tagged PD-old, Urdu Wikipedia, UCI Roman Urdu sentiment datasets, AI4Bharat’s upstream Sangraha `verified/urd` partition, and a CC0 Ghalib transcription. Klam preserves the applicable source terms: licenses can differ by row. See `klam-original/DATASET_CARD.md` and `klam-original/SOURCES.md` for actual release counts, source details, and license summaries.

No automated filter counts as native-speaker review. Records without reviewer evidence are marked `unreviewed`.

## Dataset contents

| Task | Main field | Related fields |
| --- | --- | --- |
| `text` | Urdu text | `title`, `label` when supplied |
| `transliteration_pair` | Urdu-script text | `paired_text` for Roman Urdu, `label=sentence` for full sentences |
| `sentiment_classification` | Roman Urdu text | `label` for the source sentiment |

Dakshina sentence pairs follow the publisher's development and test assignments, exposed
as `validation` and `test`. The Urdu prompts come from Wikipedia and may appear in
other corpora. Exact record deduplication does not measure this evaluation overlap.

The release also includes Tatoeba Urdu sentences with author attribution and
Wikivoyage Urdu phrases paired with the source's Latin-script pronunciation
guides (`label=phrase`). These guides retain the source spelling and stress
notation.

## Quality, provenance, and intended use

Klam is a mixed-source corpus for language research and experimentation. For Pakistani school assessment materials, select modern sources, screen passages for regional suitability and rights, and have an educator review the generated questions and answers. The corpus has no reliable document-level region or topic labels. A place name alone does not establish dialect. Filter out `urwikisource-pd-old` when building modern spelling statistics.

The November corpus release has **6,022,654 train**, **40,316 validation**, and **15,253 test** records. Sangraha accounts for **4,867,774 of 6,078,223 records (80.1%)**. These are record counts. Published token totals count whitespace-separated units, which depend on spelling and spacing choices and differ from tokenizer counts.

“Verified” in Sangraha source IDs refers to the upstream partition name. Klam’s importer accepted fastText `lid.176` Urdu predictions at confidence **0.70** or above in the published November corpus. The updated importer defaults to **0.85** and skips PDF-typed records and obvious boilerplate or placeholder text on future builds. Arabic quotations, OCR artifacts, boilerplate and mixed-script text can still occur. The upstream CC BY 4.0 declaration does not by itself establish rights for each original webpage or scanned book. Copyright notices and unclear provenance warrant per-item review. Retain source attribution and license metadata. See the [Creative Commons collection guidance](https://creativecommons.org/faq/#if-i-create-a-collection-that-includes-a-work-offered-under-a-cc-license-which-licenses-may-i-choose-for-the-collection) for the distinction between collections and adaptations.

Klam checks exact normalized text across sources subject to task and label identity. Near-duplicates, partial quotations and overlap between training material and Wikipedia-derived evaluation prompts can remain. Before making an assessment benchmark, audit overlap across releases and splits, including Dakshina and Sangraha web text against Wikipedia. Inspect sentence boundaries, punctuation spacing, mixed digit forms, ZWNJ and diacritics in a derived copy. Keep the original text for provenance.

For Urdu-script passages, select `task == "text"` and `script == "Arabic"`. Roman Urdu sentiment uses `script == "Latin"` (`ur-Latn`), with source-specific labels. Keep it separate from passage generation and review label quality before training.

Pin a Hugging Face commit SHA for reproducibility and cite Klam plus the original sources used. Use the [quality audit script](https://github.com/DaniyalMusadiq1/open-urdu-datasets/blob/main/scripts/audit_klam_quality.py) on selected JSONL or JSONL.GZ shards to report screening flags and source counts. Raw Sangraha ingestion shards contain confidence and source type fields. The normalized Klam release may omit them.

## Load Klam

The `klam` configuration declares a shared schema across all tasks. For rows without a paired form, `paired_text` and `paired_script` load as null.

```bash
python -m pip install "datasets>=3,<5"
```

```python
from datasets import load_dataset

data = load_dataset(
    "Daniyal643/open-urdu-datasets",
    split="train",
    streaming=True,
)
for row in data.take(3):
    print(row["text"], row["license"], row["source_id"])
```

Users can load this one dataset without selecting upstream datasets or managing their revisions. Per-record provenance and license fields carry those details inside Klam.

See the [quick start](https://github.com/DaniyalMusadiq1/open-urdu-datasets/blob/main/docs/QUICKSTART.md) and [license policy](https://github.com/DaniyalMusadiq1/open-urdu-datasets/blob/main/docs/LICENSE_POLICY.md).


## Load Klam Chat

Select the `klam-chat` configuration for Urdu-script and Roman Urdu supervised fine-tuning examples. It provides separate train, validation, and test splits. Each row has a `messages` array with alternating `user` and `assistant` turns. The `script` field uses `Arab` for Urdu script and `Latn` for Roman Urdu.

```python
from datasets import load_dataset

chat = load_dataset("Daniyal643/open-urdu-datasets", "klam-chat")
print(chat["train"][0]["messages"])
```

The chat examples are AI-generated and unreviewed. They are intended for small fine-tuning trials. See the [Klam Chat dataset card](github-sync/training/klam-chat/README.md) for split counts, license information, and limitations.

## ExamForge passages

Use `klam-examforge` for the [100-passage Urdu Wikipedia pilot](github-sync/training/klam-examforge/README.md). It preserves attribution and uses screened, punctuation-normalized excerpts with original record IDs. The full `klam` configuration remains available for reproducibility.
