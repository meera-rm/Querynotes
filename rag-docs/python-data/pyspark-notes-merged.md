---
title: PySpark Notes — Merged
topic: pyspark
note_kind: study-notes
source_type: my-notes
source_file: studynotes/pyspark-notes-merged.md
---

# PySpark Notes — Merged

# Part 1 — PySpark and Spark internals

## What Spark is

Apache Spark processes large datasets **in parallel across a cluster**. PySpark is its Python API. Data is split into **partitions**, and each partition is processed by a task on some machine.

## Architecture

| Part | Role |
| --- | --- |
| **Driver** | Runs your program, builds the plan, schedules tasks |
| **Executors** | Processes on worker machines that run tasks and hold cached data |
| **Cluster manager** | Allocates resources — YARN, Kubernetes, Spark standalone (or a managed platform such as Databricks or EMR) |
| **SparkSession** | Your entry point (wraps the older `SparkContext`) |

```python
from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("orders-etl").getOrCreate()
```

## Reading data and schemas

```python
# Schema inference: convenient, but reads data an extra time and may guess wrong
df = spark.read.csv("s3://bucket/orders/", header=True, inferSchema=True)

# Explicit schema: faster and safer in production
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType
schema = StructType([
    StructField("order_id", StringType(), False),
    StructField("qty", IntegerType(), True),
    StructField("price", DoubleType(), True),
])
df = spark.read.schema(schema).csv("s3://bucket/orders/", header=True)
```

Prefer columnar formats such as **Parquet** or Delta: they store the schema and let Spark read only the needed columns.

## DataFrame operations

```python
from pyspark.sql import functions as F

result = (df
    .filter(F.col("qty") > 0)
    .withColumn("total", F.col("qty") * F.col("price"))
    .drop("internal_note")
    .groupBy("region")
    .agg(F.sum("total").alias("revenue"), F.countDistinct("customer_id").alias("customers"))
    .orderBy(F.desc("revenue")))
```

Use built-in functions (`F.*`) instead of Python UDFs where possible — UDFs move data between the JVM and Python and block optimisations.

## Lazy evaluation: transformations vs actions

- **Transformations** (`filter`, `select`, `withColumn`, `join`, `groupBy`) only build a plan.
- **Actions** (`count`, `show`, `collect`, `write`) trigger execution.

Spark waits until an action so it can optimise the whole plan at once.

## Narrow vs wide transformations and shuffles

| Narrow | Wide |
| --- | --- |
| Each output partition depends on one input partition | Output partitions need data from many input partitions |
| `filter`, `select`, `withColumn` | `groupBy`, `join` (non-broadcast), `distinct`, `orderBy` |
| No data movement | Requires a **shuffle** across the network |

Shuffles are the most expensive part of most jobs (disk + network). They also split a job into **stages**.

## Joins

