# %% [markdown]
# # Data Engineering Challenge
#
# Click **Run Cell** above a cell or press Shift+Enter; the output appears in the Interactive Window.
# The tasks are in `2_DataEngineering_Challenge.md`. Paths are relative to the repository folder.

# %%
from spark_setup import get_spark

spark = get_spark()

# %%
co2 = spark.read.csv("datasets/annual-co2-emissions-per-country.csv", header=True)
co2.show(5)
