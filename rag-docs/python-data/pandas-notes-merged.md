---
title: pandas Notes — Merged
topic: pandas
note_kind: study-notes
source_type: my-notes
source_file: studynotes/pandas-notes-merged.md
---

# pandas Notes — Merged

# Part 1 — pandas essentials

## Core objects

- **Series**: one labelled column.
- **DataFrame**: a table of Series sharing an index.

## Reading and writing

```python
df = pd.read_csv("sales.csv", parse_dates=["order_date"])
df = pd.read_json("events.json")
df = pd.read_excel("budget.xlsx", sheet_name="2025")
df.to_csv("clean.csv", index=False)
df.to_parquet("clean.parquet")      # compact, keeps types
```

## Viewing

`df.head()`, `df.tail()`, `df.shape`, `df.columns`, `df.dtypes`, `df.info()`, `df.describe()`, `df["region"].value_counts()`.

## Selecting

| Goal | Code |
| --- | --- |
| One column | `df["price"]` |
| Several columns | `df[["name", "price"]]` |
| Rows by label | `df.loc[5]`, `df.loc[df["price"] > 10, ["name", "price"]]` |
| Rows by position | `df.iloc[0:5]` |

`loc` uses labels (end inclusive); `iloc` uses integer positions (end exclusive).

## Filtering

```python
df[(df["region"] == "West") & (df["price"] > 10)]   # use & | ~ and brackets
df[df["region"].isin(["West", "East"])]
df.query("price > 10 and region == 'West'")
df[df["name"].str.contains("pro", case=False)]
```

## Changing values

```python
df["status"] = df["status"].replace({"Y": "yes", "N": "no"})
df["price"] = df["price"].astype(float)
df["total"] = df["price"] * df["qty"]
df = df.rename(columns={"qty": "quantity"})
df = df.drop(columns=["notes"])
```

## Sorting

`df.sort_values("price", ascending=False)`, `df.sort_values(["region", "price"])`, `df.sort_index()`.

## Missing data

```python
df.isna().sum()
df.dropna(subset=["price"])
df["price"].fillna(df["price"].median())
df["temp"].interpolate()     # fill gaps in ordered data from neighbours
df.ffill()                   # carry the last value forward
```

## Duplicates

`df.drop_duplicates()`, or by key with `subset=[...]` and `keep="first"/"last"`.

## Combining tables

```python
pd.merge(orders, customers, on="customer_id", how="left")   # SQL-style join
pd.concat([jan, feb], ignore_index=True)                    # stack rows
```

`how` = `inner`, `left`, `right`, `outer`. Check row counts after a merge — duplicate keys multiply rows.

## Grouping and aggregation

```python
df.groupby("region")["total"].sum()
df.groupby(["region", "product"]).agg(revenue=("total", "sum"), orders=("order_id", "count"))
df.pivot_table(index="region", columns="month", values="total", aggfunc="sum")
```

## Dates and time series

```python
df["order_date"] = pd.to_datetime(df["order_date"])
df["month"] = df["order_date"].dt.to_period("M")
daily = df.set_index("order_date")["total"].resample("D").sum()
weekly = df.set_index("order_date")["total"].resample("W").mean()
```

`resample` groups by time buckets; `rolling(7).mean()` gives moving averages.

## Statistics helpers

`cumsum`, `cumprod` (compounding growth), `pct_change`, `std`, `var`, `corr`, `cov`, `quantile`.

## Memory and speed

- `df.memory_usage(deep=True)` shows real memory use.
- Convert repeated text to `category`; downcast numbers (`int64` → `int32`) where safe.
- Read only the needed columns: `pd.read_csv(..., usecols=[...])`.
- Prefer vectorised operations over `apply` with Python functions and over row loops.
- For data that doesn't fit in memory, read in chunks (`chunksize=`) or use tools such as Polars, DuckDB or PySpark.

---

# Part 2 — Preparing a dataset with pandas

Steps for turning a raw table into something clean enough to analyse or train on.

## 1. Inspect before changing anything

```python
df.shape            # rows, columns
df.info()           # column types and non-null counts
df.head()           # first rows
df.describe()       # numeric summaries
df.isna().sum()     # missing values per column
df.nunique()        # distinct values per column
```

Look for wrong types (numbers stored as text), unexpected nulls, and columns with one value only.

## 2. Stable IDs with hashing

If rows have no reliable id, build one from the content so the same row always gets the same id, across runs and machines:

```python
import hashlib

def stable_id(row):
    key = f"{row['title']}|{row['author']}|{row['date']}"
    return hashlib.sha256(key.encode()).hexdigest()[:12]

df["row_id"] = df.apply(stable_id, axis=1)
```

Python's built-in `hash()` is **not** suitable — it changes between runs for strings.

## 3. Duplicates

```python
df.duplicated().sum()                                   # exact duplicates
df = df.drop_duplicates()
df = df.drop_duplicates(subset=["email"], keep="first") # duplicates by key
```

Decide what "the same record" means before dropping anything.

## 4. Multi-value columns with `explode`

A column holding lists (e.g. `tags = ["sql", "python"]`) is hard to count. `explode` gives one row per element:

```python
df["tags"] = df["tags"].str.split(",")       # if stored as "sql,python"
tags = df.explode("tags")
tags["tags"] = tags["tags"].str.strip().str.lower()
tags["tags"].value_counts()
```

## 5. Cross-tabulation

`pd.crosstab` counts combinations of two categories; `normalize` turns counts into proportions:

```python
pd.crosstab(df["level"], df["passed"])                    # counts
pd.crosstab(df["level"], df["passed"], normalize="index") # share per row
```

`normalize="index"` makes each row sum to 1 — e.g. pass rate per level.

## 6. Sampling

```python
df.sample(n=100, random_state=42)        # fixed sample size
df.sample(frac=0.1, random_state=42)     # 10 %
df.groupby("level").sample(n=20, random_state=42)  # stratified sample
```

Setting `random_state` makes the sample reproducible.

## Checklist

1. Inspect shape, types, nulls.
2. Fix types and obvious errors.
3. Add stable ids.
4. Remove duplicates by a clear rule.
5. Explode list columns before counting.
6. Summarise with `value_counts`, `groupby`, `crosstab`.
7. Sample reproducibly.

---

# Part 3 — Feature engineering with pandas

Feature engineering turns raw columns into inputs a model can learn from. The steps below are a typical order of work.

## 1. Look at distributions (box plots)

A box plot shows the median, the middle 50 % (the box, from Q1 to Q3) and points beyond the whiskers that may be outliers.

```python
import matplotlib.pyplot as plt
df.boxplot(column="price", by="category")
plt.show()
```

Use it to spot skewed columns and suspicious values before modelling.

## 2. Correlation

```python
corr = df.select_dtypes("number").corr()           # correlation matrix
corr["target"].sort_values(ascending=False)        # how each feature relates to the target
```

- Values range from -1 to 1; near 0 means no **linear** relationship (there may still be a non-linear one).
- Two features that are highly correlated with **each other** (e.g. > 0.9) carry similar information — consider dropping one.
- Correlation is not causation.

A heatmap (e.g. `seaborn.heatmap(corr, annot=True)`) makes the matrix easy to scan.

## 3. Outliers with the IQR rule

```python
q1, q3 = df["price"].quantile([0.25, 0.75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
outliers = df[(df["price"] < low) | (df["price"] > high)]
df["price_capped"] = df["price"].clip(low, high)    # cap instead of deleting
```

Decide per case: remove data-entry errors, but keep (or cap) real extreme values.

## 4. Missing values

- Drop rows only when few are missing and they're random: `df.dropna(subset=["age"])`.
- Fill numbers with the median (robust to outliers), categories with the mode or `"Unknown"`.
- Add a flag column (`df["age_missing"] = df["age"].isna()`) — sometimes "missing" is itself informative.
- Compute fill values on the **training data only**, then apply them to test data, to avoid leakage.

## 5. Binning

Turn a continuous number into ranges:

```python
df["age_group"] = pd.cut(df["age"], bins=[0, 18, 35, 60, 120], labels=["child", "young", "adult", "senior"])
df["income_band"] = pd.qcut(df["income"], q=4, labels=["Q1", "Q2", "Q3", "Q4"])   # equal-sized groups
```

`cut` uses fixed edges; `qcut` uses quantiles so each bin has about the same count.

## 6. Encoding categories

Models need numbers.

| Method | Code | When |
| --- | --- | --- |
| Label/ordinal encoding | `df["size"].map({"S": 0, "M": 1, "L": 2})` | Categories with a natural order |
| One-hot encoding | `pd.get_dummies(df, columns=["city"])` | No order, few categories |
| Category codes | `df["city"].astype("category").cat.codes` | Quick ids; tree models tolerate it |

Plain integer codes on unordered categories can mislead linear models into thinking "city 3 > city 1".

## 7. New features

- Ratios: `price_per_sqft = price / sqft`.
- Date parts: `df["dow"] = df["date"].dt.dayofweek`, month, is_weekend.
- Aggregates: average spend per customer via `groupby().transform("mean")`.
- Log transform for skewed values: `np.log1p(df["income"])`.

## 8. Sorting, saving and reloading

- Sort by time before creating lag features or splitting train/test chronologically.
- Save the processed data (`to_parquet` keeps types; `to_csv` is universal) so you don't repeat cleaning every run.

## Checklist

Distributions → correlations → outliers → missing values → binning/encoding → new features → save. Fit any statistics (medians, bins, encoders) on training data only.

---

# Part 4 — pandas commands, grouped

> Built from the 19 pages under **Cornell Note taking Method → aitanner → notes** in Notion (pandas 3.0 user-guide pages you saved).
> Every command that showed up across those pages is pulled together here **by what it does**. When the same command appeared on several pages (for example `fillna` on Basics, Missing Data, Time Deltas and Cookbook), it's listed once, with all its variants side by side.
> All examples run on **one small support-ticket dataset** (defined once below) and were tested on pandas 3.0.

---

## Contents