- Types: `inner`, `left`, `right`, `full`, plus `left_semi` (keep left rows that match) and `left_anti` (keep left rows that don't).
- **Broadcast join**: when one table is small, copy it to every executor so the big table doesn't shuffle.

```python
big.join(F.broadcast(small_lookup), on="country_code", how="left")
```

- **Data skew**: one key with huge numbers of rows makes one task very slow. Fixes: AQE skew handling, salting the key, or handling the hot key separately.

## The Catalyst optimizer

Spark turns your code into a **logical plan**, optimises it, then picks a **physical plan**. Optimisations include:
- **Predicate pushdown**: apply filters as early as possible, even inside the file reader.
- **Column pruning**: read only the columns you use.
- **Constant folding**: compute constant expressions once.
- **Join reordering and strategy selection** (e.g. choosing a broadcast join).

`df.explain(True)` prints the plans — look for `Exchange` (a shuffle) and `BroadcastHashJoin`.

## Adaptive Query Execution (AQE)

AQE re-optimises **during** execution using real statistics: it merges tiny shuffle partitions, switches to a broadcast join when a table turns out small, and splits skewed partitions. It's on by default in modern Spark.

## Partition pruning

If data is stored partitioned by a column (e.g. `.../date=2025-03-01/`), a filter on that column makes Spark skip whole folders.

```python
df.write.partitionBy("date").parquet("s3://bucket/orders_clean/")
```

Choose partition columns with moderate cardinality — partitioning by user id creates millions of tiny files.

## Tungsten

Spark's execution engine work on memory and CPU efficiency: compact binary row format, off-heap memory management and whole-stage code generation (compiling several operators into one function).

## Caching and persistence

```python
df.cache()                         # keep in memory after first use
df.persist(StorageLevel.MEMORY_AND_DISK)
df.unpersist()
```

Cache only when a DataFrame is reused several times; caching everything wastes memory.

## Partitions: repartition vs coalesce

- `repartition(n)` reshuffles to exactly n partitions (can increase or decrease; full shuffle).
- `coalesce(n)` merges partitions to reduce the count without a full shuffle — good before writing to avoid many small files.

## Common performance problems

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| One task runs far longer than others | Skew | AQE, salting, broadcast |
| Thousands of tiny output files | Too many partitions | `coalesce` before writing |
| Out-of-memory on the driver | `collect()` on big data | Write results out or use `take`/`limit` |
| Slow joins | Large shuffle | Broadcast small side, filter early |
| Slow reads | CSV/JSON, no pruning | Parquet/Delta, partitioning |

## Data quality in pipelines

- Remove duplicates: `dropDuplicates(["order_id"])`.
- Handle bad records when reading: `mode="PERMISSIVE"` with a corrupt-record column, `DROPMALFORMED`, or `FAILFAST`.
- Validate: null checks on keys, value ranges, row counts versus the source.

## Incremental loads

Process only new data instead of everything:
1. Store the last processed timestamp (the **watermark**).
2. Read rows with `updated_at > last_watermark`.
3. Merge into the target (upsert with Delta `MERGE`, or append).
4. Save the new watermark only after the write succeeds.

## Write modes

`append` (add rows), `overwrite` (replace — can be limited to affected partitions with dynamic partition overwrite), `ignore`, `error`/`errorifexists` (the default).

## RDDs

The original low-level API (Resilient Distributed Datasets): fault-tolerant through **lineage** (Spark can recompute a lost partition from the steps that created it). DataFrames are preferred today because Catalyst can optimise them; RDDs are for unusual low-level needs.

## Running in production

`spark-submit` with settings for executor count, cores and memory, on YARN, Kubernetes or a managed service. Monitor jobs in the **Spark UI** (stages, tasks, shuffle sizes, skew).

---

# Part 2 — PySpark cheatsheet (full)

5 PySpark & Distributed Computing Basics < vs

Suyog Patil

 

 

 

 

 

 

 

 

 

( suyogroww )
Uy
(4) What is Apache Spark and PySpark? ® Spark vs Hadoop MapReduce
a sei ee ie 7 like Hieteiohed eae xa Feature Apache Spark Hadoop MapReduce |
puting engine for big processing.
. tt data in memory hich anakes Spark K Processing Model Th-memory processing Disk-based processing
it much foster than traditional systems. Speed Faster (up to 100x) Slower
Bufo inthe Eyton APL for Apache: Spark. RE Data Storage | Uses memory (RAM) | Reads/Writes from disk
* It allows us to write Spark applications (HDFS)
using Python instead of Scala or Java.
en eens Le Se ee Tterative Processing Very efficient Tnefficient
( 4
| Key Features ; | « ' Fault Tolerance Yes (via lineage) Yes
e Fast (in-memory processing) | ' i
: Supports batch, streaming iis araluatnns: | | Use Cases Batch, Streaming , Batch processing only
| + acy to use with Python (PySpark) vt _ hy Se Gore
|e Runs on cluster and handles large dota _ dor Spee oe 3 Programming Model | Easy (PySpark, Scala,/ Map and Reduce
| # Fault tolerant ond highly scalable Java, SQL) (Complex)

 

 

 

 

@ Driver,

Executors & Cluster Manager

 

 

 

 

 

 

 

 

 

 

Dri Runs the main program (your PySpark code),
river
Driver * Creates SparkContext / SparkSession.
eeeneaine) Breaks the job into stages ond tasks.
* Coordinates with executors through the cluster manager.
© Run on worker nodes.
Executors | ° Execute the tasks assigned by the driver.
t © Process data, in
J b ® Store data in memory or disk (cache, shuffle).
( Executor } | Executor | | Executor } ;
| (Worker Node) | | (Worker Node) | (Worker Node) | diate 1° Manages the resources in the cluster.
1 | | | ' © Allocates executors on worker nodes.
HH i | HH i | HH | Manager | + Options: Standalone, YARN, Mesos, Kubernetes.
nets Mieennertrermnpeete Nteeetioomeeratireess | I ® Monitors the application ond handles failures.

 

 

 

G) Distributed Processing 6) Lazy Evaluation

¢ Spark splits large data into smaller
partitions and processes them in parallel
across multiple nodes.

e Each executor works on different partitions
of the data at the same time.

e This helps to process huge data faster
and makes the system scalable.
pose :

Soo.
~ Executor 2 \|—

transformations.

prwwancnannconmes

df. filker()
.select()
-groupBy()

Final
Result

(Partition 2)
000

Executor 3 ra
— —

@) Transformations vs Actions

 

<apeecenigannssanennsnuasaenyt

 

Large Dataset

© Spark uses lazy evaluation, which means
transformations are not executed immediately.

e Instead, Spark builds a logical plan (DAG) of all

e The actual execution happens only when an action

Action
(Triggers Execution)

.write()

 

 

| Transformations Actions

© Used to create a new DataFrame from nae DataFrame .

© They are lazy and not executed i

¢ Examples: filter(), select(), withColuma(), groupBy(),
join, distinct(), ete.

@ Trigger the actual computation.
© Return ao result to the driver program .

write(), save(), etc.

¢ Examples: show(), count(), collect(), take(),

 

SY [ PySpark helps you process large data in a distributed ond efficient way using the power of Apache Spark ! ) Ay

;-

@) Creating a SparkSession

¢ SparkSession is the entry point to use
PySpark

e It provides a unified interface to work
with different Spark features (DatoFrame,
SQL, Streaming, etc)

¢ You usually create one SparkSession
per application.

 

from pyspark.sql import SparkSession

spark = (
SparkSession. builder
-appName("MySparkApp" )
master ("“Llocal[*]")
.getOrCreate()


 

® Creating DataFrames

* DataFrame is a distributed collection of data organized

in named columns (like a table)
* You can create a DataFrame from many sources:

* Python objects (list, dictionary)

e Existing files (CSV, JSON, Parquet)

¢ Databases or other data sources

From Python list i
data = [(4, “Alice”, 25),

(2, "Bob", 30)]

columns = ["id", "name", “age”]
df = spark. createDataFrame(data,

  

columns) _ “eesti }

© Schema Inference vs Explicit Schema

¢ Spark can automatically infer the schema from the data

or you can define the schema manually.

¢ Using explicit schema gives better control and can avoid
incorrect data types

> SparkSession & DataFrame Essentials < Spark

(2) Understanding SparkContext

¢ SparkContext is the core object behind Spark.

Tt connects to the cluster manager and manages resources
across the cluster.

In modern PySpark, you don’t create SparkContext directly ;

it is created automatically when you create a SparkSession.

