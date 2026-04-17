import sys
import json
import warnings
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore")

PROJECT_INFO = Path(__file__).parents[1] / "project-info"
RESULTS_BASE = Path(__file__).parent / "results"

DATASET_SUFFIXES = {".csv", ".parquet", ".json"}
CONTEXT_FILES = ["context.md", "data-dictionary.md", "goals.md"]


def make_run_dir() -> Path:
    run_id = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    run_dir = RESULTS_BASE / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "plots").mkdir()
    return run_dir


def resolve_dataset(arg: str | None) -> Path:
    if arg:
        return Path(arg)
    candidates = [p for p in PROJECT_INFO.iterdir() if p.suffix.lower() in DATASET_SUFFIXES]
    if not candidates:
        raise FileNotFoundError(f"No dataset found in {PROJECT_INFO}. Add a .csv/.parquet/.json file or pass a path.")
    if len(candidates) > 1:
        names = ", ".join(p.name for p in candidates)
        raise ValueError(f"Multiple datasets in project-info: {names}. Pass one explicitly: python analyze.py <file>")
    print(f"Auto-detected dataset: {candidates[0].name}")
    return candidates[0]


def load_dataset(path: Path) -> pd.DataFrame:
    loaders = {".csv": pd.read_csv, ".parquet": pd.read_parquet, ".json": pd.read_json}
    loader = loaders.get(path.suffix.lower())
    if loader is None:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    return loader(path)


def load_context() -> dict[str, str]:
    context = {}
    for name in CONTEXT_FILES:
        p = PROJECT_INFO / name
        if p.exists():
            context[name] = p.read_text(encoding="utf-8").strip()
    return context


# ── EDA ──────────────────────────────────────────────────────────────────────

def run_eda(df: pd.DataFrame, out: Path) -> dict:
    numeric = df.select_dtypes(include="number")
    categorical = df.select_dtypes(include=["object", "category", "bool"])

    summary = {
        "shape": list(df.shape),
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing": df.isnull().sum().to_dict(),
        "missing_pct": (df.isnull().mean() * 100).round(2).to_dict(),
        "duplicates": int(df.duplicated().sum()),
        "numeric_describe": numeric.describe().round(4).to_dict() if not numeric.empty else {},
        "categorical_describe": categorical.describe().to_dict() if not categorical.empty else {},
    }

    with open(out / "eda_summary.json", "w") as f:
        json.dump(summary, f, indent=2, default=str)

    return summary


# ── VISUALISATIONS ────────────────────────────────────────────────────────────