0. [Source pages → sections](#0-source-pages--sections)
1. [One-page cheat sheet](#1-one-page-cheat-sheet)
2. [Shared example data](#2-shared-example-data)
3. [Create objects](#3-create-objects)
4. [Inspect & summarize](#4-inspect--summarize)
5. [Select & filter](#5-select--filter)
6. [Add, change, rename, drop columns & labels](#6-add-change-rename-drop-columns--labels)
7. [Missing data (NaN / NA / NaT)](#7-missing-data-nan--na--nat)
8. [Duplicates](#8-duplicates)
9. [Data types & conversion](#9-data-types--conversion)
10. [Math, stats, comparison & binning](#10-math-stats-comparison--binning)
11. [Applying functions: `pipe` / `apply` / `agg` / `transform` / `map`](#11-applying-functions)
12. [Text: the `.str` accessor](#12-text-the-str-accessor)
13. [Dates & times: `Timestamp`, `.dt`, offsets, time zones, `Period`](#13-dates--times)
14. [Time deltas](#14-time-deltas)
15. [GroupBy (split → apply → combine)](#15-groupby)
16. [Window functions: `rolling` / `expanding` / `ewm`](#16-window-functions)
17. [Resampling time series](#17-resampling)
18. [Reshape: pivot, melt, stack, dummies, explode, crosstab](#18-reshape)
19. [Combine: concat, merge, join, merge_asof, compare](#19-combine)
20. [Iterating (and why to avoid it)](#20-iterating)
21. [Read & write files / databases (IO)](#21-io)
22. [Plotting](#22-plotting)
23. [Table styling (`.style`)](#23-table-styling)
24. [Options & display settings](#24-options--display-settings)
25. [Same command, many places](#25-same-command-many-places)
26. [Parameters that mean the same thing everywhere](#26-shared-parameters)
27. [Look-alike commands that are NOT the same](#27-look-alikes)
28. [Top resources with reasoning](#28-top-resources-with-reasoning)

---

## 0. Source pages → sections

| # | Notion page | Feeds sections |
|---|---|---|
| 1 | Essential basic functionality | 4, 6, 9, 10, 11, 12, 13, 20 |
| 2 | Indexing and selecting data | 5, 6, 8 |
| 3 | IO tools (text, CSV, HDF5, …) | 21 |
| 4 | Merge, join, concatenate and compare | 19 |
| 5 | Reshaping and pivot tables | 10 (`cut`), 18 |
| 6 | Working with text data | 12 |
| 7 | Working with text data *(duplicate of #6 — same content, safe to delete one)* | 12 |
| 8 | Working with missing data | 7 |
| 9 | Duplicate Labels | 8 |
| 10 | Nullable integer data type | 7, 9 |
| 11 | Nullable Boolean data type | 7, 9 |
| 12 | Group by: split-apply-combine | 15 |
| 13 | Chart visualization | 22 |
| 14 | Table Visualization | 23 |
| 15 | Windowing operations | 16 |
| 16 | Time series / date functionality | 13, 17 |
| 17 | Time deltas | 14 |
| 18 | Options and settings | 24 |
| 19 | Cookbook | 5, 6, 15, 18, 21 (recipes) |

---

## 1. One-page cheat sheet

| Task | Command(s) | SQL / PySpark mental model |
|---|---|---|
| Peek | `df.head()` · `df.tail(3)` · `df.sample(5)` | `LIMIT` |
| Shape & types | `df.shape` · `df.dtypes` · `df.info()` | `DESCRIBE` |
| Summary stats | `df.describe(include="all")` | — |
| Count values | `s.value_counts()` · `df.value_counts([cols])` · `s.nunique()` | `GROUP BY … COUNT(*)` |
| Pick columns | `df["a"]` · `df[["a","b"]]` | `SELECT a, b` |
| Pick by label | `df.loc[rows, cols]` *(end inclusive)* | — |
| Pick by position | `df.iloc[0:5, 0:3]` *(end exclusive)* | — |
| One cell fast | `df.at[label, col]` · `df.iat[i, j]` | — |
| Filter rows | `df[mask]` · `df.loc[mask, cols]` · `df.query("a > 1")` | `WHERE` |
| Membership | `s.isin([...])` · `~s.isin([...])` | `IN` / `NOT IN` |
| Conditional value | `np.where(cond, a, b)` · `np.select(conds, choices)` · `s.where()` / `s.mask()` | `CASE WHEN` / `F.when` |
| New column | `df["c"] = …` · `df.assign(c=…)` | `withColumn` |
| Rename / drop | `df.rename(columns={…})` · `df.drop(columns=[…])` | `withColumnRenamed` / `drop` |
| Index | `df.set_index("k")` · `df.reset_index()` · `df.reindex([...])` | — |
| Missing | `isna` · `dropna` · `fillna` · `ffill/bfill` · `interpolate` · `replace` | `COALESCE` / `fillna` |
| Duplicates | `duplicated` · `drop_duplicates(subset, keep)` | `DISTINCT` / `dropDuplicates` |
| Types | `astype` · `to_numeric` · `to_datetime` · `convert_dtypes` · `select_dtypes` | `CAST` |
| Sort / top-N | `sort_values` · `sort_index` · `nlargest` · `nsmallest` | `ORDER BY … LIMIT` |
| Bin | `pd.cut` (fixed edges) · `pd.qcut` (quantiles) | `CASE` / `ntile` |
| Text | `s.str.strip/lower/contains/replace/split/get_dummies` | `TRIM/LOWER/LIKE/REGEXP_REPLACE` |
| Dates | `s.dt.date/hour/day_name()/to_period()` · `pd.offsets.*` | `date_trunc` / `date_format` |
| Group | `df.groupby(k).agg(name=(col, func))` | `GROUP BY` |
| Group → same shape | `groupby(k)[c].transform("mean")` | window `AVG() OVER (PARTITION BY k)` |
| Moving window | `rolling(3)` · `expanding()` · `ewm(span=3)` | `ROWS BETWEEN 2 PRECEDING` |
| Time buckets | `resample("D")` · `pd.Grouper(key, freq)` | `date_trunc` + `GROUP BY` |
| Wide ↔ long | `pivot` · `pivot_table` · `melt` · `stack/unstack` | `PIVOT` / `UNPIVOT` (`stack()` in Spark) |
| One-hot | `pd.get_dummies` · `s.str.get_dummies("|")` | — |
| List → rows | `explode` | `explode` |
| Stack tables | `pd.concat([a, b])` | `UNION ALL` |
| Join | `a.merge(b, on, how)` · `a.join(b)` | `JOIN` |
| Nearest-time join | `pd.merge_asof` | as-of join |
| Read / write | `pd.read_*` ↔ `df.to_*` (csv, json, parquet, excel, sql, pickle…) | `spark.read` / `df.write` |
| Display | `pd.set_option("display.max_columns", None)` · `pd.option_context(...)` | — |

---

## 2. Shared example data

Every example below uses this frame. Run it once first.

```python
import numpy as np
import pandas as pd

tickets = pd.DataFrame(
    {
        "ticket_id": [101, 102, 103, 104, 105, 106, 107, 108],
        "team": ["billing", "tech", "tech", "billing", "sales", "tech", "billing", None],
        "priority": ["high", "low", "high", "medium", "low", "high", "low", "medium"],
        "opened": pd.to_datetime([
            "2026-01-03 09:15", "2026-01-03 11:40", "2026-01-04 08:05", "2026-01-05 14:30",
            "2026-01-05 16:10", "2026-01-06 10:00", "2026-01-07 13:45", "2026-01-07 15:20",
        ]),
        "hours_to_close": [4.5, 30.0, np.nan, 12.0, 2.0, 48.0, 6.5, np.nan],
        "tags": ["refund|urgent", "login", "outage|urgent", "invoice", "demo", "outage", "refund", "login|sso"],
        "customer": [" Acme Corp", "globex ", "Initech", "acme corp", "Umbrella", "Globex", "Initech ", "umbrella"],
    }
)
```

> Real-world shape: one row per support ticket, messy customer names, a missing team, missing close times, and multi-value tags — the same mess you clean in a bronze → silver step.

---

## 3. Create objects

| Command | What it makes | Seen in |
|---|---|---|
| `pd.Series(data, index=, name=, dtype=)` | 1-D labeled array | Basics, Indexing, Text, Missing |
| `pd.DataFrame(dict / 2-D array, index=, columns=)` | 2-D table | every page |
| `pd.Index([...], name=, dtype=)` | Labels object (rows/columns) | Indexing |
| `pd.MultiIndex.from_tuples / from_arrays / from_product` | Hierarchical labels | Basics, Reshaping, GroupBy, Merge |
| `pd.array([...], dtype="Int64" / "boolean" / "string")` | Nullable extension array | Nullable int/bool, Missing |
| `pd.Categorical(values, categories=, ordered=)` | Fixed set of labels | Reshaping, GroupBy |
| `pd.date_range` · `pd.bdate_range` · `pd.period_range` · `pd.timedelta_range` | Ranges of times | Time series, Time deltas |
| `pd.Timestamp` · `pd.Period` · `pd.Timedelta` | Single time values | Time series, Time deltas |
| `df.copy()` | Independent copy | Basics, Indexing |

```python
s = pd.Series([4.5, 30.0, None], index=["a", "b", "c"], name="hours")
labels = pd.Index(["x", "y"], name="key")
nullable_ints = pd.array([1, None, 3], dtype="Int64")              # keeps ints, missing = <NA>
mi = pd.MultiIndex.from_product([["tech", "billing"], ["high", "low"]], names=["team", "priority"])
days = pd.date_range("2026-01-01", periods=7, freq="D")
workdays = pd.bdate_range("2026-01-01", periods=5)                  # skips weekends
sizes = pd.Categorical(["low", "high", "low"], categories=["low", "medium", "high"], ordered=True)
```

---

## 4. Inspect & summarize

| Command | Use | Seen in |
|---|---|---|
| `head(n)` · `tail(n)` | First/last n rows (default 5) | Basics, Cookbook, GroupBy |
| `shape` · `dtypes` · `columns` · `index` · `empty` | Metadata | Basics, Indexing |
| `info()` | Columns, non-null counts, dtypes, memory | Options |
| `describe(percentiles=, include=, exclude=)` | Summary stats (numeric by default; `include="all"` for everything) | Basics, GroupBy |
| `value_counts()` (Series or DataFrame; `subset=`) | Frequency table | Basics, IO |
| `nunique()` · `unique()` · `mode()` | Distinct count / values / most common | Basics, GroupBy |
| `memory_usage()` | Bytes per column | Options (`display.memory_usage`) |

```python
tickets.head(3)
tickets.shape                     # (8, 7)
tickets.dtypes
tickets.info()
tickets.describe()                # numeric columns
tickets.describe(include="all")   # every column
tickets["priority"].value_counts()
tickets.value_counts(["team", "priority"])          # combinations
tickets["team"].nunique(), tickets["team"].unique()
tickets["priority"].mode()
tickets.empty
```

---

## 5. Select & filter

### 5.1 The four indexers

| Indexer | Selects by | Slice end | Raises | Seen in |
|---|---|---|---|---|
| `df[...]` | column name(s); a slice selects **rows**; a boolean mask filters rows | — | `KeyError` | Indexing, Duplicates |
| `df.loc[rows, cols]` | **labels** (or boolean mask / callable) | **inclusive** | `KeyError` | Indexing, Cookbook, Missing |
| `df.iloc[rows, cols]` | **integer positions** (or boolean *array*) | exclusive | `IndexError` | Indexing, Cookbook |
| `df.at[label, col]` · `df.iat[i, j]` | one scalar, fastest | — | — | Indexing |

### 5.2 Filtering tools

| Command | Use | Seen in |
|---|---|---|
| `df[mask]` with `&` `|` `~` (wrap each condition in `( )`) | Boolean filter | Indexing, Cookbook |
| `s.isin(list or dict)` · `index.isin()` | Membership | Indexing, Cookbook |
| `df.query("a < b and c in ['x', 'y']")` · `@var` for Python variables | SQL-like string filter | Indexing |
| `s.where(cond, other)` | Keep where True, replace elsewhere (same shape) | Indexing, Missing, Cookbook |
| `s.mask(cond, other)` | Replace where True (inverse of `where`) | Indexing |
| `np.where(cond, a, b)` · `np.select(conds, choices, default)` | Build values from conditions | Indexing, Cookbook |
| `df.loc[lambda d: …]` | Filter inside a method chain | Indexing |
| `df.get(key, default)` | Dict-style safe get | Indexing |
| `df.xs(key, level=)` | Cross-section of a MultiIndex | Indexing, Cookbook |
| `df.sample(n= / frac=, replace=, weights=, random_state=)` | Random rows | Indexing |
| `df.nlargest(n, col)` · `df.nsmallest(n, col)` | Top/bottom N | Basics |
| `df.truncate(before=, after=)` | Slice a sorted index | Time series |
| `idx.get_loc()` · `idx.get_indexer()` | Label → position | Indexing |

```python
tickets["team"]                                  # Series
tickets[["team", "priority"]]                    # DataFrame
tickets.loc[0:2, "team":"priority"]              # labels, END INCLUDED (rows 0,1,2)
tickets.iloc[0:2, 0:3]                           # positions, end excluded (rows 0,1)
tickets.at[0, "team"], tickets.iat[0, 1]

slow_high = tickets[(tickets["priority"] == "high") & (tickets["hours_to_close"] > 10)]
not_tech = tickets[~tickets["team"].isin(["tech"])]
q = tickets.query("priority == 'high' and hours_to_close > 10")
limit = 10
q2 = tickets.query("hours_to_close > @limit")    # @ = Python variable

capped = tickets["hours_to_close"].mask(tickets["hours_to_close"] > 24, 24)
kept = tickets["hours_to_close"].where(tickets["hours_to_close"] < 24)   # others -> NaN
chained = tickets.loc[lambda d: d["hours_to_close"] > 10, ["ticket_id", "hours_to_close"]]
tickets.get("not_a_column", default="missing")
tickets.sample(n=3, random_state=1)
tickets.nlargest(3, "hours_to_close")
```

> ⚠️ pandas 3 uses **Copy-on-Write**: `df[df.a > 1]["b"] = 0` (chained assignment) never changes `df`. Always write `df.loc[df.a > 1, "b"] = 0`.

---

## 6. Add, change, rename, drop columns & labels

| Command | Use | Seen in |
|---|---|---|
| `df["new"] = …` · `df.loc[mask, "col"] = …` | Create / conditional update | Indexing, Cookbook |
| `df.assign(new=…, other=lambda d: …)` | Add columns inside a chain | Basics, Reshaping |
| `df.insert(pos, name, value)` | Add at a position | Basics |
| `df.rename(columns={…}, index={…})` · `rename(str.upper)` | Rename labels | Basics, GroupBy, Duplicates |
| `df.rename_axis(...)` · `idx.set_names` · `idx.rename` | Rename index **names** (not labels) | Basics, Indexing |
| `df.drop(columns=[…])` · `df.drop([rows], axis=0)` | Remove labels | Basics |
| `df.set_index(col or [cols])` · `df.reset_index(drop=)` | Column ↔ index | Indexing, Merge, Cookbook |
| `df.reindex(labels / index= / columns=, method=, fill_value=)` | Conform to new labels (adds NaN for new ones) | Basics, Indexing, Missing |
| `df.reindex_like(other)` · `a.align(b, join=)` | Match another object's labels | Basics |
| `df.sort_values(by, ascending=)` · `df.sort_index()` | Order rows | Basics, Cookbook, Indexing |
| `df.T` / `df.transpose()` | Swap rows/columns | Basics |
| `df.columns = df.columns.str.strip().str.lower()` | Clean all column names | Text |

```python
t = tickets.copy()
t["sla_breached"] = t["hours_to_close"] > 24
t = t.assign(
    opened_day=t["opened"].dt.day_name(),
    hours_x2=lambda d: d["hours_to_close"] * 2,
)
t["speed"] = np.where(t["hours_to_close"] > 24, "slow", "fast")
t["level"] = np.select(
    [t["priority"].eq("high"), t["priority"].eq("medium")], [3, 2], default=1
)
t.loc[t["team"].isna(), "team"] = "unassigned"
t.insert(1, "source", "email")
t = t.rename(columns={"hours_to_close": "hrs"}).drop(columns=["hours_x2"])
t = t.set_index("ticket_id").sort_index(ascending=False).reset_index()
t.reindex(columns=["ticket_id", "team", "new_col"])          # new_col filled with NaN
t.sort_values(["team", "hrs"], ascending=[True, False])
```

---

## 7. Missing data (NaN / NA / NaT)

### 7.1 Which "missing" you get

| Sentinel | Used by | Compare with `==`? |
|---|---|---|
| `np.nan` | float, `str` dtype, object | `nan == nan` → `False` |
| `pd.NaT` | datetime, timedelta, period | `NaT == NaT` → `False` |
| `pd.NA` | nullable `Int64`, `Float64`, `boolean`, `string`, pyarrow | `NA == NA` → `<NA>` (3-valued logic) |

**Always test with `isna()` / `notna()`**, never `== np.nan`.

### 7.2 Commands

| Command | Use | Seen in |
|---|---|---|
| `isna()` · `notna()` (also `pd.isna(x)`) | Detect | Missing, Basics |
| `dropna(axis=, how="any"/"all", subset=, thresh=)` | Remove rows/cols | Missing, GroupBy |
| `fillna(value / dict / Series)` | Fill with value(s) | Missing, Basics, Time deltas, Nullable bool |
| `ffill(limit=)` · `bfill()` | Carry last/next value | Missing, Basics, Cookbook |
| `interpolate(method="linear"/"time"/"values"/…, limit=, limit_direction=, limit_area=)` | Estimate from neighbors | Missing, Basics |
| `replace(to_replace, value, regex=)` | Swap values (incl. to/from NaN) | Missing |
| `convert_dtypes()` | Switch to nullable dtypes that keep ints as ints | Missing |
| `combine_first(other)` | Fill holes from another frame | Basics, Merge |
| `add(other, fill_value=0)` | Arithmetic treating one-sided NaN as 0 | Basics |
| `sum(skipna=False)` · `cumsum(skipna=False)` | Let NaN propagate | Basics, Missing |
| `mask.fillna(True)` | Decide how `NA` behaves in a boolean filter | Nullable bool |

```python
tickets.isna().sum()                                     # missing per column
tickets.dropna(subset=["hours_to_close"])
tickets.dropna(axis=1)                                   # drop columns with any NaN
h = tickets["hours_to_close"]
h.fillna(h.median())
tickets.fillna({"team": "unassigned", "hours_to_close": 0})
h.ffill(), h.bfill(), h.interpolate()
tickets.replace({"priority": {"medium": "med"}})
tickets.replace(r"^\s+|\s+$", "", regex=True)            # trim strings everywhere
tickets.convert_dtypes().dtypes                          # Int64 / string / boolean / Float64
pd.Series([1, None], dtype="Int64")                      # 1, <NA>  (stays integer)

primary = pd.Series([1.0, np.nan, 3.0])
backup = pd.Series([9.0, 2.0, 9.0])
primary.combine_first(backup)                            # 1, 2, 3
```

> Engineering tip: decide **why** a value is missing before filling. Fill close-time with 0 and your SLA dashboard says tickets were closed instantly.

---

## 8. Duplicates

| Command | Use | Seen in |
|---|---|---|
| `df.duplicated(subset=, keep="first"/"last"/False)` | Boolean flag per row | Indexing |
| `df.drop_duplicates(subset=, keep=)` | Remove duplicate rows | Indexing |
| `df.index.duplicated(keep=)` → `df[~mask]` | Duplicate **labels** | Indexing, Duplicates |
| `df.index.is_unique` · `df.columns.is_unique` | Quick check | Duplicates |
| `df.groupby(level=0).first()` / `.mean()` | Resolve duplicate labels by rule | Duplicates |
| `df.set_flags(allows_duplicate_labels=False)` · `df.flags` | Make pandas raise if duplicates appear later | Duplicates |

```python
clean_customer = tickets["customer"].str.strip().str.lower()
clean_customer.duplicated()
deduped = tickets.assign(customer=clean_customer).drop_duplicates(subset=["customer"], keep="last")
tickets.duplicated(subset=["team"], keep=False)          # True for EVERY member of a dup group

s = pd.Series([1, 2, 3], index=["a", "a", "b"])
s.index.is_unique                                        # False
s[~s.index.duplicated()]                                 # keep first label
s.groupby(level=0).sum()                                 # or combine them

guarded = deduped.set_flags(allows_duplicate_labels=False)   # later ops that create dup labels raise
```

---

## 9. Data types & conversion

| Command | Use | Seen in |
|---|---|---|
| `astype(dtype or {col: dtype})` | Cast | Basics, Text, Nullable int, Time deltas |
| `convert_dtypes()` | Best nullable dtypes automatically | Missing |
| `pd.to_numeric(s, errors="coerce")` | Text → numbers, bad → NaN | IO |
| `pd.to_datetime(s, format=, errors=, dayfirst=, unit=, utc=)` | Text/epoch → datetime | IO, Time series, Reshaping |
| `pd.to_timedelta(s, unit=)` | Text/numbers → durations | Time deltas |
| `dtype="category"` · `pd.CategoricalDtype(cats, ordered=True)` | Low-cardinality labels | IO, GroupBy |
| `dtype="str"` (default, NaN) vs `"string"` (pd.NA) | Text dtypes in pandas 3 | Text |
| `"Int64"` · `"Float64"` · `"boolean"` (capitalised = nullable) | Keep ints/bools with missing values | Nullable int/bool |
| `select_dtypes(include=, exclude=)` | Pick columns by type | Basics, Text |
| `to_numpy(dtype=)` · `.array` | Get the underlying values (avoid `.values`) | Basics |
| `infer_objects()` | Re-infer object columns | Basics |

```python
tickets["hours_to_close"].astype("Float64")
priority_type = pd.CategoricalDtype(["low", "medium", "high"], ordered=True)
pri = tickets["priority"].astype(priority_type)
pri.sort_values()                                     # low < medium < high, not alphabetical
pri > "low"                                           # ordered comparisons work

pd.to_numeric(pd.Series(["1", "2", "x"]), errors="coerce")        # 1, 2, NaN
pd.to_datetime(pd.Series(["2026-01-03", "bad"]), errors="coerce") # 2026-01-03, NaT
pd.to_datetime(pd.Series(["03/01/2026"]), dayfirst=True)          # 3 Jan
pd.to_datetime([1767225600], unit="s")                            # epoch seconds
pd.to_timedelta(["1 days", "4h"])

tickets.select_dtypes(include="number")
tickets.select_dtypes(exclude=["number", "datetime"])
tickets["hours_to_close"].to_numpy()
```

---

## 10. Math, stats, comparison & binning

| Group | Commands | Seen in |
|---|---|---|
| Reductions | `sum mean median min max std var count prod quantile` (all take `axis=`, `skipna=`, `numeric_only=`) | Basics, Missing, GroupBy, Time deltas |
| Cumulative | `cumsum cumprod cummax cummin` | Basics, Missing, GroupBy |
| Row-to-row | `diff()` · `pct_change()` · `shift(n)` · `rank()` | GroupBy, Time series, Cookbook |
| Position of extreme | `idxmin()` · `idxmax()` | Basics, Time deltas, Cookbook |
| Flexible arithmetic | `add sub mul div floordiv mod pow` + `radd…` (`axis=`, `fill_value=`, `level=`) · `divmod()` | Basics |
| Flexible comparison | `eq ne lt gt le ge` | Basics |
| Boolean reduce | `any()` · `all()` · `empty` | Basics, Indexing |
| Equality | `a.equals(b)` (treats NaN==NaN) | Basics |
| Rounding/limits | `round(n)` · `clip(lower, upper)` · `abs()` | Options, Time deltas |
| Correlation | `corr(method=)` · `cov()` · `corrwith()` | Cookbook, Window |
| Binning | `pd.cut(x, bins, labels=)` (fixed edges) · `pd.qcut(x, q)` (equal-size groups) | Basics, Reshaping, Cookbook |
| Encoding | `pd.factorize(x)` → codes, uniques | Reshaping |

```python
h = tickets["hours_to_close"]
h.sum(), h.mean(), h.median(), h.std(), h.quantile(0.9)
h.sum(skipna=False)                       # NaN because some values are missing
h.cumsum(), h.diff(), h.shift(1), h.rank()
h.idxmax()                                # row label of the slowest ticket
h.add(1, fill_value=0)
h.gt(10)
h.clip(upper=24).round(0)
(tickets[["hours_to_close"]] > 0).all()
h.equals(h.copy())                        # True even with NaNs

pd.cut(h, bins=[0, 8, 24, np.inf], labels=["same day", "next day", "slow"])
pd.qcut(h, q=2, labels=["fast half", "slow half"])
codes, uniques = pd.factorize(tickets["priority"])
tickets[["ticket_id", "hours_to_close"]].corr()
```

---

## 11. Applying functions

These five come up on Basics, GroupBy, Window, Time series, Missing, Cookbook — **same names, same rules**.

| Command | Function receives | Output shape | Use when |
|---|---|---|---|
| `df.pipe(f, *args)` | the whole DataFrame | whatever `f` returns | Chain your own table-level steps |
| `df.apply(f, axis=0/1)` | each column (0) or row (1) as a Series | reduced or same | Custom logic per column/row (slow on rows) |
| `df.agg(func / [funcs] / {col: funcs})` (`aggregate`) | each column | **reduced** (one value per col/func) | Summaries |
| `df.transform(func / [funcs] / {col: func})` | each column | **same shape** as input | Normalising, filling, ranking |
| `s.map(dict / Series / func)` · `df.map(func)` | each **element** | same shape | Lookups, value recoding |

```python
def flag_sla(df, limit):
    return df.assign(sla_breached=df["hours_to_close"] > limit)

tickets.pipe(flag_sla, limit=24)

tickets[["ticket_id", "hours_to_close"]].apply(lambda col: col.max() - col.min())
tickets.apply(lambda row: f"{row['team']}-{row['priority']}", axis=1)

tickets["priority"].map({"low": 1, "medium": 2, "high": 3})        # lookup table
tickets[["hours_to_close"]].map(lambda v: round(v) if pd.notna(v) else v)   # DataFrame.map (was applymap)

tickets["hours_to_close"].agg(["min", "max", "mean"])
tickets.agg({"hours_to_close": ["mean", "max"], "ticket_id": "count"})

tickets["hours_to_close"].transform(lambda x: x / x.max())          # same length as input
tickets[["hours_to_close"]].transform(["abs", "sqrt"])
```

---

## 12. Text: the `.str` accessor

Works on Series **and** on `df.columns` / any Index. Missing values are skipped automatically.

| Group | Commands | Seen in |
|---|---|---|
| Case & spaces | `lower upper title capitalize swapcase strip lstrip rstrip` | Text, Basics |
| Length & slicing | `len()` · `str[0]` · `str[1:3]` · `str.get(i)` · `slice()` | Text |
| Search (→ bool) | `contains(pat, case=, regex=, na=)` · `match` (anchored at start) · `fullmatch` (whole string) · `startswith` · `endswith` | Text, Indexing |
| Replace | `replace(pat, repl, regex=, case=)` · `removeprefix` · `removesuffix` | Text, Basics |
| Split | `split(sep, n=, expand=)` · `rsplit` | Text, Reshaping, Basics |
| Join | `cat(others, sep=, na_rep=, join=)` | Text |
| Extract | `extract(r"(group)")` · `extractall` · `findall` *(not in your saved copy — the page skips that section)* | — |
| Count/test | `count(pat)` · `isdigit` · `isalpha` · … | Text |
| Indicators | `str.get_dummies(sep="|")` | Text, Reshaping |

```python
c = tickets["customer"]
c.str.strip().str.lower().str.title()          # " Acme Corp" -> "Acme Corp"
c.str.contains("acme", case=False)
c.str.strip().str.startswith("G")
c.str.len()

tags = tickets["tags"]
tags.str.split("|")                            # lists
tags.str.split("|", expand=True)               # one column per piece
tags.str.split("|").str[0]                     # first tag
tags.str.get_dummies(sep="|")                  # one-hot per tag
tags.str.contains("urgent")

c.str.strip().str.replace(r"\s+corp$", "", case=False, regex=True)
pd.Series(["$1,200", "$75"]).str.replace("$", "", regex=False).str.replace(",", "")
c.str.strip().str.cat(sep=", ")                # one combined string
pd.Series(["TKT-101", "TKT-202"]).str.extract(r"TKT-(\d+)")

messy = pd.DataFrame(columns=[" Ticket ID ", "Team Name "])
messy.columns = messy.columns.str.strip().str.lower().str.replace(" ", "_")
```

> `str.match` vs `str.contains` vs `str.fullmatch` = `re.match` vs `re.search` vs `re.fullmatch`.

---

## 13. Dates & times

### 13.1 Commands

| Group | Commands | Seen in |
|---|---|---|
| Create | `pd.Timestamp` · `pd.to_datetime` · `pd.date_range(start, end, periods, freq)` · `pd.bdate_range` · `pd.DatetimeIndex` | Time series, Basics |
| `.dt` parts | `date time year month day hour minute second dayofweek day_name() month_name() quarter is_month_end isocalendar()` | Basics, Time series |
| `.dt` transforms | `strftime(fmt)` · `normalize()` · `floor/ceil/round(freq)` · `to_period(freq)` | Basics, Time series |
| Time zones | `tz_localize(tz)` (attach) · `tz_convert(tz)` (move) · `tz=` in constructors · `utc=True` in `to_datetime` | Basics, Time series, IO |
| Offsets | `pd.offsets.Day/BDay/Hour/Minute/Week(weekday=)/MonthEnd/MonthBegin/QuarterEnd/YearEnd/BusinessHour/CustomBusinessDay` · `pd.DateOffset(months=2)` · `rollforward/rollback` | Time series, Time deltas |
| Frequency aliases | `"D" "B" "h" "min" "s" "W-MON" "MS" "ME" "QS" "QE" "YS" "YE"` | Time series, Window |
| Index slicing | `ts.loc["2026-01"]` · `ts.loc["2026-01-04":"2026-01-06"]` · `between_time` · `at_time` · `truncate` | Time series |
| Shift | `shift(n)` · `shift(freq="1D")` | Time series, Cookbook |
| Periods | `pd.Period` · `pd.period_range` · `to_period()` / `to_timestamp()` · `asfreq` | Time series |
| Holidays | `USFederalHolidayCalendar` · `CustomBusinessDay(calendar=)` | Time series |

```python
o = tickets["opened"]
o.dt.date, o.dt.hour, o.dt.day_name(), o.dt.month
o.dt.strftime("%Y-%m-%d")
o.dt.floor("D")
o.dt.to_period("W")
o.dt.tz_localize("America/New_York").dt.tz_convert("UTC")

pd.Timestamp("2026-01-02") + pd.offsets.BDay(2)          # skips the weekend -> Tue 6 Jan
pd.Timestamp("2026-01-15") + pd.offsets.MonthEnd(0)       # snap to month end
pd.Timestamp("2026-01-15") + pd.DateOffset(months=2)
pd.date_range("2026-01-01", periods=4, freq="W-MON")

ts = tickets.set_index("opened")["hours_to_close"]
ts.loc["2026-01-05"]                                      # every row on that day
ts.loc["2026-01-04":"2026-01-06"]
ts.between_time("09:00", "12:00")
ts.truncate(before="2026-01-04")
ts.shift(1)

pd.Period("2026-01", freq="M").asfreq("D", how="end")     # 2026-01-31
pd.period_range("2026-01", periods=3, freq="M")
```

> `tz_localize` says *"these times were recorded in X"*; `tz_convert` says *"show the same instant in Y"*. Localize once, convert as often as you like.

---

## 14. Time deltas

| Command | Use | Seen in |
|---|---|---|
| `pd.Timedelta("1 days 2 hours")` · `pd.Timedelta(hours=4.5)` · `pd.Timedelta(1, unit="D")` | One duration | Time deltas, Time series |
| `pd.to_timedelta(values, unit=)` | Many durations | Time deltas |
| `datetime - datetime` · `datetime + timedelta` | Durations & shifted times | Time deltas |
| `.dt.days` · `.dt.seconds` · `.dt.total_seconds()` · `.dt.components` | Parts | Time deltas, Basics |
| `td / pd.Timedelta(hours=1)` · `td // pd.Timedelta(days=1)` · `td.astype("timedelta64[s]")` | Convert units | Time deltas |
| `pd.timedelta_range` · `pd.TimedeltaIndex` | Ranges / index | Time deltas |
| `fillna(pd.Timedelta(0))` · `mean/median/sum` | Missing & stats | Time deltas |

```python
closed = tickets["opened"] + pd.to_timedelta(tickets["hours_to_close"], unit="h")
dur = closed - tickets["opened"]
dur / pd.Timedelta(hours=1)          # back to hours as floats
dur.dt.total_seconds()
dur.dt.components                    # days, hours, minutes, … as columns
dur.fillna(pd.Timedelta(0))
dur.mean(), dur.max()
pd.timedelta_range("0 days", periods=3, freq="12h")
```

---

## 15. GroupBy

### 15.1 The three patterns

| Pattern | Returns | Commands | SQL analogue |
|---|---|---|---|
| **Aggregate** | one row per group | `sum mean count size nunique min max first last describe` · `agg(...)` | `GROUP BY` |
| **Transform** | same rows as input | `transform(...)` · `cumsum cumcount rank diff shift` · `ffill` | window `OVER (PARTITION BY …)` |
| **Filter** | subset of rows | `filter(func)` · `head(n)` · `tail(n)` · `nth(n)` | `QUALIFY` / `HAVING` |

### 15.2 Commands

| Command | Use | Seen in |
|---|---|---|
| `df.groupby(by, as_index=, sort=, dropna=, observed=, group_keys=)` | Make groups (`by` = column(s), Series, function, `level=`, `pd.Grouper`) | GroupBy, Duplicates, Cookbook |
| `g.agg(new=("col", "func"), …)` (named aggregation) · `pd.NamedAgg` | Clean output column names | GroupBy, Cookbook |
| `g.agg({"col": ["sum", "mean"]})` | Different funcs per column | GroupBy |
| `g.size()` vs `g.count()` | Rows per group vs non-null per column | GroupBy |
| `g.groups` · `len(g)` · `g.get_group(key)` · `for name, grp in g` | Inspect groups | GroupBy |
| `g.apply(f)` · `g.pipe(f)` | Free-form per group / whole-groupby step | GroupBy, Cookbook |
| `g.ngroup()` · `g.cumcount()` | Number groups / rows in group | GroupBy |
| `g.rolling(n)` · `g.expanding()` · `g.resample(freq)` | Windows per group | GroupBy, Window |
| `pd.Grouper(key=, freq=, level=)` | Group by time buckets | GroupBy, Reshaping |
| `groupby(...).boxplot()` | Plot per group | GroupBy, Charts |

```python
g = tickets.groupby("team")                      # team=None row is dropped (dropna=True)
g.size()
g["hours_to_close"].mean()
summary = g.agg(
    tickets=("ticket_id", "count"),
    avg_hours=("hours_to_close", "mean"),
    worst=("hours_to_close", "max"),
)
tickets.groupby(["team", "priority"], dropna=False).size()     # keep the None team
tickets.groupby("team", as_index=False)["hours_to_close"].sum()  # flat output, no index

t = tickets.copy()
t["team_avg"] = t.groupby("team")["hours_to_close"].transform("mean")
t["vs_team"] = t["hours_to_close"] - t["team_avg"]
t["nth_in_team"] = t.groupby("team").cumcount()
t["team_rank"] = t.groupby("team")["hours_to_close"].rank(ascending=False)

busy = tickets.groupby("team").filter(lambda d: len(d) >= 3)    # only teams with 3+ tickets
first_per_team = tickets.sort_values("opened").groupby("team").head(1)
tickets.groupby("team").get_group("tech")
spread = g["hours_to_close"].apply(lambda s: s.max() - s.min())
daily_counts = tickets.groupby(pd.Grouper(key="opened", freq="D")).size()
for team, rows in g:
    pass  # rows is a DataFrame for that team
```

---

## 16. Window functions

| Command | Window | Seen in |
|---|---|---|
| `rolling(window=n or "2D", min_periods=, center=, closed=, win_type=)` | Fixed size or time span, sliding | Window, GroupBy, Cookbook, Basics |
| `expanding(min_periods=)` | From the start to now | Window, GroupBy |
| `ewm(span= / com= / halflife= / alpha=, adjust=)` | Exponentially weighted | Window |
| then `.mean() .sum() .std() .min() .max() .count() .median() .quantile() .corr() .cov()` | Aggregation | Window |
| `.agg([...])` · `.apply(f, raw=True)` | Many / custom aggregations | Window, Cookbook |
| `FixedForwardWindowIndexer` · `VariableOffsetWindowIndexer` · `BaseIndexer` | Forward-looking / custom windows | Window |

```python
daily = tickets.set_index("opened")["hours_to_close"].resample("D").mean()
daily.rolling(window=3, min_periods=1).mean()        # 3-day moving average
daily.rolling(3, center=True, min_periods=1).mean()
daily.expanding().max()                              # worst so far
daily.ewm(span=3).mean()                             # recent days weigh more
daily.rolling(3, min_periods=1).agg(["mean", "max"])

ts = tickets.set_index("opened")["hours_to_close"]
ts.rolling("2D").sum()                               # time-based window (index must be sorted)
```

> `min_periods` defaults to the window size for count windows → early rows are NaN. Set `min_periods=1` for dashboards.

---

## 17. Resampling

| Command | Use | Seen in |
|---|---|---|
| `ts.resample("D").sum()/mean()/count()/ohlc()/agg({...})` | Downsample into time buckets | Time series, Time deltas, Cookbook |
| `resample(..., on="col")` / `level=` | Use a column instead of the index | Time series |
| `closed="left"/"right"` · `label="left"/"right"` · `origin=` · `offset=` | Bucket edges | Time series |
| `resample("12h").ffill()/bfill()/asfreq()/interpolate()` | Upsample | Time series |
| `df.groupby(key).resample(freq)` | Per-group buckets | GroupBy |
| `asfreq(freq)` | Re-index to a frequency without aggregating | Time series |

```python
by_time = tickets.set_index("opened")
by_time.resample("D")["ticket_id"].count()
by_time.resample("D").agg({"ticket_id": "count", "hours_to_close": "mean"})
tickets.resample("D", on="opened")["ticket_id"].count()          # no set_index needed
by_time.resample("W-MON", label="left", closed="left")["ticket_id"].count()
by_time["hours_to_close"].resample("D").ohlc()
daily.resample("12h").ffill()                                     # upsample
```

---

## 18. Reshape

| Command | Direction | Seen in |
|---|---|---|
| `df.pivot(index, columns, values)` | long → wide (keys must be unique) | Reshaping |
| `pd.pivot_table(df, index, columns, values, aggfunc, fill_value, margins)` | long → wide **with aggregation** | Reshaping, Cookbook |
| `df.melt(id_vars, value_vars, var_name, value_name)` | wide → long | Reshaping, Basics |
| `pd.wide_to_long(df, stubnames, i, j)` | wide → long for `A1970, A1980…` columns | Reshaping |
| `stack(level)` · `unstack(level, fill_value)` | columns ↔ inner index level | Reshaping, GroupBy, Cookbook |
| `pd.get_dummies(df / s, prefix=, columns=, drop_first=, dtype=)` · `pd.from_dummies` | Category ↔ indicator columns | Reshaping, Text |
| `explode(col)` | List-cells → rows | Reshaping |
| `pd.crosstab(a, b, values=, aggfunc=, normalize=, margins=)` | Frequency table | Reshaping |
| `T` | Transpose | Basics |

```python
counts = tickets.pivot_table(
    index="team", columns="priority", values="ticket_id",
    aggfunc="count", fill_value=0, margins=True,
)
hours_wide = tickets.pivot(index="ticket_id", columns="priority", values="hours_to_close")
long = (
    counts.reset_index()
    .melt(id_vars="team", var_name="priority", value_name="n")
)
stacked = counts.stack()            # priority becomes an inner index level
stacked.unstack()                   # and back

pd.get_dummies(tickets["priority"], prefix="p", dtype=int)
pd.from_dummies(pd.get_dummies(tickets["priority"]))
one_tag_per_row = tickets.assign(tag=tickets["tags"].str.split("|")).explode("tag")
pd.crosstab(tickets["team"], tickets["priority"], normalize="index")   # row %
```

> Rule of thumb: duplicates in your `index × columns` pairs → `pivot` raises, `pivot_table` aggregates.

---

## 19. Combine

| Command | Like | Key params | Seen in |
|---|---|---|---|
| `pd.concat([a, b], axis=0/1, ignore_index=, keys=, join="outer"/"inner")` | `UNION ALL` (axis 0) / side-by-side (axis 1) | `keys` adds an outer level | Merge, Text, Cookbook, IO |
| `a.merge(b, on= / left_on= right_on= / left_index=, how=, suffixes=, indicator=, validate=)` | `JOIN` on columns | `how`: left, right, inner, outer, cross | Merge, Cookbook |
| `a.join(b, on=, how=, lsuffix=, rsuffix=)` | `JOIN` on the **index** of `b` | default `how="left"` | Merge, Reshaping |
| `pd.merge_ordered(a, b, fill_method="ffill", left_by=)` | Ordered outer join with fill | | Merge |
| `pd.merge_asof(a, b, on=, by=, tolerance=, direction=)` | Nearest earlier match (both sorted) | | Merge |
| `a.compare(b, align_axis=, keep_shape=, keep_equal=)` | Diff two same-shape frames | | Merge |
| `a.combine_first(b)` · `a.combine(b, func)` | Patch holes / element-wise combine | | Basics, Merge |
| `a.update(b)` | In-place overwrite with non-NA values | | Basics |

```python
teams = pd.DataFrame({"team": ["billing", "tech", "sales", "legal"], "manager": ["Ana", "Raj", "Lee", "Kim"]})

enriched = tickets.merge(teams, on="team", how="left", validate="many_to_one", indicator=True)
enriched["_merge"].value_counts()          # left_only = tickets with no team match
pd.merge(tickets, teams, on="team", how="outer")

renamed = teams.rename(columns={"team": "team_name"})
tickets.merge(renamed, left_on="team", right_on="team_name", how="inner")

tickets.set_index("team").join(teams.set_index("team"), how="inner")

week1 = tickets.head(4)
week2 = tickets.tail(4)
pd.concat([week1, week2], ignore_index=True)
pd.concat({"week1": week1, "week2": week2}, names=["batch"])      # labeled sources
pd.concat([tickets[["ticket_id"]], tickets[["team"]]], axis=1)

shifts = pd.DataFrame({
    "start": pd.to_datetime(["2026-01-03 08:00", "2026-01-05 00:00"]),
    "on_call": ["Ana", "Raj"],
})
pd.merge_asof(tickets.sort_values("opened"), shifts, left_on="opened", right_on="start")

before = tickets.loc[:2, ["priority", "hours_to_close"]]
after = before.copy()
after.loc[1, "priority"] = "high"
before.compare(after)                       # only the changed cells
```

> `validate="one_to_one"/"one_to_many"/"many_to_one"` turns silent row explosions into errors — use it in pipelines.

---

## 20. Iterating

| Command | Yields | Seen in |
|---|---|---|
| `for col in df` | column names | Basics |
| `df.items()` | `(column, Series)` | Basics |
| `df.iterrows()` | `(index, row Series)` — slow, **loses dtypes** | Basics, Cookbook |
| `df.itertuples(index=, name=)` | namedtuples — faster, keeps dtypes | Basics |
| `for name, grp in df.groupby(k)` | group key + sub-frame | GroupBy |
| `for chunk in pd.read_csv(path, chunksize=n)` | DataFrame chunks | IO |

```python
for col, series in tickets.items():
    pass
for idx, row in tickets.head(2).iterrows():
    pass
for row in tickets.head(2).itertuples(index=False):
    row.team, row.priority
```

> Reach for vectorised code, `.map`, `.apply`, or `groupby` first. Never modify the object you're iterating over.

---

## 21. IO

### 21.1 Reader ↔ writer pairs

| Format | Read | Write | Key options | Needs |
|---|---|---|---|---|
| CSV / text | `pd.read_csv` · `pd.read_fwf` · `pd.read_table` | `to_csv` | `sep usecols dtype parse_dates index_col na_values keep_default_na thousands chunksize nrows skiprows comment encoding on_bad_lines dtype_backend` | — |
| JSON | `pd.read_json` · `pd.json_normalize` | `to_json` | `orient` (`records`, `split`, `index`, `columns`, `values`, `table`) · `lines=True` · `date_format="iso"` | — |
| Excel / ODS | `pd.read_excel` · `pd.ExcelFile` | `to_excel` · `pd.ExcelWriter` | `sheet_name` (`None` = all sheets) · `usecols="A,C:E"` · `engine` | openpyxl / xlsxwriter |
| Parquet | `pd.read_parquet` | `to_parquet` | `columns` · `engine="pyarrow"` · `partition_cols` · `index=False` | pyarrow |
| Feather / ORC | `pd.read_feather` · `pd.read_orc` | `to_feather` · `to_orc` | | pyarrow |
| SQL | `pd.read_sql` · `read_sql_query` · `read_sql_table` | `to_sql` | `con` · `if_exists` · `index` · `chunksize` · `dtype` | SQLAlchemy (or `sqlite3`) |
| Pickle | `pd.read_pickle` | `to_pickle` | `compression` | — |
| HDF5 | `pd.read_hdf` · `pd.HDFStore` | `to_hdf` | `format="table"` · `where` | PyTables |
| HTML | `pd.read_html` (returns a **list**) | `to_html` | `match` · `attrs` · `extract_links` | lxml / bs4 |
| XML | `pd.read_xml` | `to_xml` | `xpath` | lxml |
| LaTeX | — | `df.style.to_latex()` | | jinja2 |
| Stata / SAS / SPSS | `read_stata` · `read_sas` · `read_spss` | `to_stata` | | — |
| Iceberg | `pd.read_iceberg` | `to_iceberg` | `catalog_name` | pyiceberg |
| Clipboard | `pd.read_clipboard` | `to_clipboard` | | — |
| Remote | any reader with `s3://`, `https://` + `storage_options=` | | | fsspec / s3fs |

### 21.2 Examples

```python
import sqlite3
import tempfile
from io import StringIO

out = tempfile.mkdtemp()

tickets.to_csv(f"{out}/tickets.csv", index=False)
back = pd.read_csv(
    f"{out}/tickets.csv",
    parse_dates=["opened"],
    dtype={"team": "string", "ticket_id": "Int64"},
    usecols=["ticket_id", "team", "opened", "hours_to_close"],
    na_values=["", "NA"],
)
pd.read_csv(StringIO("a;b\n1;2\n3;4"), sep=";")
for chunk in pd.read_csv(f"{out}/tickets.csv", chunksize=3):
    pass                                                    # process big files piece by piece

tickets.to_json(f"{out}/tickets.jsonl", orient="records", lines=True, date_format="iso")
pd.read_json(f"{out}/tickets.jsonl", lines=True)
pd.json_normalize([{"id": 1, "customer": {"name": "Acme", "tier": "gold"}}])   # customer.name, customer.tier

tickets.to_parquet(f"{out}/tickets.parquet", index=False)
pd.read_parquet(f"{out}/tickets.parquet", columns=["ticket_id", "team"])

tickets.to_pickle(f"{out}/tickets.pkl.gz")                  # compression inferred from .gz
pd.read_pickle(f"{out}/tickets.pkl.gz")

with pd.ExcelWriter(f"{out}/report.xlsx") as writer:
    tickets.to_excel(writer, sheet_name="tickets", index=False)
    tickets.groupby("team").size().to_excel(writer, sheet_name="by_team")
all_sheets = pd.read_excel(f"{out}/report.xlsx", sheet_name=None)   # dict of DataFrames

con = sqlite3.connect(":memory:")
tickets.to_sql("tickets", con, index=False)
pd.read_sql_query("SELECT team, COUNT(*) AS n FROM tickets GROUP BY team", con)
con.close()

tables = pd.read_html(StringIO(tickets.head(2).to_html()))      # list of DataFrames
```

> Pipeline habit: land raw files with everything as text (`dtype=str`) in bronze, then cast with `to_numeric` / `to_datetime(errors="coerce")` and count the coerced NaNs in silver.

---

## 22. Plotting

All use matplotlib under the hood (`pd.set_option("plotting.backend", …)` to switch).

| Command | Chart | Seen in |
|---|---|---|
| `df.plot()` · `df.plot(x=, y=, kind=)` | Line (default) | Charts, Missing, GroupBy |
| `plot.bar()` · `plot.barh(stacked=True)` | Bars | Charts |
| `plot.hist(bins=, alpha=)` · `df.hist()` | Histogram | Charts |
| `plot.box()` · `df.boxplot(by=)` · `groupby(k).boxplot()` | Box | Charts, GroupBy, Cookbook |
| `plot.area()` · `plot.scatter(x, y, c=, s=)` · `plot.hexbin()` · `plot.pie()` · `plot.kde()` | Other kinds | Charts |
| `pandas.plotting.scatter_matrix` · `andrews_curves` · `parallel_coordinates` · `lag_plot` · `autocorrelation_plot` · `bootstrap_plot` · `radviz` · `table` | Diagnostic plots | Charts |
| common args: `title xlabel ylabel legend logy secondary_y subplots layout figsize colormap yerr table ax` | Formatting | Charts |

```python
import matplotlib
matplotlib.use("Agg")                     # headless; drop this line in Jupyter

tickets["priority"].value_counts().plot.bar(title="Tickets by priority")
tickets["hours_to_close"].plot.hist(bins=5)
tickets.boxplot(column="hours_to_close", by="team")
daily.plot(title="Avg hours to close", ylabel="hours")
tickets.plot.scatter(x="ticket_id", y="hours_to_close")
```

---

## 23. Table styling

`df.style` returns a **Styler** (for notebooks, HTML, Excel, LaTeX — it doesn't change the data).

| Command | Use | Seen in |
|---|---|---|
| `format(fmt / {col: fmt}, precision=, na_rep=, thousands=)` · `format_index()` | Display formatting | Table viz |
| `highlight_max / highlight_min / highlight_null / highlight_between / highlight_quantile` | Built-in highlights | Table viz |
| `background_gradient(cmap=)` · `text_gradient()` · `bar(subset=, color=)` | Heatmap / in-cell bars | Table viz |
| `map(func)` (cell) · `apply(func, axis=)` (column/row/table) · `apply_index()` | Custom CSS per cell | Table viz |
| `set_properties(**css, subset=)` · `set_table_styles([...])` · `set_td_classes()` · `set_caption()` · `set_tooltips()` | CSS & captions | Table viz |
| `hide(axis=, subset=)` · `concat(other_styler)` · `relabel_index()` | Layout | Table viz |
| `to_html()` · `to_excel()` · `to_latex()` · `export()` / `use()` | Output & reuse | Table viz, IO |

```python
styled = (
    tickets[["ticket_id", "team", "hours_to_close"]]
    .style.format({"hours_to_close": "{:.1f}"}, na_rep="—")
    .highlight_null(color="lightyellow")
    .highlight_max(subset=["hours_to_close"], color="salmon")
    .bar(subset=["hours_to_close"], color="#9ecae1")
    .set_caption("Ticket close times")
    .hide(axis="index")
)
html = styled.to_html()
```

---

## 24. Options & display settings

| Command | Use | Seen in |
|---|---|---|
| `pd.get_option(name)` · `pd.set_option(name, value)` · `pd.options.display.max_rows = n` | Read/change | Options, Basics |
| `pd.reset_option(name or "^display")` | Back to default | Options |
| `pd.describe_option(name)` | Docs for options | Options |
| `with pd.option_context(name, value, …):` | Temporary change | Options |
| `pd.set_eng_float_format(accuracy=, use_eng_prefix=)` | Engineering notation | Options |

Most used: `display.max_rows`, `display.min_rows`, `display.max_columns`, `display.max_colwidth`, `display.precision`, `display.width`, `display.expand_frame_repr`, `display.float_format`, `mode.chained_assignment`, `compute.use_numexpr`, `compute.use_bottleneck`, `plotting.backend`.

```python
pd.set_option("display.max_columns", None)       # show every column
pd.set_option("display.precision", 2)
with pd.option_context("display.max_rows", 5, "display.max_colwidth", 20):
    print(tickets)
pd.reset_option("^display")
```

---

## 25. Same command, many places

These names show up on several of your pages because they work on **many object types with the same syntax**. Learn once, reuse everywhere.

| Command | DataFrame / Series | GroupBy | Rolling / Expanding / EWM | Resampler | Index | Styler |
|---|---|---|---|---|---|---|
| `agg` / `aggregate` | ✅ | ✅ | ✅ | ✅ | — | — |
| `apply` | ✅ | ✅ | ✅ (not EWM) | ✅ | — | ✅ (CSS) |
| `transform` | ✅ | ✅ | — | ✅ | — | — |
| `pipe` | ✅ | ✅ | ✅ (not EWM) | ✅ | — | ✅ |
| `map` | ✅ (element) | — | — | — | ✅ | ✅ (CSS) |
| `sum mean min max std count` | ✅ | ✅ | ✅ | ✅ | `min`/`max` only | — |
| `first` / `last` | — *(the offset version was removed in pandas 3; use `.loc["2026-01"]`)* | ✅ | ✅ (rolling) | ✅ | — | — |
| `head` / `tail` | ✅ | ✅ (per group) | — | — | — | — |
| `ffill` / `bfill` | ✅ | ✅ (within group) | — | ✅ (upsample) | — | — |
| `shift` / `diff` / `cumsum` / `rank` | ✅ | ✅ (within group) | — | — | — | — |
| `fillna` | ✅ | — | — | — | ✅ | — |
| `isin` | ✅ | — | — | — | ✅ (`level=`) | — |
| `plot` / `boxplot` / `hist` | ✅ | ✅ | — | — | — | — |
| `.str` / `.dt` | Series | — | — | — | ✅ | — |
| `rename` | ✅ | — | — | — | ✅ | — |
| `to_*` writers | ✅ | — | — | — | — | `to_html/excel/latex` |

---

## 26. Shared parameters

The same keyword means the same thing across commands.

| Parameter | Meaning | Appears in |
|---|---|---|
| `axis=0` / `"index"` | operate **down** rows (per column) | stats, `apply`, `dropna`, `drop`, `concat`, `sample`, `where` |
| `axis=1` / `"columns"` | operate **across** columns (per row) | same |
| `subset=` | limit to these columns | `dropna`, `duplicated`, `drop_duplicates`, `value_counts`, Styler methods |
| `keep="first"/"last"/False` | which duplicate survives | `duplicated`, `drop_duplicates`, `index.duplicated`, `nlargest` |
| `how=` | join type / NaN rule | `merge`, `join` (`left/right/inner/outer/cross`), `dropna` (`any/all`) |
| `on=` / `left_on=` / `right_on=` | join keys | `merge`, `join`, `merge_asof`, `resample` (`on=` column) |
| `ignore_index=True` | rebuild 0..n-1 index | `concat`, `melt`, `explode`, `sort_values`, `drop_duplicates` |
| `as_index=False` | keep group keys as columns | `groupby` |
| `dropna=` | include/exclude NaN keys | `groupby`, `value_counts`, `crosstab`, `pivot_table`, `nunique` |
| `skipna=` | ignore NaN in reductions | `sum`, `mean`, `cumsum`, `idxmax`… |
| `numeric_only=True` | skip non-numeric columns | stats, `groupby` aggregations, `corr` |
| `fill_value=` | value for missing combos | `add/sub/…`, `reindex`, `unstack`, `pivot_table` |
| `errors="coerce"/"raise"/"ignore"` | bad input handling | `to_numeric`, `to_datetime`, `to_timedelta`, `astype` (`raise/ignore`), `drop` |
| `regex=` | treat pattern as regex | `replace`, `str.replace`, `str.contains`, `filter` |
| `na=` / `na_rep=` | value used for missing | `str.contains(na=)`, `str.cat(na_rep=)`, `to_csv(na_rep=)`, `format(na_rep=)` |
| `freq=` | time step | `date_range`, `resample`, `shift`, `Grouper`, `to_period`, `asfreq` |
| `min_periods=` | minimum non-NaN values | `rolling`, `expanding`, `ewm`, `corr` |
| `level=` | which MultiIndex level | `groupby`, `xs`, `stack/unstack`, `sum`, `isin`, `sub` |
| `random_state=` | reproducible randomness | `sample` |
| `observed=` | only categories that appear | `groupby`, `pivot_table`, `crosstab` (`dropna=`) |
| `dtype_backend="numpy_nullable"/"pyarrow"` | nullable/Arrow dtypes on load | `read_csv`, `read_json`, `read_parquet`, `read_sql` |

---

## 27. Look-alikes

| These… | …differ like this |
|---|---|
| `loc` vs `iloc` vs `[]` | labels (end **inclusive**) vs positions (end exclusive) vs columns / row slice / mask |
| `at`/`iat` vs `loc`/`iloc` | scalar-only, faster |
| `apply` vs `map` vs `transform` vs `agg` | row/column function vs element-wise vs same-shape vs reduced |
| `replace` vs `str.replace` | whole-cell value swap (any dtype) vs substring/regex inside text |
| `where` vs `mask` vs `np.where` | keep-if-True vs replace-if-True vs build new array from scratch |
| `fillna` vs `ffill`/`bfill` vs `interpolate` | constant vs carry neighbour vs estimate |
| `dropna()` vs `groupby(dropna=)` | remove rows vs keep/drop NaN **group keys** |
| `size()` vs `count()` | rows per group incl. NaN vs non-NaN per column |
| `pivot` vs `pivot_table` vs `crosstab` | reshape only vs reshape + aggregate vs count two factors |
| `merge` vs `join` vs `concat` | column keys vs index keys vs stack/glue |
| `stack` vs `melt` | moves a column **level** to index vs turns columns into rows with `variable/value` |
| `cut` vs `qcut` | your bin edges vs equal-count bins |
| `get_dummies` vs `str.get_dummies` | one category per cell vs delimited multi-values per cell |
| `str.match` vs `str.contains` vs `str.fullmatch` | anchored at start vs anywhere vs whole string |
| `NaN` vs `NA` vs `NaT` vs `None` | float/str vs nullable dtypes vs datetimes vs object; test all with `isna()` |
| `"int64"` vs `"Int64"` | NumPy (no missing) vs nullable (supports `<NA>`) |
| `"str"` vs `"string"` | pandas 3 default text (NaN) vs `pd.NA`-based text |
| `tz_localize` vs `tz_convert` | attach a zone vs change the zone |
| `resample` vs `groupby(pd.Grouper(freq=))` vs `rolling("2D")` | calendar buckets vs same buckets alongside other keys vs sliding windows |
| `.values` vs `.to_numpy()` vs `.array` | legacy/ambiguous vs NumPy array vs pandas ExtensionArray |
| `drop_duplicates` vs `index.duplicated` | duplicate **rows** vs duplicate **labels** |
| `equals` vs `==` | whole-object check (NaN==NaN) vs element-wise (NaN≠NaN) |

---

## 28. Top resources with reasoning

| # | Resource | Why it's worth your time |
|---|---|---|
| 1 | **pandas User Guide** (pandas.pydata.org/docs/user_guide) — the pages you saved | The source of every command here. Use the per-method API reference links when you need every parameter. |
| 2 | **pandas "10 minutes to pandas"** | Fastest refresher of sections 3–6 and 15–19 in one sitting. |
| 3 | **pandas Comparison with SQL** (docs → Getting started → Comparison with other tools) | Maps `SELECT/WHERE/GROUP BY/JOIN/UNION` to pandas one-to-one — matches how you already think as a data engineer. |
| 4 | **Official Cheat Sheet PDF** (pandas.pydata.org/Pandas_Cheat_Sheet.pdf) | Two-page visual of reshape/combine/group — good for desk reference beside this file. |
| 5 | **Wes McKinney — *Python for Data Analysis*, 3rd ed.** (free at wesmckinney.com/book) | Written by the pandas creator; best long-form explanation of indexing, groupby, time series. |
| 6 | **Matt Harrison — *Effective Pandas*** | Teaches method chaining with `assign/pipe/query`, the style used in this file; great for clean pipeline code. |
| 7 | **Kaggle Learn: Pandas** (kaggle.com/learn/pandas) | Short hands-on exercises to practise selection, groupby, merge with instant feedback. |
| 8 | **PySpark pandas API / Spark DataFrame docs** | Most commands here have a Spark twin (`groupBy().agg`, `withColumn`, window `over`); useful when the same logic has to scale on Databricks/Glue. |
| 9 | **AWS SDK for pandas (awswrangler)** | Adds `wr.s3.read_parquet`, `wr.athena.read_sql_query`, `wr.s3.to_parquet(dataset=True)` — the IO section extended to S3/Glue/Athena, handy for AWS cert labs. |

**Suggested practice loop:** load a real CSV (your `ticket-data` page is a good candidate) → run sections 4 → 7 → 8 → 9 to clean it → 15 & 18 to summarise → 19 to enrich → 21 to write Parquet.

---

# Part 5 — pandas cheatsheet

Ticket Data Pandas Cheatsheet

· Week 1 assignment


Every pandas task actually run against the Tobias Bueck support-ticket parquet — loading, hashing stable record IDs, deduping, building `ticket_text`, missingness and language-leakage checks, the raw→English→final filter funnel, plus the sampling, dedup-vectorization and read/write patterns from the production scripts. Code and comments are taken from the actual notebooks and scripts, trimmed to the reusable pattern.

[1. Load & inspect](#load) [2. Schema table](#schema) [3. Stable record IDs](#hashing) [4. De-duplicate](#dedup) [5. Filter to English](#filter) [6. Build ticket\_text](#derive) [7. Missingness](#missing) [8. Text-length stats](#textstats) [9. Groupby & crosstab](#groupby) [10. Language leakage (regex)](#leakage) [11. Duplicate text groups](#duplicates) [12. Filter funnel](#funnel) [13. Sample export & verify](#sample) [14. Stratified sampling](#stratified) [15. Vectorized dedup with where()](#where) [16. assign() + iterrows()](#assign) [17. insert() a column by position](#insert) [18. map() + boolean mean()](#mapmean) [19. Normalize before comparing](#normalize) [20. Write CSV + Parquet outputs](#write) [Method reference](#methods)

Task 1

## Load the parquet and get a first look

**Why:** confirm the file reads cleanly and see row/column counts before anything else. Always read the raw copy fresh — don't reuse a variable from an earlier cell that may already be filtered.

``` code
import pandas as pd
from IPython.display import display

RAW = "/Users/janedoe/hw1_data/tobi_bueck/tobi_bueck_ddf1c81a.parquet"
df_raw = pd.read_parquet(RAW)

# row/column counts as a small table instead of raw prints —
# reads better in a notebook and copies cleanly into a report
summary = pd.DataFrame({
    "Metric": ["Number of rows", "Number of columns"],
    "Value": [df_raw.shape[0], df_raw.shape[1]]
})
display(summary)
display(df_raw.head())
```

Task 2

## Confirm the schema — names and dtypes together

**Why:** `df.dtypes` alone is hard to scan for 20+ columns. Building it as its own DataFrame with a running column number made it easy to reference "column 7" when writing up notes.

``` code
schema = pd.DataFrame({
    "Column Number": range(1, len(df_raw.columns) + 1),
    "Column Name": df_raw.columns,
    "Data Type": df_raw.dtypes.astype(str).values
})
display(schema)
```

Task 3

## Create a stable, content-based record ID

**Why:** the raw file has no primary key. Hashing every raw field (sorted by column name, so column order never changes the hash) gives every ticket a deterministic ID that's the same across re-runs and re-exports — needed before any dedup or sampling step downstream can refer back to a specific row.

``` code
import hashlib
import pandas as pd

# sort so hashing never depends on the column order in the file
raw_cols = sorted(df_raw.columns.tolist())

def make_content_hash(row):
    """Deterministic SHA-256 hash from all raw field values.
    Column names are sorted so column order doesn't affect the ID."""
    parts = []
    for col in raw_cols:
        value = row[col]
        # represent missing values the same way every time
        value = "<NULL>" if pd.isna(value) else str(value)
        # include the column name so "a=1,b=" can't collide with "a=1b="
        parts.append(f"{col}={value}")
    blob = "|".join(parts)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12]

df_raw["record_id"] = df_raw.apply(make_content_hash, axis=1)

print("Rows:", len(df_raw))
print("Unique record IDs:", df_raw["record_id"].nunique())
print("Duplicate record IDs:", df_raw["record_id"].duplicated().sum())
```

Task 4

## Number exact-duplicate rows instead of dropping them

**Why:** two tickets can hash identically (truly identical raw content). Rather than silently losing one, `groupby(...).cumcount()` numbers occurrences within each identical-content group, so the first keeps the base ID and later copies get a suffix — every row stays traceable.

``` code
# cumcount: 0 for the first row in each identical-content group, 1 for the next, ...
duplicate_number = (
    df_raw.groupby(raw_cols, dropna=False, sort=False)
          .cumcount()
)
duplicate_mask = duplicate_number > 0

# only the non-first copies get a suffix appended to their base ID
df_raw.loc[duplicate_mask, "record_id"] = (
    df_raw.loc[duplicate_mask, "record_id"]
    + "_" + duplicate_number[duplicate_mask].astype(str)
)
```

Task 5

## Filter to the English subset

**Why:** the assignment's downstream labeling only covers English tickets. `.copy()` after the boolean filter matters — without it, later assignments to `df_en[...]` raise pandas's `SettingWithCopyWarning`.

``` code
print(df_raw["language"].value_counts(dropna=False))

df_en = df_raw[
    df_raw["language"].fillna("").str.strip().eq("en")
].copy()

print("Raw rows:", len(df_raw))
print("English rows:", len(df_en))
```

Task 6

## Derive `ticket_text` from subject + body

**Why:** the model input is one combined text field, not two separate columns. `fillna("")` before concatenation is required — concatenating a `NaN` string column with `+` silently turns the \*whole\* result to `NaN`, not just that one row.

``` code
df_en["ticket_text"] = (
    df_en["subject"].fillna("").astype(str).str.strip()
    + "\n"
    + df_en["body"].fillna("").astype(str).str.strip()
).str.strip()

print("ticket_text nulls:", df_en["ticket_text"].isna().sum())
display(df_en[["subject", "body", "ticket_text"]].head())
```

Task 7

## Missing vs. blank — two different checks

**Why:** `.isna()` only catches real `NaN`/`None`. A field can also be a non-null empty string (`""` or all whitespace) — invisible to `.isna()`. Both counts get reported side by side so nothing is missed.

``` code
rows = []
for col in ["subject", "body", "ticket_text"]:
    null_count = df_en[col].isna().sum()
    blank_count = (
        df_en[col].fillna("").astype(str).str.strip().eq("").sum()
    )
    rows.append({
        "Field": col,
        "Null Count": null_count,
        "Null/Blank Count": blank_count,
        "Null/Blank %": round(blank_count / len(df_en) * 100, 2)
    })
display(pd.DataFrame(rows))
```

Task 8

## Character & word counts, then describe()

**Why:** `.describe()` on the two derived count columns gives min/median/max in one call — the fastest way to spot suspiciously short tickets (an empty subject and a one-word body) worth a manual spot check.

``` code
df_en["text_char_count"] = df_en["ticket_text"].str.len()
df_en["text_word_count"] = df_en["ticket_text"].str.split().str.len()

display(
    df_en[["text_char_count", "text_word_count"]].describe().round(2)
)

# the actual rows worth a manual read
SHORT_WORD_THRESHOLD = 5
short = (
    df_en[df_en["text_word_count"] <= SHORT_WORD_THRESHOLD]
    .sort_values(["text_word_count", "record_id"])
)
print("Tickets with <=", SHORT_WORD_THRESHOLD, "words:", len(short))
```

Task 9

## Tag coverage with groupby, crosstab and value\_counts

**Why:** tickets carry up to 8 tag slots (`tag_1`…`tag_8`). Counting how many are actually filled per ticket, and cross-tabbing the primary tag against queue, surfaced how sparse and how skewed the tagging really is.

``` code
tag_cols = [f"tag_{i}" for i in range(1, 9)]
filled = df_raw[tag_cols].notna()

# distribution of "how many tags does this ticket have"
tag_count = (
    filled.sum(axis=1).value_counts().sort_index()
    .rename_axis("Tags per ticket").reset_index(name="Tickets")
)
tag_count["Share"] = (tag_count["Tickets"] / len(df_raw) * 100).round(1)

# normalize="index" turns raw counts into row-wise proportions —
# "of tickets with this tag_1, what share land in each queue"
pd.crosstab(df_raw["tag_1"], df_raw["queue"], normalize="index").round(2)
```

Task 10

## Catch mislabeled language with a regex hint

**Why:** the `language` column is self-reported by the source data and isn't fully reliable. Counting hits against a small list of common German function words flags rows worth a manual re-check inside the "English" subset instead of trusting the label blindly.

``` code
german_words = r"\b(?:und|nicht|bitte|ich|wir|ihr|sehr|geehrte|vielen|dank|mit|für)\b"

hits = df_en["ticket_text"].str.lower().str.count(german_words)
suspect = df_en[hits >= 3].sort_values("record_id")

print(
    "Flagged (>= 3 German function words):", len(suspect),
    f"({len(suspect) / len(df_en):.2%})"
)
display(suspect[["record_id", "subject", "body", "queue"]].head(10))
```

Task 11

## Duplicate ticket text, including conflicting labels

**Why:** two different raw rows can still produce the exact same `ticket_text` after cleaning. Worse, the \*same\* text sometimes gets routed to more than one queue — those are the ones worth flagging, since they can't both be right.

``` code
# how many exact-duplicate ticket_text groups exist at all
dup_groups = df_en.groupby("ticket_text").size()
dup_groups = dup_groups[dup_groups > 1]
print("Duplicate text groups:", len(dup_groups))

# of those groups, which ones disagree on the routing queue
text_queue_counts = df_en.groupby("ticket_text")["queue"].nunique()
conflicting = text_queue_counts[text_queue_counts > 1]
print("Conflicting-label duplicate groups:", len(conflicting))
```

Task 12

## Document the filter funnel

**Why:** every filtering step drops rows silently unless it's logged. Recording the row count and the delta at each stage turns "why do I have fewer rows than I started with" into a table anyone reviewing the work can check in one glance.

``` code
n_raw = len(df_raw)
n_english = len(df_en)
n_text = (df_en["ticket_text"].str.strip() != "").sum()
n_final = (
    (df_en["ticket_text"].str.strip() != "")
    & (df_en["queue"].notna())
).sum()

funnel = pd.DataFrame({
    "Stage": ["Raw", 'English (language == "en")',
              "Non-empty ticket text", "Non-empty queue"],
    "Rows": [n_raw, n_english, n_text, n_final],
    "Rows removed at step": [0, n_raw - n_english, n_english - n_text, n_text - n_final]
})
funnel["% of raw retained"] = (funnel["Rows"] / n_raw * 100).round(1)
display(funnel)
```

Task 13

## Export a sample and verify it against expectations

**Why:** a manual inspection sample (20 rows) got written to CSV for spot-checking labels. Re-reading it back and asserting the counts match what was expected while building the sample is what actually catches a bad sampling script — printing the numbers isn't enough on its own without a known target to compare against.

``` code
s = pd.read_csv("/Users/janedoe/homework1/sample_output/task2/inspection_sample_20.csv")

# each check states the expected value in a comment, so a mismatch is obvious
print(s["label_fits_text"].value_counts())          # expect Y 8, N 6, Unclear 6
print("Missing subject:", s["subject"].isna().sum())  # expect 5
print("Language OK:", (s["language_ok"] == "Y").sum()) # expect 20

# explode turns "tag1, tag2" strings into one row per tag before counting
print(
    s["issues"].fillna("").str.split(r",\s*").explode()
     .replace("", pd.NA).dropna().value_counts()
)
```

Task 14 · `task2/profile_tobi_bueck.py`

## Shuffle once, then sample round-robin per queue

**Why:** a plain random sample can accidentally skip small queues entirely. Shuffling the whole frame with `.sample(frac=1, ...)` first, then taking "1st of each queue, then 2nd of each queue" via `.groupby().cumcount()`, guarantees every queue gets covered before any queue gets a second pick.

``` code
def build_sample(df: pd.DataFrame) -> pd.DataFrame:
    """Shuffle with random_state=SEED, then take the 1st ticket of
    each queue, then the 2nd of each queue, ... until SAMPLE_N."""
    # frac=1 samples every row — this shuffles, it doesn't subset
    shuffled = df.sample(frac=1, random_state=SEED).copy()

    shuffled["_sample_order"] = range(len(shuffled))
    # position of each row within its queue, after shuffling
    shuffled["_queue_round"] = shuffled.groupby(LABEL_COL, sort=False).cumcount()

    # sort by round first: everyone's "round 0" pick comes before anyone's "round 1"
    round_robin = shuffled.sort_values(["_queue_round", "_sample_order"])
    return round_robin.head(SAMPLE_N)[SAMPLE_COLS].copy()
```

Task 15 · `task2/profile_tobi_bueck.py`

## Vectorized dedup suffix with `Series.where()`

**Why:** the notebook version used `.loc[mask, col] = ...` to suffix duplicate IDs. The script version does the same thing in one vectorized expression — `Series.where(cond, other)` keeps the original value where `cond` is true, and substitutes `other` where it's false — the inverse of `Series.mask()`.

``` code
base = raw.apply(content_hash, axis=1)
dup_number = base.groupby(base, sort=False).cumcount()

# where dup_number == 0 (first occurrence): keep base unchanged.
# where dup_number != 0 (a later copy): substitute the suffixed version.
record_id = base.where(dup_number == 0, base + "_" + dup_number.astype(str))
```

Task 16 · `task2/profile_tobi_bueck.py`

## Attach a throwaway column with `assign()`, then walk rows with `iterrows()`

**Why:** `.assign(_w=words)` attaches the precomputed word-count Series under a temporary name without mutating `df` itself, so it can be filtered and sorted in one chained expression. `.iterrows()` is the right (if slower) tool here — only 15 rows, building a list of report dicts for JSON output, not a bulk column transform.

``` code
# suspiciously short texts (<= SHORT_WORDS words)
short = df.assign(_w=words)[words <= SHORT_WORDS].sort_values(["_w", "record_id"])

rep["short_texts"] = {
    "threshold_words": SHORT_WORDS,
    "count": len(short),
    # .iterrows() gives (index, row) pairs — used here to build plain
    # dicts for a JSON report, not for a bulk numeric transform
    "examples": [
        {"record_id": r.record_id, LABEL_COL: str(r[LABEL_COL]), "text": r.ticket_text}
        for _, r in short.head(15).iterrows()
    ],
}
```

Task 17 · `task2/profile_tobi_bueck.py`

## Insert a derived column at a fixed position

**Why:** a plain `df["record_id"] = ...` assignment tacks the new column onto the end. `.insert(0, name, values)` puts it first, so `record_id` is always the leftmost column in every exported CSV — easier to scan and to join on later.

``` code
raw = pd.read_parquet(RAW)
df = raw.copy()

# position 0 = first column, not appended at the end
df.insert(0, "record_id", derive_ids(raw))
assert df["record_id"].is_unique, "record_id is not unique"
df["ticket_text"] = build_text(df)
```

Task 18 · `task3/synth_tickets.py`, `task2/profile_tobi_bueck.py`

## `Series.map()` for per-cell cleaning, `.mean()` on a boolean mask for a proportion

**Why:** `.map(fn)` applies a plain Python function element-by-element — the right tool for a custom `clean()` function with no vectorized `.str` equivalent. Separately, `.mean()` on a boolean Series is a one-line trick for "what fraction is True" — `True`/`False` average out to exactly the proportion of missing values.

``` code
# custom cleaning function, applied cell-by-cell — not vectorizable
# the way .str.strip() or .str.lower() are
en["subject_c"], en["body_c"] = en["subject"].map(clean), en["body"].map(clean)

# is_missing(df[c]) returns a bool Series; .mean() over True/False
# values IS the proportion of True (missing) values — no separate
# .sum() / len() division needed
def missing_table(df: pd.DataFrame, cols: list) -> dict:
    return {
        c: {
            "count": int(is_missing(df[c]).sum()),
            "proportion": round(float(is_missing(df[c]).mean()), 4),
        }
        for c in cols
    }
```

Task 19 · `task2/profile_tobi_bueck.py`

## Normalize case and whitespace before comparing duplicates

**Why:** two tickets with the exact same words but different capitalization or double-spacing won't match under a strict `.duplicated()`. Lowercasing and collapsing whitespace with `.str.replace(regex=True)` first gives a second, looser duplicate count — the gap between the two numbers is how much near-duplication the strict check was missing.

``` code
# regex=True is required — without it, "\s+" is matched as a literal
# three-character string instead of "one or more whitespace chars"
norm = (
    df["ticket_text"]
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

rep["duplicates"]["redundant_rows_after_case_whitespace_normalisation"] = (
    int(norm.duplicated().sum())
)
```

Task 20 · `task1/datasets/*.py`, `_common.py`

## Write CSV + Parquet together, and convert a HF dataset to pandas

**Why:** every download script writes both formats side by side — CSV for readability, Parquet for the faster, typed reads the profiling notebooks actually use. `.to_pandas()` is the bridge from a HuggingFace `datasets.Dataset` object into a regular DataFrame, so every pandas method above becomes available immediately after.

``` code
# HuggingFace dataset -> plain pandas DataFrame
df = load_dataset(REPO, revision=commit, split="train").to_pandas()

# index=False on both — the row number isn't meaningful data,
# re-reading either file should reproduce the same columns
df.to_csv(dest / f"{tag}.csv", index=False, encoding="utf-8")
df.to_parquet(dest / f"{tag}.parquet", index=False, engine="pyarrow")

# the reproducible-sample helper does the same pairing for a subset
sample = df.sample(min(n, len(df)), random_state=seed)
sample.to_csv(out, index=False, encoding="utf-8")
sample.to_parquet(out.with_suffix(".parquet"), index=False)
```

## Method quick reference

| Method                                    | What it did here                                                                                                                         |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `.fillna("").astype(str).str.strip()`     | The standard three-step guard before any string op, so a NaN never silently poisons a concatenation or comparison.                       |
| `.copy()`                                 | After every boolean-mask filter (`df[df.x == y].copy()`), to avoid `SettingWithCopyWarning` on later column assignments.                 |
| `.groupby(cols).cumcount()`               | Numbered duplicate rows within identical-content groups instead of dropping them.                                                        |
| `.value_counts(dropna=False)`             | Language and tag distributions, including how many rows are actually null.                                                               |
| `pd.crosstab(a, b, normalize="index")`    | Row-wise proportions of tag\_1 against queue — "of this tag, what share go where."                                                       |
| `.str.count(pattern)`                     | Counted regex hits per row to flag likely-German text inside the English subset.                                                         |
| `.duplicated(subset=[...])`               | Flagged exact-duplicate ticket\_text rows.                                                                                               |
| `.explode()`                              | Split a comma-joined "issues" string into one row per tag before `value_counts()`.                                                       |
| `.describe().round(2)`                    | Min/median/max of char and word counts in one call, to spot outliers fast.                                                               |
| `.apply(fn, axis=1)`                      | Ran the SHA-256 hash function row-wise to build `record_id`.                                                                             |
| `.sample(frac=1, random_state=)`          | Shuffled the full frame reproducibly before round-robin sampling across queues.                                                          |
| `Series.where(cond, other)`               | Vectorized alternative to `.loc[mask, col] = ...` — kept the base hash where `cond` holds, substituted the suffixed one where it didn't. |
| `.assign(col=values)`                     | Attached a temporary word-count column for one chained filter + sort, without mutating `df`.                                             |
| `.iterrows()`                             | Walked 15 short-ticket rows to build plain dicts for a JSON report — not a bulk transform.                                               |
| `.insert(pos, name, values)`              | Placed `record_id` as column 0 instead of appending it at the end.                                                                       |
| `Series.map(fn)`                          | Applied a custom `clean()` function cell-by-cell where no vectorized `.str` method existed.                                              |
| `bool_series.mean()`                      | One-line proportion trick: the mean of a True/False Series is exactly the share that's True.                                             |
| `.str.replace(pattern, repl, regex=True)` | Collapsed whitespace and case before a second, looser duplicate check.                                                                   |
| `.to_csv() / .to_parquet()`               | Wrote every dataset in both formats — CSV to read by eye, Parquet for the notebooks' actual reads.                                       |
| `.to_pandas()`                            | Converted a HuggingFace `datasets.Dataset` into a DataFrame right after downloading it.                                                  |

---

# Part 6 — pandas practice drills

Generic, standalone exercises — not tied to any specific assignment or dataset. Use any small CSV, or build a toy one (5–10 fake rows, one obvious null, one obvious duplicate) so you know the "answer" going in before repeating on a real CSV.

## Reading & inspecting
1. Read a CSV, print the shape, column names, and dtypes.
2. Read a CSV, display only 5 columns of your choice with `.head()`.
3. Read a CSV, print the first 5 rows and the last 5 rows.
4. Read a CSV, print one column as a plain list and as a Series — note the difference in output.

## Null / missing checks
5. Print null count per column with one line (`.isna().sum()`).
6. Print which rows have a null in a specific column (`df[df["col"].isna()]`).
7. Print percent null per column, sorted highest to lowest.
8. Check for "hidden" missing values — empty strings or whitespace-only — separately from real nulls.

## Duplicates
9. Print how many fully-duplicate rows exist (`.duplicated().sum()`), then display them.
10. Find duplicates based on just one or two columns, not the whole row (`.duplicated(subset=[...])`).
11. Drop duplicates, keeping the first occurrence, and print how many rows were removed.

## Cleaning
12. Fill nulls in a numeric column with the column mean; fill nulls in a text column with `"unknown"`.
13. Strip whitespace and lowercase every value in a text column.
14. Drop any column that's more than 50% null.
15. Convert a column of strings like `"$1,200"` into a proper float column.

## Small report writing
16. Build a 5-column summary table: column name, dtype, null count, unique count, sample value.
17. Group by one categorical column and print count + mean of a numeric column per group.
18. Print the 3 most common values in a column with their counts and percentages.
19. Write a function `quick_report(df)` that combines 16–18 into one printed report, called on any DataFrame.

---

# Part 7 — pandas practice drills (notebook)

This notebook has the same 19 exercises, one markdown
cell per question with an empty code cell underneath for your solution.

## How to use this notebook

1. **Build a toy DataFrame first**, in the setup cell below, before touching a real CSV.
   5–10 fake rows with one obvious null and one obvious duplicate, so you know the "answer"
   going in.
2. **Work top to bottom** within a section — later drills in "Cleaning" and "Report writing"
   assume the toy frame from setup still exists.
3. **Re-run against a real CSV** once each drill works on the toy data — swap `df` for a
   `pd.read_csv(...)` call and see what breaks.
4. Don't peek at `pandas-cheatsheet` until you're stuck for a few minutes on a drill.

## Setup — build a toy dataset

Create a small DataFrame by hand here (5–10 rows, a mix of numeric and text columns, at least one null and one duplicate row). Every drill below reuses this `df` unless you point it at a real CSV instead.

```python
import pandas as pd
import numpy as np

# df = pd.DataFrame({...})
```

## Reading & inspecting

### 1. Read a CSV, print the shape, column names, and dtypes.

```python
import pandas as pd
csv_file10="inspection_10.csv"
df=pd.read_csv(csv_file10)
```

### 2. Read a CSV, display only 5 columns of your choice with `.head()`.

```python
df=pd.read_csv(csv_file10)
df.head(5)
```

### 3. Read a CSV, print the first 5 rows and the last 5 rows.

```python
csv_file20="inspection_sample_20.csv"
df=pd.read_csv(csv_file20)
df.head()
df.tail()
```

### 4. Read a CSV, print one column as a plain list and as a Series — note the difference in output.

```python
df=pd.read_csv(csv_file20)
df["priority"].tolist()
print(df["priority"])
```

## Null / missing checks

### 5. Print null count per column with one line (`.isna().sum()`).

```python
print(df.isna().sum())
```

### 6. Print which rows have a null in a specific column (`df[df["col"].isna()]`).

```python
print(df[df["text_clear"].isna()])
```

### 7. Print percent null per column, sorted highest to lowest.

```python
print((df.isnull().mean() * 100).sort_values(ascending=False))
```

### 8. Check for "hidden" missing values — empty strings or whitespace-only — separately from real nulls.

```python
null_count=0
whitespace_ct=0
for col in df.columns:
    null_count = df[col].isna().sum()

    whitespace_count = (
        df[col]
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )

    print(col, "nulls:", null_count, "empty/whitespace:", whitespace_count)
```

## Duplicates

### 9. Print how many fully-duplicate rows exist (`.duplicated().sum()`), then display them.

```python
print(df.duplicated().sum())
```

### 10. Find duplicates based on just one or two columns, not the whole row (`.duplicated(subset=[...])`).

```python
print(df.duplicated(subset=["subject","body","priority"]))
```

### 11. Drop duplicates, keeping the first occurrence, and print how many rows were removed.

```python
before=len(df)
print(df.drop_duplicates(keep="first"))
after=len(df)
num_rows=before-after
print(before,after,before,num_rows )
```

## Cleaning

### 12. Fill nulls in a numeric column with the column mean; fill nulls in a text column with `"unknown"`.

```python
df["text_clear"]=df["text_clear"].fillna("unknown")
df["body"]=df["body"].fillna(df["body"].mean())
```

### 13. Strip whitespace and lowercase every value in a text column.

```python
print(df["body"]
      .str.strip()
      .str.lower())
```

### 14. Drop any column that's more than 50% null.

```python
null_percent = df.isnull().mean()

columns_to_drop = null_percent[null_percent > 0.5].index

df = df.drop(columns=columns_to_drop)

print("Dropped columns:", columns_to_drop.tolist())
```

### 15. Convert a column of strings like `"$1,200"` into a proper float column.

```python
df[amount]= (df[amount]
             .str.replace("$","",regex=False)
             .str.replace(",","",regex=False)
             .astype(float)
)
```

## Small report writing

### 16. Build a 5-column summary table: column name, dtype, null count, unique count, sample value.

```python
cols=["column name","dtype","null count","unique count","sample value"]
df[cols].describe()
```

### 17. Group by one categorical column and print count + mean of a numeric column per group.

```python
table = pd.DataFrame({

    "region": ["East", "North", "South", "West"],

    "count": [25, 18, 30, 22],

    "mean": [120.5, 98.2, 135.7, 110.4]

})

print(table)
#df.groupby("category")["numeric_col"].agg(["count", "mean"])
df.groupby("region")["sales"].agg(["count", "mean"])
```

### 18. Print the 3 most common values in a column with their counts and percentages.

```python
top3 = df["column"].value_counts().head(3).reset_index()

top3.columns = ["value", "count"]

top3["percentage"] = top3["count"] / len(df) * 100

print(top3)
```

### 19. Write a function `quick_report(df)` that combines the previous 3 drills into one printed report, called on any DataFrame.

```python
def quick_report(df, numeric_cols, group_col, value_col):

    

    # 1. Summary statistics for numeric columns

    print("=== SUMMARY STATISTICS ===")

    print(df[numeric_cols].describe())

    

    # 2. Count + mean by categorical group

    print("\n=== GROUP SUMMARY ===")

    group_summary = (

        df.groupby(group_col)[numeric_cols[0]]

          .agg(["count", "mean"])

          .reset_index()

    )

    print(group_summary)

    

    # 3. Top 3 most common values

    print("\n=== TOP 3 VALUES ===")

    top3 = df[value_col].value_counts().head(3).reset_index()

    top3.columns = ["value", "count"]

    top3["percentage"] = (

        top3["count"] / df[value_col].count() * 100

    )

    print(top3)
```

```python
quick_report(

    df,

    numeric_cols=["sales", "profit", "quantity", "price", "discount"],

    group_col="region",

    value_col="product"

)
```

---

# Part 8 — pandas cheatsheet (full)

Pandas
CheatSheet
Import Export Data
pd.read_csv(filename): Read data from a CSV file.
pd.read_table(filename): Read data from a
delimited text file.
pd.read_excel(filename): Read data from an Excel
file.
pd.read_sql(query, connection_object): Read
data from a SQL table/database.
pd.read_json(json_string): Read data from a
JSON formatted string, URL, or file.
pd.read_html(url): Parse an HTML URL, string, or file
to extract tables to a list of DataFrames.
pd.DataFrame(dict): Create a DataFrame from a
dictionary (keys as column names, values as lists).
df.to_csv(filename): Write to a CSV file.
df.to_excel(filename): Write to an Excel file.
df.to_sql(table_nm, connection_object): Write to
a SQL table.
df.to_json(filename): Write to a file in JSON format.
Inspect Data
df.head(): View the first 5 rows of the DataFrame.
df.tail(): View the last 5 rows of the DataFrame.
df.sample(): View the random 5 rows of the
DataFrame.
df.shape: Get the dimensions of the DataFrame.
df.info(): Get a concise summary of the
DataFrame.
df.describe(): Summary statistics for numerical
columns.
df.dtypes: Check data types of columns.
df.columns: List column names.
df.index: Display the index range.

comment “pands” and get it’s
complete pdf in your DM

📌
Select Index Data
df['column']: Select a single column.
df[['col1', 'col2']]: Select multiple columns.
df.iloc[0]: Select the first row by position.
df.loc[0]: Select the first row by index label.
df.iloc[0, 0]: Select a specific element by position.
df.loc[0, 'column']: Select a specific element by
label.
df[df['col'] > 5]: Filter rows where column > 5.
df.iloc[0:5, 0:2]: Slice rows and columns.
df.set_index('column'): Set a column as the index.
Cleaning Data
df.isnull(): Check for null values.
df.notnull(): Check for non-null values.
df.dropna(): Drop rows with null values.
df.fillna(value): Replace null values with a specific
value.
df.replace(1, 'one'): Replace specific values.
df.rename(columns={'old': 'new'}): Rename
columns.
df.astype('int'): Change data type of a column.
df.drop_duplicates(): Remove duplicate rows.
df.reset_index(): Reset the index.
Sort Filter Data
df.sort_values('col'): Sort by column in ascending
order.
df.sort_values('col', ascending=False): Sort by
column in descending order.
df.sort_values(['col1', 'col2'], ascending=[True,
False]): Sort by multiple columns.
df[df['col'] > 5]: Filter rows based on condition.
df.query('col > 5'): Filter using a query string.
df.sample(5): Randomly select 5 rows.
df.nlargest(3, 'col'): Get top 3 rows by column.
df.nsmallest(3, 'col'): Get bottom 3 rows by column.
df.filter(like='part'): Filter columns by substring.
Group Data
df.groupby('col'): Group by a column.
df.groupby('col').mean(): Mean of groups.
df.groupby('col').sum(): Sum of groups.
df.groupby('col').count(): Count non-null values in
groups.
df.groupby('col') ['other_col'].max(): Max value in
another column for groups.
df.pivot_table(values='col', index='group',
aggfunc='mean'): Create a pivot table.
df.agg({'col1': 'mean', 'col2': 'sum'}): Aggregate
multiple columns.
df.apply(np.mean): Apply a function to columns.
df.transform(lambda x: x + 10): Transform data
column-wise.
Merge Join Data
pd.concat([df1, df2]): Concatenate DataFrames
vertically.
pd.concat([df1, df2], axis=1): Concatenate
DataFrames horizontally.
df1.merge(df2, on='key'): Merge two DataFrames
on a key.
df1.join(df2): SQL-style join.
df1.append(df2): Append rows of one DataFrame
to another.
pd.merge(df1, df2, how='outer', on='key'): Outer
join.
pd.merge(df1, df2, how='inner', on='key'): Inner
join.
pd.merge(df1, df2, how='left', on='key'): Left join.
pd.merge(df1, df2, how='right', on='key'): Right
join.
Statistical Operations
df.mean(): Column-wise mean.
df.median(): Column-wise median.
df.std(): Column-wise standard deviation.
df.var(): Column-wise variance.
df.sum(): Column-wise sum.
df.min(): Column-wise minimum.
df.max(): Column-wise maximum.
df.count(): Count of non-null values per column.
df.corr(): Correlation matrix.

comment “panda” and get it’s
complete pdf in your DM

📌
Data Visualization
df.plot(kind='line'): Line plot.
df.plot(kind='bar'): Vertical bar plot.
df.plot(kind='barh'): Horizontal bar plot.
df.plot(kind='hist'): Histogram.
df.plot(kind='box'): Box plot.
df.plot(kind='kde'): Kernel density estimation
plot.
df.plot(kind='pie', y='col'): Pie chart.
df.plot.scatter(x='c1', y='c2'): Scatter plot.
df.plot(kind='area'): Area plot.

comment “panda” and get it’s
complete pdf in your DM

📌

---

# Part 9 — pandas notes (full)

Pandas
Notes

| Pandas Full Notes

| Introduction

| Pandas is an open-source Python library for data analysis

| and manipulation. It provides data structures like Series and
| DataFrame for handling structured data.

| Installation

| pip install pandas

| Key Data Structures

], Series

| A one-dimensional labeled array capable of holding any data
| type Cinteger, float, string, etc.).

 

Created using:

| import pandas as pd
s = pd SeriesC[l, 2, 3, 9])

 

| 2. DataFrame

 

 

| A two-dimensional labeled data structure with columns of
| potentially different types.

Created using:

df = pd.DataFrame(fA': LI, 2], 'B': [3, 4] f)

 

| Data Input/Output

1, CSV

 

Reading:

df = pd.read_csvCfile.csv')

 

Writing:

df.to_csvCoutput.csv', index=False)

 

2. Excel

 

Reading:

df = pd.read_excel(fle.xlsx')

 

 

 

| Writing:

df.to_excelCoutput.xlsx’, index=False)

3. JSON

Reading:

 

df = pd.read_jsonCfle,json')

Writing:

 

df.to_jsonCoutput,json')

 

G. Parquet

Reading:

 

df = pd.read_parquetCfile.parquet')

Writing:

 

df.to_parquet Coutput. parquet’)

 

Data Exploration

 

 

 

View top rows:

df. headO

View bottom rows:

df.tail

 

Summary statistics:

df.describeO

 

Column names:

df.columns

 

Data types:

df.dtypes

 

Check for missing values:

df.isnullO sumO

 

Data Selection

 

]. Select a column:

df[’'column_name’]

 

 

 

2. Select multiple columns:

| aflLcoll’, 'col2']]

| 3. Select rows by index:

| dfilocl0:S]

| 4. Select rows by condition:

dfldf{’column_name'] > 10]

| Data Manipulation

 

| 1. Add a new column:

| aflnew_col'] = dflcoll'] + df{'col2']

 

| 2. Drop columns:

 

| af = df.drop([coll’, ‘col2'], axis=I)

3, Rename columns:

 

 

| df = df.rename(columns=fold_name': 'new_name'})

| 4. Replace values:

| df[{'column_name'] = df['column_name'].replace(old_value,
| new_value)

| Grouping and Aggregation
| 1, Group data:

grouped = df.groupbyCcolumn_name')

| 2, Aggregate data:

 

| grouped coll'].sumO

 

| 3. Multi-level grouping:

| df.groupbyClcoll’, 'col2']).meanQ

 

| Sorting

 

 

| 1. Sort by a column:

df.sort_valuesCcolumn_name', ascending=True)
)

| 2. Sort by multiple columns:

| df.sort_values({coll’, 'col2'], ascending=[True, False])

| Missing Data Handling
| 1. Fill missing values:

df{'column_name'].fillnaCvalue, inplace=True)

2. Drop rows with missing values:

 

| df.dropnaCinplace=True)

 

| Merging and Joining

| ]. Concatenate DataFrames:

 

| pd.concatCldfl, df2], axis=0)

| 2. Merge DataFrames:

 

 

| pd.merge(afl, df2, on='key_column')

3, Join DataFrames:

| dfl joinCdf2, on='key_column')

| Pivot Tables

| 1. Create pivot table:

'

df.pivot_table(values='coll', index='col2', columns='col3',
| aggfunc='mean')

 

| Apply Functions

| 1, Apply custom function:

 

| afl'column_name'].applyClambda x: x * 2)

2. Apply row-wise or column-wise:

 

| df.applyClambda row: row[coll'] + rowl'col2'], axis=I)

 

 

Time Series

1. Convert column to datetime:

| df['date_column'] = pd.to_datetime(df[date_column'])

| 2. Extract specific date parts:

df['year'] = df['date_column'].dt.year

| Visualization with Pandas

| |, Line plot:

 

| dfplot(x='coll’, y='col2', kind=line')

| 2. Bar plot:

 

| df.plot(kind='bar’)

 

| 3. Histogram:

| df{coll'] plotCkind='hist')

 

 

| Performance Optimization

| 1. Use efficient data types:

| dflint_column’'] = dflint_column’].astypeCint32')
| 2. Use vectorized operations:

| df['new_col'] = df{coll'] + dflcol2']

100 One-Liner Pandas Codes

| |, Import pandas:

 

| import pandas as pd

2. Create a Series:

 

| s = pd Series(ll, 2, 3)

 

3. Create a DataFrame from a dictionary:

| df = pd.DataFrame(fA': LI, 2], 'B': [3, 4]#)

 

 

| 4. Read a CSV file:

df = pd.read_csvCflle.csv')

| S. Write a DataFrame to a CSV file:

df.to_csvCoutput.csv', index=False)

 

6. View the first S rows:

df. headO

 

7. View the last S rows:

 

df.tailO

8. Get DataFrame info:

 

df.infoO

 

9. Get summary statistics:

df.describeO

 

 

 

10. Rename a column:

| df.rename(columns=f old’: 'new'}, inplace=True)

| I. Select a column:

| afl‘col')

| 12, Select multiple columns:

dfl[coll’, 'col2']]

| 13, Add a new column:

 

| df['new_col'] = df[{coll'] + dflcol2']

14, Drop a column:

 

| df.dropCcol', axis=l, inplace=True)

 

| IS, Check for null values:

| df.isnullO .sumO

 

 

| 16. Fill null values:

| df.fillnaC0, inplace=True)

| 17. Drop rows with null values:

| df.dropnaCinplace=True)

| 18. Filter rows by condition:

| aflaf{'col'] > 10]

| 19, Sort by a column:

 

| df.sort_valuesCcol’, ascending=False)

20. Get unigue values in a column:

 

| df['col'].uniqueO

 

| 2). Count unique values:

| dfl'col'] nuniqueO

 

 

| 22. Group by a column:

| df.groupbyCcol').meanQ)

| 23. Reset the index:

| df.reset_index(drop=True, inplace=True)

| 24. Set a column as index:

df.set_indexCcol', inplace=True)

| 25S. Concatenate DataFrames:

 

| pd.concat(ldfl, df2])

| 26. Merge DataFrames:

 

| pd.merge(dfl, df2, on='key')

 

| 27. Get column data types:

| df.dtypes

 

 

| 28. Change data type of a column:

| df{col'] = df€col'].astypeCfoat')

| 29. Apply a function to a column:

| df{'col'] = dflcol'].applyClambda x: x * 2)

| 30. Apply a function to rows:

df.applyClambda row: row.sumQ), axis=1)

| 3). Get the index of a DataFrame:

 

df.index

32. Get column names:

 

| df.columns

 

| 33. Transpose the DataFrame:

| df.T

 

 

| 34, Drop duplicates:

| df.drop_duplicates(inplace=True)

| 3S. Check if a column has duplicates:

| df.duplicatedQ) anyO

| 36. Pivot a DataFrame:

| df.pivotCindex='coll’, columns='col2', values='col3')

| 37, Melt a DataFrame:

 

| df.meltCid_vars=[coll'], value_vars=[col2'])

33. Create a crosstab:

 

| pd.crosstab(df[coll'], df{'col2'])

 

39, Calculate cumulative sum:

| dfl'col'].cumsumO

 

 

| 40. Calculate cumulative product:

| df{'col'].cumprodQ)

| 41. Get rolling mean:

| df['col'].rolling(3).meanO

| 42. Get column max value:

dfl'col'].maxO

| 43. Get column min value:

 

| dfl'col']minO

44. Get column mean:

 

| df['col']meanO

 

4S. Get column median:

| dfl'col'].medianO

 

 

| 96, Get column standard deviation:

| af{‘col'].stdO

47. Count non-N& values in a column:

| dfl'col'].countO

| 48. Drop rows with specific condition:

| af = dfldf{‘col'] != 0]

| 49. Sample n rows:

 

| df.sample(S)

| S50. Generate random DataFrame:

 

| pd.DataFrame(np.random.rand(3, 3))

 

| $1. Calculate correlation:

| df.corrO

 

 

| §2. Calculate covariance:

| df.covO

| 53. Add prefix to column names:

| df.add_prefixCprefix_')

| Sq. Add suffix to column names:

df.add_suffixC _suffix')

SS. Get row with maximum value in column:

 

| dfloclafl col'].idxmaxQ]

S56. Get row with minimum value in column:

 

| df.locldfl'col'].idxminO]

 

| S57. Create a DataFrame from a list:

| pd.DataFrame(lI, 2, 3], columns=[col'])

 

 

| 58. Filter rows by multiple conditions:

| dflCdfl'coll'] > 0) & Cdff'col2'] < 10)]

| 59. Create a datetime column:

| df[{‘date'] = pd.to_datetime(df[date'])

| 60. Extract year from datetime:

| df['year'] = df[{date'].dt.year

| 6]. Extract month from datetime:

 

df['month'] = dfUdate'].dt.month

| 62. Extract day from datetime:

 

| df{day'] = dfldate'].dt.day

 

| 63. Get the difference between dates:

| df{'days_diff] = (df['date2'] - df[datel']).dt.days

 

 

| 64. Check for missing data:

| df.isnaO

6S. Replace missing values:

| df['col'].replace(np.nan, 0, inplace=True)

| 66. Get data types of all columns:

df.dtypes

| 67. Calculate column-wise sum:

 

| df.sum Caxis=0)

68. Calculate row-wise sum:

 

| df.sum(Caxis=I)

 

69, Read JSON file:

| df = pd.read_jsonCfile,json')

 

 

| 70. Write JSON fle:

| df.to_jsonCoutput,json')

| 71, Append a new row:

| df = df.append(€ coll’: 1, 'col2': 2$, ignore_index=True)

| 72. Extract text from a string column:

| df['new_col'] = dfl'col'].str.extract('(\d+)')

| 73. Check for string pattern:

 

| afl col'].str.containsCpattern')

