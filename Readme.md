# AI On-site Challenges

Welcome! If you're not instructed otherwise, please start with

1. [The data science challenge](./1_DataScience_Challenge.md)

If you were invited for data engineering, continue with

2. [The data engineering challenge](./2_DataEngineering_Challenge.md)

## Getting Started

You can use any tool you like. If you work with Python, follow the five steps below. They take a few minutes;
if you can, do them before the interview.

> [!TIP]
> No local setup possible, or something does not work? Switch to [Google Colab](#google-colab-no-local-setup)
> instead of losing time. It works in the browser.

### Step 1 — Get the repository

```bash
git clone https://github.com/squer-solutions/CO2-Electricity-Analysis.git
cd CO2-Electricity-Analysis
```

No git? On GitHub, click **Code → Download ZIP** and unpack it.

### Step 2 — Install uv

[uv](https://docs.astral.sh/uv/) installs Python and all libraries for you. You do not need to install Python or
Java yourself, and the Python already on your machine does not matter.

```bash
# macOS, Linux, WSL2
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Afterwards, **open a new terminal** so that the `uv` command is found.

### Step 3 — Install the dependencies

Run this inside the repository folder:

| Challenge        | Command                 | Download | Duration                                      |
| ---------------- | ----------------------- | -------- | --------------------------------------------- |
| Data science     | `uv sync`               | ~140 MB  | usually under a minute                        |
| Data engineering | `uv sync --group spark` | ~600 MB  | under a minute on a fast connection, up to 5 on slow Wi-Fi |

The data engineering command includes everything for the data science challenge.

### Step 4 — Check Spark (data engineering only)

```bash
uv run python spark_setup.py
```

After 10–20 seconds you should see a line like this:

```text
OK: Spark 4.2.1, Java 21, Python 3.13.18: wrote and read 29137 rows, first country 'AFGHANISTAN' (9s)
```

If your machine has no suitable Java, the script downloads one first (~45 MB, once, into the `.jdk/` folder).

### Step 5 — Start working

Use whatever editor you like. Our suggestion is **VS Code with interactive cells**: plain `.py` files, split into
cells by `# %%`, that you run one by one like a notebook.

1. After Step 3, open the **repository folder** in VS Code (`code .` or **File → Open Folder**), not just a single
   file. The folder comes with presets that use the project's `.venv` interpreter.
2. When VS Code asks, install the recommended extensions (Python, Jupyter, Rainbow CSV, Data Wrangler).
3. Open `starter/data_science.py` or `starter/data_engineering.py` and work right there.
4. Click **Run Cell** above a cell, or press **Shift+Enter**. The output, tables and plots appear in the
   Interactive Window next to your code. New cells start with `# %%`.

To look at the data:

- **Rainbow CSV** gives every column its own colour when you open a CSV file from `datasets/`.
- **Data Wrangler** shows large tables with sorting, filtering and column statistics. Right-click a `.csv` or
  `.parquet` file in the Explorer and choose **Open in Data Wrangler**, or open a pandas DataFrame from the
  **Jupyter → Variables** panel. For Spark, look at a sample: `df.limit(1000).toPandas()`. If Data Wrangler asks for
  a kernel, choose `.venv`.

Other options:

- **Jupyter Lab:** `uv run --with jupyterlab jupyter lab`, then create notebooks in the repository folder itself
- **PyCharm or other IDEs:** select `.venv/bin/python` (Windows: `.venv\Scripts\python.exe`) as interpreter
- **Plain script:** `uv run python your_analysis.py`

## Windows

- **Data science:** works natively with the steps above.
- **Data engineering:** Spark cannot write files on native Windows. Use Google Colab (fastest) or
  [WSL2](https://learn.microsoft.com/windows/wsl/install): run `wsl --install` in an administrator PowerShell,
  restart, open "Ubuntu" and follow the steps above in that terminal.

## Google Colab (no local setup)

Open [Google Colab](https://colab.research.google.com/), create a new notebook and run in the first cell:

```python
!git clone https://github.com/squer-solutions/CO2-Electricity-Analysis.git
%cd CO2-Electricity-Analysis
```

**Data science:** most libraries (pandas, plotly, scipy, statsmodels) are preinstalled. Install the rest on demand,
e.g. `!pip install polars`.

**Data engineering:** additionally run

```python
!pip install -q pyspark==4.2.1

from spark_setup import get_spark

spark = get_spark()
```

## Without uv

Prefer plain pip? Create and activate a virtual environment, then install:

```bash
pip install pandas polars plotly statsmodels ipykernel nbformat      # data science
pip install pyspark==4.2.1 "pandas<3" pyarrow                        # data engineering
```

## Troubleshooting

| Problem | Solution |
| --- | --- |
| `uv: command not found` | Open a new terminal after installing uv. |
| `No module named 'pyspark'` | Run `uv sync --group spark`. A plain `uv sync` removes Spark again. |
| `No module named 'spark_setup'` or `datasets/...` not found | VS Code: open the repository folder, not a single file. Jupyter Lab: create notebooks in the repository folder itself. |
| Notebook or IDE cannot find the libraries | VS Code: Command Palette → **Python: Select Interpreter** → `.venv`. Other IDEs: see Step 5. |
| `Java gateway process exited` | Run `uv run python spark_setup.py` and restart your notebook kernel. |
| Java download blocked, e.g. by a corporate proxy | Install Java 21 (`brew install openjdk@21` or `sudo apt install openjdk-21-jre-headless`); it is found automatically. |
| Anything else | Switch to Google Colab and tell us. Setup problems are not part of the challenge. |

> [!IMPORTANT]
> To us, it is important to see how you think, analyze, and fit certain tools together. There is no need to do
> something in one specific technology as long as you have a sufficient replacement. Overall, the most
> important part is to get the job done and ask the right questions.

Have fun and good luck!