def plot_distributions(df: pd.DataFrame, out: Path):
    numeric = df.select_dtypes(include="number")
    if numeric.empty:
        return
    cols = numeric.columns.tolist()
    n = len(cols)
    ncols = min(3, n)
    nrows = (n + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(6 * ncols, 4 * nrows))
    axes = np.array(axes).flatten()
    for i, col in enumerate(cols):
        axes[i].hist(numeric[col].dropna(), bins=30, edgecolor="white", color="#4C72B0")
        axes[i].set_title(col, fontsize=10)
        axes[i].set_xlabel("")
    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)
    fig.suptitle("Numeric Distributions", fontsize=13, y=1.01)
    plt.tight_layout()
    fig.savefig(out / "plots" / "distributions.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


def plot_missing(df: pd.DataFrame, out: Path):
    missing = df.isnull().mean() * 100
    missing = missing[missing > 0].sort_values(ascending=False)
    if missing.empty:
        return
    fig, ax = plt.subplots(figsize=(max(8, len(missing) * 0.6), 4))
    missing.plot.bar(ax=ax, color="#DD8452", edgecolor="white")
    ax.set_ylabel("Missing %")
    ax.set_title("Missing Values per Column")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    fig.savefig(out / "plots" / "missing_values.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


def plot_correlation(df: pd.DataFrame, out: Path):
    numeric = df.select_dtypes(include="number")
    if numeric.shape[1] < 2:
        return
    corr = numeric.corr()
    size = max(8, len(corr) * 0.7)
    fig, ax = plt.subplots(figsize=(size, size * 0.85))
    sns.heatmap(
        corr, annot=True, fmt=".2f", cmap="coolwarm",
        center=0, linewidths=0.5, ax=ax,
        annot_kws={"size": 8},
    )
    ax.set_title("Correlation Matrix")
    plt.tight_layout()
    fig.savefig(out / "plots" / "correlation.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


def plot_categorical_counts(df: pd.DataFrame, out: Path, top_n: int = 15):
    categorical = df.select_dtypes(include=["object", "category", "bool"])
    if categorical.empty:
        return
    for col in categorical.columns:
        counts = df[col].value_counts().head(top_n)
        fig, ax = plt.subplots(figsize=(max(6, len(counts) * 0.5), 4))
        counts.plot.bar(ax=ax, color="#55A868", edgecolor="white")
        ax.set_title(f"{col} — top {top_n} values")
        ax.set_xlabel("")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        safe = col.replace("/", "_").replace(" ", "_")
        fig.savefig(out / "plots" / f"cat_{safe}.png", dpi=120, bbox_inches="tight")
        plt.close(fig)


# ── REPORT ────────────────────────────────────────────────────────────────────

def _context_section(context: dict[str, str]) -> str:
    if not context:
        return ""
    blocks = ""
    for filename, content in context.items():
        import re
        html_content = re.sub(r"^(#{1,3}) (.+)$", r"<strong>\2</strong>", content, flags=re.MULTILINE)
        html_content = html_content.replace("\n", "<br>")
        blocks += f"<h3>{filename}</h3><div class='context-block'>{html_content}</div>\n"
    return f"<h2>Project Context</h2>\n{blocks}"


def write_report(df: pd.DataFrame, summary: dict, run_dir: Path, dataset_path: Path, context: dict[str, str]):
    plots = sorted(p.name for p in (run_dir / "plots").glob("*.png"))
    img_tags = "\n".join(
        f'<figure><img src="plots/{p}" alt="{p}"><figcaption>{p}</figcaption></figure>'
        for p in plots
    )

    missing_rows = "".join(
        f"<tr><td>{col}</td><td>{v}</td><td>{summary['missing_pct'][col]}%</td></tr>"
        for col, v in summary["missing"].items()
        if v > 0
    ) or "<tr><td colspan='3'>No missing values</td></tr>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Dataset Analysis Report</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 1100px; margin: 40px auto; padding: 0 20px; color: #222; }}
  h1 {{ color: #2c5f8a; }} h2 {{ color: #3a7abf; border-bottom: 1px solid #ddd; padding-bottom: 4px; }}
  h3 {{ color: #555; margin-top: 16px; }}
  table {{ border-collapse: collapse; width: 100%; margin-bottom: 20px; }}
  th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
  th {{ background: #f0f4f8; }}
  figure {{ display: inline-block; margin: 10px; }}
  img {{ max-width: 520px; border: 1px solid #ddd; border-radius: 4px; }}
  figcaption {{ font-size: 12px; color: #666; text-align: center; }}
  pre {{ background: #f6f8fa; padding: 12px; border-radius: 4px; overflow-x: auto; font-size: 13px; }}
  .context-block {{ background: #f9f9f9; border-left: 3px solid #3a7abf; padding: 10px 16px; margin-bottom: 12px; font-size: 14px; line-height: 1.6; }}
</style>
</head>
<body>
<h1>Dataset Analysis Report</h1>
<p><strong>File:</strong> {dataset_path.name}<br>
<strong>Run:</strong> {run_dir.name}<br>
<strong>Rows:</strong> {summary['shape'][0]:,} &nbsp; <strong>Columns:</strong> {summary['shape'][1]}<br>
<strong>Duplicates:</strong> {summary['duplicates']:,}</p>

{_context_section(context)}

<h2>Column Types</h2>
<table><tr><th>Column</th><th>dtype</th></tr>
{"".join(f"<tr><td>{c}</td><td>{t}</td></tr>" for c, t in summary['dtypes'].items())}
</table>

<h2>Missing Values</h2>
<table><tr><th>Column</th><th>Count</th><th>%</th></tr>{missing_rows}</table>

<h2>Numeric Summary</h2>
<pre>{pd.DataFrame(summary['numeric_describe']).to_string() if summary['numeric_describe'] else 'No numeric columns'}</pre>

<h2>Visualisations</h2>
{img_tags}
</body>
</html>"""

    (run_dir / "report.html").write_text(html, encoding="utf-8")


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    dataset_path = resolve_dataset(sys.argv[1] if len(sys.argv) > 1 else None)

    print(f"Loading {dataset_path} ...")
    df = load_dataset(dataset_path)
    print(f"  Shape: {df.shape}")

    context = load_context()
    if context:
        print(f"  Context files loaded: {', '.join(context.keys())}")
    else:
        print("  No context files found in project-info/ (optional)")

    run_dir = make_run_dir()
    print(f"Results → {run_dir}")

    print("  Running EDA ...")
    summary = run_eda(df, run_dir)

    print("  Plotting distributions ...")
    plot_distributions(df, run_dir)
    print("  Plotting missing values ...")
    plot_missing(df, run_dir)
    print("  Plotting correlations ...")
    plot_correlation(df, run_dir)
    print("  Plotting categorical counts ...")
    plot_categorical_counts(df, run_dir)

    print("  Writing report ...")
    write_report(df, summary, run_dir, dataset_path, context)

    print(f"Done. Open {run_dir / 'report.html'}")


if __name__ == "__main__":
    main()