74, Replace strings in a column:

 

| dfl'col'] = df{col'].strreplaceCold’, ‘new')

 

| 7S. Strip whitespace from strings:

| df{col'] = dflcol'].str.stripO

 

 

| 76. Capitalize strings:

| df{col'] = df{col'].str.capitalizeQ)

77. Lowercase strings:

| dfl'col'] = dflcol'].str.lowerO

| 78. Uppercase strings:

df[‘col'] = df[col'].str.upperO

| 79. Convert column to category:

 

| df€col'] = dfl'col'].astypeCcategory')

30. Rename index:

 

df.rename_axisCindex_name’, inplace=True)
?

 

| 8). Explode a list column:

| df.explodeCcol')

 

 

| 82. Check memory usage:

| df.memory_usage(deep=True)

| 33. Get column value counts:

| dfl'col'].value_countsO

| 84, Select rows by index range:

| df.ilocl2:S]

| 8S. Select specific cells:

 

| df.atl0, ‘col']

36. Convert column to numeric:

 

pd.to_numeric(df[col'], errors='coerce')

| 87. Create a DataFrame of random integers:

 

| pd.DataFrame(np.random.randint(0, 100, size=(S, S)),
| columns=listCABCDE'))

 

 

| 38. Resample time-series data:

| df.resampleCM').meanQ

| 89. Perform string split:

| df['col'].str.splitC,)

| 90. Filter DataFrame by regex:

dfldf{'col'].str.contains(r\d+')]

| 91. Create a range of dates:

 

| pd.date_range(start='2023-0I-01, periods=10, freq='D')

| 92. Get the shape of the DataFrame:

 

| df. shape

 

| 93. Filter DataFrame by index values:

| df.locldf.index > S]

 

 

| 94, Drop a row by index:

| df.dropCindex=3, inplace=True)

| 95. Rename DataFrame index:

| df.index = ['rowl', 'row2']

96. Filter numeric columns:

| df.select_dtypesCinclude='number')

| 97, Filter categorical columns:

 

| df.select_dtypes(include='category')

| 98. Convert DataFrame to NumPy array:

 

| df.to_numpyO

 

| 99. Create a Multilndex DataFrame:

| pd.MultilIndex.from_tuples([CA’, I), CB’, 2)))

 

 

