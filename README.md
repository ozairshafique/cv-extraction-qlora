# CV → JSON extraction with QLoRA (Qwen2.5-1.5B)

Fine-tuning a small open model to read CVs in **Italian or English** and return **structured JSON**, with an honest before/after evaluation on held-out data.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ozairshafique/cv-extraction-qlora/blob/main/notebooks/finetune_qlora.ipynb)
[![View on nbviewer](https://img.shields.io/badge/view%20on-nbviewer-orange?logo=jupyter)](https://nbviewer.org/github/ozairshafique/cv-extraction-qlora/blob/main/notebooks/finetune_qlora.ipynb)
![Model](https://img.shields.io/badge/model-Qwen2.5--1.5B-blue)
![Method](https://img.shields.io/badge/method-QLoRA-green)
![Framework](https://img.shields.io/badge/training-Unsloth%20%2B%20TRL-yellow)
![GPU](https://img.shields.io/badge/GPU-free%20Colab%20T4-lightgrey)

## Results

Evaluated on **50 held-out CVs** never seen during training, with the same code and greedy decoding for both models.

| Metric                                          | Base Qwen2.5-1.5B | Fine-tuned (QLoRA) |
| ----------------------------------------------- | ----------------- | ------------------ |
| Valid JSON                                      | 100%              | 100%               |
| Exactly the 7 required keys                     | 94%               | **100%**           |
| Full name                                       | 80%               | **90%**            |
| Current title (normalised to English)           | 76%               | **100%**           |
| Location                                        | 98%               | **100%**           |
| Years of experience                             | 98%               | **100%**           |
| Education (degree, institution, year)           | 0%                | **100%**           |
| Languages (language + level)                    | 24%               | **100%**           |
| Skills F1                                       | 99.3%             | **100%**           |
| Null handling (missing fields left empty)       | 95.8%             | **100%**           |
| Values filled in for fields missing from the CV | 1                 | **0**              |
| Average latency per CV (Tesla T4)               | 2.29 s            | **1.95 s**         |

A second full run of the notebook reproduced the same accuracy numbers.

**What fine-tuning fixed.** The base model already wrote valid JSON, but used its own key names (`university`, `year_of_graduation`), kept Italian values (_Sviluppatore Full Stack_, _Tedesco_), left names in capitals and once invented a language that was not in the CV.

**What still fails.** Names written in CAPITALS: in one case `MARANGONI-FILANGIERI` became _Filangioli_. In capitals the surname is split into different tokens, so the model has to re-spell it. Simple post-processing in code is a better fix than more training.

## Example

Input (a CV format not used in training):

```
Mario Bianchi
Data Engineer - Bari
Competenze: Python, SQL, Airflow, Docker
Lingue: Italiano (madrelingua), Inglese (B2)
```

Output of the fine-tuned model:

```json
{
  "full_name": "Mario Bianchi",
  "current_title": "Data Engineer",
  "location": "Bari",
  "years_experience": null,
  "skills": ["Python", "SQL", "Airflow", "Docker"],
  "education": null,
  "languages": [
    { "language": "Italian", "level": "native" },
    { "language": "English", "level": "B2" }
  ]
}
```

Missing information is returned as `null` instead of being invented, and Italian values are normalised to English.

## How it works

1. **Synthetic data** (`data/make_dataset.py`): 300 fake candidates generated with Faker (seed 42). For each one, the CV text and the correct JSON are built from the same record, so every label is correct by construction.
   - Italian and English CVs, 8 different layouts
   - Fields hidden on purpose (location 15%, years 15%, education 10%, languages 20%) so the model learns to answer `null` / `[]`
   - Labels normalised to English (_Laurea Magistrale in Informatica_ → _MSc in Computer Science_, _madrelingua_ → _native_)
   - 250 training / 50 test examples, no overlap; regenerating with the same seed gives identical files
2. **Model:** `Qwen2.5-1.5B-Instruct` loaded in 4-bit (NF4) with [Unsloth](https://github.com/unslothai/unsloth).
3. **QLoRA:** LoRA adapters (r = 16, alpha = 16) on all attention and MLP projections → **18.5M trainable parameters (1.18%)**.
4. **Training:** TRL `SFTTrainer`, loss computed on the JSON answer only, sequence packing, 2 epochs (70 steps), learning rate 2e-4, 8-bit AdamW, fp16.
5. **Evaluation:** base and fine-tuned models on the same 50 test CVs: valid JSON, exact keys, per-field accuracy, skills F1, null handling, latency.

| Training detail | Value                                                                         |
| --------------- | ----------------------------------------------------------------------------- |
| Hardware        | Free Google Colab, Tesla T4 (15 GB)                                           |
| Training time   | ~1 minute                                                                     |
| GPU memory      | 1.53 GB (model in 4-bit), 7.62 GB peak while training                         |
| Training loss   | 0.199 → 0.0004                                                                |
| Adapter size    | 70.5 MB                                                                       |
| Libraries       | Unsloth 2026.12.8, Transformers 5.18.0, TRL, PEFT, bitsandbytes, PyTorch 2.14 |

![Training loss](results/loss_curve.png)

## Repository structure

```
cv-extraction-qlora/
├── data/
│   ├── make_dataset.py      # synthetic CV → JSON generator
│   ├── train.jsonl          # 250 training examples (chat format)
│   └── test.jsonl           # 50 held-out test examples
├── notebooks/
│   └── finetune_qlora.ipynb # training + evaluation, with outputs
├── results/
│   ├── metrics.json         # all metrics, base vs fine-tuned
│   ├── results.md           # results table
│   ├── loss_curve.png
│   └── predictions_finetuned.jsonl   # every test CV, gold answer and model output
├── requirements.txt
└── .gitignore
```

The trained adapter is not stored in Git (`.gitignore` excludes model weights).

## How to run

**Generate the data (local, CPU):**

```bash
pip install faker==40.69.0
cd data
python make_dataset.py --n 300 --test 50 --seed 42
# Generated 250 training samples and 50 test samples
```

**Train and evaluate:** open the notebook in Colab with the badge above, select **Runtime → Change runtime type → T4 GPU**, then **Run all**. It clones this repository, installs Unsloth and runs every step in about 15 minutes.

## Limitations

- **Synthetic test data.** The test CVs come from the same generator as the training CVs (same layouts and vocabularies), so near-perfect scores are expected. Performance on real CVs (PDFs, unseen job titles and layouts) has not been measured yet.
- **Narrow hallucination metric.** It counts values filled in for fields missing from the CV; an invented extra value (such as an extra language) appears as a wrong field instead.
- **Small evaluation set.** 50 CVs, one model size, one training configuration.

## Next steps

- Post-processing for names written in capitals
- Evaluation on real, anonymised CVs (including PDF text extraction)
- Comparison with a large API model on the same test set: accuracy vs cost and privacy
- Export to GGUF and run locally with Ollama on CPU, so CV data never leaves the machine (relevant for GDPR)

## Author

Uzair Shafique · MSc in Computer Science (Artificial Intelligence), University of Bari Aldo Moro

[LinkedIn](https://www.linkedin.com/in/uzair-shafique-97836810a/) · [GitHub](https://github.com/ozairshafique)
