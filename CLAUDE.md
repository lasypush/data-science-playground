# Claude Rules — Data Science Playground

This file is loaded automatically by Claude Code at the start of every session in this project.

---

## Project shape

This is a toolkit repo. Each subfolder is an independent, runnable pipeline module.
Current modules: `dataset-analysis/`.

There is also a `project-info/` folder where the user drops datasets and context files (data dictionaries, goals, column descriptions). Always read this folder at the start of a session before running or suggesting any pipeline.

---

## project-info/ — read this first

Before doing any analysis work:
1. Check `project-info/` for datasets (`.csv`, `.parquet`, `.json`)
2. Check for context files: `context.md`, `data-dictionary.md`, `goals.md`, or any `.md` / `.txt` file
3. Use the context to inform pipeline choices — e.g. which column is the target, known data quality issues, what questions to answer
4. If no context file exists, proceed based on what can be inferred from the data, but suggest the user add one

---

## Rules

### After adding a new pipeline module
- Create the subfolder with a descriptive kebab-case name
- Include a `requirements.txt` and at least one runnable entry-point script
- Results must always be written to `<module>/results/<YYYY-MM-DD_HH-MM-SS>/` — never flat, never overwriting
- Add the module to the **Modules** section of `README.md` with install + run instructions and a description of the output structure

### After adding a feature to an existing module
- Update the relevant **Modules** section in `README.md` to reflect the new behaviour
- If the output structure changes (new files/folders), update the output tree shown in `README.md`

### After removing or renaming a feature
- Remove or update the corresponding entry in `README.md`
- Do not leave stale documentation

### Results folders
- Always gitignore `results/` directories — they are never committed
- Each run must be fully isolated in its own timestamped subfolder

### Code style
- Scripts should be runnable from the repo root: `python <module>/script.py <args>`
- Use `pathlib.Path` for all file I/O, not string concatenation
- No hardcoded absolute paths

### General
- Keep modules self-contained — no cross-module imports
- When unsure whether a change warrants a README update, it does