| 100. Plot a DataFrame: python df.plot(kind='line’)

The most important points about Pandas, covering various
concepts and operations:

|, Pandas Library: Pandas is a powerful open-source library
for data manipulation and analysis in Python, built on top of
NumPy.

2. Series: A one-dimensional array-like object in Pandas that
can hold any data type Cintegers, strings, floats, etc.).

| 3. DataFrame: A two-dimensional, size-mutable, and
| potentially heterogeneous tabular data structure with labeled
| axes Crows and columns).

4. Creating DataFrames: DataFrames can be created from
dictionaries, lists, NumPy arrays, and external data sources

 

 

Clike CSV or SQL).

S. Indexing: DataFrames and Series can be indexed using
labels or integers for both rows and columns.

| 6, Selecting Columns: You can select columns from a
DataFrame using df['column_name'] or df.column_name.

| 7. Selecting Rows: Rows can be selected using iloc Cby
| integer location) or loc (by label).

| 8. DataFrame Shape: The shape of a DataFrame can be
| accessed using the .shape attribute, returning the number of
rows and columns.

| 9, Accessing Data Types: Data types of columns can be
accessed using df.dtypes.

| 10. Handling Missing Data: Pandas provides methods like
| isnaQ, .fillvaQ, and .dropnaQ) to detect and handle missing
data.

