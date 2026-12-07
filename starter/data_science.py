# %% [markdown]
# # Data Science Challenge
#
# Click **Run Cell** above a cell or press Shift+Enter; the output appears in the Interactive Window.
# The tasks are in `1_DataScience_Challenge.md`. Paths are relative to the repository folder.

# %%
import pandas as pd

co2 = pd.read_csv("datasets/annual-co2-emissions-per-country.csv")
co2.head()

# %%
electricity = pd.read_csv("datasets/access-to-electricty.csv")
electricity.head()
