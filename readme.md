# Multimodal Document Search (PDF + XLSX)

Visual document retrieval over PDF and Excel files using a **multimodal multi-vector model (ColQwen2.5)** and the **Weaviate** vector database.
Instead of extracting text, every page / sheet is indexed **as an image**, so tables, charts and layout are preserved and searchable with plain-language queries (in Polish or English).


## Pipeline

```text
PDF  ──(pdf2image + poppler)──────────────▶ PNG per page ─┐
XLSX ──(openpyxl → matplotlib table)──────▶ PNG per sheet ┤
                                                          ▼
                                 ColQwen2.5 → multi-vector embeddings (~760 × 128 per page)
                                                          ▼
                                 Weaviate collection (MUVERA encoding + HFresh index)
                                                          ▲
text query ── ColQwen2.5 → multi-vector query ────────────┘  → top-k matching pages
```

## Tech stack

| Component | Role |
|---|---|
| **ColQwen2.5** (`vidore/colqwen2.5-v0.2`, `colpali_engine`) | multimodal model: page images and text queries → multi-vector embeddings (late interaction / MaxSim) |
| **Weaviate 1.41.1** (Docker / OrbStack) | vector database with self-provided multi-vectors |
| **MUVERA** | compresses each multi-vector into a fixed-length vector for fast indexing |
| **HFresh** | disk-based, cluster-partitioned vector index |
| **pdf2image + poppler** | PDF → PNG |
| **openpyxl + matplotlib** | XLSX sheet → table rendered as PNG (no LibreOffice needed) |
| **PyTorch (MPS)** | model inference on Apple Silicon |

## Data

[*Polska w liczbach 2026*](https://plwliczbach.stat.gov.pl/pl/) — Statistics Poland (GUS), public data:
- PDF publication: 42 pages
- XLSX tables: a subset of 15 sheets (out of 130+) covering the same topics as the PDF

Source: Główny Urząd Statystyczny (GUS).

## Project structure

| Path | Content |
|---|---|
| `docker-compose.yml` | Weaviate container configuration |
| `scripts/extract_pages_as_png.py` | PDF → PNG (one file per page) |
| `scripts/render_xlsx_sheets.py` | XLSX → PNG (one file per sheet, named by sheet code, e.g. `II.1.png`) |
| `search.ipynb` | model loading, embeddings (cached as `.npy`), Weaviate import and search |
| `data/` | source PDF / XLSX (generated pages and embeddings are git-ignored) |
| `requirements.txt` | Python dependencies |

## Setup

```bash
conda create -n multimodal_search python=3.13 -y
conda activate multimodal_search
conda install -c conda-forge poppler
pip install -r requirements.txt

docker compose up -d   # starts Weaviate on localhost:8080 (gRPC: 50051)
```

## Usage

1. `python scripts/extract_pages_as_png.py` — render PDF pages
2. `python scripts/render_xlsx_sheets.py` — render XLSX sheets
3. Run `search.ipynb` top to bottom:
   - load ColQwen2.5 (~5 GB download on first run),
   - compute embeddings for all 57 pages and cache them in `data/embeddings/`,
   - create the `PolskaWLiczbach` collection and import vectors with metadata (`source_type`, `source_file`, `page_id`, `image_path`),
   - search: `search("Ile osób mieszka w Polsce?")`

One query searches **both formats at once**; an optional metadata filter can narrow results:

```python
search("...", filters=Filter.by_property("source_type").equal("xlsx"))
```

## Results

A single vector collection indexes PDF pages and Excel sheets together, and retrieves the right page for natural-language questions without any text extraction or OCR.

| Query | Expected | Top result | Correct? |
|---|---|---|---|
| TODO | TODO | TODO | TODO |

## Limitations

- XLSX sheets are rendered from cell values, so original formatting and merged header cells are simplified.
- MUVERA is an approximation of exact MaxSim scoring; it trades some recall for speed and memory.
- Retrieval only: the system returns the most relevant pages, not a generated answer. A natural extension is visual RAG (passing top-k page images to a vision-language model).
- Vector search always returns the nearest pages, even for questions not covered by the data.