| Il, Renaming Columns: Columns can be renamed using the

 

| srenameQ) method.

| 12. Filtering Data: Use boolean indexing or conditions to filter

 

 

| data (eg., dfldf['column’] > 10]).

13, Sorting: Sorting data can be done by using
| df.sort_valuesO and df.sort_indexQO.

| 19. Aggregation: Grouping data for aggregation can be done
| using df.groupbyQ for operations like sum, mean, count, etc.

IS. Descriptive Statistics: Pandas provides df.describeQ) to
| generate summary statistics like count, mean, std, min, and
max.

| 16. Handling Duplicates: Use .drop_duplicatesC) to remove
| duplicate rows based on specific columns.

| 17, Merging DataFrames: Combine multiple DataFrames using
pd.mergeQ) or df.mergeC) based on a common column.

| 13. Concatenation: You can concatenate DataFrames
vertically or horizontally using pd.concatQ..

 

 

| 19, Pivot Tables: Pivot data using df.pivotQ or
|| df pivot_tableQ to restructure the DataFrame for analysis.

| 20. Reshaping: Pandas provides meltQ) and stackO functions
| to reshape the data for better manipulation.

| 21, Datetime Handling: Pandas has powerful tools for working

| with time-series data, using pd.to_datetimeQ to convert
| strings to dates.

