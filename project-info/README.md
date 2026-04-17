# Project Info

Drop your datasets and related context files here before starting any pipeline.

## What belongs here

| File type | Purpose |
|-----------|---------|
| `.csv`, `.parquet`, `.json` | Raw or processed datasets |
| `context.md` | Plain-text description of the dataset — what it is, where it came from, what the columns mean |
| `data-dictionary.md` / `.csv` | Column definitions, units, allowed values |
| `goals.md` | What questions you want the analysis to answer |
| Any other reference docs | Domain knowledge, data collection notes, etc. |

## How it works

Before running any pipeline, Claude will check this folder for context files and use them to tailor the analysis — column descriptions, known issues, target variables, etc.

If only a dataset is present (no context file), the analysis still runs but purely on what can be inferred from the data itself.

## Example layout

```
project-info/
  my-dataset.csv
  context.md          ← "This is sales data from 2023, target column is revenue..."
  data-dictionary.md  ← column-by-column definitions
  goals.md            ← "Find seasonality patterns, flag outliers in revenue"
```