SparkSession
(High level API)

SparkContext
(Core of Spark)

¢ Connects to cluster

   

. Manages resources

e Coordinates execution

(4) Reading CSV, JSON and Parquet

e Spark can read data from different file formats easily

using spark.read

© These files can be stored in local file system, HDFS, S3

or any supported storage.

 

 

Schema Inference Explicit Schema
df = ( from pyspark.sql.types import *
spark.read schema = StructType([

.option("header", True)
-option("inferSchema", True)
.esv("data.csv")

df = spark.read. schema (schema)

.esv("“data.csv")

re | W Full control over data types
| Let Spark detect dota types | | VY More reliable for production
| Y Can be slower and sometimes | V. Better performance
detects aes data te | fal

@s StructType and StructField

© StructType is used to define the schema for a DataFrame

StructField(“id", IntegerType(), True),
StructField (“name", StringType(), True),
StructField(“age", IntegerType(), True)
)

 

(Read CSV |{ Read JSON | { Read. Parquet
df_esv = ( df_json = ( df_parquet = (
spark.read | spark. read spark.read
option ("header "| True) _json(“data. json") parquet (“data parquet”)

 

-option (“inferSchema", True)

.csv("data.csv") | |
)

. } )

(6) printSchema(), show() and describe()

¢ These methods help you quickly explore the structure and
content of a DataFrame

 

 

 

| printSchema( ) ~> Shows the schema with column names and types. |
+ root
, | |--- id: integer (nullable = true)
df .printSchema() | |--- name: string (nullable = true)
| |--- age: integer (nullable = true)
| show() > Displays the top. rows of the DatoFrame.
$rn-- $------ +---- +
| id| name | age |
df .show(5) 2 See ee ese
| 1 | Alice| 25]
| 2 | Bob | 30|
+---- ¢------ ono + J
| describe(}) -> Shows basic statistics for numeric and string columns
teneeee-- t----- t------ $annnnaen nen nen eee +
| df.describe().show() | Sumaryl i¢ | age | name !
jecomt 12 f. 2 f. 2 |
| mean | 1.5 | 27.5 [| null |
| stddev | 0.7 | 3.5 | null |
| min }1 | 25 | Alice |
| max | 2 | 30 | Bob |
$-------- +----- to----- ann 2-2-2 +--+ === 22 +

 

 

* StructField represents a single column in the schema (name, data type, nullable)

 

| from pyspark.sql.types import StructType,, StructField, StringType, IntegerType

schema = StructType([
StructField("id", IntegerType(), True),

 

 

~ Schema Structure
StructType
(Whole schema)

     

Integer

 

StructField("name”, StringType(), True),
y StructField("age”, IntegerType(), True)

StructField

DoubleType()  - Decimal
BooleanType() - True/False

     

‘ter

 

 

 

 

StructField
Cid”, IntegerType()) || ("rame”, StringType()) || Cage”, IntegerType())

 

TimestampType() - Date & time

 

 

a ve SparkSession and DataFrame APIs make it easy “to work with large datasets using a simple and powerful interface ! J ey

> Data Manipulation with PySpark = sae Sam

@) select() and filter() @) withColumn() and withColumnRenamed()

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

° select() is used to choose specific columns. ° withColumn() adds a new column or modifies an existing column
e filter() is used to filter rows based on a condition e withColumnRenamed() renames an existing column.
from pyspark.sql.functions import col From pyspark.sql.functions import col
nw i) a ae df1 = df.withColumn(“age_plus_5", col("“age") + 5)
woe , a ee df2 = df1.withColumRenamed("name”, fullname")
df filter(col("age") > 25).show() df 2. show()
A te ere eee =
select() filter(age > 25) | Result - | Use Cases |
id name age id name age id | fallname | age age_plus_5 | | V Create new features
Ali iw 25 2 Bob 30 1 Alice 25 30 i Modify existing columns |
si | W Keep original data unchanged |
2 Bob 30 3 Charlie 28 2 Bob 30 35 l¥ Improve readability with |
3 | Charlie | 28 33 | meaningful names
! See ae
G3) drop() and distinct() (4) when() and otherwise() G) cast() and Type Conversions
¢ drop() is used to remove columns ¢ Used to create conditional columns ¢ cast() is used to convert a column to a different
© distinct() is used to remove (similar to CASE WHEN in SQL) data type
duplicate rows | pay ‘i pockanl: Fuakions ae ‘dian a | . ae when working with strings, numbers, dates
# Drop a column ¢ e df. withColumn( from spark.sql. functions import col
df .drop(""age" ). show() Beg uP PY 7
’ 6 by ¥ t j when(col("age") < 25, “Young” ) dF1 = df withColumn("age_str”, col(“age" ).cast(" string" ))
eee Sieh Se s . when(col( "age") <= 30, “Adult") df2 = df1.withColuma("age_int”, col("age_str”).cast(“int"))
df . select(""name"). distinct ().show() cotherwise( Senior") df2. show()
-_drop("age") | | distinct) | df. show () | Result (Ganon Cmerions |
id name name a Result id | name | age_str | ageint | | cast("string") - String
i | ae Alice id | name | age | age_group ‘| Mim | os | oe | [ORNS ~ Oe
2 | Bob Bob 1 | Al 25 | Adult a eee tee
- - -—- 7 -——- = ~ 2 | Bob 30 30 cast ("boolean )- Boolean
3 | Charlie Charlie 2 x sul 3|Charlie| 28 | 28 | | cast("date”) - Date
3 | Charlie | 28 Adult | ~ | cask ("timestamp") -
| 4 David 40 Senior | | Timestamp J
(©) Handling Nulls with fillta() and dropna() (7) String and Date Functions
. fillna() replaces null values with o given value, String Functions
‘ dropna() removes rows (or columns) containing wall. valiaes ¢ PySpark provides many built-in functions to work with string data
ies a 0 from pyspark.sql.functions import col, upper, Lower, trim, concat, substring, length
df select
fi 0 bls ot to °))
from pyspark.sql. functions import lit, # Drop rows with any null values upper( “name” ).alias(“name_upper” ),
df2 = df Q) lower (“name*). alias("name_lower”),
df1 = df. fillna({ -dropna trim("name”), alias( “name_trim”),
“age”: 0 df2. show() concat (col("name”), Lit(” - "). col("age”)).alias( "name_age”),
Omes.s : ; substring( “name”, 1, 3).alias(“name_short*),
"name"; "Unknown" # Drop rows based on specific column Length( “name” ). alias( “name_length")
) df3 = df dropna (subset =[ "age" }) dhe
df1., show() df3. show() | Result -
oe 2 name | name_upper name_lower | name_trim | name_age name_short name_length
R Result Result Alice | ALICE alice Alice | Alice - 25 | Ali 5
| id name | age | | id | name age Bob | BOB bob Bob | Bob - 30 | Bob | 3
| 4 Alice 25 1 Ali 25 —————————— 5
| es Date Functions
| 2 Unknown 0 3 Charlie 28 * : .
3 Charlie 28 J * PySpark provides functions to work with date and timestamp data me BE
\ J from pyspark.sql. functions import col current _date, to date,to_timestamp, Common Date Functions
a tanner phism nine coneemss oan iereisoveiens can conpetanbna bbe \ ae year, month, dayofmonth, datediff > ‘earjenk date)
Parameters cal ‘order_date”), * to_date()
to_date(“order_date”).alias (“date® ),  to_timestamp()
+ df fillta(value) > Replace all nls with single valu eee ee ees, + ae fora

dayofmonth (*order_date*).alias(*day’), “yet eee)

df .fillna({ "coli"; valuet, “col2":value2}) > Replace per column

 

 

 

|
ks | dayofmonth()
| date_format(*orderdote”, “yyyy-MM-dd*).alios( “formatted dete’ ), ‘ake ak caats
7 : \ iff *order_date” ).alias( “days. diff” © datedif§(), adds
| i df dropna (subset =[ cal a) PE Drop falls A fic ! | aan (current_date(), col (*order_date”).alias( *days_diff*)
® e |
© dfdropna(how="all") —» Drop rows where all columns are null | Result
® df. dropna(how=" any") ay Drop (ole Ghere any column is null | | order_date ] date | year | month | day |_ formatted date days diff
}|| | 20ze-or-15 | 2oze-or-15 | zoze | 1 | 25 | 2024-01-15  —
2024-02-20 | 2024-02-20 | 2024 | 2 | 20 | 2024-02-20 84

(4) groupBy( ) and agg()

. groupBy() is used to group data based on one or more columns,

. agq() is used to apply aggregate functions on grouped data

> Aggregations, Ivins & Window Functions <

APACHE Suyog Patil
< soak _

@) count(), sum(), avg(), min() and 7

e These are common aggregate functions used to get summary statistics
e They can be used with groupBy( ) or on the entire DataFrame.

 

 

 

 

 

 

 

 

 

 

 

from pyspark.sql.functions import col, sum, avg, count from pyspark. sql. functions import ¢ 7 co
df. groupBy( "department" ).agg( count, sum, avg, max |
count("id").alias("total_count”), df -agg( count() - Count of rows |
sum("salary").alias("total_salary"), count(“id")-alias( “total at")
avg(*salary").alias("avg,_salary") Dee Weg, Re ere eee leo | sum() - Sum of values |
\ahowt) sum( "salary" ).alias("total_salary ),
avg( "salary" ).alias("avg_salary”), avg() - Average value |
Result min(" salary” ). alias( "min salary” ), \ a |
department total_count | total_salary avg_salary | max(" salary” ).alias( "max _salary" ) | min() - Minimum value |
Sales 3 | __ 180000 60000 yao) © max() - Maximum value
IT 2 160000 80000 Once
HR 2 |_ 120000 60000

 

 

GB) Joins in PySpark

¢ Joins are used to combine data from two DataFrames based on a common column

¢ Types: Inner, Left, Right and Full joins
” (Employees } df2 (Departments)

 

 

 

 

 

 

 

 

Inner Join

<>

 

(4) Broodcast Joins

© Broadcast join is used when one DataFrame is small.

e The small DataFrame is sent to all worker nodes to avoid
shuffling large data

e Useful for improving performance

 

 

. . t ae

7. “ “es i es Only matching. rows ( from pyspark. sql. functions import broadcast

2 Bob 102 | 102 IT Left Join # Broadcast the small DataFrame (df2)

3 Charlie 103 104 HR df_joined = dfi.join(broadcast(df2), “dept_id", “inner™)
x df _joined.. show( )

# Inner Join All from left + matched from right || nnn,

aes "dept_id", “inner” ).show() f Right =< Mh teins? |

# Left Join |

avatar "dept_id®, “Left").show() (® Y One of the DataFrames is small (eg. < 100 MB)

# Right Join Wibon hs amet oes V Reduces shuffle and network 1/0,

Afi join(df2, “dept_id", "right").show() Cis V Improves join performance.

# Full Join | ¥ Common in star schema joins (fact + dimension ). |

dfi join(df2, “dept_id", "full").show() :

 

 

ALL rows from both sides

 

6) Window Functions

e Window functions perform calculations across a set of rows
related to the current row.
e Useful for ranking, running totals, 7 overages etc

 

=

Fam pyspark. sql. varies import Window
From pyspark.sql.functions import row_number, rank, dense_rank, lag, lead, col

window_spec = Window. partitionBy( “department *}. orderBy( s salary *y
a -withColumn("row_num", row_number( ). over (window_spec) ). show( )

 

 

 

og empne ts ~ |
© partitionBy() - divides data into groups (like SQL PARTITION BY)

 

 

. orderBy( ) - defines the order within each partition
. » a) ~ applies the window iil to a function
| Window Spfalia

window_spec = Window. partitionBy( "department" ), orderBy( “salary” )

 

 

| | You can use multiple columns in partitionBy( ) and
| orderBy ( ) as well

 

@) lag() and lead()

© lag() gives the value from a previous row,
© lead() gives the value from a next row.

¢ Useful for comparing current row with previous/next row

(6) row_number(), rank() and dense_rank( )

e These functions are used to assign a rank or sequence number to rows

within a. window partition,

 

from pyspark.sql window import Window

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

from pyspark.sql.window import Window

from pyspark. sql. functions import lag. lead

window_spec = Window. partitionBy(” department” ). orderBy( * salary" )

df . withColumn("prev_salary", lag(" salary” , 1).over(window_spec)) \
withColuma("next_salary”, lead( "salary", 1). over(window_spec)) \
. show( )

id department salary from pyspark.sql.functions import row_number,
1 Sales 50000 eet
= - —— window_spec = Window. partitionBy( “department” ).
Sal 60000 a 7 '
2 es orderBy( “salary )
3 Sales 60000 df withColuma(“row_number” ,
4 Sales 70000 row_number( ).over(window_spec)) \
— t withColumn( “rank”,
| 5 = a i 45000 = rank( ). over (window_spec)) \
6 IT 45000 ewithColumn( "dense rank"
7 IT 0000 _dense_rank(). ereeltoindoe _spec)) \
—sshow() _ a
Result
id department | salary | _row_number rank dense_rank
1 Sales } 50000 1 1 1
2 Sales 60000 2 2 2
3 Sales 60000 3 2 2
4 Sales | 7000 | 4 | 4&4 3
5 IT | 45000 | 1 1 1
tf eee tg
I | 80000 | 3 3 2 J
= or ir -
id | department | salary salary | next_salary Us Coses
1 Sales 50000 null 60000 Y Find previous/next
2 Sales | _ 60000 50000 60000 day's value
3 Sales 60000 60000 70000 | Y Calculate differences |
4 we 70000 | 60000 | _mall__| | Detect changes
| 5 TT |__ 45000 null 45000 V Time series analysis
| 6) 7 | 48000 _|_#s000_| __#0000_| | v’ Find first/last events |
7 | | 0000 | 45000 | nal etre aloo

Patil
~_ a soa Suyog
Page 5) — > RDDs, Partitions & Data Distribution < SEG mi
"
® What are RDDs? (2) RDD vs DataFrame vs Dataset
RDD (Resilient Distributed Dataset) is the f
Siridasignal: dukes sbeackicn Ae Spark | Large Dataset Feature oy DataFrame Dataset
© It is a distributed collection of data across a SS Data Model Collection of Structured data Typed, structured
dictas Sea i: objects (any type) | with named columns | data
© RDDs are immutable (read-only) and fault tolerant Type Safety | No No (untyped) Yes (strongly typed )
© Support parallel processing and can be created from i Loa tavel High-Level High-Level
various sources (files, collections, etc) ce io | eee 7 APL (Functional) (SQL like) (Typed, Object oriented)
 # Create on RDD from a Python list cr o4 | Optimizations | No Yes (Catalyst Yes (Catalyst
rdd = sc.parallelize({1, 2, 3, 4, 5]) | _ Optimizer) Optimizer)
| print(rdd.collect()) [Lo ae =| Performance | Slower Faster Faster
# Create an RDD from a file Distributed ipa lene ;
rdd2 = sc.textFile("data.txt") srt sce Use Cases transformations, General data ro a
print(rdd2.collect()) custom logic PrOSeeeng in Scala/Java)

 

G) Narrow vs Wide Transformations

¢ Narrow transformations: each partition of the parent RDD
contributes to at most one partition of the child RDD
e Wide transformations: data from multiple partitions is shuffled

across partitions.

 

 

 

 

(4) repartition() vs coalesce()

© repartition(): increases or decreases the number of partitions
using a full shuffle (expensive but balanced)

e coalesce(): decreases the number of partitions without a full
shuffle (faster, used to reduce partitions)

 

 

 

 

 

 

 

 

 

 

 

Narrow Transformations Wide Transformations repartition( ) coalesce( )
© No data shuffle * Requires data shuffle © Can increase or decrease partitions * Can only decrease partitions
© Each partition —> one partition Data from multiple partitions © Uses full shuffle ¢ No full shuffle (faster)
i bined ‘ nhs ;
e Examples: map, filter, flatMap Pere Data is evenly distributed © Useful after filters/aggregations
* Examples: groupByKey, reduceBykey, to reduce partitions
join, distinct rdd2 = rdd.repartitiion(10)
print(rdd2.getNumPartitions( )) rdd2 = rdd.coalesce(5)
Parent RDD Child RDD Parent RDD Child RDD print(rdd2.getNumPartitions())
| Pt | Pt | PA | | Pt } ~—repartition(6) |!  —coalesce(1)
Partitions: 3 > 6 Partitions: 3 — 1
| P2 — | P2 } | P2 | P2 | (with shuffle) (without full shuffle)
Before Before
com ee -5|
[ +3 [ 3 | a | | SSS os

| © Data Skew a

¢ Data skew happens when some partitions are much larger

than others
* It causes slow performance because some tasks take much longer
© Common in joins, aggregations and groupBy operations

 

G) Shuffle Operations
© Shuffle is the process of redistributing data across the cluster
e It happens during wide transformations (eg., groupByKey, join)
© Data is written to disk, transferred across the network, and read

a the next stage

 

 
   

   

 

 

Map ap Stage Shuffle Reduce Stage | Without Skew With Skew |
| (Write shuffle’ data) (Network + Disk) (Read shuffle data) (Balanced Partitions) (Unbalanced Partitions)
pt || p2 || p3 || pe pt || P2 P3 Pl
= pS) || | | all Lt | [eh | al em LS

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

 

ie

(7) Partition Sizing ond Parallelism

 

f Ways to Handle Data Skew

1
| V Use salting for skewed keys WV Use broadcast joins (for small. tables)
V Filter skewed data separately VY Repartition by a better key

~ Ga)
|_¥ Increase umber of partitions __v/_Use AQE (Adaptive Query Execution)

 

 

 

 

 

 

 

| Parallelism Example }
© Partition size affects performance, memory usage and parallelism ( Example ) Cluster
© Too few partitions > low parallelism, underutilized cluster # Check number of partitions = | | a a
© Too many partitions —> high overhead and small tasks print(rdd.getNumPartitions( )) Node 1 | Node 2 Node 3
© Teel postion He 298 St oe # Repartition for better parallelism | | Task 1 | ' | Task 3 Tosk 5 5 | '
| Factors to Consider rdd2 = rdd.repartition( 200) | | | | > |
| v7 Sie of ing data (oe 2) | (teak) | task) |

 

| WY Number of executors and cores # Coalesce after aggregations
| w Type of transformation (narrow vs wide) rdd3 = rdd2.coalesce( 10)
| v Cluster resources (memory and CPU) a |

 

| Me pari + mare paral tks > eter itn |

(1) Catalyst Optimizer {Catalyst Optinizaion Flow

© Catalyst is Spark's query optimizer
¢ Tk automatically optimizes the - plan
of your query using rule-based and
cost-based optimization
It applies various optimization rules
like predicate pushdown, column pruning,
constant folding, ete,

Unresolved Logical Plan
(from SQL / DataFr

ame)

A

sis

(Resolve attributes)

 

v Predicate pushdown
VY Column pruning

VY Constant folding

V Join reordering

Y Eliminate unnecessary computations

 

 

@ Adaptive Query Execution ~(AQE)

AQE optimizes the query plan at runtime based on actual data,

Tt can automatically change join strategies, coalesce partitions
and handle data skew.
It is enabled by default in recent Spark versions,

Enable Adaptive Query Execution

spark.conf.set("spark.sql.adaptive.enabled", “true”)

# Optional configurations
spark.conf.set("spark.sql.adaptive.coalescePartitions. enabled",
| spark.conf.set("spark.sql.adaptive.skewJoin.enabled", “true")

“true")

| W Automatically optimizes join strategy

| ¥ Handles data skew

| ¥ Coalesces shuffle partitions

V Improves query performance without manual tuning

6) Predicate and Partition Pruning
© Predicate pruning: filters data early to read only required rows

* Partition pruning: reads only relevant partitions from storage
based on filter conditions

Predicate Pruning

df = spark.read.parquet("sales")
filter(col("date") >= "2024-01-01") |
filter (col("region” ) == "West")

Partition Pruning

df = spark.read.parquet("sales")
where(col(“year”) == 2024)
where(col("month”) ==

Only required partitions

Only rows matching conditions
are read and processed.

(7) explain() and Spark UI

 

PySpark Performance Optimization =

Suyog Patil
( suyogroww)

APACHE

par

(2) Tungsten Execution Concepts

© Tungsten is Spark's optimized execution engine.

© Ik uses efficient in-memory data representation ”
and code generation to improve performance.

© It reduces CPU and memory overhead using
binary format and off-heap memory

Tungsten Features

Vv Binary data format
V Off-heap memory
v Whole-stage code generation

v Cache-ftdy iment |
V Reduced serialization overhead |

 

  
 

Tungsten Architecture
| Optimized Binary Whole-stage
aay Data Format —>| Code Generation

 

@) Broadcast Joins and Join Strategies

© Broadcast join is used when one of the DataFrames is small
¢ Spark broadcast the small table to all worker nodes to avoid shuffle.

© Spark automatically selects the best join strategy based on data size
and statistics

from pyspark.sql.fuinctions import broadcast
# Broadcast join (small DataFrame)

 

 

 

 

 

df_joined = df_Llarge.join(broadcast(df_small), “id”, inner”)
Join Strategies When to use Broadcast Join?
__ | Small table is broodcasted V One of the tables is small
| Broadcast Join | to ll nodes (typically < 100 MB)
| Both tables are shuffled V Awids shuffle
| See Tm joined using hash V Significantly improves
Both = performance
Sort te Join | ed merge for ay dls) Y You can use broadcast()
+ eal fe hint or let AQE handle
| ne Loop iia cae — pe it automatically.

 

(6) Cache vs Persist

© Caching stores data in memory (default)
Persist allows you to choose the storage level (memory, disk, etc)
e Use caching for iterative operations to avoid recomputation.

Cache (default: MEMORY_ONLY) Persist (custom storage level)
from pyspark import Storagelevel
df_cached = df.cache()

7 df_persisted = df.persist(
df_cached.count() # materialize StorageLevel. MEMORY_AND_DISK

df_persisted.count()
Use when:

Vv Data is large (doesn't fit in memory)
| W You want to store on disk as well

Use when:

V Data fits in memory
VY You need quick access multiple times

Common
Bottleneck

Performance Bottlenecks

 

 

 

 

e explain() shows the query execution plan (logical and physical). (Couto Soluhion
© Spark UI helps you analyze job stages, tasks, shuffle operations, Data. Skew Uneven data distribution Use alta, repartition,
and identify performance issues. |__| across partitions Ba = rem
———— ee s . ise coalesce or
| Using explain() | ( Spark UI (Key Sections) | Pe Hey Reo | Niketan earn tune partition size
# Shows formatted execution plan V Jobs: stages, tasks, duration Shuffle Overhead [se Pye ao - broadcast
af-explain() V Stages: shuffle ead/urit, task time | | = —— Gh aoe
< P ” 7 se or
V Storage: cached DataFrames bated Too many small input zal os ingestion :
# Detailed formatted plan . ane — in , ry ve Memory pressure, OOM intone slasher se
df.explain ("formatted") Vv ee usage Use built-in functi
A Inefficient UDFs | Python UDFs ae slower | se bull-in functions or
a= — andas UDFs
Access‘ eT ‘ si Use broadcast let
| Open Spark UL a p//<drir- 4a 4040 Nes-optinited Joins | Wrong jl: strategy AE E optimize ee

® ETL vs ELT

ETL (Extract, Transform, Load): Transform data
before loading into the target system.

e ELT (Extract, Load, Transform): Load raw data
first, then transform inside the target system
(e.g. Databricks, Snowflake)

¢ Both approaches are used in data engineering
based on use case, data size and tools

ETL (Transform before Load) ELT (Transform after Load)

I ae airs Re

Ss =o SF S&S Ss.

= OC Se S S&S ©

Source Transform Target Source Tor Transform
(PySpark) (Raw Data) — (PySpark/SQL)

Good for data cleaning and small/medium deta —

Geed for large data and modem data palferns |

(3) Deduplication and Data Quality Checks

¢ Deduplication removes duplicate records based on one or more columns
© Data quality checks help ensure clean, reliable and consistent data

Deduplication Data Quality Checks
from pyspark.sql. functions from pyspark. sql. functions import col, count

| # Check for null values
df.select( [count (when(col(c).isNull(), c))
-alias(c) for ¢ in df.columns]).show()

import col

# Remove duplicates based on
a column
df_dedup = df.dropDuplicates(["id"])

# Check for duplicate records
df_dedup. show()

df groupBy( “id” ).count().filter(col(" count”) >1)
. show()

6) Append = Overwrite Modes

© Append mode adds new data to existing data
© Overwrite mode replaces the existing data

Append Mode

df.write.mode("append") \
-parquet("s3://data/sales")

Overwrite Mode

df.write.mode( “overwrite") \

-parquet("s3://data/sales”)

 

T )

Mode Description When to Use
append | Adds new data to existing data | Tneremental, loads
overwrite | Replaces enisting data | Full refresh loads
ignore | Ignores write if data exists Avoid accidental overwrite
error (default) Throws error error if data exists | Safer option

 

@ Handling Bod Records

© Bad records can have incorrect schema, missing values, or invalid
formats

e You can handle them using schema validation, try-catch Logic,
or by directing them toa separate error path

 

Handle Bad Records using PERMISSIVE mode | Other Modes

df = spark.read\ PERMISSIVE
-option("header”, True)\ (invalid records go to
-option("mode", "PERMISSIVE" )\ _corrupt_record column)

-option( “columnNameOfCorruptRecord” ,
-esv("s3://data/input/sales.csv")

corrupt_record” )

DROPMALFORMED
(drops bad records)
# View bad records

4f.filter(col("_corrupt_record” ).isNotNull()).show() FAILFAST

(throws error on bad record)

Data Engineering with PySpark =

Building Reusable Transformation Functions

@) Incremental Data Processing

¢ Incremental processing loads only new or changed data instead
of reprocessing the entire dataset
© Common methods: timestamp column, high-watermark, or

change data capture (CDC)

 

| from pyspark.sql functions import col

# Process only new data based on last processed timestamp
last_timestamp = "2024-01-01 00:00:00"

df_new = df.filter(col("updated_at") > last_timestamp)
df_new.show()

 

Incremental Processing Flow

Read last
processed timestamp

| Filter new/ bags
| changed records

Process ess
transformations

(4) Reading and Writing Parquet
© Parquet is a columnar storage format, optimized for big data
¢ It provides better compression and faster query performance.

Read Parquet

| df = spark.read. parquet (
"s3://data/input/sales" )

df .printSchema()

df.show() )

Parquet Advantages |
V Columnar storage format WV Supports partitioning
v Efficient compression (snappy, grip) / Widely used in data lakes
¥ Faster query performance Y Optimized for big data processing

Write Parquet

| af. write. parquet (
"s3://data/output/sales”,
mode=" overwrite”

 

© Partitioned Data Storage

© Partitioning helps organize data into folders based on column values
© Tt improves query performance by reading only relevant partitions

Af onite \ F Resulting Folder Structure
-mode( “append” ) | s3://data/sales_partitioned/ |
-partitionBy( "year", "month") | t+ year=2024/ i
parquet ("s3://data/sales_partitioned”) | “tesimentheoie |

— — | |} month=02/ |

Benefits of Partitioning } | b..

vY Foster reads (partition pruning) L, year=2025/ |

oY Better performance for large datasets | |— month=01/ |

VY Easier data management f= |

VY Commonly. used columns: date, region, category |

© You can create reusable functions to apply common transformations
across multiple datasets
e This makes your code modular, maintainable and easy to test.

~ Example: Reusable Clean & & Transform Function “|

from pyspark.sql functions import col, trim, when Benefits
def clean_sales_data(df): VY Code reusability
return (df . "
swithColumaC"id”, col("id*).cast(*int")) || 0° “xsishont beneformations
-withColumn("name”, trim(col("name”))) v Easy to maintain
-withColumn( “amount”, col("ameunt”),cost(“deuble")) 7 Can be oberded for
filter (col( “amount” ).isNotNull()) different datasets
.dropDuplicates({*id"])
V Helps in building scalable
Usage pipelines

df_clean = clean_sales_data(df_raw)
df_clean.show()

APACHE Suyog Patil
( suyogroww )
Spar '

= Pydpark in Production & Interview Essentials < gave ( a)

@ Spark Job Execution: Jobs, Stages & Tasks @) Local Mode vs Cluster Mode
e When an action is triggered, Spark creates a Job

e A job is divided into Stages based on shuffle boundaries Local Node Cluster Mode
Each stage is further divided into multiple Tasks * Runs on a single machine © Runs on a cluster (production)
e Tasks run in parallel across executors. MM = (for development and testing) e Uses a cluster manager like
het Key Points e Master URL: local{ *] YARN, Kubernetes or a managed
om .
(e.g, df-count()) V A job can have © Uses local CPU cores platform (EMR, Databricks)

one or more stages © Good for learning and small data, © Distributes work across multiple
Vv Asstage can have nodes and executors
“i | from pyspark.sql import SparkSession

 

 

 

i, hi = SparkSession. bralder \
“a as . oe 5 spark = SparkSession. builder
Stages v Tasks run in parallel k = SparkSession.builder \ . ”
L oh boundaries ries) ; on different executors = N a de") ‘ -appName( ClusterMode )
v Stages are separated | ter(“locall*]") \ -master(“yarn”)
> ee huffle ki ELEN Oe -getOrCreate( )
(Stage = Stage 2 | by sl er tons getOrCreate( )
cigaga ‘Task 1 || Task 2 || Task 3 |
GB) YARN, Kubernetes and Managed Spark Platforms (4) Fault ‘ens and Lineage
YARN Kihara © Spark automatically handles failures using lineage
(Hadoop Ecosystem) ee Managed Platforms © Lineage keeps track of transformations applied on a DataFrame/RDD
+ Daede diab naage ¢ Container-based cluster © Cloud ee offer ° Ifa diate is lost, ~ can — it “sng the lineage oor
manager mana park services c =
ds pork : @ Runs Spark jobs in Docker © Reduces infrastructure ——— as i
. ges resource allocation : f Tamiami .
arid iofechasilin containers management overhead Read Data — > Action
+ Comer in on-renmises ‘Provides better scalability © Examples: Databricks. hy (keep lineage)
and Hadoop ie and resource management AWS EMR, Google Dataproc, | | ; |
Azure S aaa
a une: CYNOpee. Result ]
Client [ Client |
ae G aws Key Points i
YARN Kubernetes : — oinl
(Resource Manager) (API Server) databricks — Eur —
= ‘ape 2 v Data is not lost even if a node fails
= _ 7 a) £Y A wv Spark recomputes lost partitions using lineage
Node 1 Node 2 Pod. | Pod. eee Oty
| | Seti awe Vv No need for data replication (like HDFS)
| Executrs | | Exeautors | | Executors | | Executors | Dataproc Synapse Y Checkpointing can be used for long lineage chains
6) Logging and Error Handling (6) Common PySpark Interview Questions
Use logging to track progress, errors and important events ;
© Handle exceptions to make jobs more robust @) What is the difference between RDD, DataFrame and Dataset?
Log important information like start time, record counts, etc @) Explain lazy evaluation in Spark
import. logging . = a imc, What is shuffle and when does it happen?
5 ; : . proper
logging. basicConfig( Level Logging. INFO, (INFO, WARNING, ERROR). ()) What is the difference between conlesce() and repartition)?
format="%(asctime)s - %(levelname)s - %( message)s ) VY log bostfend Wine ctadl
logger = logging. getLogger( _name__) facard cours 6) How does Spark achieve fault tolerance?
try: v U ~ block: : Kg
logger. info( "Reading input data”) y ine fei ©) Explain Catalyst optimizer and Tungsten.
df = spark.read.parquet("s3://data/input/”) ‘ . ; zs 5
logger. info(f*Total records: {df.count()}") eens (7) What are the different join types in PySpark?

except Exception as e:

vY Store * in a centralized
logger. error(f*Error while reading data: {str(e)}")

system (e.g. CloudWatch, How do you handle data skew in Spark?
Datadog) \

@) Be Cee ET Rage Best Practices for Production Worklonds

from pyspark.sql import SparkSession

© Read raw data from a source (eg $3) from pyspark.sql. functions import col oY Use proper cluster sizing (executors, memory, cores)
© Apply transformations (cleaning, deduplication, business logic). spark = aye —. ’ oo » — sa
e Write the processed data to a target $3/Delta/Parquet appName ipeline e broadcast joins for smal es
i ii we | poate) 7 Enalle:Alogtbia Quiry Exeation, (NE)
Read Tr Write a vY Cache frequently used data
® (Sours) ibis boby. hemes Logic) ® Cage df = spark.rend. parquet("s3://daba/raw/" v¥ Avoid unnecessary shuffles
df clean = 4 dropiaplicates( Cia) \ VW Use data formats like Parquet /Delta
im Qo _, filbor(col("is_walid!') == 4) VY Implement proper logging and monitoring
df_clean, write.mode( “overwrite") \ v e bad records and data quality checks
$3 partitionBy( “date” ) v Use decking for long jobs
an he (Processed Data) parquet(“s3://data/processed/") wv Test jobs in lower plo a before production.
wv Set up alerts for job failures.
Y Follow modular and reusable code structure