| 22. Time Resampling: Resample time-series data for
| different frequencies (e.g., df.resample(M').meanQ) for
| monthly data).

| 23. String Methods: Pandas has a suite of string
| manipulation methods (.str) for operations like .splitQ,
| replaceQ), and .lowerQ.

24, Apply Function: The .apply) method allows you to apply
| a function along a DataFrame or Series axis Crows or
| columns).

 

| 25. Vectorization: Pandas operations are highly optimized for
vectorized operations, making them faster than iterating over
rows,

 

 

| 26. Multilndex: Pandas supports hierarchical indexing,
| allowing for multi-level row and column indexing with
|| pd.Multilndex.

| 27. Missing Data Imputation: Use methods like .fillnaQ or

interpolateQ) to replace missing values with specific values
| or estimates.

| 23. Dropping Columns/Rows: Columns or rows can be
| dropped using drop) by specifying axis=0 Crows) or axis=!
| Columns).

| 29, Sorting by Multiple Columns: You can sort DataFrame by
| multiple columns using df.sort_values([coll’, ‘col2']).

| 30. Efficient Memory Usage: Use df.memory_usageQ) to
| monitor memory usage, and astype() to optimize data types
| for better performance.

| 3). Applymap: The .applymapO method allows applying a

 

 

| function element-wise to the entire DataFrame.

32. Column-Wise Operations: Operations like sum, mean,
min, max can be done column-wise using the .sumQ,
mean) functions, etc.

33. Row-Wise Operations: You can perform operations row-
wise by specifying axis=I in functions like sum(axis=1).

34. Indexing with Conditions: You can filter data by creating
conditional expressions directly in DataFrame indexing (e.g.,

| afldf{col'] > SI).

| 3S. Window Functions: Pandas offers moving window
statistics such as rolling mean using .rollingQ.

| 36. DataFrame to NumPy: You can convert a DataFrame or
Series to a NumPy array using .to_numpyQ.

| 37. Handling Categorical Data: Pandas supports categorical
| data types, which help reduce memory usage and improve
| performance with pd.Categorical.

| 38. Using Apply for Row Operations: The .applyO function

 

 

can be used to apply a function to each row for row-wise
operations.

| 39, DataFrame Indexing: You can access and manipulate the
index of a DataFrame directly using df.index.

40. Column Selection by Data Type: Select columns by their
| data type using df.select_dtypesCinclude='Hoat).

| 41. Using Loc for Label-based Indexing: The Jocl] method
| allows selecting rows and columns by their labels.

| 42. Using lloc for Integer Position-based Indexing: The .ilocl]
| method is used for selecting rows and columns by integer
|| positions.

| 43. Saving to Excel: You can save DataFrames to Excel files
using .to_excelQ).

| 44. Reading Excel Files: Pandas allows reading Excel files
| with pd.read_excel().

| 4S. Handling JSON: Use pd.read_jsonQ to read JSON data
and df.to_jsonO) to save data in JSON format.

 

| 46. Handling CSV: Use pd.read_csvQ) for reading CSV files
and df.to_csvC) for saving DataFrames to CSV format.

 

 

| 47. Filter DataFrame Columns: Select columns based on data
|| type or condition using df.select_dtypesQ.

| 48. Copying Data: When making a copy of a DataFrame, use

| copy) to avoid modifying the original DataFrame.

| 99. Broadcasting: You can perform operations like arithmetic
or applying functions directly to columns or rows without
| loops, leveraging Pandas broadcasting.

| 50. Pivoting and Unstacking: Use df.pivotO or unstackO to
| reorganize your DataFrame for better representation or
summarization of the data.

| History of Pandas :
| The history of Pandas traces its development from the need
for a powertul, flexible tool for data manipulation and

analysis in Python. Here's an overview of its key milestones:

1, Origin and Initial Development (2003)

 

 

| Creator: Pandas was created by Wes McKinney, a former
| employee of AQR Capital Management.

|| Problem: While working as a quantitative analyst, Wes

| McKinney needed a flexible tool for working with time-series
| data and financial datasets, which were difficult to manage

| using existing tools like NumPy or R.

| Inspiration: McKinney was inspired by tools such as R and
| Matlab which provided rich data manipulation functionality.

He aimed to create something similar for Python, a language
| that was gaining popularity for scientific computing.

| Early Development: The first version of Pandas was developed
| in 2008 as an internal tool for handling financial data at
AQR.

| 2. Release to the Public (2009)

| Open Source: Wes McKinney released Pandas to the public in
| 2009 under the BSD open-source license. This allowed other
| developers to contribute and enhance the tool.

Initial Features: The initial versions of Pandas included
| support for data structures like Series (for one-dimensional
| data) and DataFrame (for two-dimensional data). These
| structures were designed to make it easier to work with
labeled data, which was a challenge in many existing Python

 

 

| libraries at the time.

| 3. Growth and Adoption (2010-2013)

| Increased Popularity: As the demand for data analysis and

| manipulation tools in Python grew, Pandas quickly gained

| adoption in both the academic and business worlds. Its

| ability to handle missing data, perform time-series
operations, and interface with various data sources (CSV,

| Excel, SQL, etc.) made it a go-to library for data scientists.

Key Contributions: In these early years, various features were
| added, including improved time series support, better 1/0

| capabilities, and more efficient methods for handling large

| datasets.

Community Contributions: The open-source nature of Pandas
| allowed the community to contribute code, fix bugs, and

| suggest improvements. Many new features were added by

| contributors from the data science and machine learning
communities.

4. Continued Enhancement and Performance Improvements
(2014-2017)

| Performance Focus: As Pandas grew, performance became a
| key focus. The library introduced more efficient ways to

| handle large datasets and optimized internal algorithms for
better memory usage and speed.

 

 

| Enhanced Compatibility: Over this period, support for
| different file formats (like Parquet and HDFS) was added,
|| making it easier to work with big data.

Pandas in Jupyter: With the rise of Jupyter Notebooks

(formerly Python notebooks), Pandas became increasingly

| popular as a tool for exploratory data analysis in an

|| interactive environment. The ability to view DataFrames as
tables within Jupyter made data manipulation and

| visualization easier.

| S. Modern Pandas (2013-Present)
| Version 1.0 (2020): Pandas 1.0 was released in 2020,
marking a significant milestone with many new features, bug

fixes, and improved performance. The 1.0 release included:

| New data types and extension arrays (e.g., support for
| nullable integers and Boolean data types).

Enhanced support for timezones in datetime operations.
Improvements to GroupBy and merge operations.

Ongoing Improvements: The Pandas team and contributors
continue to add new features, address bugs, and enhance

| performance. Notable features include:

DataFrame.queryQ): Allowing users to query DataFrames

 

 

using a string expression.
Improved pd.mergeQ: Making join operations more efficient.
Performance enhancements: With each release, Pandas

continues to optimize its internal implementation for
handling larger datasets with lower memory overhead.

6. Integration with Modern Data Science and Machine

| Learning Workfows

| Ecosystem Integration: Pandas became an essential part of

| the Python data science stack, alongside libraries like
NumPy, SciPy, matplotlib, Seaborn, scikit-learn, and

| TensorFlow. It is often used for data wrangling and

| preprocessing before analysis or feeding data into machine

| learning models.

Collaboration with PyArrow and Dask: In recent years,

| Pandas has also integrated well with libraries such as
PyArrow Cfor handling Apache Arrow data structures) and
| Dask Cfor parallelizing operations on larger-than-memory

| datasets), allowing it to scale with big data.

7. Pandas in the Future

Better Support for Big Data: Although Pandas is extremely

 

 

powerful, its memory usage has always been a limitation

| when dealing with very large datasets. The introduction of

| Dask DataFrame and Modin as distributed alternatives has

| helped scale operations for big data, while Pandas continues
| to work on memory optimizations.

| Enhanced API and Features: Future versions of Pandas will

| likely continue to improve the library's performance, introduce
| new functionalities Clike better support for category types
and new 1/0 capabilities), and further integrate with other

| popular tools in the Python data ecosystem.

Key Contributions and Evolutionary Impact

Tool for Data Science: Pandas has become the cornerstone of

| data science and is a required tool for anyone working with
data in Python. Its ease of use, flexibility, and powerful data

| manipulation capabilities have made it widely adopted by

| data analysts, data scientists, and researchers.

Influence on Other Libraries: Many libraries in the Python

| data ecosystem (like Koalas, Dask, and Modin) have drawn
| inspiration from Pandas for their API design, ensuring that
| its features are replicated and extended for distributed
computing or bigger datasets.

| Pandas has gone from an internal tool for financial data

| analysis to one of the most important libraries in the Python
| ecosystem for data manipulation and analysis. Its
development is ongoing, and it continues to evolve with the

 

 

needs of the data science community.

| Advantages of Pandas:
1, Easy to Use and Intuitive:

| Pandas provides simple, easy-to-understand data structures

| like DataFrame and Series, making it easy to load,
manipulate, and analyze data. The syntax is intuitive, and its

| learning curve is relatively shallow for those familiar with

| Python.

| 2. Data Cleaning and Preprocessing:

| It has powerful tools for data cleaning, handling missing
| data, duplicate removal, and filtering data. Operations like
| fillnaQ, dropnaQ, drop_duplicatesO), and replaceO are

| highly efficient and intuitive.

| 3, Flexible Data Structures:

| Pandas’ primary data structures, Series (ID) and DataFrame
| (2D), are flexible and capable of holding a wide range of

| data types Cintegers, strings, dates, etc.). This makes it very
| versatile for data wrangling.

 

| 4. Powerful Data Aggregation:

 

 

| Pandas excels at aggregating and summarizing data through
| methods like groupbyQ, pivot_tableQ, and aggQ. It allows
| easy manipulation of large datasets by grouping,

