# AI On-site Challenges

If you're not instructed otherwise, please start with

1. [The data science challenge](./1_DataScience_Challenge.md)

If you were invited for data engineering, continue with

2. [The data engineering challenge](./2_DataEngineering_Challenge.md)

## Getting Started

### Option 1 — Local setup with uv

It is not required to use Python! However, if you want to, we recommend [uv](https://docs.astral.sh/uv/):

```bash
# Install uv (macOS/Linux) — see https://docs.astral.sh/uv/ for other options
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
# powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Create the environment (auto-installs Python 3.13 + all dependencies)
uv sync
```

You do not need to install Python yourself, and the Python version already on your machine does not matter: uv
downloads Python 3.13 for this project. To use a different version, run e.g. `uv sync --python 3.14`
(3.10 to 3.15 are tested).

Then run your analysis:

```bash
# Option A — run a script directly
uv run python your_analysis.py

# Option B — Jupyter Lab (pulled in on the fly, no dependency change)
uv run --with jupyterlab jupyter lab
```

You will find the interpreter in `.venv/bin/python`.

### Option 2 — Google Colab (no local setup)

Prefer to work in the browser? Open [Google Colab](https://colab.research.google.com/) and, in a new notebook, clone the repository:

```python
!git clone https://github.com/squer-solutions/CO2-Electricity-Analysis.git
%cd CO2-Electricity-Analysis
```

Most libraries (pandas, plotly, scipy, statsmodels) are preinstalled in Colab; install the rest on demand, e.g.:

```python
!pip install polars
```

The datasets are now available under `datasets/`, ready to load.

## Data Engineering Challenge: Spark Setup

Only needed for the data engineering challenge. If you can, do this before the interview: the first install
downloads about 450 MB (mostly Spark itself) and takes a few minutes on a slow connection.

### Local (macOS, Linux, Windows via WSL2)

```bash
uv sync --group spark               # Python packages incl. PySpark 4.2
uv run python spark_setup.py        # checks the setup, prints "OK: Spark 4.2.1, Java 21, ..."
```

In your own scripts and notebooks (created in the repository root), get a ready-to-use Spark session with:

```python
from spark_setup import get_spark

spark = get_spark()
```

**You do not need to install Java.** Spark 4.2 runs on Java 17, 21 or 25. `get_spark()` uses one of these if it is
installed. Otherwise it downloads Eclipse Temurin 21 (~45 MB) once into the `.jdk/` folder of this repository.
Other versions, such as Java 11 or the newest Java 27, do not work with Spark and are skipped automatically.

**Windows:** Spark cannot write files on native Windows without extra Hadoop binaries. Please use
[WSL2](https://learn.microsoft.com/windows/wsl/install) (open an Ubuntu terminal and follow the steps above) or
Google Colab.

### Google Colab

```python
!git clone https://github.com/squer-solutions/CO2-Electricity-Analysis.git
%cd CO2-Electricity-Analysis
!pip install -q pyspark==4.2.1

from spark_setup import get_spark

spark = get_spark()
```

### Without uv

Any Python from 3.10 to 3.14 works with pip:

```bash
python -m venv .venv
source .venv/bin/activate
pip install pyspark==4.2.1 "pandas<3" pyarrow
python spark_setup.py
```

### Troubleshooting

| Problem | Solution |
| --- | --- |
| `ModuleNotFoundError: No module named 'pyspark'` | Run `uv sync --group spark` again. A plain `uv sync` removes Spark. |
| `ModuleNotFoundError: No module named 'spark_setup'` | Create your script or notebook in the repository root, not in a subfolder. |
| Jupyter or VS Code cannot find packages | Select the kernel/interpreter `.venv/bin/python` of this repository. |
| `Java gateway process exited` | Run `uv run python spark_setup.py`; it reports which Java it uses. Restart the notebook kernel afterwards. |
| Java download is blocked (e.g. corporate proxy) | Install Java 21 yourself, e.g. `brew install openjdk@21` or `sudo apt install openjdk-21-jre-headless`. `get_spark()` finds it automatically. |

> [!IMPORTANT]
> To us, it is important to see how you think, analyze, and fit certain tools together. There is no need to do
> something in one specific technology as long as you have a sufficient replacement. Overall, the most
> important part is to get the job done and ask the right questions.

Have fun and good luck!
