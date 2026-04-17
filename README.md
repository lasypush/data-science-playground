# Data Science Playground

A personal toolkit of reusable data science pipelines. Each subfolder is a self-contained module you can run independently.

---

## Structure

```
data-science-playground/
  project-info/         ← put your datasets and context files here
  dataset-analysis/     ← EDA, profiling, visualisations
  ...                   ← future pipelines go here
```

Each module follows the same convention:
- **Script(s)** at the module root — the thing you actually run
- **`results/`** subfolder — auto-created by the script, never committed
- **`requirements.txt`** — module-level dependencies

---

## Getting started

1. Drop your dataset (`.csv`, `.parquet`, or `.json`) into `project-info/`
2. Optionally add a `context.md`, `data-dictionary.md`, or `goals.md` so Claude understands the domain
3. Run the relevant pipeline pointing at that file

---

## Modules

### `dataset-analysis/`

Automated exploratory data analysis for any tabular dataset.

**Supports:** `.csv`, `.parquet`, `.json`

**Install:**
```bash
pip install -r dataset-analysis/requirements.txt
```

**Run:**
```bash
# auto-detects dataset from project-info/
python dataset-analysis/analyze.py

# or point to a specific file
python dataset-analysis/analyze.py project-info/my-data.csv
```

**Output** — each run creates a timestamped folder under `results/`:
```
results/
  2026-04-17_14-30-00/
    report.html        ← open this in a browser
    eda_summary.json   ← machine-readable summary
    plots/
      distributions.png
      missing_values.png
      correlation.png
      cat_<column>.png   ← one per categorical column
```

Every run is isolated — re-running never overwrites previous results.

---

## Adding a New Pipeline

1. Create a subfolder: `mkdir <pipeline-name>`
2. Add your script(s) and a `requirements.txt`
3. Make sure results are written to `<pipeline-name>/results/<timestamp>/`
4. Document it in this README under **Modules**

---

## Conventions

- Results folders are gitignored — only code is versioned
- Each module is runnable standalone; no shared runtime dependencies
- Timestamped output dirs keep every run reproducible and comparable