| transforming, and applying functions.

| S. Efficient 1/0 Handling:

| Pandas provides fast and efficient methods to read and write
| data from/to a wide variety of formats, including CSV, Excel,
| SQL databases, JSON, Parquet, and HDFS, among others.

| 6. Time Series Handling:

| One of the standout features of Pandas is its support for

| time-series data. It offers robust features for resampling,

| shifting, windowing, and working with time zones, making it
| ideal for applications like financial analysis.

7, Advanced Indexing and Selection:

 

 

Pandas offers powerful, flexible indexing and selection
| capabilities, such as locl], ilocl], atl], iatl], allowing easy
| access and manipulation of data based on labels, integer
| positions, and conditional filters.

| 8. Integration with Other Libraries:

| Pandas integrates seamlessly with other libraries in the
| Python ecosystem, like NumPy, Matplotlib, Seaborn, scikit-

and TensorFlow, providing a comprehensive workflow for data
analysis, visualization, and machine learning.

9, Large Community and Documentation:

Pandas has an extensive community and rich documentation,
with many tutorials, guides, and resources available for
learning. The large user base ensures that any issues or bugs
can be guickly addressed.

10. Compatibility with Python Ecosystem:

| Being built on top of NumPy, Pandas provides seamless
compatibility with numerical and scientific computation tools.
It also works well in the broader Python data science stack.

 

 

 

| Disadvantages of Pandas:

1, Memory Consumption:

Pandas can be memory-intensive, particularly when working
with large datasets. It loads the entire dataset into memory,
which can lead to out-of-memory errors when dealing with

| very large datasets that don’t fit into the available RAM.

| 2. Performance with Large Datasets:

While efficient for small to medium-sized datasets, Pandas

| can struggle with very large datasets, especially those that

|| exceed memory capacity. Operations on huge DataFrames can
| be slow, and multi-core or distributed processing is not

| natively supported (though libraries like Dask and Modin can

| help).

3. Complexity with Multi-Indexing:

 

 

Multi-indexing Chaving more than one index level) is a

| powertul feature but can become complex and difficult to

| manage when trying to perform certain operations or
transformations, leading to confusion and bugs in large data
| manipulation tasks.

4. Lack of Built-in Parallelism:

Pandas doesv’t have built-in support for parallelism or multi-
| threading. For parallel data processing, users need to use

| additional tools like Dask, Joblib, or multiprocessing, which

| complicates the workflow for large-scale data analysis.

| 5. Not Designed for Distributed Systems:

Unlike libraries such as Dask or Spark, which are specifically
| designed for distributed systems and can handle datasets

| that do not fit in memory, Pandas is meant for single-

| machine use. It reguires all data to fit into the machine's

| memory.

| 6. Limited Support for Complex Data Types:

 

 

While Pandas excels with structured data, it does not handle
| more complex or nested data types like graphs or geospatial
| data as efficiently as specialized libraries such as NetworkX
| or GeoPandas.

| 7. Slow for Certain Operations:

| While Pandas is fast for many tasks, operations like merging
| and joining large DataFrames can be slow, especially when

the datasets are large and require complex joins. This issue is
| particularly evident when merging on non-unigue keys.

8. Difficult to Debug for Large Operations:

| Because of its implicit and chained operations, debugging

| complex Pandas code, especially with large datasets, can be
tricky. Errors can often appear as a result of operations on
| multiple chained methods, making it harder to pinpoint

| where the issue lies.

| 9. Handling Sparse Data:

| While Pandas does support sparse data through special data
structures, it is not as efficient in handling sparse matrices

 

 

| as SciPy, which is specifically designed for sparse data.

10. Inconsistent Behavior with Certain Data Types:

Certain operations may behave inconsistently when applied
| to different data types. For example, handling string data,
| date types, and categorical data might require additional
effort to ensure smooth processing, and not all edge cases
| are well-documented.

| Pandas is an incredibly powerful and widely used library for

| data manipulation and analysis in Python. While it provides a
wealth of features and excellent functionality for most data
| science tasks, its limitations with memory, performance on

| very large datasets, and lack of built-in parallelism and

| distribution support are key drawbacks. Users working with

| larger datasets or needing high-performance computing may
| need to look into additional tools like Dask, Modin, or

| PySpark to overcome these limitations.

| S Use Cases of Pandas:

|, Data Cleaning and Preprocessing:

Scenario: You have a dataset with missing values, duplicate
entries, and inconsistent formats.

 

 

Pandas Solution: Pandas provides tools like fillmaQ), dropnaQ,
| and drop_duplicatesC) for cleaning and preprocessing data.

| You can also use replaceQ to handle outliers or incorrect
values and astypeQ to convert data types, ensuring that the
| dataset is ready for analysis.

Example:

| import pandas as pd

df = pd.read_csvCdata.csv')

| df.dropnaCinplace=True) # Remove rows with missing values
| df€'column_name'] = dff' column_name’].replaceCold_value’,
| 'new_value'!) # Replace values

| 2. Data Aggregation and Grouping:

| Scenario: You want to summarize a dataset by grouping it by
| a specific column (e.g., category) and calculating statistics
such as mean, sum, or count.

| Pandas Solution: The groupbyO method in Pandas allows you
| to split the data into groups based on a column and then
apply aggregation functions like sum, meanQ), countQ, or
| custom aggregation.

| Example:

 

 

| df = pd.read_csvCsales_data.csv')

| grouped = df.groupbyCregion').agg(f'sales': ‘sum’, ‘profits’:
| 'mean'})

‘| print grouped)

3. Time Series Analysis:

| Scenario: You have time-series data, such as daily stock
| prices, and you want to resample the data to find monthly

| or yearly trends.

| Pandas Solution: Pandas has built-in support for time series
| operations like resampling, shifting, and rolling windows. You
| can easily convert date columns to datetime format and

| perform operations like resampleQ), shiftQ, and rollingO to
| analyze trends over time.

| Example:

| af = pd.read_csvCstock_data.csv', parse_dates=[date'])
| df.set_index(Cdate’, inplace=True)

| monthly_data = df.resampleC(M').meanQ) # Resample to
monthly data

print(monthly_data)

4. Merging and Joining Datasets:

 

 

| Scenario: You have two datasets (e.g., customer information
| and order history) and need to combine them based on a
|| common key (e.g., customer ID).

| Pandas Solution: Pandas provides efficient merging functions
| like mergeQ) and joinQ to combine datasets based on

| common columns. This enables you to link data from

| different sources easily.

| Example:

| customer_df = pd.read_csvCcustomers.csv')

| orders_df = pd.read_csvCorders.csv')

| merged_df = pd.merge(customer_df, orders_df,
| on='customer_iad’, how='inner')

| print(merged_df)

| 5. Data Visualization Preparation:

| Scenario; You need to prepare your data for visualization,
| such as calculating averages, totals, or creating new features
| before plotting charts.

| Pandas Solution: You can use Pandas to manipulate and

| aggregate data, creating summary statistics or new derived
| features, which can then be visualized using libraries like

| Matplotlib or Seaborn,

 

| Example:

 

 

import matplotlib.pyplot as plt
| df= pd.read_csvCsales_data.csv')
| sales_by_category = df.groupbyCcategory') ['sales'].sumO
| sales_by_category.plot(kind='bar')
| plt.showQ)

Each of these use cases demonstrates how Pandas can help
| streamline and optimize data processing, analysis, and

| preparation for further tasks such as reporting or machine

| learning.

| 50 top Pandas interview questions that are commonly asked:
| Basic Questions:

1, What is Pandas, and why is it used in data analysis?

2. What are the main data structures in Pandas?

 

3. How do you create a DataFrame in Pandas?

4. What is the difference between a Pandas Series and a

 

 

DataFrame?
| S. How do you import a CSV file into a Pandas DataFrame?

6. Explain the concept of indexing in Pandas.

7. How do you access specific rows or columns in a
DataFrame?

| 8. What is the purpose of the locl] and ilocl] indexers in
| Pandas?

| 9. How do you filter data in a Pandas DataFrame based on
| certain conditions?

10. How can you check for missing values in a DataFrame?

| Intermediate Questions:

| Il. How do you handle missing data in Pandas?

 

| 12, What is the purpose of the dropnaQ) and fillnaQ)
functions?

 

| 13. How can you change the data type of a column in a
DataFrame?

 

 

| 14, What is the purpose of the applyO function in Pandas?

| IS. How do you rename columns in a Pandas DataFrame?
| 16. What is a Multilndex in Pandas?

17, How can you sort a DataFrame based on one or more
columns?

| 13. Explain the difference between mergeQ, joinQ, and
| concatC) in Pandas.

| 19, What is the purpose of the groupbyQ) function in
| Pandas?

| 20. What is the difference between aggQ and applyO?

 

| Advanced Questions:

 

| 21. How do you handle categorical data in Pandas?

 

 

| 22. Explain the pivot_tableQ) function in Pandas.

23. How can you handle duplicate rows in a DataFrame?

| 24. What is the difference between pivot) and meltQ in
Pandas?

| 25. Explain how to merge multiple DataFrames on different
columns.

| 26. What is the purpose of the shiftQ function in Pandas?
27. How can you work with time-series data in Pandas?

23. What is resampling, and how is it done in Pandas?

 

29, How do you convert a string column to a datetime
column in Pandas?

 

30. How can you find the correlation between two columns
| in a Pandas DataFrame?

 

 

Data Transformation Questions:

3). What is the difference between mapQ and applyO in
Pandas?

| 32. Explain how to use the transform() function in Pandas.

33. How can you combine two or more columns into a single
column in Pandas?

| 34. What is vectorized operation, and how is it used in
Pandas?

3S. How can you create a new column based on conditions
in Pandas?

 

36. Explain the concept of "broadcasting" in Pandas.

37. How can you use Pandas to deal with outliers in your

 

data?

38. How do you work with missing data when performing

 

 

statistical operations in Pandas?

39, How can you filter out specific rows from a DataFrame
| based on string values?

40. How do you handle infinite values in Pandas?
Performance and Optimization Questions:
4I. How can you improve the performance of Pandas

| operations on large datasets?

|| 92. What is the purpose of the inplace=True parameter in
| many Pandas functions?

43. How can you handle large datasets that dow’t fit in

 

memory in Pandas?

44, What are some memory-efficient ways to work with

 

 

large datasets in Pandas?

I 4S. What is the difference between Pandas and Dask when
working with large data?

Time Series and Date/Time Questions:

46. How can you extract the year, month, and day from a
datetime column in Pandas?

47. How do you resample time-series data in Pandas?

48. What are time-shifts in Pandas, and how are they used?

49. How do you handle time zone conversions in Pandas?

50. How do you calculate rolling averages or moving windows
in time-series data?

 

Basic Questions:

1, What is Pandas, and why is it used in data analysis?
Pandas is a Python library used for data manipulation and

 

 

analysis. It provides data structures like Series and
DataFrame for efficiently handling and analyzing structured
data.

2. What are the main data structures in Pandas?
Pandas has two main data structures: Series (ID labeled

| array) and DataFrame (2D labeled data structure).

| 3. How do you create a DataFrame in Pandas?
You can create a DataFrame using a dictionary, list of
dictionaries, or from other data formats like CSV, Excel, or

| SQL databases.
| Example:

| import pandas as pd
| df= pd.DataFrame(EA': LI, 2], 'B': [3, 9] 9)

| G. What is the difference between a Pandas Series and a
DataFrame?

| A Series is a one-dimensional labeled array, while a

| DataFrame is a two-dimensional labeled data structure with
| rows and columns.

 

| S. How do you import a CSV file into a Pandas DataFrame?
| Use the read_csvQ function.
Example:

 

 

| df = pd.read_csvCflle.csv')

6. Explain the concept of indexing in Pandas.
Indexing allows accessing data in rows and columns using
| labels or integer-based positions.

7. How do you access specific rows or columns in a
DataFrame?

| Use column names for accessing columns, and locl] or ilocl]
| for accessing rows.

| Example:

| dff{'column_name'] # Access column

| df.locl0] # Access row by label
| dfiloclO] # Access row by position

| 8. What is the purpose of the locl] and ilocl] indexers in
| Pandas?

locl]: Label-based indexing.

| ilocl]: Integer-based indexing.

 

| 9. How do you filter data in a Pandas DataFrame based on
| certain conditions?
Use boolean indexing.

 

 

| Example:

| df_filtered = dflaf{column'] > 10]

| 10. How can you check for missing values in a DataFrame?
| Use the isnaO or isnullO functions.

| Example:

| df.isnaQ) .sumO

Intermediate Questions:

| I, How do you handle missing data in Pandas?
| Use fillnaQ to fill missing values and dropnaQ) to remove
them.

| 12. What is the purpose of the dropnaQ) and fillnaOC
| functions?

 

dropnaQ): Removes rows or columns with missing data.

 

| fillnaQ: Replaces missing data with a specified value or
| method.

 

 

| 13, How can you change the data type of a column in a
DataFrame?
| Use the astypeQ function.

Example:

| df{'column'] = df['column'].astypeCint')

14, What is the purpose of the applyO function in Pandas?
It applies a function to each element, row, or column of a
DataFrame or Series.

IS. How do you rename columns in a Pandas DataFrame?
Use the rename() function or directly modify the columns
| attribute.
|| Example:

df.rename(columns=fold_name': 'new_name’$, inplace=True)

 

16. What is a Multilndex in Pandas?
| A Maltilndex is a hierarchical index that allows multiple
levels of indexing in rows or columns.

 

 

17, How can you sort a DataFrame based on one or more
| columns?

| Use the sort_valuesO function.

Example:

| df.sort_values(by='column', ascending=True, inplace=True)

| 13. Explain the difference between mergeQ), joinQ), and
| concatQ) in Pandas.

| merge(): Combines DataFrames based on keys.

| join): Combines DataFrames based on the index.

| concat(); Combines DataFrames along rows or columns.
19, What is the purpose of the groupbyQ) function in

| Pandas?

| It is used for grouping data based on column values and
| applying aggregate functions.

 

| 20. What is the difference between aggQ and applyC)?

 

 

| aggQ); Used for aggregation operations like sum, mean.

I applyO: Used for custom functions applied to rows/columns.

| Advanced Questions:

| 21, How do you handle categorical data in Pandas?
| Use the astypeCcategory') method or pd.get_dummies() for
| one-hot encoding.

| 22. Explain the pivot_tableC) function in Pandas.
It is used for summarizing data with an aggregation function
| and reshaping the DataFrame.

23. How can you handle duplicate rows in a DataFrame?
| Use drop_duplicatesQ).
| Example:

 

| df.drop_duplicates(Cinplace=True)

| 24, What is the difference between pivot©) and meltQ in

 

 

| Pandas?

|| pivotO: Reshapes data into a wider format.

| melt(): Reshapes data into a longer format.

| 25. Explain how to merge multiple DataFrames on different

| columns.

| Use the mergeO function with the on parameter for multiple
| column names.

| Example:

| pdmergeCdfl, df2, on=[coll’, 'col2'])

| 26. What is the purpose of the shiftC) function in Pandas?
| Shifts data by a specified number of periods along an axis.

27. How can you work with time-series data in Pandas?
| Use pd.to_datetimeQ for conversion and various time-series
| functions like resampleQ).

 

| 28. What is resampling, and how is it done in Pandas?
| Resampling is changing the frequency of time-series data
| using resampleQ).

 

 

| 29. How do you convert a string column to a datetime
| column in Pandas?

| Use the pd.to_datetimeQ) function.

| Example:

| df{date'] = pd.to_datetime(df[date'])
| 30. How can you find the correlation between two columns
| in a Pandas DataFrame?

| Use the corrO function.
| Example:

| dfl'coll'].corrCdf['col2'})

Data Transformation Questions:

| 3). What is the difference between mapQ and applyO in
| Pandas?

 

mapQ): Element-wise operations on Series.

 

| applyQ): Works on rows/columns of DataFrame.

| 32, Explain how to use the transformQ function in Pandas.

 

 

transformQ applies a function element-wise and maintains
the DataFrame’s shape.

| 33. How can you combine two or more columns into a single
| column in Pandas?

| Use string concatenation or the + operator.

| Example:

| df['new_col'] = df{coll'] + '' + dfl'col2']

| 34, What is vectorized operation, and how is it used in
| Pandas?

Operations applied to entire arrays for performance

| optimization.

| 35. How can you create a new column based on conditions
| in Pandas?

| Use the np.whereO or .applyO.

| Example:

 

| af{'new_col'] = np.whereCdf'col'] > 10, ‘High’, 'Low')

Amar Sharma

Al Engineer

Follow me on LinkedIn for more
informative content 7

---

# Part 10 — pandas feature engineering (full)

( 1. IMPORT |

E

va

a

ee es

a is og

_—

Python Data tare Made Easy!

 

import matplotlib.pyplot as plt
import numpy as np

= = 922 ees

 

ee

Soliant

 

 

J @ ele em)

 

 

 

 

 

 

 

plt.hist(data)
Waal]

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

  

Ee el

  

 

a

elena eet nee net en ee cee

 

BAR CHART
aed ve
i in
i 1
i x 7
ff. Vy lt. pie(values,
plt.scatter(x, y) 1 plt.bar(x, y) i P ee i aE
Vv Relationship Between 7 v Compare 7 Ve eee
Variables it eT Tg it Distribution
(0) 28-8,

 

~~ SS ee ee ee ee ee eee
——— ee

   

plt.plot(x, y1)
plt.plot(x, y2)

 

 

 

 

ee eee

—

Nee

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

  

 

  
 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

Distribution Ve lira Ua
Reese eee
sien plt.title("Sales Analysis") Re Ge SSC PDD wae
va ats 0 ae dha q Or aD MT ah Tatar) 4s
nae) Peer ae lie Oa Va Merle amar a (WaT TE >
es : or HEX code) 8. SUBPLOTS ; re,
YY Label plt.ylabel ("Revenue") ere ee a
= (rows, columns, position) Peas
Arm Legend plt.legend() — i an | ee oe a
Grid wee on bg a plt.savefig("plot.png", dpi=300) fe
eee eh ee ese sen CET) Sk beh lls pe
plt.ylim(@, 10@) eS FQ ae, ame aT Te)h j
'o' KS a) ‘x! a ‘Dp ee show()
\ Wismes markers with plot/scatter) CXS ae eee) 4
oa ( re MOST USED PIs -
FUNCTION PURPOSE = PURPOSE
plt.plot() Line Chart Pak plt.xlabel() X-axis Label x
plt. ery Scatter Plot Pe plt.ylabel() bar Sate 1 oy) Y
plt.bar() Bar Chart rire plt.title() Chart Title aT
plt.hist() Rael la lat | ' plt.legend() Legend a
plt.pie() an Oates & plt.grid() Grid Ht
plt.boxplot() Box Plot u a) a plt.figure() Figure Size ae
plt.fill_between() Area Chart cancel plt.savefig() aces lo)
oR aETU ooh Kops 0 beth Aelia il — “al iy plt.show() 7 Plot

 

Ce alas

¥ Use color, linestyle & marker for better visualization.
NNEC ome sae C1) 1 2 ele olla
¥ Save your plots in high resolution using dpi=300.

Use plt.tight_layout() to avoid overlapping.

 

 

 

 

 

 

 

 

 

 

 

Cas aes eee aes ees eee ee es ee os ee

MASTER VISUALS,

TELL BETTER STORIES WITH DATA!
Save this cheat sheet & follow for more
Python | SQL | Excel | Power BI

content!

 

Se

@. ED

A IN PYTHON
CHEAT SHEET

a

 

 

1. IMPORT LIBRARIES

import pandas as pd

import numpy as np

import matplotlib.pyplot as plt
import seaborn as sns

Smatplotlib inline

4. DATA TYPES & MISSING VALUES

df .dtypes
df .isnull().sum() # Missing values count

df.isnull().mean()*166 #& % Missing

df.notnull().sum() # Non-missing count

sns.heatmap(df.isnull(), cbar=-False)
plt.title('Missing Values Heatmap')

7. BIVARIATE ANALYSIS

Analysis

Numerical vs Numerical
(Scatter Plot)

Numerical vs Categorical
(Box Plot)

Categorical vs Categorical
(Count Plot)

Numerical (Correlation)

Pair Plot sns.pairplot(df)

9. MULTIVARIATE ANALYSIS

