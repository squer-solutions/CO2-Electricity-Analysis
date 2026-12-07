"""Local Spark for the data engineering challenge.

    from spark_setup import get_spark
    spark = get_spark()

Run `python spark_setup.py` once to check that everything works.
"""

from __future__ import annotations

import os
import platform
import re
import shutil
import ssl
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

# Spark 4.2 runs on Java 17, 21 and 25 only; newer releases such as Java 27 fail at startup.
SUPPORTED_JAVA = (21, 17, 25)
JDK_DIR = Path(__file__).resolve().parent / ".jdk"
TEMURIN_URL = "https://api.adoptium.net/v3/binary/latest/21/ga/{os}/{arch}/jre/hotspot/normal/eclipse"


def java_version(java_home: Path) -> int | None:
    exe = java_home / "bin" / ("java.exe" if os.name == "nt" else "java")
    if not exe.is_file():
        return None
    try:
        out = subprocess.run([str(exe), "-version"], capture_output=True, text=True, timeout=60).stderr
    except (OSError, subprocess.SubprocessError):
        return None
    match = re.search(r'version "(?:1\.)?(\d+)', out)
    return int(match.group(1)) if match else None


def _java_candidates():
    if os.environ.get("JAVA_HOME"):
        yield Path(os.environ["JAVA_HOME"])
    yield from (d / "Contents" / "Home" if (d / "Contents").is_dir() else d for d in sorted(JDK_DIR.glob("jdk*")))
    if sys.platform == "darwin":
        for version in SUPPORTED_JAVA:
            found = subprocess.run(
                ["/usr/libexec/java_home", "-v", str(version), "--failfast"], capture_output=True, text=True
            )
            if found.returncode == 0:
                yield Path(found.stdout.strip())
    java = shutil.which("java")
    # macOS ships a /usr/bin/java stub that opens an install dialog when no JDK exists.
    if java and java != "/usr/bin/java":
        yield Path(java).resolve().parent.parent
    # Installed but not the default: Homebrew kegs and Linux distribution packages.
    for brew in ("/opt/homebrew/opt", "/usr/local/opt"):
        yield from (Path(brew) / f"openjdk@{v}/libexec/openjdk.jdk/Contents/Home" for v in SUPPORTED_JAVA)
    yield from sorted(Path("/usr/lib/jvm").glob("*"))


def _download(url: str, target: Path) -> None:
    # The Adoptium API rejects urllib's default User-Agent.
    request = urllib.request.Request(url, headers={"User-Agent": "spark-setup"})
    try:
        response = urllib.request.urlopen(request, timeout=120)
    except urllib.error.URLError as error:
        if not isinstance(error.reason, ssl.SSLCertVerificationError):
            raise
        import certifi  # python.org builds on macOS ship without CA certificates

        response = urllib.request.urlopen(
            request, timeout=120, context=ssl.create_default_context(cafile=certifi.where())
        )
    with response, open(target, "wb") as file:
        shutil.copyfileobj(response, file)


def _install_temurin() -> Path:
    os_name = {"darwin": "mac", "linux": "linux", "win32": "windows"}[sys.platform]
    arch = {"x86_64": "x64", "amd64": "x64", "arm64": "aarch64", "aarch64": "aarch64"}[platform.machine().lower()]
    print(f"No Java 17/21/25 found, downloading Eclipse Temurin 21 (~45 MB) to {JDK_DIR} ...")
    JDK_DIR.mkdir(exist_ok=True)
    # Unpack into a temp dir first so an interrupted download never leaves a half-installed JDK behind.
    with tempfile.TemporaryDirectory(dir=JDK_DIR) as tmp:
        archive, unpacked = Path(tmp) / "jre.archive", Path(tmp) / "unpacked"
        _download(TEMURIN_URL.format(os=os_name, arch=arch), archive)
        if zipfile.is_zipfile(archive):
            with zipfile.ZipFile(archive) as zf:
                zf.extractall(unpacked)
        else:
            with tarfile.open(archive) as tf:
                tf.extractall(unpacked, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
        (top,) = unpacked.iterdir()
        top.rename(JDK_DIR / top.name)
    home = JDK_DIR / top.name
    return home / "Contents" / "Home" if (home / "Contents").is_dir() else home


def find_java_home() -> Path:
    for home in _java_candidates():
        version = java_version(home)
        if version in SUPPORTED_JAVA:
            return home
        if version and Path(os.environ.get("JAVA_HOME", "")) == home:
            print(f"Ignoring JAVA_HOME={home}: Java {version} is not supported by Spark 4.2.")
    return _install_temurin()


def get_spark(app_name: str = "co2-pipeline"):
    try:
        from pyspark.sql import SparkSession
    except ImportError:
        raise ImportError("PySpark is missing. Install it with `uv sync --group spark` (see Readme).") from None
    if os.name == "nt" and not os.environ.get("HADOOP_HOME"):
        print("Warning: Spark cannot write files on native Windows without Hadoop's winutils. Use WSL2 or Colab.")

    os.environ["JAVA_HOME"] = str(find_java_home())
    # Python workers must use this interpreter, not whichever `python3` comes first on PATH.
    os.environ["PYSPARK_PYTHON"] = sys.executable
    # Hostname lookups hang or fail on VPNs and some macOS setups; Spark only needs localhost.
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    os.environ.setdefault("SPARK_LOCAL_HOSTNAME", "localhost")

    spark = (
        SparkSession.builder.appName(app_name)
        .master("local[*]")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    return spark


def _self_check() -> None:
    from pyspark.sql import functions as F

    started = time.perf_counter()
    spark = get_spark("setup-check")
    datasets = Path(__file__).resolve().parent / "datasets"
    co2 = spark.read.csv(str(datasets / "annual-co2-emissions-per-country.csv"), header=True, inferSchema=True)
    with tempfile.TemporaryDirectory() as tmp:
        co2.write.mode("overwrite").parquet(tmp + "/co2")
        rows = spark.read.parquet(tmp + "/co2").count()
    # A Python UDF and toPandas() exercise the Python workers and the Arrow bridge.
    upper = F.udf(lambda name: name.upper())
    sample = co2.select(upper("Country Name").alias("country")).limit(1).toPandas()
    print(
        f"OK: Spark {spark.version}, Java {java_version(Path(os.environ['JAVA_HOME']))}, "
        f"Python {platform.python_version()}: wrote and read {rows} rows, "
        f"first country {sample['country'][0]!r} ({time.perf_counter() - started:.0f}s)"
    )
    spark.stop()


if __name__ == "__main__":
    _self_check()