« Pair Plot
sns.pairplot(df, hue="target’)

* Heatmap (Correlation)

sns.heatmap(df.corr(numeric_only«True),

¢ 3D Scatter Plot
from mpl_toolkits.mplot3d import Axes3D

fig = plt.figure()
ax © fig.add_subplot(111, projections ‘3d')
ax.scatter(df[{*x'), df{‘y’], df{'z")})

12. TARGET ANALYSIS

« Target Distribution
sns.countplot(x="target’, data=df)

« Target vs Features

df = pd.read_csv('data.csv') iH
df.
df = pd.read_excel( 'data.xlsx") df
df = pd.read_sql(‘query', conn) df.
df = pd.read_json( ‘data. json’) df.
df.
df.
df.
df.

5. STATISTICAL SUMMARY

2. LOAD DATA

EXPLORE * ANALYZE « VISUALIZE « INSIGHT

3.

6. UNIVARIATE ANALYSIS

 

 

OVERVIEW OF DATA

head() # First 5 rows
tail() # Last 5 rows
sample(5) # Random 5 rows
shape # (rows, columns)
info() # Summary info
describe() # Statistical summary
columns # Column names
dtypes # Data types
memory_usage(deep=True)

Data Type Plots Seaborn/Matplotlib
df .describe() Histogram sns.histplot(df{"col*])
df .describe(includes’all*) Numerical
(Continuous) KDE Plot sns.kdeplot(df{‘col'])
Sf elect eyeerncltome: ad Box Plot sns.boxplot(y=df["col'])
describe()
Numerical tank?
ae asain; s(include=‘object'). (Discrete) Count Plot sns.countplot(x=df['col"])
describet) Count Plot sns.countplot(x=df['col"])
Categorical —_ df{‘col').value_counts().plot(

Code

sns.scatterplot(xe'coll', ye'col2", datasdf)

sns.boxplot(x="col_cat', y='col_num', datasdf)

sns.countplot(xe'coll’, huew’col2’, datardf)

df{["coll', ‘col2")).corr()

10.

# Box

kinde'pie', autopct="%1.1f%%")

8. CORRELATION ANALYSIS

# Correlation Matrix

corr « df.corr(numeric_only*True)

sns.heatmap(corr, annoteTrue, cmap*'coolwarm' )

plt.title( "Correlation Matrix’)

plt.show()

# Correlation with target

df.corr(numeric_only=True)[ ‘target’ ].sort_values(ascending-False)

OUTLIER DETECTION

Plot Method

sns.boxplot(yedf['col*})

# IQR

Method

Ql = df[*col’).quantile(@.25)
Q3 = df[‘col’).quantile(6.75)

IQR =
Lower
Upper

Q3 - qi
= Qi - 1.5*IQR
= Q3 + 1.S5*IQR

outliers = df[(df['col'} < Lower) | (df[{"col") > Upper))

sns.boxplot(x«'target', ye'feature', dataedf)

sns.violinplot(x«'target’, y="feature’, data-df)

+ Mean of Target by Category

4f .groupby( ‘category))[ ‘target’ ) mean). sort_values(ascending*False)

EDA WORKFLOW

Define the Problem
Load & Understand Data

Univariate Analysis

Bivariate / Multivariate Analysis
Feature Engineering

Draw Insights

Prepare for Modeling

O08000006

Clean Data (Missing, Duplicates, Outliers)

13. TIME SERIES EDA

« Line Plot
df. set_index( ‘date’ )[ "value" ).plot(figsizes(12,4))

« Moving Average
df{"HA_7") = df['value*).rolling(7).sean()

« Resample
df.resample('M').sum() # Monthly
-mean() # Monthly Mean

TIPS

Always check df.info() and df.describe() first.

Visualize data before and after cleaning.

Use correlation to remove redundant features.

Handle missing values before analysis.
Understand your target variable well.

Keep your plots simple and clear.

11. FEATURE ENGINEERING

« Create New Feature
df[{ ‘new feature’) = df[{'coll'] / df{‘col2"]

* Log Transformation
df[‘log_col’] = np.logip(df{'col'})

e Binning
df[{*bin_col’) = pd.cut(df[{‘col*], bins=4,
labels=["Low', ‘Med’, "Very High’])

* Date Features
df[{‘date’'}) «= pd.to_datetime(df[ date’ })
df[*year’] = df({‘date’).dt.year
df{‘month'] = df[{'date’).dt.month

14. USEFUL PLOTS QUICK REFERENCE

+ Line Plot df .plot(kind=' line’)

* Bar Plot df .plot(kind="bar')

+ Histogram df{‘'col').hist()

+ KDE Plot sns.kdeplot(df[‘col'])

+ Box Plot sns.boxplot(yedf['col'])

+ Violin Plot sns.violinplot(yedf['col"]})
+ Heatmap sns. heatmap(data)

+ Pair Plot sns.pairplot(df)

+ Count Plot sns.countplot(x=edf["col’])

IMPORTANT FUNCTIONS

* head(), tail() * unique()

* info(), describe() * sort_values()
¢ isnull(), notnull() * dropna()

+ value_counts() * fillna()

* groupby() * apply()

* corr() * map()

* nunique()

ee we ee ee ee ee eR eR RM em eM Om Om KM KE eM RP HP em ee em ee em ee em em em em em em em em em em em ee em em ee em ee em em em em ee ee ee em em ew ee em ee em em em em em wm wm ewe ee

FEATURE ENGINEERING
— CHEAT SHEET —

 

 

machine learning models.

1. WHY IS IT IMPORTANT?

v Improves model accuracy

Vv Reduces overfitting

VY Makes model faster to train

v¥ Helps algorithms understand data better

¥ Sometimes more important than the algorithm itself

WHAT IS FEATURE ENGINEERING?

Feature Engineering is the process of using domain knowledge and data to create,

transform or select features (variables) that improve the performance of

2. TYPES OF FEATURES

e Numerical Features — Continuous or Discrete values

¢ Categorical Features — Nominal or Ordinal values

¢ Binary Features — 0/1 values
* Date/Time Features — Timestamp, Date, Time
¢ Text Features — Text data / NLP

3. COMMON FEATURE ENGINEERING TECHNIQUES

Technique
>} Missing Value
i 7} Handling
Encoding
CAT Categorical
Variables

Feature Scaling

Creating New

HR Ff

Features

Binning
os Date/Time
3333] Features

Description

Handle missing or
NaN values

Convert categorical
data into numerical
format

Scale numerical
features to a
similar range

Create new features
from existing ones

Convert continuous
variable into bins

Extract useful
information from
dates

Combine two or more

.

Example

Drop rows/columns

Impute with mean/
median/mode

One-Hot Encoding
Label Encoding

Standardization (Z-score)
Normalization (0-1)

Arithmetic operations
Ratios, differences,
combinations

Equal width
Equal frequency

Year, Month, Day
Day of week, Week
of year, etc.

df .dropna()
df[(‘col'].fillna(df[‘col'].mean())

e Interaction Features — Combination of features

Python Code (Pandas/NumPy)

pd.get_dummies(df, columns=[‘col'))

from sklearn.preprocessing import
LabelEncoder

le = LabelEncoder()
df({‘'col') = le. fit_transform(df['col'])

from sklearn.preprocensing import

StandardScaler, MinMaxScaler

StandardScaler().fit_transform(df)
MinMaxScaler().fit_transform(df)

df(*total’'] = df{‘a‘) + df[{'b']
df{‘ratio'] = df[{'a’]) / (df["b'] + 1)

pd.cut(df['age’'], bins=(8,18,35,68,100),
labelse['child’, ‘young’, ‘adult', 'senior'])

df[{‘date’'] = pd.to_datetime(df[ ‘date’ ])
df(‘year']) = df['date’).dt.year
df(‘'month'] «= df['date').dt.month
df(‘dayofweek') = df['date']).dt.dayofweek

~ Interaction * Multiplication
> F features to capture 3 df{‘interaction']) = df{'a']) * df[‘'b']
eatures : i * Grouping
interactions
Qi = df['col']).quantile(@.25)
ee Outlier Detect and handle * Capping (IQR method) Q3 = df[{"col").quantile(@. 75)
oe" Handling outliers * Remove outliers a 2

df = df[((df{'col’') >= Q1-1.5*IQR) &
(df['col') <= Q3+1.5*IQR))

4. FEATURE TRANSFORMATION TECHNIQUES 5. FEATURE SELECTION METHODS

* Log Transformation np. logip(df['col"]}) * Remove Low Variance VarianceThreshold(thresholde®@.61)

* Square Root Transformation

np-sqrt(df['col"}) * Correlation Analysis df.corr()

* Power Transformation np.power(df['col’], 6.5)

* Chi-Square Test SelectKBest(chi2, k=16)

from scipy.stats import boxcox
boxcox(df[ ‘col’ }))(@}

from sklearn.preprocencing import
PolynomialPeatures

poly = PolynomialFeatures(degree=2)
poly. fit_transform(df[['a',°b’)})

* Box-Cox Transformation

Mutual Information SelectKBest(mutual_info_classif, k=1@)

Polynomial Features

* Model Based (Importance) RandowmForestClassifier().

feature_importances_

6. BEST PRACTICES

Q Understand your data and domain.

@ Handle missing values before modeling.

@ Avoid data leakage (use only past information).
@ Use feature scaling for distance based models.
Q Create simple and meaningful features.

7. FEATURE ENGINEERING WORKFLOW

8+ 4-0-6

4 5

@ Validate the impact of new features. Understand Clean Create/Transform Select Train & Evaluate
Data Data Features Features Model
MOST USED LIBRARIES
wy

“a d F
li; pandas _ feature_engine

| Ne | ». |
Nes NumPy @éa.

category_encoders

> NUMPY CHEAT SHEET =

Quick Reference for Data Science in Python

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

r
13. WHERE() FUNCTION

a = np.array([1, 2, 3, 4])
np.where(a > 2, ‘High’, ‘Low’)
# ["Low’ ‘Low’ ‘High’ ‘High’

np.where(a > 2) # (array([2, 3]),

np.where(a > 2, a, ©) #[(00 3 4]

.

)

 

14. LINEAR ALGEBRA (Linalg)

a = np.array([{1, 2], [3, 4]])
np. linalg.det(a) # Determinant
np.linalg.inv(a) # Inverse

np.linalg.transpose(a) # Transpose

np. linalg.eig(a) # Eigenvalues & Eigenvectors

 

 

 

i

16. SORTING

a = np.array([3, 1, 4, 2])

np.sort(a) # (123 4)

np. argsort(a)

# [1 3 0 2] (indices)

17. UNIQUE VALUES

a = mp.array({1, 2, 2, 3, 4, 4, 4))

np.unique(a) # (1 2 3 4)

np.unique(a, return_counts=True)

 

 

=~ ~
1. IMPORT NUMPY 2. CREATE ARRAYS 3. ARRAY ATTRIBUTES
< np.array([1, 2, 3]) . .
import numpy as np dgckieettti: Be Sis ae # Dimensions
wi sercetes, 333 a.size # Total elements
np.ones((2, 3)) a.ndim # Number of dimensions
np.full((2, 3), 7) a.dtype # Data type
np.eye(3) # Identity matrix a.itemsize # Size of each element
np.arange(®, 10, 2) # Start, Stop, Step a.nbytes # Total bytes consumed
np.linspace(®, 1, 5) # Evenly spaced
LX ee
c >
4. BASIC INDEXING & SLICING 5. DATATYPES 6. ARRAY OPERATIONS
a = np.array([10, 20, 30], : : a = np.array([1, 2, 3])
[40, 50, 60], Mp=ANkSe; Np» dakes b = np.array([4, 5, 6])
[78, 80, 90))}) np. float32, np.float64 me #579]
a[®, 90] # First row, first col np .bool_ ai # [-3 -3 -3]
ae 1 ; res ne a np.complex64, np.complex128 a*b # [4 10 18]
a[:, rows, 2nd column /b # (0.25 0.4 0.5
a{0:2, 1:3] # Row @-1, Col 1-2 3 IIb ft . © 0] }
a{-1] * Kest pce a.astype(np. float32) . chan
pl dk # Convert type .
a[:, -1) # Last column w yP mr #1 49)
\ iw
Ba = 2. = ‘)
7. UNIVERSAL FUNCTIONS (ufuncs) 8. AGGREGATION FUNCTIONS 9. ARRAY SHAPE MANIPULATION
a = np.array([1, 4, 9, 16]) a = np.array([1, 2, 3, 4)) a = np.array([1, 2, 3, 4, 5, 6))
np. sqrt(a) # Square root oo. : “ a.reshape(2, 3) # Change shape
np.exp(a) # e*x a . as a.reshape(3, 2)
np. log(a) # Natural log = : s . a.ravel() # Flatten (1D)
np. sin(a) # Sine ae ad a.T # Transpose (for 2D)
np.cos(a) # Cosine ; a, a. flatten() # Copy & Flatten
. std # Standard Deviat . ‘ .
np.abs(a) # Absolute value - a a a ue wrens” | a. squeeze() # Remove single-dimensions
e np.expand_dims(a, axis*®) # Add new axis
Nei — a
‘és “y
10. STACKING & SPLITTING 11. BROADCASTING 12. BOOLEAN INDEXING
: < oy = a = np.array([{1, 2, 3]) a = np.array([10, 20, 30, 40, 50])
b = 10 mask = a > 25
np.vstack((a, b)) # Vertical stack
np.hstack((a, b)) # Horizontal stack a[mask] # [30 40 50]
ALUM SE SRGES, BID. © Coleen etern ho ee ee ee
np.split(a, 2) # Split into 2 parts a* bb # [10 20 30)
np.array_split(a, 3) # Split into 3 parts a{(a > 15) & (a < 40)) # [20 30)
hs i
~)

15. RANDOM NUMBER GENERATION

np.random.rand(2, 3) # Uniform [6,1)
np.random.randn(2, 3) # Standard normal
np.random.randint(@, 10, (2, 3)) # Random int
np.random.choice([1, 2, 3], sizeeS) # Random choice
np. random. seed(42) # For reproducibility

J
———

18. SAVE & LOAD ARRAYS

a = np.array((1, 2, 3))
# Save
# Load

np. save('array. npy', a)
b = np. load(‘array.npy')

np. savetxt(‘'data. txt’, a) # Save as text

 

 

 

 

 

 

 

 

 

 

 

 

 

 

in Python.

rc

 

 

 

 

 

algebra operations.

a.sort() # Sort in-place # (array([1, 2, 3, 4)), array({1, 2, 1, 3)))
c = np. loadtxt('data. txt’) # Load text
19. COMMONLY USED FUNCTIONS f anes )
np. zeros(shape) # Array of zeros np.tile(a, reps) # Repeat array uy QUICK TIPS
np. ones (shape) ® Array of ones np.repeat(a, repeats) # Repeat elements
np.full(shape, value) # Array filled with value np. flip(a) # Reverse array @ NumPy arrays are faster and memory
np. eye(n) # Identity matrix np. rot90(a) # Rotate 90 degrees efficient than Python lists.
np. arange(start, stop, step) np. clip(a, amin, a.max) # Clip values @ Use vectorized operations instead of loops.
np. linspace(start, stop, num) np.isin(a, [1,2,3)) # Element-wise check @ Check shape bahar operations
np. logspace(start, stop, mum) np.all(a > @) # All True? ba auc errere:
np. diag(v) # Diagonal matrix np.any(a > 6) # Any True? 2 si
np. triu(a) # Upper triangle np.sum(a, axis=0) # Sum along axis o a oe = mi eggragetian
: . z functions.
np. tril(a) # Lower triangle np.mean(a, axis=1) # Mean along axis ;
tin: WieiaienalGe;, WA: eens) ® Comat @ Use np.random.seed() for reproducible
results.
X & wa
ae KEY POINTS oo ~)
TT NumPy is the Provides fast cI Powerful for Works seamlessly Vectorization
r¢2)7] foundation for ; N-dimensional array = e mathematical, E with Pandas, SciPy, Z makes code
scientific computing “% object and tools. statistical & linear Matplotlib and more. faster and cleaner.

~ PANDAS CHEAT SHEET -

Quick Reference for Data Analysis in Python

 

co

1. IMPORT PANDAS 2. CREATE OBJECTS

import pandas as pd

df = pd.DataFrame ({
‘ees (7° A" °°? 5 2C*1:;
‘age’: (25, 30, 35],
‘City’: [‘Delhi'
})

 

s = pd.Series([10, 20, 30], index=[‘a

» Mumbai’, “Pune']

3. DATA I/O
Read

pd.read_csv(‘file.csv')
pd.read_excel('file.xlsx')
pd.read_sql( ‘query’, conn)
pd.read_json( ‘file. json’)

Write

df.to_csv('file.csv', index=False)

df .to_excel(‘file.xlsx', indexeFalse)
df.to_sql(‘table', conn, if_exists="replace’')
df .to_json(‘file.json', orient='records')

 

 

 

 

 

 

 

Se

Nee e
g 7)
4. VIEW DATA 5. SELECT DATA 6. FILTERING DATA
df .head(n) # first n rows (default 5)| By pene attafl*Age*] > 30)
df.tail(n) # last n rows ll # Series
df[[‘Name’, ‘Age'})] # DataFrame
eo ee df[(df[Age’] > 25) & (df['City"] == "Delhi*)]
df. shape # (rows, columns) By Position (iloc)
df .iloc[@ # first row
df. info() # summary of en aaa ‘5 san ash: tach df[df[ ‘Name’ ].str.startswith(‘A')]
df.describe() # summary statistics
i a  ccma cae df.iloc({®:3, 1:3] # slice
. column
df[df['Age’].between(25, 35)]
df. index # index labels By Label (loc) *
df .dtypes # data types af.300[8] O row wae nee
df.loc[{:, ‘Age’] # all rows, column Age | df[df['City'].isin(['Delhi', 'Pune’])]
df.loc[@:2, ["Name’, ‘Age’}]
L J
P =
7. ADD / MODIFY COLUMNS 8. HANDLE MISSING DATA 9. SORT DATA
df['Salary’] = [S0@@8, 60000, SSeee) # add SFT HAR? ORR Nees df .sort_values( ‘Age’ ) # ascending
df .isnull().sum() # count missing

df["Bonus") = df[‘Salary’] * 6.1 # from existing

df .dropna()
df[‘Total’) = df[{‘Salary'] + df['Bonus']

df .dropna(axisel)

‘Employee'}, inplace=True)
7 : df.fillna(@)

df. rename(columnse{' Name":

df .drop(columns=["Bonus’], inplace=True)

 

df. fillina(df[ ‘Age’ ).mean())

df.sort_values( ‘Age’, ascending»False)
# drop rows with any NaN
df .sort_values([‘City’,° ts
m drop columns with any NaN eres y', Age’)

# fill NoN with @ ascendings[True, False)})

df .sort_index() # by index

 

u

 

 

10. GROUP BY

=

11. AGGREGATION

 

 

 

 

 

 

 

 

 

 

 

 

 

 

df.groupby( “City') # group by single column
df[ ‘Age’ ].sum() df[ ‘Age’ ].mean() df[ ‘Age’ ].min()
df .groupby( ‘City').size() # count
f[' nOnis ; sl ‘| niate
df .groupby( ‘City’)[ ‘Age’ ].mean() # mean age df[ ‘Age’ ).max() df[ ‘Age’ }.count() df[ ‘Age’ ).nunique()
df .groupby([{ ‘City’, "Age']).sum() # multiple columns df .agg({"Age':[‘min’, ‘max’, ‘mean’, ‘count’ ]})
= JJ
6 il
12. MERGE / JOIN 13. CONCATENATION
pd.merge(df1, df2, on='ID") # inner join (default) pd.concat([{df1, df2]) # row wise
pd.merge(df1, df2, one ‘ID’, hows ‘left’ ) pd.concat( {df1, df2) a axis=1) # column wise
pd.merge(dfl, dfZ, on="ID", how="right*) pd.concat([dfl, df2], ignore_index=True)
pd.merge(df1, df2, on="ID', how=‘outer’)
= wt
( ~)
14. APPLY FUNCTIONS 15. STRING OPERATIONS
df{'Age'].apply(lambda x: x+1) # element-wise df['Name').str.lower()
' . df['Name').str.upper()
‘ . fi i
df[ ‘Name’ ] .apply(str.upper) # string function dff ‘Nane*}.str.2en()
df .apply(lambda x: x.max()) # column-wise df[ ‘Name’ }].str.contains('A')
df .applymap(lambda x: x*2) # element-wise all columns df[‘Name'].str.replace(*A’, ‘Z*)
ec us
‘e =
16. DATE & TIME 17. UNIQUE VALUES 18. PIVOT TABLE
df['Date'] = pd.to_datetime(df[ ‘Date’ ]) df[ 'City*)-unique() # unique values df.pivot_table(values="Sales’, index="City’,
df['Date’}.dt.year Bae tie . columns='Product', aggfunc='sum',
df[ ‘City’ }).nunique() # count unique
df['Date’].dt.month ‘ : § fi1l_value=@)
df[‘'Date*}].dt.day an ae, FORER OPER), 9 CeRRONTY df.pivot(index="City’, columns=‘Preduct’,
df[ ‘Date’ ).dt.day_name() df[ ‘City ne eee valueo=*Saiee")
3)
c *
19. DATA TRANSFORMATION 20. REMOVE DUPLICATES
df.set_index("ID', inplaces*True) # set index df .duplicated() # check duplicates
df .reset_index() # reset index ‘ \
df.melt(id_varse{'ID‘, ‘Name'}, df .duplicated(subset=[ 'Name']) # by column
value_vars=[‘Hath’, ‘Sci‘}) # wide to long df.drop_duplicates() # remove duplicates
df.pivot(index="ID", columns=‘Subject’, values="Marks') # long to wide df.drop_duplicates(subset=["Name'], keeps’ first’)
J
TT : “
“Q> Quick TIPS 4x COMMON ALIASES >s%
wv Pandas works with Series (1D) and DataFrame (2D). pd => pandas
wv Most functions return a new DataFrame (original not changed). df 25 DetaEpn
v Use inplace=True to modify original DataFrame. :
s -> Series
v Use .values or .to_numpy() to get NumPy array. ‘
Lv Use .copy() to create a deep copy. ? —r 4
