---
title: SQL notes — merged
topic: databases
source_type: my-notes
note_kind: study-notes
source_file: studynotes/sql-notes-merged.md
---

# SQL Notes — Merged

Topic-merged study notes. Each topic appears once, and repeated material is folded into the topic it belongs to.

# 1. Foundations, DDL and Constraints

## 1.1 Core terms

**Data** is raw facts, such as a name, an age or a salary amount. On its own it means little.

A **database** is an organised collection of data stored electronically so it can be easily accessed, managed and updated. Think of it as a digital filing cabinet. Example: an e-commerce customer database that stores each customer's name, email, contact number and purchase history.

A **DBMS** (Database Management System) is the software that lets you create, store, manage and retrieve data. You never talk to the raw files on disk directly; you talk to the DBMS. Examples: MySQL, PostgreSQL, Oracle, SQL Server, SQLite.

Two main kinds of DBMS:
- **RDBMS (relational)** stores data in tables of rows and columns, and tables are related to each other. Examples: MySQL, PostgreSQL, Oracle, SQL Server.
- **NoSQL (non-relational)** stores data as key–value pairs, documents or graphs rather than fixed tables. Examples: MongoDB, Redis.

Vocabulary you need first:

| Term | Meaning |
|------|---------|
| Table | A grid of data, also called a *relation* |
| Row | One record, also called a *tuple* |
| Column | One field or attribute of every record |
| Field | One cell: one column's value in one row |

The hierarchy is Database → Table → Row (one record) → Column (one field).

## 1.2 SQL and MySQL

**SQL** (Structured Query Language) is the standard language for communicating with relational databases. You use it to store, retrieve, update and delete data, and to create and change database structures such as tables, views and indexes. Every statement ends with a semicolon. Example: `SELECT * FROM Employees;` returns every record in the table.

SQL and MySQL are often confused. **SQL is the language. MySQL is the software that uses SQL.** SQL is a standard developed by ANSI and works across Oracle, SQL Server, PostgreSQL and others. MySQL is an RDBMS developed by Oracle Corporation.

Case sensitivity:
- Keywords are case-insensitive. `SELECT` and `select` both work; by convention, write them in uppercase.
- Column names are usually not case-sensitive.
- Table names depend on the database and operating system. On Linux, MySQL table names are case-sensitive; on Windows they are not.
- MySQL compares strings case-insensitively by default. Use `BINARY` to force a case-sensitive comparison:

```sql
SELECT * FROM Employee WHERE BINARY Name = 'Vinay';
```

Given rows `(101, 'Vinay')` and `(102, 'VINAY')`, a normal `WHERE Name = 'Vinay'` returns both, but the `BINARY` version returns only row 101.

## 1.3 How a query runs

A query goes through a query language processor (parser and optimizer), then the DBMS engine (file manager and transaction manager), and finally reaches the physical database on disk.

- **Parsing** breaks the statement into tokens and checks its syntax.
- **Optimising** picks the best algorithm and access path.
- **The DBMS engine** finds the data on disk and keeps each operation safe and consistent.

You describe *what* you want and the optimizer decides *how*. That is why SQL is called a declarative language, and why indexes and execution plans matter (covered later in these notes).

## 1.4 The five command families

| Family | Full name | Purpose | Commands |
|--------|-----------|---------|----------|
| **DDL** | Data Definition Language | Defines or changes structure | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` |
| **DML** | Data Manipulation Language | Manages the data inside the structure | `INSERT`, `UPDATE`, `DELETE` |
| **DQL** | Data Query Language | Retrieves data | `SELECT` |
| **DCL** | Data Control Language | Controls access and permissions | `GRANT`, `REVOKE` |
| **TCL** | Transaction Control Language | Manages transactions | `COMMIT`, `ROLLBACK`, `SAVEPOINT` |

Memory hooks: DDL works on structure, DML works on data, and CRUD maps to INSERT, SELECT, UPDATE and DELETE. CREATE makes, ALTER changes, DROP deletes, and TRUNCATE empties.

`SELECT` is sometimes listed under DML and sometimes as its own family, DQL. Say DQL and mention that some books group it with DML.

Permissions examples:

```sql
GRANT SELECT ON Student TO john;
REVOKE ALL PRIVILEGES ON <object> FROM <user>;
```

Transactions: `COMMIT` saves everything since the transaction began, so you cannot commit only part of it. For a partial undo, use `SAVEPOINT` with `ROLLBACK TO`.

### ALTER vs UPDATE

| ALTER (DDL) | UPDATE (DML) |
|-------------|--------------|
| Adds, deletes or modifies columns | Changes the data in existing rows |
| Changes the table structure | Changes the data |
| A new column is initialised to NULL for existing rows | Sets the specified value on matching rows |

## 1.5 Data types

Data types tell the database what kind of value a column holds and how much space to reserve.

| Category | Types | Notes |
|----------|-------|-------|
| Whole numbers | `INT`, `BIGINT`, `SMALLINT`, `TINYINT` | Use `INT` for IDs and counts |
| Decimals | `DECIMAL(p,s)`, `NUMERIC(p,s)`, `FLOAT`, `DOUBLE` | Use `DECIMAL` for money; `FLOAT` has rounding errors |
| Text | `CHAR(n)`, `VARCHAR(n)`, `TEXT` | See the CHAR vs VARCHAR table below |
| Dates and times | `DATE`, `TIME`, `DATETIME`, `TIMESTAMP` | `TIMESTAMP` usually stores time-zone-aware instants |
| True or false | `BOOLEAN` / `BIT` | |
| Semi-structured | `JSON`, `XML` | Covered in the JSON section |

**CHAR vs VARCHAR**

| Criterion | CHAR | VARCHAR |
|-----------|------|---------|
| Full form | Character | Variable character |
| Storage | Fixed length | Variable length |
| Memory | Always uses the full length, even if the value is shorter | Uses only the space the data needs, plus one or two bytes for the length |
| Performance | Faster for fixed-size data | Slower when sizes vary |
| Padding | Pads with spaces to the fixed length | No padding |
| Use case | Consistent lengths: PIN codes, gender, country codes | Varying lengths: names, addresses |

```sql
CREATE TABLE Person (
    Name    CHAR(10),      -- always takes 10 bytes
    Address VARCHAR(200)   -- takes only what it needs
);
```

## 1.6 Creating and changing tables

`CREATE TABLE` builds a new table. The example below creates an empty table with four columns:

```sql
CREATE TABLE User (
    FirstName VARCHAR(50),
    LastName  VARCHAR(50),
    Email_id  VARCHAR(100),
    Password  VARCHAR(50)
);
```

`ALTER TABLE` changes an existing table:

```sql
-- Add a column
ALTER TABLE Student ADD email VARCHAR(50);

-- Change a column's type (MySQL/Oracle, then PostgreSQL)
ALTER TABLE Student MODIFY age INT;
ALTER TABLE products ALTER COLUMN product_name TYPE VARCHAR(255);

-- Remove a column
ALTER TABLE Student DROP COLUMN email;

-- Rename a column or a table
ALTER TABLE customers RENAME COLUMN phone TO phone_number;
ALTER TABLE clients RENAME TO customers;
```

Adding a NOT NULL column to a table that already has rows needs a default, or the existing rows would break the constraint:

```sql
ALTER TABLE employees ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE orders ADD COLUMN created_at TIMESTAMP NOT NULL DEFAULT NOW();
```

To rename a table without breaking code that still uses the old name, rename it and leave a view behind under the old name:

```sql
ALTER TABLE clients RENAME TO customers;
CREATE VIEW clients AS SELECT * FROM customers;
```

## 1.7 DROP vs TRUNCATE vs DELETE

```sql
DROP TABLE table_name;                     -- removes the table and its structure
TRUNCATE TABLE table_name;                 -- removes all rows, keeps the empty table
DELETE FROM table_name WHERE condition;    -- removes chosen rows
```

| Feature | DELETE | TRUNCATE | DROP |
|---------|--------|----------|------|
| Family | DML | DDL | DDL |
| Removes | Specific rows | All rows | The whole table |
| `WHERE` clause | Yes | No | No |
| Table structure | Stays | Stays | Removed |
| Rollback | Yes, inside a transaction | No in most RDBMS | No |
| Logging | Logs each deleted row | Minimal logging; deallocates pages rather than logging row deletions | — |
| Speed | Slow, row by row | Fast | Fastest |
| Identity or auto-increment | Keeps its current value | Resets to the seed | Gone with the table |

Once a table is dropped, the data cannot be recovered. Use `DELETE` for conditional removal, `TRUNCATE` to empty a table quickly when rollback is not needed, and `DROP` to remove the data and the table itself.

## 1.8 Constraints

Constraints are the rules applied to a table's data. They are also called integrity constraints because they keep the data correct. Put them in the database itself, not only in application code, so that an application bug cannot bypass them. Design them in from the start, because retrofitting constraints onto dirty data is painful.

| Constraint | Meaning | Syntax | Example |
|-----------|---------|--------|---------|
| NOT NULL | The column must have a value | `col TYPE NOT NULL` | `age INT NOT NULL` |
| UNIQUE | Values in the column are distinct | `col TYPE UNIQUE` | `email VARCHAR(100) UNIQUE` |
| PRIMARY KEY | Uniquely identifies each row | `col TYPE PRIMARY KEY` | `id INT PRIMARY KEY` |
| FOREIGN KEY | Links two tables | `col TYPE FOREIGN KEY REFERENCES parent(col)` | `dept_id INT FOREIGN KEY REFERENCES Department(dept_id)` |
| CHECK | Values must satisfy a condition | `CONSTRAINT name CHECK (condition)` | `age INT CHECK (age >= 18)` |
| DEFAULT | Value used when none is given | `col TYPE DEFAULT value` | `status VARCHAR(10) DEFAULT 'Active'` |
| AUTO_INCREMENT / IDENTITY | Generates a unique sequential number | `col INT AUTO_INCREMENT` | `id INT AUTO_INCREMENT` |
| INDEX | Speeds up reads | `CREATE INDEX ix ON t(col)` | covered in the indexing section |

**NOT NULL** prevents NULL values in mandatory columns:

```sql
CREATE TABLE Employees (
    Name  VARCHAR(50) NOT NULL,   -- must always have a value
    Email VARCHAR(100)            -- may be NULL
);
```

**DEFAULT** fills in a value when an insert omits the column:

```sql
CREATE TABLE Employees (
    EmpID  INT,
    Salary DECIMAL(10,2) DEFAULT 5000
);
INSERT INTO Employees (EmpID) VALUES (1);   -- Salary becomes 5000
```

**AUTO_INCREMENT** generates unique numbers, usually for a primary key. It starts at 1 and goes up by 1:

```sql
CREATE TABLE Employees (
    EmployeeID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(50)
);
```

Adding constraints to an existing table:

```sql
ALTER TABLE employees ADD CONSTRAINT chk_salary_positive CHECK (salary > 0);
ALTER TABLE employees ADD CONSTRAINT uq_employee_email UNIQUE (email);

-- Remove orphan rows first, or the foreign key will fail
DELETE FROM orders WHERE customer_id NOT IN (SELECT customer_id FROM customers);
ALTER TABLE orders ADD CONSTRAINT fk_orders_customer
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id);

-- Composite primary key on a junction table
ALTER TABLE enrollments ADD CONSTRAINT pk_enrollments PRIMARY KEY (student_id, course_id);

-- Self-referencing foreign key for a manager hierarchy
ALTER TABLE employees ADD CONSTRAINT fk_manager
    FOREIGN KEY (manager_id) REFERENCES employees(id);
```

**ON DELETE CASCADE** deletes related child rows automatically when the parent row is deleted:

```sql
ALTER TABLE order_items
DROP CONSTRAINT fk_order_items_order,
ADD CONSTRAINT fk_order_items_order
FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE;
```

A table can have multiple foreign keys, one for each parent table it relates to. A CHECK constraint is the right tool when values must meet a business rule, such as `age >= 18`.

## 1.9 Keys

**Primary key.** A column or combination of columns that uniquely identifies each row. It cannot contain duplicates or NULL. A table can have only one, and it automatically creates a unique clustered index.

```sql
CREATE TABLE tablename (
    column1 datatype,
    column2 datatype,
    PRIMARY KEY (column1)
);
```

Example: in a table with Roll No, Name and Address, the names and addresses repeat (two people live in Delhi), but Roll No is unique, so Roll No is the primary key.

**Foreign key.** A column in one table that refers to the primary key of another table. It creates the relationship and enforces referential integrity. It can contain duplicates and NULLs. It is the parent–child link: a `Department` table is the parent, and a `Student` table is the child with `dept_id` as the foreign key pointing to `Department.dept_id`.

| id (PK) | name | dept_id (FK) | age |
|---------|------|--------------|-----|
| 1 | Abhi | 10 | 22 |
| 2 | Ravi | 20 | 23 |
| 3 | Sita | 10 | 21 |

| dept_id (PK) | dept_name |
|--------------|-----------|
| 10 | IT |
| 20 | HR |
| 30 | Finance |

Mark scores can be linked the same way. Add the roll number to a `Result` table, where it acts as a foreign key, so you can look up a student's marks.

```sql
CREATE TABLE tablename (
    column1 datatype,
    column2 datatype,
    FOREIGN KEY (column1) REFERENCES ParentTable(PrimaryKeyColumn)
);
```

**UNIQUE key.** Ensures all values in a column are distinct. It allows one NULL in most databases, you can define several per table, and it creates a unique non-clustered index.

**Candidate key.** A column or set of columns that could serve as the primary key. A table can have several candidate keys but only one primary key. The primary key is the candidate you chose.

| | Primary key | UNIQUE key |
|--|-------------|------------|
| Purpose | Identifies each row | Enforces uniqueness without identifying the row |
| NULL allowed | No | One NULL, in most databases |
| Count per table | One | Several |
| Index | Unique clustered | Unique non-clustered |

A unique constraint enforces uniqueness on one or more columns. A unique index does that and also speeds up queries. Most engines implement the constraint with an index.

| Key | Summary |
|-----|---------|
| Primary key | Uniquely identifies each row; never NULL or duplicate |
| Foreign key | References another table's primary key to maintain a relationship |
| Candidate key | Any column set that could be the primary key |

**Database vs schema.** A database is a container for tables, views, indexes and procedures. A schema is a container inside a database that holds objects and defines their ownership.

```sql
CREATE SCHEMA reporting;
ALTER TABLE monthly_sales_summary SET SCHEMA reporting;
```

## 1.10 Normalization and denormalization

**Normalization** organises data to reduce redundancy and improve integrity, by splitting large tables into smaller related tables. Benefits: less redundancy, more consistency, simpler maintenance, and better integrity.

The normal forms:
1. **1NF**: each column holds atomic (indivisible) values, with no repeating column groups.
2. **2NF**: no partial dependency. Every non-key column depends on the whole primary key.
3. **3NF**: no transitive dependency. Non-key columns depend only on the key, not on other non-key columns.
4. **BCNF**: every determinant is a candidate key.
5. **4NF**: no multi-valued dependencies.
6. **5NF** (project-join normal form): no join dependencies.

Example. An unnormalised table repeats the department name and location on every employee row:

| EmployeeID | EmployeeName | Department | DepartmentLocation |
|------------|--------------|------------|--------------------|
| 101 | Vinay | IT | Bangalore |
| 102 | Awadhesh | IT | Bangalore |

Split it into an Employee table (`EmployeeID`, `EmployeeName`, `DepartmentID`) and a Department table (`DepartmentID`, `DepartmentName`, `Location`). If IT moves office, you now change one row instead of thousands.

**Denormalization** deliberately adds redundancy, combining tables or repeating data, to make reads faster. It reduces the number of joins and is common in data warehouses and reporting systems. The trade-off is more redundancy. In the example above, storing `DepartmentName` directly on the employee row speeds up retrieval but repeats the name.


---

# 2. Working with Data: DML, Filtering and Ordering

## 2.1 INSERT

`INSERT` adds rows to a table. The number of values must match the number of columns listed.

```sql
INSERT INTO tableName (column1, column2, ...)
VALUES (value1, value2, ...);

INSERT INTO USER (FirstName, LastName, Email_id, Password)
VALUES ('Jai', 'Sharma', 'abc@gmail.com', 'abc#123');
```

Several rows in one statement:

```sql
INSERT INTO USER (FirstName, LastName, Email_id, Password)
VALUES ('Jai',  'Sharma', 'abc@gmail.com', '123'),
       ('Jaya', 'Sharma', 'xyz@gmail.com', 'abc');
```

Inserting into a table that already has rows only adds to the end. Starting from `Jai Kumar (10)`, `Jaya Singh (15)` and `Amit Sharma (20)`, the statement `INSERT INTO user (FirstName, LastName, Age) VALUES ('abc', 'xyz', 25);` adds a fourth row, `abc xyz 25`.

## 2.2 SELECT

`SELECT` retrieves data. Name the columns you want, or use `*` for every column:

```sql
SELECT FirstName FROM USER;     -- returns Jai, Jaya, Amit
SELECT * FROM tableName;
```

In production code, avoid `SELECT *`. Naming columns cuts network traffic and lets an index cover the query.

## 2.3 UPDATE

`UPDATE` changes existing rows. `SET` says which columns to change.

```sql
UPDATE table_name
SET column1 = value1, column2 = value2
WHERE some_column = some_value;

UPDATE USERS SET age = age + 1;   -- no WHERE: every row is updated
```

An `UPDATE` without `WHERE` changes every row. That is intentional in this example, but usually it's a bug.

## 2.4 DELETE

`DELETE` removes rows. Once committed it cannot be reversed, and without a `WHERE` clause it removes all rows.

```sql
DELETE FROM tablename WHERE condition;
DELETE FROM Student WHERE id = 1;
```

## 2.5 NULL values

`NULL` means missing or unknown. It is not zero, not an empty string and not FALSE. NULL means "we don't know."

```sql
INSERT INTO tablename (column1, column2) VALUES (value1, NULL);
```

You cannot test NULL with `=`, because NULL is never equal to anything, not even another NULL. Use `IS NULL` and `IS NOT NULL`:

```sql
SELECT column1, column2 FROM table_name WHERE column2 IS NULL;
SELECT column1, column2 FROM table_name WHERE column1 IS NOT NULL;
SELECT * FROM employees WHERE manager_id IS NULL;
```

Five ways to handle NULLs:

1. `IS NULL` and `IS NOT NULL` check for NULL, as above.
2. `COALESCE()` returns the first non-NULL value from a list of expressions:
   ```sql
   SELECT name, COALESCE(phone_number, 'Not Provided') AS contact FROM customers;
   ```
3. `IFNULL()` (MySQL), `NVL()` (Oracle) and `ISNULL()` (SQL Server) replace NULL with a value:
   ```sql
   SELECT NVL(Salary, 0) FROM Employees;      -- Oracle
   SELECT IFNULL(Salary, 0) FROM Employees;   -- MySQL
   ```
4. `NULLIF(a, b)` returns NULL when the two expressions are equal. It is useful for avoiding divide-by-zero:
   ```sql
   SELECT total / NULLIF(count_value, 0) FROM t;
   ```
5. `CASE` labels rows based on NULL:
   ```sql
   SELECT name,
          CASE WHEN salary IS NULL THEN 'Unknown' ELSE 'Known' END AS salary_status
   FROM employees;
   ```

NULL in aggregates is a common interview question:
- `COUNT(*)` counts all rows, including those with NULLs.
- `COUNT(column)` counts only the non-NULL values in that column.
- `SUM`, `AVG`, `MAX` and `MIN` ignore NULLs.
- If every value is NULL, `SUM` and `AVG` return NULL, not 0.

## 2.6 WHERE and comparison operators

`WHERE` filters rows before any grouping. It also works with `UPDATE` and `DELETE`.

```sql
SELECT FirstName, LastName FROM USER WHERE Age > 20;
```

| Operator | Meaning | Example |
|----------|---------|---------|
| `=` | Equal | `age = 22` |
| `>` | Greater than | `salary > 50000` |
| `<` | Less than | `age < 30` |
| `>=` | Greater than or equal | `salary >= 40000` |
| `<=` | Less than or equal | `age <= 25` |
| `!=` or `<>` | Not equal | `dept != 'HR'` |

## 2.7 AND, OR and NOT

- `AND` is true only if both conditions are true.
- `OR` is true if either condition is true.
- `NOT` reverses a condition.

```sql
WHERE age > 20 AND dept = 'IT'
WHERE salary > 50000 OR dept = 'HR'
WHERE NOT (dept = 'HR')
```

`AND` binds more tightly than `OR`, which causes a classic bug. Use parentheses:

```sql
-- These mean different things
WHERE a = 1 OR a = 2 AND b = 3
WHERE (a = 1 OR a = 2) AND b = 3
```

## 2.8 DISTINCT

`DISTINCT` returns unique values. With several columns, it removes duplicate combinations, not duplicates in each column.

```sql
SELECT DISTINCT Password FROM USER;    -- returns 123 and xyz
```

If you add `DISTINCT` to hide duplicate rows after a join, you likely have a join fan-out bug. `DISTINCT` hides the symptom. Fixing the join or pre-aggregating fixes the cause.

## 2.9 BETWEEN, IN and LIKE

`BETWEEN` tests a range, inclusive at both ends:

```sql
SELECT * FROM employees WHERE salary BETWEEN 40000 AND 80000;
```

`IN` tests against a list. It is cleaner than a chain of ORs:

```sql
SELECT * FROM employees WHERE job_title IN ('Manager', 'Director');
```

`LIKE` matches patterns. `%` stands for zero or more characters, and `_` stands for exactly one character:

| Pattern | Matches |
|---------|---------|
| `'A%'` | Starts with A |
| `'%n'` | Ends with n |
| `'%an%'` | Contains "an" |
| `'%an_'` | "an" followed by exactly one character |
| `'% %'` | Contains a space (more than one word) |

```sql
SELECT * FROM employees WHERE name LIKE 'A%';
SELECT * FROM employees WHERE email NOT LIKE '%@%';   -- rough check for invalid emails
```

## 2.10 ORDER BY

`ORDER BY` sorts the result. `ASC` is the default and `DESC` reverses it. You can sort by several columns.

```sql
SELECT * FROM user ORDER BY Age;
SELECT name, salary FROM Employee ORDER BY salary DESC, name ASC;
```

`GROUP BY` and `ORDER BY` do different jobs. `GROUP BY` combines rows that share values, usually with an aggregate such as `COUNT`, `SUM` or `AVG`, and comes before `ORDER BY`. `ORDER BY` sorts the final rows and never needs an aggregate.

## 2.11 LIMIT, TOP and FETCH FIRST

The syntax for limiting rows depends on the database:

```sql
SELECT * FROM Employee LIMIT 5;                      -- MySQL, PostgreSQL, SQLite
SELECT TOP 5 * FROM Employee;                        -- SQL Server
SELECT * FROM Employee FETCH FIRST 5 ROWS ONLY;      -- Oracle, and ANSI standard
```

Top N, with `ORDER BY`:

```sql
SELECT DISTINCT Salary FROM Employee ORDER BY Salary DESC LIMIT 3;
```

`OFFSET` skips rows. That is the basis of pagination, and of "Nth highest":

```sql
-- 3rd highest salary: skip the top 2, take the next one
SELECT DISTINCT Salary FROM Employee ORDER BY Salary DESC LIMIT 1 OFFSET 2;
```

## 2.12 Aliases

An alias is a temporary name for a column or table. Table aliases are required for self joins, where the same table appears twice:

```sql
SELECT name AS employee_name, salary AS monthly_salary FROM Employee;

SELECT e.name, e.dept FROM Employee e WHERE e.salary > 50000;
```

## 2.13 Execution order

You write a query in one order, and the database runs it in another:

```
Written:   SELECT → FROM → JOIN → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT
Executed:  FROM → JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```

Each step:
1. **FROM** chooses the tables.
2. **JOIN** combines them.
3. **WHERE** filters individual rows.
4. **GROUP BY** builds the groups.
5. **HAVING** filters the groups.
6. **SELECT** picks the columns and creates the aliases.
7. **ORDER BY** sorts the result.
8. **LIMIT** caps how many rows come back.

This order explains three common results:
- `WHERE COUNT(*) > 2` is an error, because `WHERE` runs before grouping, so the aggregate doesn't exist yet. Use `HAVING`.
- An alias created in `SELECT` cannot be used in `WHERE`, because `WHERE` runs first.
- An alias created in `SELECT` can be used in `ORDER BY`, because `ORDER BY` runs after `SELECT`.

A simple way to build a query: choose columns (`SELECT`), choose tables (`FROM`), filter rows (`WHERE`), sort (`ORDER BY`), and optionally limit (`LIMIT`).

### Worked examples

These examples use one table. They were run in SQLite, and the outputs below are the results.

```sql
CREATE TABLE employees (id INT PRIMARY KEY, name VARCHAR(50), dept VARCHAR(20), salary INT);
INSERT INTO employees VALUES
 (1,'Ann','IT',60000),(2,'Bo','IT',50000),(3,'Cy','IT',70000),
 (4,'Di','HR',45000),(5,'Ed','HR',48000),(6,'Flo','Ops',52000);
```

| id | name | dept | salary |
|----|------|------|--------|
| 1 | Ann | IT | 60000 |
| 2 | Bo | IT | 50000 |
| 3 | Cy | IT | 70000 |
| 4 | Di | HR | 45000 |
| 5 | Ed | HR | 48000 |
| 6 | Flo | Ops | 52000 |

1. **`WHERE` cannot use an aggregate.** `SELECT dept, COUNT(*) FROM employees WHERE COUNT(*) > 2 GROUP BY dept;` fails with `misuse of aggregate: COUNT()`.

2. **`HAVING` is the fix.** `SELECT dept, COUNT(*) AS n FROM employees GROUP BY dept HAVING COUNT(*) > 2;` returns `IT | 3`.

3. **An alias works in `ORDER BY`.** `SELECT name, salary * 12 AS yearly FROM employees ORDER BY yearly DESC;` returns Cy 840000, Ann 720000, Flo 624000, Bo 600000, Ed 576000, Di 540000.

4. **In `WHERE`, repeat the expression.** `SELECT name, salary * 12 AS yearly FROM employees WHERE salary * 12 > 600000;` returns Ann 720000, Cy 840000, Flo 624000.

5. **Alias in `WHERE` is not portable.** `WHERE yearly > 600000` works in SQLite but fails in standard SQL, PostgreSQL and SQL Server with `column "yearly" does not exist`. Don't judge legality from SQLite alone.

6. **`WHERE` and `HAVING` together.**
   ```sql
   SELECT dept, AVG(salary) AS avg_sal
   FROM employees
   WHERE salary > 46000
   GROUP BY dept
   HAVING AVG(salary) > 50000
   ORDER BY avg_sal DESC;
   -- IT | 60000.0
   -- Ops | 52000.0
   ```
   `WHERE` removes Di (45000). `GROUP BY` makes IT, HR (Ed only) and Ops. `HAVING` drops HR, whose average is 48000. `ORDER BY` uses the alias because `SELECT` has already run.

7. **`WHERE` changes what gets counted.**
   ```sql
   SELECT dept, COUNT(*) AS n FROM employees WHERE salary > 50000 GROUP BY dept;
   -- IT | 2     (Bo, at exactly 50000, is removed before counting)
   -- Ops | 1    (HR disappears: nobody there earns over 50000)
   ```

8. **`DISTINCT`, `ORDER BY` and `LIMIT` in order.** `SELECT DISTINCT dept FROM employees ORDER BY dept DESC LIMIT 2;` returns Ops, then IT.

9. **Alias in `HAVING` is not portable.** `HAVING n > 2` works in SQLite and MySQL but fails in PostgreSQL and standard SQL. Use `HAVING COUNT(*) > 2`, which works everywhere.

### From a sentence to a query

| Phrase in the problem | Clause |
|-----------------------|--------|
| A condition on each row ("employees earning...", "in IT") | `WHERE` |
| "For each X" | `GROUP BY X` |
| A condition on a group's total ("departments with at least 2") | `HAVING` |
| "Highest or lowest first" | `ORDER BY ... DESC or ASC` |
| "The top N" | `LIMIT N` |

The deciding question for `WHERE` versus `HAVING` is **when** the condition applies. "Of the employees earning more than 46,000, the average" filters people before averaging, so use `WHERE`. "Departments whose average is above 50,000" filters groups after averaging, so use `HAVING`.

**The `GROUP BY` rule:** every column in `SELECT` must be in `GROUP BY` or inside an aggregate. After grouping, a plain column like `name` has several values per group, and the database cannot choose one. Standard SQL and PostgreSQL raise an error, while SQLite quietly shows a value from an arbitrary row, which is not portable.

Clause order when writing: `SELECT`, `FROM`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`. A query always needs `FROM`. Text values use single quotes (`'IT'`). Standard SQL reads double quotes as a column name.

### Practice problems

1. **"List each department with its employee count, only departments with at least 2 employees, largest first."** Group by department, count the rows, filter groups with `HAVING COUNT(*) >= 2`, and sort descending:
   ```sql
   SELECT dept, COUNT(*) AS n FROM employees GROUP BY dept HAVING COUNT(*) >= 2 ORDER BY n DESC;
   -- IT | 3
   -- HR | 2
   ```
   Ops has one employee, so `HAVING` drops it. `HAVING` uses `COUNT(*)` rather than the alias `n` so that it works everywhere.

2. **"Names and salaries of IT employees earning more than 55,000, highest first."** Each row is one employee, so no grouping is needed:
   ```sql
   SELECT name, salary FROM employees WHERE salary > 55000 AND dept = 'IT' ORDER BY salary DESC;
   -- Cy | 70000
   -- Ann | 60000
   ```

3. **"For each department, the highest salary among employees earning less than 70,000."** The 70,000 test applies to people, so it goes in `WHERE`:
   ```sql
   SELECT dept, MAX(salary) AS max_salary FROM employees WHERE salary < 70000 GROUP BY dept;
   -- HR | 48000
   -- IT | 60000
   -- Ops | 52000
   ```
   If the test were `HAVING MAX(salary) < 70000` instead, Cy's 70000 would be IT's maximum, and the whole IT department would be removed. `WHERE` removes the person and keeps IT at 60000. Don't put `name` in the `SELECT` list, because it is neither grouped nor aggregated. Getting the name of the highest earner needs a subquery or a window function, covered later.


---

# 3. Summarising Data: Aggregates, Grouping, CASE and Functions

## 3.1 Aggregate functions

Aggregate functions work across many rows and return one value.

| Function | Returns | Example |
|----------|---------|---------|
| `COUNT(*)` | Number of rows | `SELECT COUNT(*) FROM Employee;` |
| `SUM()` | Total of numeric values | `SELECT SUM(Salary) FROM Employee;` |
| `AVG()` | Average of numeric values | `SELECT AVG(Salary) FROM Employee;` |
| `MAX()` | Highest value | `SELECT MAX(Salary) FROM Employee;` |
| `MIN()` | Lowest value | `SELECT MIN(Salary) FROM Employee;` |

Others: `STDDEV()`, `VARIANCE()`, `GROUP_CONCAT()` (MySQL) and `STRING_AGG()` (PostgreSQL).

The NULL rules from the foundations section apply: `COUNT(*)` counts every row, `COUNT(column)` counts non-NULL values, and `SUM`, `AVG`, `MAX` and `MIN` ignore NULLs.

```sql
SELECT UPPER(Name) AS Name_Upper,
       COUNT(*)    AS Total_Employees,
       AVG(Salary) AS Avg_Salary,
       MAX(Salary) AS Max_Salary
FROM Employee
WHERE Department = 'IT';
```

## 3.2 GROUP BY

`GROUP BY` collapses rows that share values into one summary row per group, such as the number of customers in each city. It runs after `WHERE` and before `ORDER BY`.

```sql
SELECT column1, AGG_FUNC(column2)
FROM table_name
GROUP BY column1, column2, ...;
```

Total salary per department:

```sql
SELECT Dept,
       COUNT(*)    AS Total_Employees,
       SUM(Salary) AS Total_Salary,
       AVG(Salary) AS Avg_Salary
FROM Employee
GROUP BY Dept;
```

| Dept | Total_Employees | Total_Salary | Avg_Salary |
|------|-----------------|--------------|------------|
| IT | 3 | 147000 | 49000.00 |
| HR | 2 | 97000 | 48500.00 |
| Finance | 2 | 69000 | 34500.00 |

To picture it: start with raw rows, such as Abhi (IT, 50000), Ravi (IT, 45000), Sita (HR, 52000), Neha (HR, 45000), Omar (Finance, 30000) and Priya (Finance, 39000). Grouping by `Dept` turns those six rows into three: Finance (2 employees, total 69000), HR (2, total 97000) and IT (2, total 95000).

**The golden rule:** every column in `SELECT` that isn't aggregated must appear in `GROUP BY`.

More examples:

```sql
SELECT category, SUM(amount) AS total_sales FROM Sales GROUP BY category;
SELECT DepartmentID, COUNT(*) AS EmployeeCount FROM Employees GROUP BY DepartmentID;
SELECT DepartmentID, MAX(Salary) AS HighestSalary FROM Employees GROUP BY DepartmentID;
```

## 3.3 HAVING and WHERE

`HAVING` filters groups after grouping, and it can use aggregate functions. `WHERE` filters rows before grouping and cannot use aggregates.

```sql
SELECT Dept, COUNT(*) AS Total_Employees
FROM Employee
GROUP BY Dept
HAVING COUNT(*) > 2;
```

| Aspect | WHERE | HAVING |
|--------|-------|--------|
| When it applies | Before grouping, on rows | After grouping, on groups |
| Aggregates allowed | No | Yes |
| Used with | `SELECT`, `UPDATE`, `DELETE` | `SELECT` with `GROUP BY` |
| Performance | Filters early, so fewer rows to group | Runs after grouping |

Both together:

```sql
SELECT department_id, COUNT(*) AS emp_count
FROM employees
WHERE salary > 30000       -- 1. filter rows first
GROUP BY department_id     -- 2. then group
HAVING COUNT(*) > 5;       -- 3. then filter groups
```

Filter as much as you can in `WHERE`. Fewer rows reach the grouping step.

## 3.4 CASE WHEN

`CASE` adds if-else logic to SQL. It works in `SELECT`, `WHERE`, `ORDER BY` and inside aggregates.

```sql
CASE
    WHEN condition1 THEN result1
    WHEN condition2 THEN result2
    ELSE resultN
END AS alias
```

Salary levels:

```sql
SELECT Name, Salary,
       CASE
           WHEN Salary >= 70000 THEN 'High'
           WHEN Salary >= 40000 THEN 'Medium'
           ELSE 'Low'
       END AS Salary_Level
FROM Employee;
```

Conditional aggregation puts several categories side by side, which is how pivots and conditional counts are written:

```sql
SELECT DATE_TRUNC('month', sale_date) AS month,
       SUM(CASE WHEN channel = 'online'   THEN amount ELSE 0 END) AS online_revenue,
       SUM(CASE WHEN channel = 'in_store' THEN amount ELSE 0 END) AS in_store_revenue
FROM sales
GROUP BY DATE_TRUNC('month', sale_date);
```

An aging report that buckets unpaid invoices by how long they're overdue:

```sql
SELECT
  CASE
    WHEN CURRENT_DATE - due_date <= 30 THEN '0-30'
    WHEN CURRENT_DATE - due_date <= 60 THEN '31-60'
    WHEN CURRENT_DATE - due_date <= 90 THEN '61-90'
    ELSE '90+'
  END AS aging_bucket,
  SUM(amount_due) AS total_due
FROM invoices
WHERE paid = FALSE
GROUP BY 1;
```

## 3.5 Functions

A function is a built-in formula that takes input and returns a value. Functions calculate, change, format and convert data.

### String functions

| Function | Description | Example | Result |
|----------|-------------|---------|--------|
| `UPPER()` | Upper case | `SELECT UPPER('abhi');` | `ABHI` |
| `LOWER()` | Lower case | `SELECT LOWER('ABHI');` | `abhi` |
| `LENGTH()` / `LEN()` | Length | `SELECT LENGTH('tajamul');` | `8` |
| `CONCAT()` | Joins strings | `SELECT CONCAT('Abhi',' ','Khan');` | `Abhi Khan` |
| `SUBSTRING()` | Part of a string | `SELECT SUBSTRING('tajamul',1,4);` | `taja` |

Also: `TRIM()`, `REPLACE()`, `INITCAP()`, `REVERSE()`, `POSITION()` or `INSTR()`, and `LPAD()` or `RPAD()`.

Patterns worth knowing:

```sql
-- Concatenate (PostgreSQL)
SELECT first_name || ' ' || last_name AS full_name FROM employees;

-- Extract the domain from an email
SELECT email, SUBSTRING(email FROM POSITION('@' IN email) + 1) AS domain FROM employees;

-- Position of a substring
SELECT email, POSITION('mail' IN email) AS position_in_string FROM employees;

-- Trim and replace
SELECT TRIM(product_name) AS cleaned_name FROM products;
SELECT product_name, REPLACE(product_name, ' ', '_') AS slug FROM products;

-- Reverse a string
SELECT name, REVERSE(name) AS reversed_name FROM customers;

-- Longest name
SELECT name, LENGTH(name) AS name_length FROM employees ORDER BY LENGTH(name) DESC LIMIT 1;

-- Count vowels: total length minus length after removing the vowels
SELECT name,
       LENGTH(name) -
       LENGTH(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(
         LOWER(name), 'a', ''), 'e', ''), 'i', ''), 'o', ''), 'u', '')) AS vowel_count
FROM employees;

-- Regex (PostgreSQL)
SELECT * FROM employees WHERE name ~ '^[A-Za-z ]+$';       -- letters only
SELECT * FROM customers WHERE phone !~ '^[0-9]{10}$';       -- not a 10-digit number

-- Case-insensitive duplicates
SELECT LOWER(name) AS name_lower, COUNT(*)
FROM employees
GROUP BY LOWER(name)
HAVING COUNT(*) > 1;
```

### Numeric functions

| Function | Description | Example | Result |
|----------|-------------|---------|--------|
| `ROUND()` | Rounds to n decimals | `SELECT ROUND(123.456, 2);` | `123.46` |
| `CEIL()` / `CEILING()` | Rounds up | `SELECT CEIL(45.2);` | `46` |
| `FLOOR()` | Rounds down | `SELECT FLOOR(45.8);` | `45` |
| `ABS()` | Absolute value | `SELECT ABS(-25);` | `25` |

Also: `POWER()`, `MOD()`, `CAST()` and `CONVERT()`.

`MOD()` separates even and odd values, since the remainder is 0 or 1:

```sql
SELECT * FROM Employee WHERE MOD(EmpID, 2) = 0;   -- even
SELECT * FROM Employee WHERE MOD(EmpID, 2) = 1;   -- odd
```

### Date functions

| Function | Description | Example | Sample result |
|----------|-------------|---------|---------------|
| `NOW()` / `CURRENT_TIMESTAMP` | Current date and time | `SELECT NOW();` | `2025-05-28 14:30:25` |
| `CURDATE()` / `CURRENT_DATE` | Current date | `SELECT CURDATE();` | `2025-05-28` |
| `DATEDIFF()` | Days between two dates | `SELECT DATEDIFF('2025-05-28','2025-05-01');` | `27` |
| `DATEADD()` / `DATE_ADD()` | Adds an interval | `SELECT DATEADD(DAY, 7, '2025-05-28');` | `2025-06-04` |

Also: `EXTRACT()`, `DATE_TRUNC()`, `TO_CHAR()`, `FORMAT()` and `AGE()`.

Calculating age from date of birth, in MySQL:

```sql
-- Accurate: days divided by 365.25, rounded down
SELECT Name, FLOOR(DATEDIFF(CURDATE(), DOB) / 365.25) AS Age FROM Employees;

-- Simple: year difference
SELECT Name, YEAR(CURDATE()) - YEAR(DOB) AS Age FROM Employees;
```

In PostgreSQL:

```sql
SELECT name, dob, EXTRACT(YEAR FROM AGE(CURRENT_DATE, dob)) AS age FROM employees;
```

Common date filters and groupings:

```sql
-- Joined in the last 6 months
SELECT * FROM employees WHERE join_date >= CURRENT_DATE - INTERVAL '6 months';

-- Joined in the last 3 months (MySQL)
SELECT * FROM Employees WHERE DATEDIFF(CURDATE(), JoinDate) <= 90;
SELECT * FROM Employees WHERE JoinDate >= DATE_ADD(CURDATE(), INTERVAL -3 MONTH);

-- Hired this calendar year
SELECT * FROM employees
WHERE EXTRACT(YEAR FROM join_date) = EXTRACT(YEAR FROM CURRENT_DATE);

-- Orders placed on weekends (0 = Sunday, 6 = Saturday)
SELECT * FROM orders WHERE EXTRACT(DOW FROM order_date) IN (0, 6);

-- Work anniversary this month
SELECT * FROM employees
WHERE EXTRACT(MONTH FROM join_date) = EXTRACT(MONTH FROM CURRENT_DATE);

-- Monthly active users
SELECT DATE_TRUNC('month', activity_date) AS month, COUNT(DISTINCT user_id) AS active_users
FROM user_activity
GROUP BY DATE_TRUNC('month', activity_date);

-- Weekly sign-ups
SELECT DATE_TRUNC('week', signup_date) AS week, COUNT(*) AS new_customers
FROM customers GROUP BY DATE_TRUNC('week', signup_date);

-- Quarterly sales
SELECT EXTRACT(QUARTER FROM sale_date) AS quarter, SUM(amount) AS total_sales
FROM sales GROUP BY EXTRACT(QUARTER FROM sale_date);

-- Busiest day of the week
SELECT TO_CHAR(order_date, 'Day') AS day_of_week, COUNT(*) AS total_orders
FROM orders
GROUP BY TO_CHAR(order_date, 'Day')
ORDER BY total_orders DESC
LIMIT 1;

-- Orders in the last 24 hours
SELECT * FROM orders WHERE order_timestamp >= NOW() - INTERVAL '24 hours';

-- Days employed
SELECT name, join_date, CURRENT_DATE - join_date AS days_employed FROM employees;

-- Shipping took more than 5 days
SELECT * FROM orders WHERE shipped_date - order_date > 5;

-- Convert a UTC timestamp to another time zone
SELECT order_id, order_timestamp AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Kolkata' AS local_time
FROM orders;
```

### Nesting and percentages

Functions can nest:

```sql
SELECT UPPER(SUBSTRING(Name, 1, 3)) FROM Employee;
SELECT ROUND(AVG(Salary), 2) FROM Employee;
```

Percentage of employees in each department:

```sql
SELECT DepartmentID,
       COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Employees) AS Percentage
FROM Employees
GROUP BY DepartmentID;
```

Multiply by `100.0`, not `100`. Integer division would truncate the result to 0.


---

# 4. Combining Tables: Joins, Set Operators and Advanced Joins

Joins combine rows from two or more tables through a related column. They make normalisation practical: you split data into clean tables, then join them back together when you need them.

Six join types:
1. **INNER JOIN**: only matching rows from both tables.
2. **LEFT JOIN**: all rows from the left table, plus matches from the right.
3. **RIGHT JOIN**: all rows from the right table, plus matches from the left.
4. **FULL JOIN**: all rows from both tables.
5. **SELF JOIN**: a table joined with itself.
6. **CROSS JOIN**: every combination of rows.

Visually: an INNER JOIN is the intersection, a LEFT JOIN keeps the whole left side, a RIGHT JOIN keeps the whole right side, a FULL JOIN keeps both sides, and a CROSS JOIN is every combination.

Sample data for the examples below:

**Customers**

| id | name | city |
|----|------|------|
| 1 | Abhi | Delhi |
| 2 | Ravi | Mumbai |
| 3 | Sita | Pune |

**Orders**

| id | customer_id | amount |
|----|-------------|--------|
| 101 | 1 | 2500 |
| 102 | 1 | 1500 |
| 103 | 3 | 3000 |
| 104 | 4 | 4000 |

## 4.1 INNER JOIN

An inner join returns only the rows where the condition holds in both tables. It is the most common join.

```sql
SELECT column_name
FROM table1
INNER JOIN table2
ON table1.column_name = table2.column_name;

SELECT * FROM Customers C
INNER JOIN Orders O ON C.id = O.customer_id;
```

| C.id | C.name | O.id | O.amount |
|------|--------|------|----------|
| 1 | Abhi | 101 | 2500 |
| 1 | Abhi | 102 | 1500 |
| 3 | Sita | 103 | 3000 |

Ravi has no orders, and order 104 has no matching customer, so both disappear. Realistic use:

```sql
SELECT e.name, d.department_name
FROM employees e
INNER JOIN departments d ON e.department_id = d.department_id;
```

## 4.2 LEFT JOIN and the anti-join pattern

A LEFT JOIN returns every row from the left table and the matching rows from the right. Where there is no match, the right-side columns are NULL.

```sql
SELECT e.name, d.department_name
FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id;
```

Use it when the left-side rows must survive even without a match. For example, "list all customers and their transactions, even if they haven't made any" needs a LEFT JOIN, because an INNER JOIN would silently drop the inactive customers, who are often the group you care about.

```sql
SELECT c.customer_id, c.name, t.transaction_id, t.amount
FROM customers c
LEFT JOIN transactions t ON c.customer_id = t.customer_id;
```

**The anti-join.** A LEFT JOIN followed by `WHERE right_key IS NULL` returns the left rows that have no match. This is one of the most useful SQL patterns:

```sql
-- Employees not assigned to any department
SELECT e.* FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id
WHERE d.department_id IS NULL;

-- Customers who never placed an order
SELECT c.* FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL;

-- Products never sold
SELECT p.* FROM products p
LEFT JOIN order_items oi ON p.product_id = oi.product_id
WHERE oi.product_id IS NULL;

-- Orphaned order items whose product no longer exists
SELECT oi.* FROM order_items oi
LEFT JOIN products p ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;

-- Employees who never took leave
SELECT e.* FROM employees e
LEFT JOIN leave_records l ON e.id = l.employee_id
WHERE l.employee_id IS NULL;

-- Customers with no purchase in the last six months
SELECT c.customer_id, c.name
FROM customers c
LEFT JOIN transactions t
  ON c.customer_id = t.customer_id
 AND t.transaction_date >= CURRENT_DATE - INTERVAL '6 months'
WHERE t.customer_id IS NULL;
```

**WHERE versus ON in an outer join.** A condition in `ON` filters before the join, and rows without a match still survive with NULLs. A condition in `WHERE` filters after the join, and it silently turns a LEFT JOIN back into an INNER JOIN. In the last query above, moving the date test into `WHERE` would break it.

## 4.3 RIGHT JOIN

A RIGHT JOIN keeps every row from the right table. It is a LEFT JOIN with the tables swapped, so most teams use LEFT JOIN for readability.

```sql
SELECT e.EmployeeName, d.DepartmentName
FROM Employees e
RIGHT JOIN Departments d ON e.DepartmentID = d.DepartmentID;
```

## 4.4 FULL JOIN

A FULL JOIN keeps every row from both tables, with NULLs where there is no match. It is useful for finding unmatched rows on both sides:

```sql
SELECT e.name, d.department_name
FROM employees e
FULL OUTER JOIN departments d ON e.department_id = d.department_id
WHERE e.id IS NULL OR d.department_id IS NULL;
```

MySQL has no `FULL OUTER JOIN`. Emulate it with `LEFT JOIN ... UNION ... RIGHT JOIN`.

Summary: an INNER JOIN is the intersection (matched rows only), and an OUTER JOIN is the union plus NULLs (matched and unmatched rows).

## 4.5 Natural join

A natural join is an inner join on every column that has the same name in both tables.

```sql
SELECT * FROM employees NATURAL JOIN departments;
```

It is convenient but fragile. If someone later adds a same-named column, the query silently changes meaning. Prefer an explicit `ON`.

## 4.6 SELF JOIN

A self join joins a table to itself, using two aliases for the two roles. It handles hierarchies and row-to-row comparisons inside one table.

```sql
SELECT a.column, b.column
FROM table1 a
JOIN table1 b ON a.common_field = b.common_field;
```

**Employees and managers.** The table below uses `manager_id` to point at another employee's `emp_id`.

| emp_id | name | manager_id |
|--------|------|------------|
| 1 | Alice | NULL |
| 2 | Bob | 1 |
| 3 | Carol | 1 |
| 4 | David | 2 |

```sql
SELECT e.name AS employee_name, m.name AS manager_name
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.emp_id;
```

Here `e` is the employee and `m` is the manager. The LEFT JOIN keeps Alice, whose manager is NULL. An INNER JOIN would drop her.

**Employees who earn more than their manager.**

| EmpID | Name | Salary | ManagerID |
|-------|------|--------|-----------|
| 101 | Vinay | 50000 | NULL |
| 102 | Nevendra | 40000 | 101 |
| 103 | Awadhesh | 60000 | 101 |
| 104 | Rituraj | 45000 | 102 |

```sql
SELECT e.Name AS Employee, e.Salary AS EmployeeSalary,
       m.Name AS Manager,  m.Salary AS ManagerSalary
FROM Employees e
JOIN Employees m ON e.ManagerID = m.EmpID
WHERE e.Salary > m.Salary;
-- Awadhesh | 60000 | Vinay | 50000
```

Other self-join patterns:

```sql
-- Pairs of employees in the same department
-- (e1.id < e2.id avoids self-pairs and counts each pair once)
SELECT e1.name AS employee1, e2.name AS employee2, e1.department_id
FROM employees e1
JOIN employees e2
  ON e1.department_id = e2.department_id
 AND e1.id < e2.id;

-- Employees who joined before their manager
SELECT e.name AS employee, m.name AS manager
FROM employees e
JOIN employees m ON e.manager_id = m.id
WHERE e.join_date < m.join_date;

-- Largest salary gap between an employee and their manager
SELECT e.name AS employee, m.name AS manager, (m.salary - e.salary) AS salary_gap
FROM employees e
JOIN employees m ON e.manager_id = m.id
ORDER BY salary_gap DESC
LIMIT 1;

-- Products frequently bought together (market-basket analysis)
SELECT oi1.product_id AS product_a, oi2.product_id AS product_b, COUNT(*) AS times_together
FROM order_items oi1
JOIN order_items oi2
  ON oi1.order_id = oi2.order_id AND oi1.product_id < oi2.product_id
GROUP BY oi1.product_id, oi2.product_id
ORDER BY times_together DESC;

-- Overlapping room bookings (a range self-join)
SELECT b1.booking_id AS booking1, b2.booking_id AS booking2
FROM bookings b1
JOIN bookings b2
  ON b1.room_id = b2.room_id
 AND b1.booking_id < b2.booking_id
 AND b1.start_time < b2.end_time
 AND b2.start_time < b1.end_time;
```

The `a.id < b.id` condition appears in most self joins. It stops a row from pairing with itself, and it returns each pair once instead of twice.

## 4.7 CROSS JOIN

A cross join returns the Cartesian product: every row of one table combined with every row of the other. No join condition is needed, and the result has (rows in table 1) × (rows in table 2) rows.

```sql
SELECT e.name, d.department_name
FROM employees e
CROSS JOIN departments d;
```

100 employees × 10 departments gives 1,000 rows. Cross joins are useful for test data, calendars and every combination of two dimensions. They are also dangerous by accident: forgetting the `ON` clause turns an inner join into a cross join. If a query suddenly returns millions of rows, check for a missing `ON`.

## 4.8 Join summary and common mistakes

| Join | What it returns |
|------|-----------------|
| INNER | Rows with matches in both tables |
| LEFT | All left rows, plus matches from the right |
| RIGHT | All right rows, plus matches from the left |
| FULL OUTER | All rows from both tables |
| SELF | A table joined with itself |
| CROSS | Every combination of rows |

Mistakes to avoid:
- Always specify the join condition with `ON`.
- A missing `ON` produces a cross join and a huge result.
- Watch for duplicate rows. A one-to-many join multiplies rows, which is called fan-out.
- Use aliases to keep queries readable.
- `ON` filters before the join. `WHERE` filters after it.

Real-world uses: customers with their orders, students with their departments, employees with their salary details, and products with their category names.

## 4.9 Set operators

Set operators stack result sets vertically, adding rows. Joins combine them horizontally, adding columns. Both SELECTs in a set operation need the same number of columns, with compatible data types, in the same order.

| Operator | Result | Example |
|----------|--------|---------|
| `UNION` | Combined rows, duplicates removed | `SELECT id FROM A UNION SELECT id FROM B;` |
| `UNION ALL` | Combined rows, duplicates kept | `SELECT id FROM A UNION ALL SELECT id FROM B;` |
| `INTERSECT` | Rows common to both queries | `SELECT id FROM A INTERSECT SELECT id FROM B;` |
| `EXCEPT` / `MINUS` | Rows in the first query but not the second | `SELECT id FROM A EXCEPT SELECT id FROM B;` (Oracle uses `MINUS`) |

With `UNION`, a value that appears in both sets, such as 3 in the example below, appears only once in the result:

```
SELECT A      SELECT B      Result
  1             3            1
  2   UNION     4     ──►    2
  3             5            3
                             4
                             5
```

`UNION` versus `UNION ALL`:

| Criterion | UNION | UNION ALL |
|-----------|-------|-----------|
| Duplicates | Removed | Kept |
| Performance | Slower, because duplicates are removed | Faster |
| Sorting | May sort as a side effect | No sorting |
| Use when | Duplicates are not wanted | Duplicates matter, or the sets cannot overlap |

```sql
SELECT city FROM customers UNION SELECT city FROM vendors;      -- unique cities
SELECT city FROM customers UNION ALL SELECT city FROM vendors;  -- all cities
```

If you know the two sets cannot overlap, use `UNION ALL`. `UNION` pays for a sort or hash to remove duplicates that don't exist.

`UNION` versus `JOIN`: `UNION` stacks rows from similar tables and removes duplicates by default. A `JOIN` widens rows using a shared key and keeps duplicates. A `UNION` needs matching columns, and a `JOIN` does not.

Practical uses:

```sql
-- Common rows from two tables without a JOIN
SELECT column_name FROM table1
WHERE column_name IN (SELECT column_name FROM table2);
-- or
SELECT column_name FROM table1 INTERSECT SELECT column_name FROM table2;

-- Unpivot: turn month columns into rows
SELECT product_id, 'Jan' AS month, jan_sales AS amount FROM sales_wide
UNION ALL
SELECT product_id, 'Feb', feb_sales FROM sales_wide
UNION ALL
SELECT product_id, 'Mar', mar_sales FROM sales_wide;

-- Label each row by its source table
SELECT name, 'Employee' AS type FROM Employee
UNION ALL
SELECT name, 'Manager'  AS type FROM Manager;

-- Reconcile two ledgers: report transactions missing on either side
SELECT 'missing_in_b' AS discrepancy, a.transaction_id, a.amount
FROM ledger_a a
WHERE NOT EXISTS (SELECT 1 FROM ledger_b b
                  WHERE b.transaction_id = a.transaction_id AND b.amount = a.amount)
UNION ALL
SELECT 'missing_in_a' AS discrepancy, b.transaction_id, b.amount
FROM ledger_b b
WHERE NOT EXISTS (SELECT 1 FROM ledger_a a
                  WHERE a.transaction_id = b.transaction_id AND a.amount = b.amount);
```

Common mistakes: mismatched column counts or types, using `UNION` when duplicates matter, and putting `ORDER BY` inside one branch. It belongs at the end, where it applies to the whole result.

## 4.10 LATERAL joins and CROSS APPLY

A `LATERAL` join lets a subquery on the right refer to columns of the table on the left. It is the clean way to write "for each row in A, get its top N rows from B", which a plain join cannot express.

```sql
-- Each customer's three most recent orders
SELECT c.customer_id, c.name, recent.*
FROM customers c
CROSS JOIN LATERAL (
  SELECT order_id, order_date, amount
  FROM orders o
  WHERE o.customer_id = c.customer_id
  ORDER BY order_date DESC
  LIMIT 3
) recent;

-- Each employee's most recent performance review
SELECT e.name, r.review_date, r.rating
FROM employees e
CROSS JOIN LATERAL (
  SELECT review_date, rating
  FROM performance_reviews pr
  WHERE pr.employee_id = e.id
  ORDER BY review_date DESC
  LIMIT 1
) r;

-- Best-selling product in each store
SELECT s.store_id, top_product.product_id, top_product.total_qty
FROM stores s
CROSS JOIN LATERAL (
  SELECT product_id, SUM(quantity) AS total_qty
  FROM store_sales ss
  WHERE ss.store_id = s.store_id
  GROUP BY product_id
  ORDER BY total_qty DESC
  LIMIT 1
) top_product;

-- Closest warehouse to each customer
SELECT c.customer_id, nearest.warehouse_id, nearest.distance
FROM customers c
CROSS JOIN LATERAL (
  SELECT w.warehouse_id,
         SQRT(POWER(w.lat - c.lat, 2) + POWER(w.lon - c.lon, 2)) AS distance
  FROM warehouses w
  ORDER BY distance ASC
  LIMIT 1
) nearest;
```

SQL Server has the equivalent `CROSS APPLY` and `OUTER APPLY`. `CROSS APPLY` calls a table-valued function or subquery for each row of the left table and returns the combined result.

## 4.11 Anti-joins with NOT EXISTS, multi-column joins and relational division

`NOT EXISTS` is another anti-join:

```sql
-- Employees assigned to a project but missing from timesheets
SELECT pa.employee_id, pa.project_id
FROM project_assignments pa
WHERE NOT EXISTS (
  SELECT 1 FROM timesheets t
  WHERE t.employee_id = pa.employee_id AND t.project_id = pa.project_id
);

-- Products sold in store A but not in store B
SELECT p.product_id
FROM store_inventory p
WHERE p.store_id = 'A'
  AND NOT EXISTS (
    SELECT 1 FROM store_inventory q
    WHERE q.store_id = 'B' AND q.product_id = p.product_id
  );
```

Joins on several columns at once:

```sql
SELECT s.*
FROM shipments s
JOIN manifests m
  ON s.order_id     = m.order_id
 AND s.warehouse_id = m.warehouse_id
 AND s.ship_date    = m.ship_date;
```

Relational division answers "find rows that match ALL of something." The pattern is always the same: count the distinct matches per group, and compare that count with the total number of things that exist.

```sql
-- Customers who bought every product in category 1
SELECT o.customer_id
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE p.category_id = 1
GROUP BY o.customer_id
HAVING COUNT(DISTINCT p.product_id) = (
  SELECT COUNT(*) FROM products WHERE category_id = 1
);

-- Products stocked in every warehouse
SELECT product_id
FROM inventory
GROUP BY product_id
HAVING COUNT(DISTINCT warehouse_id) = (SELECT COUNT(*) FROM warehouses);

-- Customers with an order in every month of the current year
SELECT customer_id
FROM orders
WHERE EXTRACT(YEAR FROM order_date) = EXTRACT(YEAR FROM CURRENT_DATE)
GROUP BY customer_id
HAVING COUNT(DISTINCT EXTRACT(MONTH FROM order_date)) = 12;
```


---

# 5. Query Building Blocks: Subqueries, EXISTS, CTEs and Temporary Tables

## 5.1 Subqueries

A subquery is a query nested inside another query. The inner query runs first, and its result feeds the outer query. It can appear in `WHERE`, `HAVING`, `FROM` and `SELECT`, and it works with `SELECT`, `INSERT`, `UPDATE` and `DELETE`.

```sql
SELECT column_name
FROM table_name
WHERE column_name operator (SELECT column_name FROM table_name WHERE condition);
```

There are three kinds:

| Type | Description | Example |
|------|-------------|---------|
| Single-row (scalar) | Returns one value | `SELECT name FROM Employee WHERE id = (SELECT MAX(id) FROM Employee);` |
| Multi-row | Returns several values, used with `IN`, `ANY` or `ALL` | `SELECT name FROM Employee WHERE dept_id IN (SELECT id FROM Department);` |
| Correlated | Refers to the outer query and runs once per row | Covered in the correlated subqueries section |

Single-row example: the employee with the highest salary.

```sql
SELECT * FROM Employees
WHERE Salary = (SELECT MAX(Salary) FROM Employees);
```

Multi-row example: employees who work in Bangalore.

```sql
SELECT * FROM Employees
WHERE DepartmentID IN (SELECT DepartmentID FROM Departments WHERE Location = 'Bangalore');
```

A nested query is a subquery used to break a larger problem into steps. For example, to find employees in the Sales department:

```sql
SELECT * FROM Employees
WHERE department_id = (SELECT department_id FROM Departments WHERE name = 'Sales');
```

A subquery in the `FROM` clause is a derived table, and it needs an alias:

```sql
SELECT department_id, AVG(total_hours) AS avg_hours_per_employee
FROM (
  SELECT e.department_id, t.employee_id, SUM(t.hours) AS total_hours
  FROM timesheets t
  JOIN employees e ON t.employee_id = e.id
  GROUP BY e.department_id, t.employee_id
) emp_project_hours
GROUP BY department_id;
```

## 5.2 Correlated subqueries

A correlated subquery depends on the outer query. It runs once for each outer row, which makes it slower than a plain subquery, and it cannot run on its own.

```sql
SELECT column_name
FROM table1 t1
WHERE column_name operator (
    SELECT column_name FROM table2 t2 WHERE t2.column = t1.column
);
```

Employees who earn more than their own department's average:

```sql
SELECT * FROM Employees e1
WHERE Salary > (
    SELECT AVG(Salary) FROM Employees e2
    WHERE e2.DepartmentID = e1.DepartmentID
);
```

Products priced above the average in their own category:

```sql
SELECT p1.*
FROM products p1
WHERE p1.price > (
  SELECT AVG(p2.price) FROM products p2 WHERE p2.category_id = p1.category_id
);
```

A correlated update changes rows using a subquery on the same row:

```sql
UPDATE orders o
SET status_id = s.status_id
FROM order_statuses s
WHERE o.status = s.status_name;
```

Correlated subqueries are clear but can be slow on large tables. Rewriting them as joins or window functions often helps (see the window functions section).

## 5.3 EXISTS and IN

`EXISTS` returns TRUE when the subquery returns at least one row. `IN` compares a value against a list.

```sql
SELECT column_name FROM table_name
WHERE EXISTS (SELECT 1 FROM table2 WHERE condition);
```

| EXISTS | IN |
|--------|----|
| Checks whether the subquery returns any row | Compares a value with a list |
| Works only with subqueries | Works with static lists or subqueries |
| Stops at the first match | Builds and scans the whole list |
| Often better on large data | Fine for small lists |

```sql
-- EXISTS
SELECT name FROM Employee e
WHERE EXISTS (SELECT 1 FROM Department d WHERE d.id = e.dept_id);

-- IN
SELECT name FROM Employee WHERE dept_id IN (SELECT id FROM Department);
```

Rule of thumb: use `EXISTS` for an existence check, and `IN` for a value comparison.

`NOT EXISTS` is true when the subquery returns no rows:

```sql
-- Employees missing from project_assignments
SELECT * FROM employees e
WHERE NOT EXISTS (SELECT 1 FROM project_assignments pa WHERE pa.employee_id = e.id);

-- Departments where every employee earns above 50000
-- ("no employee in this department earns 50000 or less")
SELECT DISTINCT department_id
FROM employees e1
WHERE NOT EXISTS (
  SELECT 1 FROM employees e2
  WHERE e2.department_id = e1.department_id AND e2.salary <= 50000
);
```

"All X satisfy Y" is written as "there is no X that violates Y". This is one of the most useful logical patterns in SQL.

**NULL trap.** `NOT IN` returns zero rows when the subquery produces any NULL, because the condition becomes unknown. `NOT EXISTS` avoids this, so prefer it.

## 5.4 ANY and ALL

Both compare a value with every or some of the values a subquery returns.

```sql
-- ALL: greater than every HR salary, i.e. greater than the maximum
SELECT * FROM Employee WHERE salary > ALL (SELECT salary FROM Employee WHERE dept = 'HR');

-- ANY (or SOME): greater than at least one HR salary, i.e. greater than the minimum
SELECT * FROM Employee WHERE salary > ANY (SELECT salary FROM Employee WHERE dept = 'HR');
```

Shortcuts:
- `> ALL (...)` is the same as `> (SELECT MAX(...))`.
- `> ANY (...)` is the same as `> (SELECT MIN(...))`.
- `= ANY (...)` is the same as `IN (...)`.

## 5.5 CTEs (Common Table Expressions)

A CTE is a named, temporary result set that exists only for the query that defines it. Think of it as a guest list you make before planning a party. It isn't permanent, but you use it in the next step.

```sql
WITH CTE_Name AS (
    SELECT column1, column2
    FROM table_name
    WHERE condition
)
SELECT *
FROM CTE_Name
WHERE another_condition;
```

Key points:
1. A CTE lasts only as long as the query that defines it.
2. It starts with `WITH`, followed by a name and a query in parentheses.
3. You can reference it several times in the same query.
4. A recursive CTE can walk hierarchical data.
5. A CTE cannot be indexed, because it isn't stored. It runs when the query runs.
6. It simplifies joins and aggregations.
7. It is not materialised by default. Unlike views or temp tables, it doesn't persist its results.
8. You can chain several CTEs in one query.

Worked example. The `Employees` table:

| EmployeeID | FirstName | LastName | DepartmentID | Salary |
|------------|-----------|----------|--------------|--------|
| 1 | Alice | Johnson | 101 | 70000 |
| 2 | Bob | Smith | 101 | 80000 |
| 3 | Charlie | Brown | 102 | 90000 |
| 4 | Diana | Lee | 102 | 75000 |
| 5 | Edward | Wilson | 103 | 60000 |
| 6 | Fiona | Carter | 103 | 65000 |

Find employees whose salary is above their department's average:

```sql
WITH DepartmentAverage AS (
    SELECT DepartmentID, AVG(Salary) AS AvgSalary
    FROM Employees
    GROUP BY DepartmentID
)
SELECT e.EmployeeID, e.FirstName, e.LastName, e.DepartmentID, e.Salary, d.AvgSalary
FROM Employees e
INNER JOIN DepartmentAverage d ON e.DepartmentID = d.DepartmentID
WHERE e.Salary > d.AvgSalary;
```

The CTE gives these averages: department 101 is 75000, department 102 is 82500 and department 103 is 62500. The result is Bob (80000) and Charlie (90000), since each is above his department's average.

### Types of CTE

- **Non-recursive CTE**: a single query that is evaluated once and used later.
- **Inline CTE**: a CTE used once, to replace a subquery and make the query easier to read.
- **Multiple CTEs**: several CTEs in one `WITH` list.
- **Recursive CTE**: covered in the recursive CTE section.
- **Materialised CTE**: covered in the materialised CTE section.

**Non-recursive example.** Total the 2024 sales, then keep totals above 500:

```sql
WITH TotalSales AS (
    SELECT SUM(SaleAmount) AS TotalAmount
    FROM Sales
    WHERE YEAR(SaleDate) = 2024
)
SELECT * FROM TotalSales WHERE TotalAmount > 500;
-- TotalAmount: 1000
```

The sample `Sales` table has eight rows, 2024 sales of 100, 200, 150, 250 and 300 (total 1000), and 2023 sales of 200, 100 and 350.

**Inline example.** Total sales per customer, keeping those at 600 or more. Customer 101 has 500 + 200 = 700, customer 102 has 300 + 400 = 700, and customer 103 has 700:

```sql
WITH CustomerSales AS (
    SELECT CustomerID, SUM(SaleAmount) AS TotalSales
    FROM Sales
    GROUP BY CustomerID
)
SELECT CustomerID, TotalSales FROM CustomerSales WHERE TotalSales >= 600;
-- 101 | 700
-- 103 | 700
```

The inline sample table has five rows, with customer 101 at 500 and 200, 102 at 300 and 400, and 103 at 700.

**Multiple CTEs.** Define them one after another, separated by commas, with one `WITH` at the start. A later CTE can read an earlier one:

```sql
WITH CTE1 AS (
    SELECT CustomerID, SUM(OrderAmount) AS TotalOrderAmount
    FROM Orders
    GROUP BY CustomerID
),
CTE2 AS (
    SELECT CustomerID, TotalOrderAmount FROM CTE1 WHERE TotalOrderAmount > 600
)
SELECT CustomerID, TotalOrderAmount FROM CTE2;
-- 101 | 700
-- 103 | 700
```

Inline CTE versus non-recursive CTE: an inline CTE replaces a subquery in a single step, while a non-recursive CTE is used for layered, multi-step calculations. Neither is recursive.

## 5.6 Materialised CTEs

Some databases can compute a CTE once, store the result, and reuse it. PostgreSQL 12 and later, Snowflake and SQL Server 2022 and later support this. `MATERIALIZED` forces the result to be stored, and `NOT MATERIALIZED` forces it to be recalculated each time.

```sql
WITH MATERIALIZED RevenueCTE AS (
    SELECT ProductID, SUM(Quantity * Price) AS TotalRevenue
    FROM Sales
    GROUP BY ProductID
)
SELECT * FROM RevenueCTE WHERE TotalRevenue > 500;
```

With the sample `Sales` table (product 101: 10 × 20 and 20 × 20, product 102: 15 × 30, product 103: 10 × 50), the output is 101 with 600 and 103 with 500.

| Simple CTE | Materialised CTE |
|------------|------------------|
| Recalculated each time it is referenced | Computed once and stored |
| Can be slower when reused | Faster when reused |
| Not stored | Stored temporarily |
| Standard `WITH` | `WITH MATERIALIZED` or the engine's equivalent |
| Supported widely | Supported by fewer engines |

Use case: avoid recalculating an expensive aggregate that is read twice.

```sql
WITH monthly_totals AS MATERIALIZED (
  SELECT DATE_TRUNC('month', sale_date) AS month, SUM(amount) AS total
  FROM sales
  GROUP BY DATE_TRUNC('month', sale_date)
)
SELECT * FROM monthly_totals WHERE total > 100000
UNION ALL
SELECT * FROM monthly_totals WHERE total < 1000;
```

## 5.7 Recursive CTEs

A recursive CTE refers to itself, so it can walk a hierarchy or generate a sequence. It has two parts:
- A **base case**, which runs once and seeds the recursion.
- A **recursive case**, which repeatedly calls the CTE until nothing new is returned.

Every recursive CTE needs a stopping condition. Without one, the query can loop forever.

```sql
WITH RECURSIVE CTEName AS (
    SELECT <columns> FROM <table_name> WHERE <conditions>   -- base case
    UNION ALL
    SELECT <columns> FROM <table_name>                       -- recursive case
    INNER JOIN CTEName ON <conditions>
)
SELECT * FROM CTEName;
```

`WITH RECURSIVE` is required in MySQL and PostgreSQL. SQL Server uses plain `WITH`.

**Employee hierarchy.** The `Employees` table:

| EmployeeID | EmployeeName | ManagerID |
|------------|--------------|-----------|
| 1 | John | NULL |
| 2 | Alice | 1 |
| 3 | Bob | 1 |
| 4 | Charlie | 2 |
| 5 | David | 3 |
| 6 | Eve | 3 |

List everyone from the top down, starting from the CEO:

```sql
WITH RECURSIVE EmployeeHierarchy AS (
    -- Base case: top-level managers (no manager)
    SELECT EmployeeID, EmployeeName, ManagerID, 0 AS Level
    FROM Employees
    WHERE ManagerID IS NULL

    UNION ALL

    -- Recursive case: employees who report to the previous level
    SELECT e.EmployeeID, e.EmployeeName, e.ManagerID, eh.Level + 1
    FROM Employees e
    INNER JOIN EmployeeHierarchy eh ON e.ManagerID = eh.EmployeeID
)
SELECT * FROM EmployeeHierarchy ORDER BY Level, EmployeeID;
```

| EmployeeID | EmployeeName | ManagerID | Level |
|------------|--------------|-----------|-------|
| 1 | John | NULL | 0 |
| 2 | Alice | 1 | 1 |
| 3 | Bob | 1 | 1 |
| 4 | Charlie | 2 | 2 |
| 5 | David | 3 | 2 |
| 6 | Eve | 3 | 2 |

```
Level 0: John (CEO)
    Level 1: Alice, Bob
        Level 2: Charlie, David, Eve
```

The base case finds John and sets his level to 0. Each recursive step finds the people who report to the previous level and adds 1 to the level. The recursion stops when no new employees are found.

More recursive patterns:

```sql
-- Dates between two dates
WITH RECURSIVE date_series AS (
  SELECT DATE '2024-01-01' AS d
  UNION ALL
  SELECT d + 1 FROM date_series WHERE d + 1 <= DATE '2024-01-31'
)
SELECT d FROM date_series;

-- Numbers 1 to 100, without a numbers table
WITH RECURSIVE seq AS (
  SELECT 1 AS n
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 100
)
SELECT n FROM seq;

-- Fibonacci sequence, 20 steps
WITH RECURSIVE fib AS (
  SELECT 1 AS a, 1 AS b, 1 AS step
  UNION ALL
  SELECT b, a + b, step + 1 FROM fib WHERE step < 20
)
SELECT step, a AS fib_value FROM fib;

-- Path from the top of an org chart to each employee
WITH RECURSIVE paths AS (
  SELECT id, name, manager_id, name::TEXT AS path
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.name, e.manager_id, p.path || ' > ' || e.name
  FROM employees e
  JOIN paths p ON e.manager_id = p.id
)
SELECT * FROM paths ORDER BY path;

-- Every direct and indirect subordinate of manager 101
WITH RECURSIVE subordinates AS (
  SELECT id, name, manager_id FROM employees WHERE manager_id = 101
  UNION ALL
  SELECT e.id, e.name, e.manager_id
  FROM employees e
  JOIN subordinates s ON e.manager_id = s.id
)
SELECT * FROM subordinates;

-- Total direct and indirect reports for each manager
WITH RECURSIVE reports AS (
  SELECT id, manager_id FROM employees WHERE manager_id IS NOT NULL
  UNION ALL
  SELECT e.id, r.manager_id
  FROM employees e
  JOIN reports r ON e.manager_id = r.id
)
SELECT manager_id, COUNT(*) AS total_reports FROM reports GROUP BY manager_id;

-- Maximum depth of the org chart
WITH RECURSIVE depth AS (
  SELECT id, manager_id, 1 AS lvl FROM employees WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.manager_id, d.lvl + 1
  FROM employees e JOIN depth d ON e.manager_id = d.id
)
SELECT MAX(lvl) AS max_depth FROM depth;

-- Employees at each level
WITH RECURSIVE levels AS (
  SELECT id, manager_id, 0 AS lvl FROM employees WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.manager_id, l.lvl + 1
  FROM employees e JOIN levels l ON e.manager_id = l.id
)
SELECT lvl, COUNT(*) AS employees_at_level FROM levels GROUP BY lvl ORDER BY lvl;

-- Category tree
WITH RECURSIVE cat_tree AS (
  SELECT category_id, category_name, parent_category_id, 1 AS depth
  FROM categories WHERE parent_category_id IS NULL
  UNION ALL
  SELECT c.category_id, c.category_name, c.parent_category_id, ct.depth + 1
  FROM categories c JOIN cat_tree ct ON c.parent_category_id = ct.category_id
)
SELECT * FROM cat_tree ORDER BY depth, category_name;

-- Walk UPWARD: every ancestor of category 42
WITH RECURSIVE ancestors AS (
  SELECT category_id, parent_category_id FROM categories WHERE category_id = 42
  UNION ALL
  SELECT c.category_id, c.parent_category_id
  FROM categories c JOIN ancestors a ON c.category_id = a.parent_category_id
)
SELECT * FROM ancestors;

-- Bill of materials: all sub-components of product 500
WITH RECURSIVE bom AS (
  SELECT parent_product_id, component_id, quantity, 1 AS level
  FROM product_components WHERE parent_product_id = 500
  UNION ALL
  SELECT pc.parent_product_id, pc.component_id, pc.quantity, b.level + 1
  FROM product_components pc JOIN bom b ON pc.parent_product_id = b.component_id
)
SELECT * FROM bom ORDER BY level;

-- Department budget rolled up through a department tree
WITH RECURSIVE dept_tree AS (
  SELECT department_id, parent_department_id, budget
  FROM departments WHERE department_id = 10
  UNION ALL
  SELECT d.department_id, d.parent_department_id, d.budget
  FROM departments d JOIN dept_tree t ON d.parent_department_id = t.department_id
)
SELECT SUM(budget) AS total_budget FROM dept_tree;

-- Friends of friends, up to two hops
WITH RECURSIVE network AS (
  SELECT user_id, friend_id, 1 AS hops FROM friendships WHERE user_id = 1
  UNION ALL
  SELECT n.user_id, f.friend_id, n.hops + 1
  FROM friendships f JOIN network n ON f.user_id = n.friend_id
  WHERE n.hops < 2
)
SELECT DISTINCT friend_id FROM network;

-- Threaded comments in conversation order
WITH RECURSIVE thread AS (
  SELECT comment_id, parent_comment_id, comment_text, 1 AS depth,
         LPAD(comment_id::TEXT, 5, '0') AS sort_path
  FROM comments WHERE parent_comment_id IS NULL
  UNION ALL
  SELECT c.comment_id, c.parent_comment_id, c.comment_text, t.depth + 1,
         t.sort_path || '.' || LPAD(c.comment_id::TEXT, 5, '0')
  FROM comments c JOIN thread t ON c.parent_comment_id = t.comment_id
)
SELECT * FROM thread ORDER BY sort_path;

-- Cycle detection with a visited array
WITH RECURSIVE chain AS (
  SELECT id, manager_id, ARRAY[id] AS visited, FALSE AS is_cycle
  FROM employees
  UNION ALL
  SELECT e.id, c.manager_id, c.visited || e.id, e.id = ANY(c.visited)
  FROM employees e JOIN chain c ON e.manager_id = c.id
  WHERE NOT c.is_cycle
)
SELECT DISTINCT id FROM chain WHERE is_cycle;
```

Safety rule: every recursive CTE needs a limit, such as a depth bound in the `WHERE` clause or a visited-list guard. Bad data, like an employee who manages themselves directly or indirectly, otherwise loops forever.

## 5.8 Temporary tables and table variables

A temporary table holds data for one session or transaction, and it is removed when that ends. Use it to store intermediate results, and drop it explicitly when you're finished.

```sql
-- MySQL / PostgreSQL
CREATE TEMPORARY TABLE temp_employees AS
SELECT * FROM Employees WHERE Salary > 50000;

-- SQL Server (the # prefix marks a temporary table)
CREATE TABLE #TempEmployees (
    EmpID INT,
    Name  VARCHAR(50)
);
```

| Temporary table | CTE |
|-----------------|-----|
| Stored physically in memory or on disk | Exists only logically |
| Created and dropped explicitly | Disappears after the query |
| Reusable across statements in a session | Usable only within one query |
| Supports indexes and DDL | No indexes or DDL |
| Slower for small data | Faster for small data |

Use a temporary table when the data must be reused across several statements. Use a CTE for short-lived logic inside one query.

A table variable is a table-shaped structure held in memory. It is limited to one batch, stored procedure or function, and it is freed when that scope ends. A temporary table lasts for the session or transaction, and you can drop it yourself.


---

# Window Functions and Analytics

## Window functions

A window function performs a calculation across a set of rows related to the current row, without collapsing the rows the way `GROUP BY` does.

- Works with the `OVER()` clause.
- Does not group rows like aggregate functions.
- Commonly used for ranking, running totals and moving averages.

**Syntax**
```sql
FUNCTION_NAME() OVER (
    PARTITION BY column      -- optional: split rows into groups
    ORDER BY column          -- optional: order within each group
    ROWS BETWEEN ... AND ... -- optional: the frame
)
```

- **PARTITION BY** divides rows into groups; the function restarts for each group. Like GROUP BY, but rows are kept.
- **ORDER BY** orders rows within each partition. Required for ranking and running totals.
- **Frame** (`ROWS`/`RANGE BETWEEN`) narrows which rows around the current one are included.

### GROUP BY vs window functions

| GROUP BY | Window functions |
|----------|------------------|
| Collapses rows into groups | Keeps all rows |
| Returns one row per group | Returns one row per input row |
| Used for aggregation | Calculates across related rows |
| Example: total salary per dept | Example: rank each employee, running totals, percentiles |

Compare a value to its group without losing the row:
```sql
-- Each employee's salary vs their department's average
SELECT name, department_id, salary,
       salary - AVG(salary) OVER (PARTITION BY department_id) AS diff_from_avg
FROM employees;

-- Each employee's salary vs the whole company's average
SELECT name, salary,
       salary - AVG(salary) OVER () AS variance_from_company_avg
FROM employees;
```
An empty `OVER ()` means the whole result set is one window.

---

## ROW_NUMBER vs RANK vs DENSE_RANK

These assign numbers based on an order. The difference is how they handle ties, and this comes up in almost every SQL interview.

| Function | Purpose | Duplicates get same value? | Skips numbers? | Example output |
|----------|---------|---------------------------|----------------|----------------|
| `ROW_NUMBER()` | Unique sequential number per row | No | No | 1, 2, 3, 4 |
| `RANK()` | Same rank for ties, then skips | Yes | Yes | 1, 2, 2, 4 |
| `DENSE_RANK()` | Same rank for ties, no gaps | Yes | No | 1, 2, 2, 3 |

**Worked example: dept-wise salary ranking**

| ID | Name | Dept | Salary | ROW_NUMBER() | RANK() | DENSE_RANK() |
|----|------|------|--------|--------------|--------|--------------|
| 1 | Abhi | IT | 70000 | 1 | 1 | 1 |
| 2 | Ravi | IT | 70000 | 2 | 1 | 1 |
| 3 | Sita | IT | 60000 | 3 | 3 | 2 |
| 4 | Neha | HR | 55000 | 1 | 1 | 1 |
| 5 | John | HR | 45000 | 2 | 2 | 2 |
| 6 | Pooja | HR | 45000 | 3 | 2 | 2 |

```sql
SELECT name, dept, salary,
       ROW_NUMBER() OVER (PARTITION BY dept ORDER BY salary DESC) AS rn,
       RANK()       OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk,
       DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS dense_rnk
FROM Employee;
```

**RANK vs DENSE_RANK**
- `RANK()` gives a unique rank per row but skips the next rank after duplicates, so gaps appear. It is the competition rank.
- `DENSE_RANK()` never skips numbers. It is the class rank.

**Which one to use**
- Exactly one row per group (deduplication, latest record per customer): `ROW_NUMBER()`.
- Top 3 salaries where ties should all be included: `DENSE_RANK()` (or `RANK()` if you want gaps).
- Reporting a competition placement: `RANK()`.

### Top-N per group

The most-used window function pattern. Rank inside a subquery, filter outside.

```sql
-- Top 3 highest paid employees in each department
SELECT *
FROM (
  SELECT e.*,
         ROW_NUMBER() OVER (PARTITION BY department_id ORDER BY salary DESC) AS rnk
  FROM employees e
) ranked
WHERE rnk <= 3;
```

You cannot filter on a window function in `WHERE`. `WHERE` runs before `SELECT`, where the window function lives, so wrap it in a subquery or CTE. Snowflake, BigQuery and DuckDB offer a `QUALIFY` clause that does this filtering directly.

More Top-N variants:
```sql
-- Nth highest salary overall
SELECT salary
FROM (SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk FROM employees) r
WHERE rnk = 3
LIMIT 1;

-- Second highest salary per department
SELECT department_id, salary
FROM (
  SELECT department_id, salary,
         DENSE_RANK() OVER (PARTITION BY department_id ORDER BY salary DESC) AS rnk
  FROM employees
) ranked
WHERE rnk = 2;

-- Top earner per job title
SELECT *
FROM (SELECT *, RANK() OVER (PARTITION BY job_title ORDER BY salary DESC) AS rnk
      FROM employees) ranked
WHERE rnk = 1;

-- 3 most recently registered customers in each country
SELECT *
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY country ORDER BY signup_date DESC) AS rnk
      FROM customers) ranked
WHERE rnk <= 3;

-- Second most expensive product in each category
SELECT category_id, product_name, price
FROM (
  SELECT category_id, product_name, price,
         DENSE_RANK() OVER (PARTITION BY category_id ORDER BY price DESC) AS rnk
  FROM products
) ranked
WHERE rnk = 2;

-- Top 2 per department, ties broken by earliest join date, with department average alongside
SELECT *
FROM (
  SELECT e.*, d.avg_salary,
         ROW_NUMBER() OVER (
           PARTITION BY e.department_id
           ORDER BY e.salary DESC, e.join_date ASC
         ) AS rnk
  FROM employees e
  JOIN (SELECT department_id, AVG(salary) AS avg_salary
        FROM employees GROUP BY department_id) d
    ON e.department_id = d.department_id
) ranked
WHERE rnk <= 2;
```

### Deduplication with ROW_NUMBER

```sql
-- Keep only the most recent record per email, delete the rest
DELETE FROM customers
WHERE customer_id NOT IN (
  SELECT customer_id FROM (
    SELECT customer_id,
           ROW_NUMBER() OVER (PARTITION BY email ORDER BY updated_at DESC) AS rn
    FROM customers
  ) t
  WHERE rn = 1
);

-- First purchase made by each customer
SELECT *
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS rn
      FROM orders) t
WHERE rn = 1;
```

---

## Running totals, moving averages, LEAD and LAG

### The frame clause

```
ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW         -- everything up to here (running total)
ROWS BETWEEN 2 PRECEDING AND CURRENT ROW                 -- 3-row trailing window
ROWS BETWEEN 2 PRECEDING AND 2 FOLLOWING                 -- 5-row centered window
ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING -- the whole partition
ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING         -- everything before, excluding current
RANGE BETWEEN INTERVAL '29 days' PRECEDING AND CURRENT ROW -- value-based, not row-based
```

With `ORDER BY` and no explicit frame, the default is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, which is why a plain `SUM(...) OVER (ORDER BY d)` already gives a running total.

### Running totals

```sql
-- Running total of sales by date
SELECT sale_date, amount,
       SUM(amount) OVER (ORDER BY sale_date) AS running_total
FROM sales;

-- Running total per department
SELECT name, dept, salary,
       SUM(salary) OVER (PARTITION BY dept ORDER BY salary DESC) AS running_total
FROM Employee;
```

| Name | Dept | Salary | Running Total |
|------|------|--------|---------------|
| Abhi | IT | 70000 | 70000 |
| Ravi | IT | 70000 | 140000 |
| Sita | IT | 60000 | 200000 |
| Neha | HR | 55000 | 55000 |
| John | HR | 45000 | 100000 |
| Pooja | HR | 45000 | 145000 |

The total resets at each new department. That is what `PARTITION BY` does.

```sql
-- Cumulative sum of sales per product, in chronological order
SELECT order_date, product_id, sales_amount,
       SUM(sales_amount) OVER (PARTITION BY product_id ORDER BY order_date) AS cumulative_sales
FROM sales;

-- Running total that resets at the start of every month
SELECT expense_date, amount,
       SUM(amount) OVER (
         PARTITION BY DATE_TRUNC('month', expense_date)
         ORDER BY expense_date
       ) AS monthly_running_total
FROM expenses;

-- Running total of revenue per product that resets each year
SELECT product_id, sale_date, amount,
       SUM(amount) OVER (
         PARTITION BY product_id, EXTRACT(YEAR FROM sale_date)
         ORDER BY sale_date
       ) AS yearly_running_total
FROM product_sales;

-- Running count of orders per customer (order sequence number)
SELECT customer_id, order_date,
       COUNT(*) OVER (PARTITION BY customer_id ORDER BY order_date) AS order_sequence
FROM orders;

-- Cumulative new customers per month
SELECT signup_month, new_customers,
       SUM(new_customers) OVER (ORDER BY signup_month) AS cumulative_customers
FROM (
  SELECT DATE_TRUNC('month', signup_date) AS signup_month, COUNT(*) AS new_customers
  FROM customers GROUP BY DATE_TRUNC('month', signup_date)
) t;

-- Running maximum ("highest so far")
SELECT trade_date, price, MAX(price) OVER (ORDER BY trade_date) AS running_max
FROM stock_prices;

SELECT employee_id, raise_date, salary,
       MAX(salary) OVER (PARTITION BY employee_id ORDER BY raise_date) AS highest_so_far
FROM salary_history;
```

### Moving averages

```sql
-- 3-order moving average per customer
SELECT customer_id, order_date, amount,
       AVG(amount) OVER (
         PARTITION BY customer_id
         ORDER BY order_date
         ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ) AS moving_avg
FROM orders;

-- 7-day rolling average of website visits
SELECT visit_date, visits,
       AVG(visits) OVER (ORDER BY visit_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
       AS rolling_7day_avg
FROM daily_visits;

-- Centered 5-row moving average (2 back, 2 forward)
SELECT sale_date, amount,
       AVG(amount) OVER (ORDER BY sale_date ROWS BETWEEN 2 PRECEDING AND 2 FOLLOWING)
       AS centered_avg
FROM sales;

-- 30-day trailing sum using a date-based RANGE frame
SELECT sale_date, amount,
       SUM(amount) OVER (
         ORDER BY sale_date
         RANGE BETWEEN INTERVAL '29 days' PRECEDING AND CURRENT ROW
       ) AS trailing_30day_sum
FROM daily_revenue;

-- Weighted moving average (quantity as the weight)
SELECT sale_date,
       SUM(amount * quantity) OVER (ORDER BY sale_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
       / NULLIF(SUM(quantity) OVER (ORDER BY sale_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0)
       AS weighted_moving_avg
FROM sales;

-- Running average that excludes the current row
SELECT customer_id, order_date, amount,
       AVG(amount) OVER (
         PARTITION BY customer_id ORDER BY order_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
       ) AS avg_excluding_current
FROM orders;
```

### LEAD and LAG

| Function | Purpose |
|----------|---------|
| `LAG(col, n, default)` | Value from the n-th preceding row |
| `LEAD(col, n, default)` | Value from the n-th following row |

```sql
SELECT name, salary,
       LAG(salary)  OVER (ORDER BY salary) AS prev_salary,
       LEAD(salary) OVER (ORDER BY salary) AS next_salary
FROM employees;

-- Difference between each order and the previous order for the same customer
SELECT customer_id, order_date, amount,
       amount - LAG(amount) OVER (PARTITION BY customer_id ORDER BY order_date) AS diff
FROM orders;

-- Year-over-year revenue growth
SELECT year, revenue,
       revenue - LAG(revenue) OVER (ORDER BY year) AS yoy_growth
FROM annual_revenue;

-- Percentage change in monthly sales
SELECT month, total_sales,
       ROUND(100.0 * (total_sales - LAG(total_sales) OVER (ORDER BY month))
             / LAG(total_sales) OVER (ORDER BY month), 2) AS pct_change
FROM monthly_sales;

-- Gap in days between consecutive orders
SELECT customer_id, order_date,
       order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS days_gap
FROM orders;

-- Average time between orders per customer
SELECT customer_id, AVG(gap_days) AS avg_gap
FROM (
  SELECT customer_id,
         order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS gap_days
  FROM orders
) t
GROUP BY customer_id;

-- 2-period lag of stock prices
SELECT symbol, trade_date, price,
       LAG(price, 2) OVER (PARTITION BY symbol ORDER BY trade_date) AS price_2_days_ago
FROM stock_prices;

-- Week-over-week: compare to 7 rows back
SELECT sale_date, total,
       LAG(total, 7) OVER (ORDER BY sale_date) AS total_last_week
FROM daily_totals;

-- Products whose sales dropped two consecutive months
SELECT product_id, month
FROM (
  SELECT product_id, month, total_sales,
         LAG(total_sales, 1) OVER (PARTITION BY product_id ORDER BY month) AS prev1,
         LAG(total_sales, 2) OVER (PARTITION BY product_id ORDER BY month) AS prev2
  FROM monthly_product_sales
) t
WHERE total_sales < prev1 AND prev1 < prev2;

-- Gap to the next lower salary
SELECT name, salary,
       salary - LEAD(salary) OVER (ORDER BY salary DESC) AS gap_to_next_lower
FROM employees;
```

**Year-over-year growth with a CTE and a self-join** (an alternative to LAG when the periods are not adjacent rows):
```sql
WITH yearly_revenue AS (
  SELECT EXTRACT(YEAR FROM transaction_date) AS year, SUM(amount) AS total_revenue
  FROM transactions
  GROUP BY EXTRACT(YEAR FROM transaction_date)
)
SELECT curr.year AS current_year,
       curr.total_revenue,
       prev.total_revenue AS previous_year_revenue,
       ROUND(((curr.total_revenue - prev.total_revenue) / prev.total_revenue) * 100, 2)
         AS yoy_growth_percent
FROM yearly_revenue curr
LEFT JOIN yearly_revenue prev ON curr.year = prev.year + 1;
```

---

## NTILE, PERCENT_RANK, CUME_DIST, PERCENTILE_CONT, FIRST_VALUE / LAST_VALUE / NTH_VALUE

### NTILE(n)
Divides the result set into `n` roughly equal buckets and numbers each row's bucket.

```sql
-- Split employees into 4 salary quartiles
SELECT name, salary, NTILE(4) OVER (ORDER BY salary) AS quartile
FROM employees;

-- Rank customers into deciles by lifetime spend
SELECT customer_id, total_spend,
       NTILE(10) OVER (ORDER BY total_spend) AS spend_decile
FROM (SELECT customer_id, SUM(amount) AS total_spend FROM orders GROUP BY customer_id) t;
```

### PERCENT_RANK and CUME_DIST
```sql
-- Percentile rank of each salary (0 to 1)
SELECT name, salary, PERCENT_RANK() OVER (ORDER BY salary) AS percentile_rank
FROM employees;

-- Cumulative distribution
SELECT name, salary, CUME_DIST() OVER (ORDER BY salary) AS cum_dist
FROM employees;
```

### PERCENTILE_CONT: medians and other percentiles
```sql
-- Median order amount
SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY amount) AS median_amount
FROM orders;

-- Total, average and median together
SELECT COUNT(*)              AS total_orders,
       SUM(amount)           AS total_revenue,
       ROUND(AVG(amount), 2) AS avg_order_value,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY amount) AS median_order_value
FROM orders;

-- Median per department
SELECT department_id,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary) AS median_salary
FROM employees
GROUP BY department_id;
```

**Median without PERCENTILE_CONT** (portable; uses LIMIT/OFFSET arithmetic to pick the middle one or two rows):
```sql
SELECT AVG(salary) AS median_salary
FROM (
  SELECT salary FROM employees ORDER BY salary
  LIMIT 2 - (SELECT COUNT(*) FROM employees) % 2
  OFFSET (SELECT (COUNT(*) - 1) / 2 FROM employees)
) AS median_subquery;
```

**Mode** (most frequent value):
```sql
SELECT salary FROM employees GROUP BY salary ORDER BY COUNT(*) DESC LIMIT 1;
```

### FIRST_VALUE, LAST_VALUE, NTH_VALUE
```sql
-- Difference from the customer's first order
SELECT customer_id, order_date, amount,
       amount - FIRST_VALUE(amount) OVER (PARTITION BY customer_id ORDER BY order_date)
       AS diff_from_first
FROM orders;

-- Salary growth since first recorded salary
SELECT employee_id, raise_date, salary,
       salary - FIRST_VALUE(salary) OVER (PARTITION BY employee_id ORDER BY raise_date)
       AS growth_since_start
FROM salary_history;

-- First and last order amount per customer (explicit frame is required for LAST_VALUE)
SELECT DISTINCT customer_id,
       FIRST_VALUE(amount) OVER (
         PARTITION BY customer_id ORDER BY order_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS first_amount,
       LAST_VALUE(amount) OVER (
         PARTITION BY customer_id ORDER BY order_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS last_amount
FROM orders;

-- 3rd highest salary per department
SELECT department_id,
       NTH_VALUE(salary, 3) OVER (
         PARTITION BY department_id ORDER BY salary DESC
         ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS third_highest
FROM employees;
```

> **LAST_VALUE gotcha:** without an explicit frame the default window ends at the current row, so `LAST_VALUE` returns the current row's value. Always add `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`.

### Percentage-of-total and z-scores

```sql
-- Each product's share of total sales
SELECT product_id, total_sales,
       ROUND(100.0 * total_sales / SUM(total_sales) OVER (), 2) AS pct_of_total
FROM (SELECT product_id, SUM(quantity * price) AS total_sales
      FROM order_items GROUP BY product_id) t;

-- Each department's share of company headcount (an aggregate inside a window)
SELECT department_id, COUNT(*) AS headcount,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_company
FROM employees
GROUP BY department_id;

-- Ratio of each salary to its department's maximum
SELECT name, department_id, salary,
       ROUND(salary::NUMERIC / MAX(salary) OVER (PARTITION BY department_id), 2)
       AS pct_of_dept_max
FROM employees;

-- Z-score of each salary
SELECT name, salary,
       (salary - AVG(salary) OVER ()) / NULLIF(STDDEV(salary) OVER (), 0) AS z_score
FROM employees;

-- Count of employees earning more (inverse rank)
SELECT name, salary,
       COUNT(*) OVER (ORDER BY salary DESC
                      ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS higher_earners
FROM employees;
```

### Window function summary

| Function | Purpose | Duplicates | Skips numbers | Typical use |
|----------|---------|------------|---------------|-------------|
| ROW_NUMBER | Unique rank | No | No | Employee ranking, dedup |
| RANK | Rank with skips | Yes | Yes | Competition rank |
| DENSE_RANK | Rank without skips | Yes | No | Class rank, Nth highest |
| NTILE | Divide rows into buckets | No | No | Quartiles, deciles |
| SUM | Running total | No | No | Salary analysis |
| AVG | Running average | No | No | Moving averages |
| LEAD | Next row's value | No | No | Price trends |
| LAG | Previous row's value | No | No | Sales trends, growth |

---

## Pivot and unpivot

A pivot turns row values into columns to produce a summary report. It is usually paired with `SUM()`, `AVG()` or `COUNT()`.

### Pivot using CASE (works everywhere)
```sql
-- Months as columns
SELECT region,
       SUM(CASE WHEN month = 'Jan' THEN sales_amount ELSE 0 END) AS Jan,
       SUM(CASE WHEN month = 'Feb' THEN sales_amount ELSE 0 END) AS Feb,
       SUM(CASE WHEN month = 'Mar' THEN sales_amount ELSE 0 END) AS Mar
FROM sales
GROUP BY region;

-- Subjects as columns
SELECT student_id,
       MAX(CASE WHEN subject = 'Math'    THEN score END) AS Math,
       MAX(CASE WHEN subject = 'Science' THEN score END) AS Science,
       MAX(CASE WHEN subject = 'English' THEN score END) AS English
FROM exam_scores
GROUP BY student_id;

-- Year-over-year quarterly revenue side by side
SELECT quarter,
       SUM(CASE WHEN year = 2024 THEN revenue END) AS revenue_2024,
       SUM(CASE WHEN year = 2025 THEN revenue END) AS revenue_2025
FROM quarterly_revenue
GROUP BY quarter
ORDER BY quarter;
```
Use `ELSE 0` with SUM when zeros are wanted for missing combinations. Omit the ELSE (giving NULL) when "no data" differs meaningfully from zero.

### PIVOT operator (SQL Server / Oracle)
```sql
SELECT region, [Jan], [Feb], [Mar]
FROM (
  SELECT region, month, sales_amount FROM sales
) AS src
PIVOT (
  SUM(sales_amount)
  FOR month IN ([Jan], [Feb], [Mar])
) AS p;
```

### Unpivot: columns back into rows
```sql
SELECT product_id, 'Jan' AS month, jan_sales AS amount FROM sales_wide
UNION ALL
SELECT product_id, 'Feb', feb_sales FROM sales_wide
UNION ALL
SELECT product_id, 'Mar', mar_sales FROM sales_wide;
```

### GROUPING SETS, ROLLUP and CUBE
Ask for several grouping levels in one query instead of several UNIONed GROUP BYs.

```sql
-- Subtotals per region and a grand total
SELECT region, product_category, SUM(amount) AS total_sales
FROM sales
GROUP BY ROLLUP (region, product_category);

-- Every combination of department and job title
SELECT department_id, job_title, COUNT(*) AS headcount
FROM employees
GROUP BY CUBE (department_id, job_title);

-- Exactly the grouping levels listed
SELECT region, product_category, SUM(amount) AS total_sales
FROM sales
GROUP BY GROUPING SETS ((region), (product_category), (region, product_category));
```

- **ROLLUP**: hierarchical subtotals (region, then region plus category, then grand total).
- **CUBE**: every possible combination of the grouping columns.
- **GROUPING SETS**: exactly the combinations you list.

---

## Gaps and islands

Gaps-and-islands problems ask about runs of consecutive values: login streaks, uptime periods, missing IDs.

### The trick
For consecutive dates, `date - ROW_NUMBER()` is constant within a run. When the run breaks, the constant changes, so group by that constant.

```sql
-- Login streak groups
SELECT customer_id, login_date,
       login_date - ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY login_date)::INT
       AS streak_group
FROM logins;
```

### Longest streak of consecutive active days per user
```sql
SELECT user_id, MAX(streak_length) AS longest_streak
FROM (
  SELECT user_id, COUNT(*) AS streak_length
  FROM (
    SELECT user_id, activity_date,
           activity_date - ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY activity_date)::INT AS grp
    FROM user_activity
  ) t
  GROUP BY user_id, grp
) streaks
GROUP BY user_id;
```

### Islands: periods a machine was continuously active
```sql
SELECT machine_id, MIN(active_date) AS island_start, MAX(active_date) AS island_end
FROM (
  SELECT machine_id, active_date,
         active_date - ROW_NUMBER() OVER (PARTITION BY machine_id ORDER BY active_date)::INT AS grp
  FROM machine_activity
) t
GROUP BY machine_id, grp;
```

### Gaps: missing dates in daily sales
```sql
SELECT d.calendar_date
FROM calendar d
LEFT JOIN sales s ON d.calendar_date = s.sale_date
WHERE s.sale_date IS NULL
  AND d.calendar_date BETWEEN (SELECT MIN(sale_date) FROM sales)
                          AND (SELECT MAX(sale_date) FROM sales);
```
You need a calendar table for this, or generate one with a recursive CTE.

### Gaps in an ID sequence
```sql
-- Start of three consecutive missing IDs
SELECT id + 1 AS missing_start
FROM sequence_table s1
WHERE NOT EXISTS (SELECT 1 FROM sequence_table s2 WHERE s2.id = s1.id + 1)
  AND NOT EXISTS (SELECT 1 FROM sequence_table s3 WHERE s3.id = s1.id + 2)
  AND NOT EXISTS (SELECT 1 FROM sequence_table s4 WHERE s4.id = s1.id + 3);
```

### Merging overlapping ranges
```sql
-- Merge overlapping subscription periods per user into continuous periods
WITH ordered AS (
  SELECT user_id, start_date, end_date,
         MAX(end_date) OVER (
           PARTITION BY user_id ORDER BY start_date
           ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
         ) AS prev_max_end
  FROM subscriptions
),
flagged AS (
  SELECT *,
         CASE WHEN start_date > prev_max_end OR prev_max_end IS NULL THEN 1 ELSE 0 END
         AS is_new_island
  FROM ordered
),
grouped AS (
  SELECT *, SUM(is_new_island) OVER (PARTITION BY user_id ORDER BY start_date) AS island_id
  FROM flagged
)
SELECT user_id, island_id,
       MIN(start_date) AS period_start,
       MAX(end_date)   AS period_end
FROM grouped
GROUP BY user_id, island_id;
```

The reusable pattern: flag where a new group starts (1 or 0), then take a running SUM of that flag to produce a group id. It generalises well beyond dates.

### Login gaps larger than 30 days
```sql
SELECT user_id, login_date,
       login_date - LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date) AS gap_days
FROM logins;
-- then filter gap_days > 30 in an outer query
```


---

# Objects and Programmability

## Views and materialized views

A view is a virtual table based on the result of a SELECT query.

- Does not store data physically.
- Simplifies complex queries.
- Provides data security by exposing only the columns people should see.
- Can be queried like a table.
- Reflects changes in the base table automatically.

```sql
CREATE VIEW view_name AS
SELECT column1, column2, ...
FROM table_name
WHERE condition;

CREATE VIEW vw_EmployeeBasic AS
SELECT id, name, dept, salary
FROM Employee
WHERE salary > 30000;

SELECT * FROM vw_EmployeeBasic;
```

Security use, exposing only non-sensitive columns:
```sql
CREATE VIEW employee_directory AS
SELECT id, name, department_id, job_title, email
FROM employees;
```

| View | Table |
|------|-------|
| Virtual table | Physical table |
| Does not store data physically | Stores data physically |
| Based on SQL queries | Contains raw data |
| Restricts access to certain columns | No restriction unless applied |
| Updates automatically when base data changes | Needs manual updates |

**Materialized view:** a physical copy of the view's result, stored and refreshed periodically. It is faster to read, at the cost of freshness.

```sql
CREATE MATERIALIZED VIEW monthly_sales_summary AS
SELECT DATE_TRUNC('month', sale_date) AS month, SUM(amount) AS total_sales
FROM sales
GROUP BY DATE_TRUNC('month', sale_date);

REFRESH MATERIALIZED VIEW monthly_sales_summary;
```

A regular view is always current and is computed on every query. A materialized view is fast and possibly stale.

---

## Indexes

An index is a data structure that speeds up retrieval on one or more columns, at the cost of extra disk space and slower writes. It works like the index at the back of a book: the engine jumps to the right page instead of reading every page (a full table scan).

```sql
CREATE INDEX index_name ON table_name (column_name);
CREATE INDEX idx_customer_id ON transactions(customer_id);
```

With that index in place, `SELECT * FROM transactions WHERE customer_id = 101;` avoids the full scan.

**Key points**
- Speeds up SELECT queries.
- Maintained automatically as data changes.
- Can cover one or more columns.
- Slows down INSERT, UPDATE and DELETE, because indexes must be updated too.
- Most valuable on large tables.
- Best on columns used in WHERE, JOIN, ORDER BY and GROUP BY.

| Feature | With index | Without index |
|---------|-----------|---------------|
| Search performance | Fast (B-tree / binary search) | Slow (full table scan) |
| Used in | WHERE, JOIN, ORDER BY, GROUP BY | Inefficient on large datasets |
| Types | B-tree (default), bitmap, hash, etc. | — |

### Types of index

1. **Primary index:** created automatically on primary key columns.
2. **Unique index:** ensures values in the column are unique.
3. **Clustered index:** sorts and stores the rows physically by key. Only one per table.
4. **Non-clustered index:** a separate structure holding pointers to rows. Many allowed.

| Clustered index | Non-clustered index |
|-----------------|---------------------|
| Stores data physically sorted by the key | Stores pointers to the data |
| Only one per table | Several allowed per table |
| Faster for retrieval | Slower than clustered |
| Created automatically on the primary key | Created manually on any column |
| Changes the physical order of the table | Leaves the physical order alone |

```sql
-- Clustered (SQL Server)
CREATE CLUSTERED INDEX idx_emp_id ON Employees(EmployeeID);

-- Non-clustered
CREATE NONCLUSTERED INDEX idx_emp_name ON Employees(Name);
```

### Advanced index types

```sql
-- Composite index for a common two-column filter
CREATE INDEX idx_orders_customer_date ON orders (customer_id, order_date);

-- Partial index: index only the rows you actually query
CREATE INDEX idx_active_employees ON employees (department_id) WHERE is_active = TRUE;
CREATE INDEX idx_active_orders    ON orders (order_date)       WHERE status = 'active';

-- Covering index: INCLUDE extra columns so the query never touches the table
CREATE INDEX idx_orders_covering ON orders (customer_id, order_date) INCLUDE (amount);
```

**Leftmost-prefix rule:** an index on `(a, b, c)` helps queries that filter on `a`, on `a, b`, or on `a, b, c`. It generally does not help a query that filters only on `b` or only on `c`. Column order matters.

### Index best practices
- Index columns that are frequently searched, joined or filtered.
- Do not over-index, since every index slows writes.
- Avoid low-cardinality columns (gender, a boolean flag): the index barely narrows anything.
- Use composite indexes when you query several columns together.
- Too many indexes slow down INSERT and UPDATE.

### Index fragmentation

Fragmentation occurs when the logical order of index pages no longer matches the physical order on disk, which makes retrieval slower.

- **Internal fragmentation:** unused space inside index pages, caused by deletes and updates.
- **External fragmentation:** index pages stored out of sequence, causing slower access.

Fixes:
- MySQL: `OPTIMIZE TABLE table_name;`
- SQL Server: `ALTER INDEX ... REORGANIZE` or `REBUILD`.
- PostgreSQL: `REINDEX` or `VACUUM FULL`.

Schedule it regularly, because fragmentation builds up over time.

---

## Stored procedures and functions

### Stored procedure

A stored procedure is a predefined group of SQL statements stored in the database and executed on demand.

- Reusable across applications.
- Parsed and compiled once, which can improve performance.
- Supports input and output parameters.
- Hides the SQL code from callers.

```sql
CREATE PROCEDURE procedure_name (IN param1 datatype)
BEGIN
    -- SQL statements
END;

CALL procedure_name(value);      -- MySQL
EXEC procedure_name value;       -- SQL Server

CREATE PROCEDURE GetEmployeesByDept (IN deptId INT)
BEGIN
    SELECT * FROM Employees WHERE DepartmentID = deptId;
END;
```

### Function vs stored procedure

| Function | Stored procedure |
|----------|------------------|
| Returns a single value or a table, always | May or may not return a value |
| Can be used inside a SELECT | Cannot be used inside a SELECT |
| Input parameters only | Input and output parameters |
| Cannot modify database state (no INSERT, UPDATE, DELETE) | Can modify database state |
| Cannot call stored procedures | Can call functions |
| Used for calculations and returning values | Used for business logic and multi-step operations |

A function computes and returns. A procedure does work.

```sql
CREATE FUNCTION GetAnnualSalary(monthly DECIMAL(10,2))
RETURNS DECIMAL(10,2)
BEGIN
    RETURN monthly * 12;
END;

SELECT name, GetAnnualSalary(salary) AS annual FROM Employees;
```

---

## Triggers

A trigger is an automatic action that runs when an INSERT, UPDATE or DELETE happens on a table. It cannot be called manually. Triggers are used for validation, auditing and logging, and they help keep data integrity.

```sql
CREATE TRIGGER trigger_name
BEFORE | AFTER  INSERT | UPDATE | DELETE
ON table_name
FOR EACH ROW
BEGIN
    -- statements
END;
```

**PostgreSQL: auto-update an `updated_at` timestamp**
```sql
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_customers_updated_at
BEFORE UPDATE ON customers
FOR EACH ROW EXECUTE FUNCTION set_updated_at();
```

**MySQL: audit logging**
```sql
CREATE TRIGGER after_employee_insert
AFTER INSERT ON Employees
FOR EACH ROW
BEGIN
    INSERT INTO Employee_Audit (EmpID, Action, ActionDate)
    VALUES (NEW.EmployeeID, 'INSERT', NOW());
END;
```

Triggers are powerful but invisible. Someone reading the application code will not know they exist, so use them sparingly and document them.

---

## Cursors

A cursor retrieves, navigates and manipulates a result set one row at a time.

- Slower than set-based operations.
- Helpful for complex row-by-row logic.
- Not recommended for large datasets.

```sql
DECLARE cursor_name CURSOR FOR SELECT column FROM table;
OPEN cursor_name;
FETCH NEXT FROM cursor_name INTO @variable;
-- loop...
CLOSE cursor_name;
DEALLOCATE cursor_name;
```

SQL is set-based. Almost anything a cursor does can be written as one set-based statement that runs far faster. Reach for a cursor only when you genuinely need procedural, row-by-row logic.

---

## Sequences and auto increment

Auto increment generates a unique sequential number for each inserted row. It is usually used for primary keys. The default start is 1, and each new row adds 1.

```sql
-- MySQL
CREATE TABLE Employees (
    EmployeeID INT AUTO_INCREMENT PRIMARY KEY,
    Name       VARCHAR(50),
    Salary     DECIMAL(10,2)
);

-- PostgreSQL
CREATE TABLE Employees (
    EmployeeID SERIAL PRIMARY KEY,
    Name       VARCHAR(50)
);

-- SQL Server
CREATE TABLE Employees (
    EmployeeID INT IDENTITY(1,1) PRIMARY KEY,
    Name       VARCHAR(50)
);

INSERT INTO Employees (Name, Salary) VALUES ('Vinay', 50000);
INSERT INTO Employees (Name, Salary) VALUES ('Awadhesh', 40000);
```

| EmployeeID | Name | Salary |
|------------|------|--------|
| 1 | Vinay | 50000 |
| 2 | Awadhesh | 40000 |

**Sequences** are standalone number generators, not tied to one table, so several tables can draw from the same sequence:
```sql
CREATE SEQUENCE invoice_seq START 10000;

UPDATE invoices
SET invoice_number = nextval('invoice_seq')
WHERE invoice_number IS NULL;
```

**Generated (computed) columns** are calculated by the database and stay correct automatically:
```sql
CREATE TABLE order_items (
  order_id   INT,
  product_id INT,
  quantity   INT,
  price      DECIMAL(10,2),
  line_total DECIMAL(10,2) GENERATED ALWAYS AS (quantity * price) STORED
);
```

---

## Dynamic SQL

Dynamic SQL builds and runs SQL statements at runtime, for example when query shape depends on user input or conditions. It is flexible, but it adds SQL injection risk if handled carelessly.

```sql
-- MySQL, unsafe: concatenating raw input
SET @query = CONCAT('SELECT * FROM Employees WHERE DepartmentID = ', @deptId);
PREPARE stmt FROM @query;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- MySQL, parameterized (preferred)
SET @query = 'SELECT * FROM Employees WHERE DepartmentID = ?';
PREPARE stmt FROM @query;
EXECUTE stmt USING @deptId;
DEALLOCATE PREPARE stmt;
```

Always use parameterized queries. Never concatenate raw user input into a query string.

---

## JSON and XML in SQL

### JSON

JSON stores semi-structured key-value data inside a relational table. It is supported in MySQL, SQL Server and PostgreSQL, and it lets you avoid a separate document database for some workloads.

```sql
CREATE TABLE Products (
    ProductID INT PRIMARY KEY,
    Details   JSON
);

INSERT INTO Products (ProductID, Details)
VALUES (1, '{"name": "Laptop", "brand": "Dell", "price": 55000}');

-- MySQL
SELECT ProductID,
       JSON_EXTRACT(Details, '$.name')  AS ProductName,
       JSON_EXTRACT(Details, '$.price') AS Price
FROM Products;

-- PostgreSQL
SELECT Details->>'name' AS ProductName FROM Products;
```

### XML

XML stores hierarchical, tag-based data. It is common for exchanging data between applications, and it is supported in SQL Server, MySQL and Oracle.

```sql
CREATE TABLE Orders (
    OrderID   INT PRIMARY KEY,
    OrderData XML          -- SQL Server; use TEXT in MySQL
);

INSERT INTO Orders (OrderID, OrderData)
VALUES (1, '<order><item>Laptop</item><qty>2</qty></order>');

-- SQL Server extraction
SELECT OrderData.value('(/order/item)[1]', 'VARCHAR(50)') AS Item
FROM Orders;
```



---

# Transactions, Performance and Reference

## Transactions and ACID

A transaction is a group of SQL operations executed as one logical unit of work. Either all of them succeed, or none of them do. The classic example is a bank transfer: debit one account, credit another. If the second step fails, the first must be undone, or money disappears.

| Property | Meaning |
|----------|---------|
| **A: Atomicity** | All or nothing. If one part fails, the whole transaction fails and the database is unchanged. |
| **C: Consistency** | The database is valid before and after the transaction. |
| **I: Isolation** | Concurrent transactions do not interfere with each other. |
| **D: Durability** | Once committed, changes persist, even after a crash. |

| Command | Purpose |
|---------|---------|
| `BEGIN TRANSACTION` / `START TRANSACTION` | Starts a transaction |
| `COMMIT` | Saves changes permanently |
| `ROLLBACK` | Undoes changes |
| `SAVEPOINT` | Marks a point to roll back to partially |

```sql
BEGIN TRANSACTION;

UPDATE Accounts SET Balance = Balance - 1000 WHERE AccountID = 1;
UPDATE Accounts SET Balance = Balance + 1000 WHERE AccountID = 2;

COMMIT;
```

- **Atomicity:** if either update fails, both are rolled back.
- **Consistency:** the total across both accounts stays the same.
- **Isolation:** another transaction touching the same account waits until this one completes.
- **Durability:** after COMMIT, the change survives a power failure.

```
        START TRANSACTION
                │
                ▼
       INSERT / UPDATE / DELETE
                │
                ▼
         SAVEPOINT (optional)
             ┌──┴──┐
             ▼     ▼
         COMMIT   ROLLBACK
       (permanent) (undo)
```

### COMMIT vs ROLLBACK

| COMMIT | ROLLBACK |
|--------|----------|
| Saves changes permanently | Undoes all uncommitted changes |
| Cannot be undone once executed | Restores the previous state |
| Used when every operation succeeds | Used when an error occurs |
| Supports durability | Supports consistency |

### SAVEPOINT (partial rollback)

```sql
SAVEPOINT savepoint_name;
ROLLBACK TO savepoint_name;
```

```sql
BEGIN TRANSACTION;

UPDATE Employees SET Salary = 60000 WHERE EmpID = 101;
SAVEPOINT sp1;

UPDATE Employees SET Salary = 70000 WHERE EmpID = 102;
ROLLBACK TO sp1;      -- undoes only the second update

UPDATE Employees SET Salary = 55000 WHERE EmpID = 103;

COMMIT;
```

The first update and the third are committed. The second is rolled back.

**Best practices:** test transactions in a safe environment before production, keep them short, and never leave one open while waiting on a user.

---

## Deadlocks

A deadlock happens when two or more transactions each hold a lock the other needs, so none can proceed.

```
Transaction A holds lock on Table 1, wants Table 2
Transaction B holds lock on Table 2, wants Table 1
→ Neither can proceed.
```

Seven ways to avoid them:

1. **Access tables in the same order** across all transactions. This prevents most deadlocks.
2. **Keep transactions short** to minimize lock-holding time.
3. **Use a lower isolation level** such as READ COMMITTED instead of SERIALIZABLE where it is safe.
4. **Never wait for user input inside a transaction.**
5. **Use non-blocking reads** (NOLOCK / READ UNCOMMITTED) for read-only work, accepting possibly uncommitted data.
6. **Index well**, so fewer rows need locking.
7. **Break large transactions** into smaller batches.

Most engines detect deadlocks automatically and kill one transaction (the victim). The application should catch that error and retry.

---

## Isolation levels

Isolation levels control how much one transaction sees of another's uncommitted work. Lower isolation gives more concurrency but more anomalies.

| Level | Dirty read | Non-repeatable read | Phantom read |
|-------|-----------|---------------------|--------------|
| READ UNCOMMITTED | Possible | Possible | Possible |
| READ COMMITTED | Prevented | Possible | Possible |
| REPEATABLE READ | Prevented | Prevented | Possible |
| SERIALIZABLE | Prevented | Prevented | Prevented |

- **Dirty read:** you read data another transaction wrote but has not committed, and which may be rolled back.
- **Non-repeatable read:** you read the same row twice in one transaction and get different values.
- **Phantom read:** you run the same query twice and a new row has appeared.

```sql
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
```

READ COMMITTED is the default in PostgreSQL, Oracle and SQL Server. REPEATABLE READ is the default in MySQL/InnoDB.

---

## Performance

### What indexing does

Indexing speeds up lookups by building a structure the engine can search, like a book index. It reduces SELECT time and is maintained automatically on insert, update and delete. Every index is a trade: faster reads, slower writes, more disk.

Find indexes that are not earning their keep (PostgreSQL):
```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan
FROM pg_stat_user_indexes
WHERE idx_scan = 0
ORDER BY relname;
```
An index that is never scanned is pure write overhead. Consider dropping it.

### Execution plans

A query execution plan is the roadmap the engine uses to run a query: how it reads each table, the join order, and how it sorts and filters. Use it to find bottlenecks, check whether indexes are used, and see how joins and filters apply.

```sql
-- MySQL / PostgreSQL
EXPLAIN SELECT * FROM Employees WHERE DepartmentID = 5;

-- PostgreSQL: run it and report real timings
EXPLAIN ANALYZE
SELECT c.name, SUM(o.amount)
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.name;

-- SQL Server
SET SHOWPLAN_ALL ON;
```

A sequential or table scan on a large table where you expected an index scan usually means a missing index, or a query shape that prevents the index being used (see the rules below).

Confirm an index helped:
```sql
CREATE INDEX idx_customers_email ON customers (email);
EXPLAIN ANALYZE
SELECT * FROM customers WHERE email = 'alice@example.com';
```

Find a blocked query (PostgreSQL):
```sql
SELECT blocked.pid AS blocked_pid, blocking.pid AS blocking_pid, blocked.query AS blocked_query
FROM pg_stat_activity blocked
JOIN pg_locks bl ON blocked.pid = bl.pid AND NOT bl.granted
JOIN pg_locks kl ON bl.locktype = kl.locktype AND bl.relation = kl.relation AND kl.granted
JOIN pg_stat_activity blocking ON kl.pid = blocking.pid
WHERE blocked.pid <> blocking.pid;
```

Check table bloat to decide whether to VACUUM or REINDEX:
```sql
SELECT relname, n_dead_tup, n_live_tup,
       ROUND(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 2) AS dead_pct
FROM pg_stat_user_tables
ORDER BY dead_pct DESC;
```

Refresh statistics after a bulk load so the planner chooses well:
```sql
COPY orders FROM '/data/orders_bulk.csv' WITH (FORMAT csv, HEADER true);
ANALYZE orders;
```

### Query optimization rules

Query optimization improves speed and reduces CPU, memory and I/O. Most engines have an optimizer that does part of this automatically.

1. **Use indexes** on columns in WHERE, JOIN and ORDER BY.
2. **Avoid SELECT \*.** Fetch only the columns you need.
   ```sql
   -- Bad
   SELECT * FROM orders;
   -- Good
   SELECT order_id, customer_id FROM orders;
   ```
3. **Use joins efficiently.** Prefer INNER JOIN over an outer join when you do not need unmatched rows.
4. **Use EXISTS instead of IN** for large subqueries.
   ```sql
   SELECT name FROM customers c
   WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id);
   ```
5. **Use WHERE instead of HAVING** where you can, to filter rows before grouping.
6. **Do not wrap indexed columns in functions.** The index becomes unusable.
   ```sql
   -- Slower: cannot use an index on order_date
   WHERE YEAR(order_date) = 2024
   -- Better: an index-friendly range
   WHERE order_date >= '2024-01-01' AND order_date < '2025-01-01'
   ```
   This single rule explains a large share of real-world slow queries.
7. **Replace correlated subqueries with joins where possible.**
   ```sql
   SELECT DISTINCT e.*
   FROM employees e
   JOIN project_assignments p ON p.employee_id = e.id;
   ```
8. **Partition large tables** (see the partitioning section below).
9. **Store intermediate results** in CTEs or temp tables instead of recomputing them.
   ```sql
   CREATE TEMP TABLE tmp_customer_orders AS
   SELECT customer_id, SUM(amount) AS total_spend
   FROM orders
   GROUP BY customer_id;

   SELECT c.name, t.total_spend
   FROM customers c
   JOIN tmp_customer_orders t ON c.customer_id = t.customer_id
   WHERE t.total_spend > 5000;
   ```
10. **Read the execution plan** with EXPLAIN, EXPLAIN ANALYZE or SHOWPLAN.

Also: use LIMIT or TOP to fetch only what you need, use appropriate data types and avoid implicit conversions, and normalize to reduce redundancy.

### Rewrite patterns worth memorizing

```sql
-- NOT IN → NOT EXISTS (avoids the NULL trap, and is usually faster)
-- Risky: if the subquery returns any NULL, you get zero rows back
-- SELECT * FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders);
SELECT c.*
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id);

-- Chained ORs → IN list
-- WHERE status = 'pending' OR status = 'processing' OR status = 'shipped'
WHERE status IN ('pending', 'processing', 'shipped')

-- Correlated scalar subquery → window function (one pass instead of quadratic)
-- SELECT a.*, (SELECT MAX(amount) FROM orders b WHERE b.customer_id = a.customer_id) FROM orders a;
SELECT customer_id, amount,
       MAX(amount) OVER (PARTITION BY customer_id) AS max_amount
FROM orders;

-- DISTINCT masking a join fan-out → pre-aggregate before joining
-- SELECT DISTINCT c.customer_id, c.name FROM customers c JOIN orders o ON c.customer_id = o.customer_id;
SELECT c.customer_id, c.name, o.order_count
FROM customers c
JOIN (SELECT customer_id, COUNT(*) AS order_count FROM orders GROUP BY customer_id) o
  ON c.customer_id = o.customer_id;

-- Range join → equality join on a pre-bucketed key (when granularity allows)
-- SELECT * FROM events e JOIN sessions s ON e.event_time BETWEEN s.start_time AND s.end_time;
SELECT *
FROM events e
JOIN sessions s ON DATE_TRUNC('hour', e.event_time) = DATE_TRUNC('hour', s.start_time);

-- Keyset pagination: indexed ORDER BY with a seek condition, instead of a huge OFFSET
SELECT order_id, order_date, amount
FROM orders
WHERE order_date < '2025-06-01'
ORDER BY order_date DESC
LIMIT 20;

-- Delete in chunks to avoid long locks (PostgreSQL); repeat until zero rows are affected
DELETE FROM logs
WHERE ctid IN (
  SELECT ctid FROM logs
  WHERE log_date < CURRENT_DATE - INTERVAL '1 year'
  LIMIT 10000
);
```

Write it, test it on small data, read the plan, then scale.

### Table partitioning

Partitioning splits a large table into smaller pieces without changing its logical shape. Queries still address one table, and the engine reads only the partitions it needs. It speeds up large-dataset queries and makes data management easier, since you can drop a whole month at once.

Types:
1. **Range:** by value range, most commonly date.
2. **List:** by specific values, such as country.
3. **Hash:** spreads rows evenly with a hash function.
4. **Composite:** a combination, such as range plus hash.

```sql
-- MySQL range partitioning
CREATE TABLE Sales (
    SaleID   INT,
    SaleDate DATE,
    Amount   DECIMAL(10,2)
)
PARTITION BY RANGE (YEAR(SaleDate)) (
    PARTITION p2023 VALUES LESS THAN (2024),
    PARTITION p2024 VALUES LESS THAN (2025),
    PARTITION p2025 VALUES LESS THAN (2026)
);

-- PostgreSQL declarative partitioning
CREATE TABLE orders (
  order_id    SERIAL,
  customer_id INT,
  order_date  DATE NOT NULL,
  amount      DECIMAL(10,2)
) PARTITION BY RANGE (order_date);

CREATE TABLE orders_2025 PARTITION OF orders
FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');
```

### Index fragmentation (checklist)

Covered in the objects section. Fix it periodically:
- MySQL: `OPTIMIZE TABLE t;`
- SQL Server: `ALTER INDEX ... REBUILD;`
- PostgreSQL: `REINDEX TABLE t;` or `VACUUM`.

### OLTP vs OLAP

| Feature | OLTP (online transaction processing) | OLAP (online analytical processing) |
|---------|--------------------------------------|-------------------------------------|
| Purpose | Day-to-day transactions, real time | Analysis and reporting |
| Operations | INSERT, UPDATE, DELETE | Complex SELECTs with aggregation, grouping and slicing |
| Focus | Consistency and speed | Aggregation and analysis |
| Data | Detailed, current | Historical and summarized |
| Structure | Highly normalized (3NF) | Denormalized (star or snowflake schema) |
| Speed | Fast single-row reads and writes | Fast for large analytical queries |
| Volume per operation | Small | Large |
| Users | Clerks, application users, DBAs | Analysts, data scientists |
| Backup | Essential and frequent | Less frequent |
| Examples | Banking, e-commerce orders | Data warehouses, BI dashboards |

OLTP is operational and fast. OLAP is analytical and works on historical data that changes slowly.

A **data warehouse** is a large, centralized store that collects data from many sources for reporting and analysis. It is the classic home of OLAP workloads.

---

## Reference

### Types of errors in SQL

| Error type | Meaning | Example |
|-----------|---------|---------|
| **Syntax** | The statement breaks the language's grammar | `SELCT * FROM users;` |
| **Semantic** | Valid SQL with the wrong logic | Using WHERE where HAVING was meant; joining on the wrong column |
| **Constraint violation** | Breaks a rule on the table | Duplicate in a UNIQUE column; NULL in a NOT NULL column; FK with no parent row |
| **Datatype** | Value does not fit the column type | A string in a numeric column |
| **Transaction** | Locking failure | Deadlocks, lock timeouts |

Semantic errors are the dangerous ones. The query runs and returns the wrong answer, so test with small, known data.

### Cheat sheet

**Basics:** SELECT, FROM, WHERE, ORDER BY, DISTINCT, aliases, LIMIT or TOP.

**Conditions:** `=`, `<`, `>`, `<=`, `>=`, `<>`; BETWEEN, IN, LIKE; IS NULL, IS NOT NULL; AND, OR, NOT.

**Joins:** INNER, LEFT, RIGHT, FULL OUTER, SELF, CROSS.

**Aggregates:** COUNT, SUM, AVG, MIN, MAX; GROUP BY; HAVING.

**Subqueries:** in WHERE or HAVING; IN, EXISTS, ANY, ALL; correlated; scalar.

**Advanced:** CTEs, window functions, CASE WHEN, PIVOT and UNPIVOT, INDEX, VIEW.

**Clause order, as written:**
```
SELECT → FROM → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT
```
**Clause order, as executed:**
```
FROM → JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```

**CRUD:** C = INSERT, R = SELECT, U = UPDATE, D = DELETE.

**Join mnemonics:** I = Inner (match), L = Left (all left), R = Right (all right), F = Full (all).

**ACID:** Atomicity, Consistency, Isolation, Durability.

**NULL:** `NULL ≠ 0`, `NULL ≠ ''`, `NULL ≠ FALSE`.

| Group | Functions |
|-------|-----------|
| String | UPPER, LOWER, INITCAP, CONCAT, SUBSTRING, LENGTH, TRIM, REPLACE |
| Date/time | NOW, CURDATE, CURTIME, DATEADD, DATEDIFF, FORMAT, EXTRACT, DATE_TRUNC |
| Numeric | ROUND, CEIL, FLOOR, ABS, POWER, MOD, CAST, CONVERT |
| Aggregate | COUNT, SUM, AVG, MIN, MAX, GROUP_CONCAT, STDDEV, VARIANCE |

**Scenario → technique**

| Scenario | Technique |
|----------|-----------|
| Second highest salary | ORDER BY with LIMIT/OFFSET, or a subquery with MAX |
| Duplicate rows | GROUP BY with HAVING COUNT(*) > 1 |
| Running total by group | SUM() OVER (PARTITION BY … ORDER BY …) |
| Nth highest salary | LIMIT/OFFSET or DENSE_RANK() |
| Delete duplicates, keep one | ROW_NUMBER() OVER (PARTITION BY …), keep rn = 1 |
| Top N per group | RANK() or DENSE_RANK() partitioned by group |
| Rows in A with no match in B | LEFT JOIN … WHERE b.key IS NULL, or NOT EXISTS |
| Has ALL of X | GROUP BY … HAVING COUNT(DISTINCT …) = (SELECT COUNT(*) …) |
| Consecutive-day streaks | date minus ROW_NUMBER() grouping trick |
| Rows into columns | SUM(CASE WHEN … THEN … END) |

**Query writing checklist:** understand requirements; identify tables and relationships; write FROM first; apply WHERE; GROUP BY if needed; HAVING for groups; ORDER BY; test with sample data; optimize with indexes and joins; review performance.

**Performance tips:** index frequently searched columns; avoid SELECT \*; filter early; keep functions off indexed columns; prefer joins to subqueries where possible; use LIMIT; analyze with EXPLAIN or ANALYZE; normalize.

**Small one-liners:** NULL check with IS NULL / IS NOT NULL; multi-value filter with IN / NOT IN; existence check with EXISTS; pattern match with LIKE '%text%'; remove duplicates with DISTINCT or GROUP BY.

**Reminders:** always handle NULLs carefully; constraints protect accuracy; transactions protect safety; practice complex joins and aggregations.

Final mantra: Write → Test → Optimize → Repeat.

---

## Practice schema used throughout

Most examples in these notes, and all 350 questions in the interview file, use this schema.

**employees**

| Column | Type | Description |
|--------|------|-------------|
| `id` | INT (PK) | Unique employee ID |
| `name` | VARCHAR | Full name |
| `department_id` | INT (FK) | Links to departments.department_id |
| `manager_id` | INT (FK, self) | Links to another employee's id |
| `job_title` | VARCHAR | Designation, e.g. Manager, Analyst |
| `salary` | DECIMAL | Salary |
| `join_date` | DATE | Hire date |
| `email` | VARCHAR | Email address |

| ID | NAME | DEPT_ID | MANAGER_ID | JOB_TITLE | SALARY | JOIN_DATE |
|----|------|---------|------------|-----------|--------|-----------|
| 1 | John Smith | 10 | NULL | Director | 120000 | 2018-03-01 |
| 2 | Aman Verma | 10 | 1 | Manager | 85000 | 2019-06-15 |
| 3 | Priya Singh | 20 | 1 | Manager | 90000 | 2020-01-10 |
| 4 | Rahul Mehta | 20 | 3 | Analyst | 55000 | 2021-09-20 |
| 5 | Sara Khan | 10 | 2 | Analyst | 52000 | 2022-02-05 |

**departments**

| Column | Type | Description |
|--------|------|-------------|
| `department_id` | INT (PK) | Unique department ID |
| `department_name` | VARCHAR | e.g. Engineering, Sales, HR |
| `location` | VARCHAR | City or office |

| DEPARTMENT_ID | DEPARTMENT_NAME | LOCATION |
|---------------|-----------------|----------|
| 10 | Engineering | New York |
| 20 | Sales | Chicago |
| 30 | HR | Boston |

**customers:** `customer_id` (PK), `name`, `email`, `phone`, `signup_date`, `country`.

**orders:** `order_id` (PK), `customer_id` (FK), `order_date`, `amount`. **order_items:** `order_id` (FK), `product_id` (FK), `quantity`, `price`.

| CUSTOMER_ID | NAME | ORDER_ID | ORDER_DATE | AMOUNT |
|-------------|------|----------|------------|--------|
| 101 | Alice Brown | 5001 | 2024-01-12 | 250.00 |
| 101 | Alice Brown | 5004 | 2024-03-02 | 180.50 |
| 102 | Mike Lee | 5002 | 2024-01-20 | 89.99 |
| 103 | Wei Zhang | 5003 | 2024-02-15 | 540.00 |

**products:** `product_id` (PK), `product_name`, `category_id` (FK), `price`, `vendor_id`, `stock_quantity`. **categories:** `category_id` (PK), `category_name`.

| PRODUCT_ID | PRODUCT_NAME | CATEGORY_ID | PRICE | STOCK_QUANTITY |
|------------|--------------|-------------|-------|----------------|
| 201 | Wireless Mouse | 1 | 25.99 | 120 |
| 202 | Mechanical Keyboard | 1 | 79.99 | 0 |
| 203 | Office Chair | 2 | 199.00 | 40 |

Some advanced questions also use small tables such as `logins`, `leave_records`, `salary_history`, `project_assignments`, `subscriptions`, `timesheets`, `ledger_a` and `ledger_b`, `enrollments`, `sales` and `transactions`. Their purpose is clear from the column names in each query.

---

## Suggested learning order

If you are starting from zero, work through the material in this order and write every query yourself:

1. **Week 1, foundations:** create a database and tables, add constraints, understand keys and normalization.
2. **Week 2, single-table queries:** SELECT, WHERE, operators, ORDER BY, LIMIT, NULL handling. Learn the execution order by heart.
3. **Week 3, summarizing:** aggregates, GROUP BY, HAVING, CASE, built-in functions.
4. **Week 4, multi-table queries:** all join types, then the LEFT JOIN plus IS NULL anti-join, then set operators.
5. **Week 5, building blocks:** subqueries, correlated subqueries, EXISTS, CTEs.
6. **Week 6, analytics:** window functions, ranking, running totals, LAG and LEAD. This is where interview difficulty concentrates.
7. **Week 7, objects and transactions:** views, indexes, procedures, triggers, ACID.
8. **Week 8, performance and practice:** execution plans and tuning, then the interview question bank end to end.

Practice daily, write queries often, and think in sets rather than loops.



---

# Revision Drills and Data Engineering SQL

## Revision drills

The topic summaries in the earlier sections already cover these concepts. This section keeps only what is new: practice questions, interview questions and memory tips. Where the main notes disagree with this material, the main notes win.

### Basics and command families

**Interview questions**
1. What is the difference between DROP, TRUNCATE and DELETE?
2. What is the difference between DDL, DML, DCL, TCL and DQL?
3. How do you add a new column to an existing table?
4. Can you roll back after TRUNCATE? Why or why not?

**Memory aids:** SQL is the language; MySQL is software that uses it. Database → table → row (record) → column (field). CREATE makes, ALTER changes, DROP deletes, TRUNCATE empties, CRUD is Insert, Update, Delete, Read.

Quick comparison:

| Feature | DELETE | TRUNCATE | DROP |
|---|---|---|---|
| Removes data | Yes | Yes | Yes (the table) |
| Table structure | Remains | Remains | Removed |
| Rollback | Yes | No | No |
| Speed | Slow | Fast | Fast |
| WHERE clause | Yes | No | No |

### Filtering

WHERE filters rows before grouping. ORDER BY sorts the final result. LIKE wildcards: `%` is any run of characters, `_` is one character.

**Practice**
1. Get all employees from the HR department.
2. Get all employees earning more than 50000.
3. Get employee names in ascending order.
4. Get the top 3 highest paid employees.
5. Get employees with salary between 30000 and 60000.
6. Get employees from IT and Sales.
7. Get employees whose name starts with S.
8. Get employees with no manager assigned.
9. Show unique departments.
10. Show name and age with aliases.

### Functions

Aggregate functions (COUNT, SUM, AVG, MAX, MIN) collapse many rows into one value. String, numeric and date functions work on individual values.

| Function | Example | Result |
|---|---|---|
| `ROUND(123.456, 1)` | — | 123.46 |
| `CEIL(45.2)` | — | 46 |
| `FLOOR(45.8)` | — | 45 |
| `DATEDIFF('2025-05-28','2025-05-01')` | — | 27 |

Quick example:
```sql
SELECT UPPER(Name) AS Name,
       COUNT(*) AS Total_Employees,
       AVG(Salary) AS Avg_Salary
FROM Employee
WHERE Department = 'IT';
```

**Interview questions**
1. What is the difference between `COUNT(*)` and `COUNT(column)`?
2. What does `AVG()` return on an empty table?
3. How does `DATEDIFF()` work?
4. What is `CONCAT()` used for?
5. What is the difference between `CEIL()` and `FLOOR()`? Give examples.

### GROUP BY, HAVING and joins

```sql
SELECT Dept, COUNT(*) FROM Employee GROUP BY Dept;
SELECT Dept, COUNT(*) FROM Employee GROUP BY Dept HAVING COUNT(*) > 2;
```

WHERE is a row-level filter; HAVING is a group-level filter. The join types are summarized in the joins section.

**Practice:** find the department name and employee count for every department with more than 2 employees.
```sql
SELECT d.dept_name, COUNT(e.id) AS total_employees
FROM Department d
INNER JOIN Employee e ON d.id = e.dept_id
GROUP BY d.dept_name
HAVING COUNT(e.id) > 2;
```

**Interview questions**
1. What is the difference between WHERE and HAVING?
2. Why can't aggregate functions appear in a WHERE clause?
3. Write a query for departments with more than 2 employees.
4. What is the difference between INNER JOIN and LEFT JOIN?
5. When would you use CROSS JOIN?

### Constraints and normalization

Constraints are column or table rules: PRIMARY KEY, FOREIGN KEY, UNIQUE, NOT NULL, CHECK and DEFAULT.

```sql
CREATE TABLE Student (
  id INT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  email VARCHAR(50) UNIQUE,
  age INT CHECK (age >= 18),
  dept_id INT,
  status VARCHAR(50) DEFAULT 'Active',
  FOREIGN KEY (dept_id) REFERENCES Department(id)
);
```

| Normal form | Rule | Before | After |
|---|---|---|---|
| 1NF | Atomic values, no repeating groups | One row with Subjects = "Maths, CS, DBMS" | Three rows, one subject each |
| 2NF | 1NF, plus no partial dependency | OrderID, ProductID, ProductName, Qty, CustomerName in one table | Orders (OrderID, CustomerName) and OrderDetails (OrderID, ProductID, Qty) |
| 3NF | 2NF, plus no transitive dependency | EmpID, EmpName, DeptID, DeptName in one table | Employee (EmpID, EmpName, DeptID) and Department (DeptID, DeptName) |
| BCNF | Every determinant is a candidate key | Concept level | Concept level |

Memory aids: 1NF is atomic values, 2NF is full dependency, 3NF is no transitive dependency, BCNF is a stronger 3NF. Normalization reduces redundancy, improves integrity, saves storage and makes data easier to maintain.

**Interview questions**
1. What are constraints, and why are they used?
2. What is the difference between UNIQUE and PRIMARY KEY?
3. What is the difference between DELETE, DROP and TRUNCATE?
4. Explain 1NF, 2NF and 3NF with examples.
5. What is BCNF, and when do you need it?

### Subqueries and set operators

```sql
SELECT name FROM Employee WHERE salary > (SELECT AVG(salary) FROM Employee);
SELECT name FROM Employee WHERE dept_id IN (SELECT dept_id FROM Department);
SELECT name FROM Employee e
WHERE salary > (SELECT AVG(salary) FROM Employee WHERE dept_id = e.dept_id);
SELECT name FROM Employee e WHERE EXISTS (SELECT 1 FROM Department d WHERE d.dept_id = e.dept_id);
SELECT name FROM Employee e WHERE NOT EXISTS (SELECT 1 FROM Department d WHERE d.dept_id = e.dept_id);
```

Set operators need the same number of columns with compatible types.

| Operator | Result |
|---|---|
| UNION | Unique rows from both queries |
| UNION ALL | All rows, duplicates included |
| INTERSECT | Rows common to both |
| EXCEPT (MINUS) | Rows in the first query that are not in the second |
| EXCEPT ALL | As EXCEPT, keeping duplicates |

Worked example. Table A: Apple, Banana, Mango, Orange. Table B: Mango, Orange, Grapes.
- UNION: Apple, Banana, Mango, Orange, Grapes.
- UNION ALL: Apple, Banana, Mango, Orange, Mango, Orange, Grapes.
- INTERSECT: Mango, Orange.
- EXCEPT (A − B): Apple, Banana.

Memory aids: IN means many values; EXISTS means presence of any row; UNION combines results; INTERSECT gives the common results.

**Practice:** using `Employee(emp_id, name, dept_id, salary)` and `Department(dept_id, dept_name)`:
1. Employees earning more than the average salary.
2. Departments with more than 3 employees.
3. Names of employees not in any department table.

---

## Data engineering SQL

This section covers what the earlier parts leave out for pipeline work: upserts, deduplication, SCD Type 2, incremental loads, date spines, arrays and structs, data-quality assertions and window performance at scale. Dialect differences are flagged, because standard SQL and Spark SQL diverge exactly where pipelines live.

### Schema used in this section

```sql
-- Bronze: raw append-only landing; duplicates expected; everything nullable
CREATE TABLE bronze_orders (
  order_id      BIGINT,
  customer_id   BIGINT,
  status        VARCHAR(20),
  amount        DECIMAL(12,2),
  currency      VARCHAR(3),
  updated_at    TIMESTAMP,
  _ingested_at  TIMESTAMP,
  _source_file  VARCHAR(500)
);

-- Silver: cleaned, deduplicated, one row per order_id
CREATE TABLE silver_orders (
  order_id      BIGINT PRIMARY KEY,
  customer_id   BIGINT NOT NULL,
  status        VARCHAR(20) NOT NULL,
  amount        DECIMAL(12,2),
  currency      VARCHAR(3),
  updated_at    TIMESTAMP NOT NULL,
  _loaded_at    TIMESTAMP
);

-- Silver dimension with history (SCD Type 2)
CREATE TABLE dim_customer (
  customer_sk   BIGINT,        -- surrogate key, unique per version
  customer_id   BIGINT,        -- natural / business key
  name          VARCHAR(100),
  tier          VARCHAR(20),
  country       VARCHAR(2),
  valid_from    TIMESTAMP,
  valid_to      TIMESTAMP,     -- NULL or 9999-12-31 for the current row
  is_current    BOOLEAN
);
```

Bronze is appended blindly, so every Silver load must deduplicate, and every Silver table must be idempotent: running the same load twice must not change the result.

### Upserts: MERGE, ON CONFLICT, ON DUPLICATE KEY

An upsert inserts the row if the key is new and updates it if the key exists.

ANSI MERGE (Oracle, SQL Server, Snowflake, Databricks/Delta, Postgres 15+):
```sql
MERGE INTO silver_orders AS t
USING staged_orders AS s
  ON t.order_id = s.order_id
WHEN MATCHED AND s.updated_at > t.updated_at THEN
  UPDATE SET status     = s.status,
             amount     = s.amount,
             currency   = s.currency,
             updated_at = s.updated_at,
             _loaded_at = CURRENT_TIMESTAMP
WHEN NOT MATCHED THEN
  INSERT (order_id, customer_id, status, amount, currency, updated_at, _loaded_at)
  VALUES (s.order_id, s.customer_id, s.status, s.amount, s.currency,
          s.updated_at, CURRENT_TIMESTAMP);
```

The `AND s.updated_at > t.updated_at` guard is essential. Without it, a late-arriving old record overwrites a newer one, which is a classic silent corruption bug in CDC pipelines.

Postgres `ON CONFLICT`:
```sql
INSERT INTO silver_orders (order_id, customer_id, status, amount, updated_at)
VALUES (101, 7, 'shipped', 250.00, '2026-09-19 10:00:00')
ON CONFLICT (order_id) DO UPDATE
  SET status     = EXCLUDED.status,
      amount     = EXCLUDED.amount,
      updated_at = EXCLUDED.updated_at
  WHERE EXCLUDED.updated_at > silver_orders.updated_at;
```
`EXCLUDED` is the pseudo-table holding the row that failed to insert. `ON CONFLICT DO NOTHING` is the idempotent insert: safe to re-run, with no error on duplicates.

MySQL:
```sql
INSERT INTO silver_orders (order_id, status, amount)
VALUES (101, 'shipped', 250.00)
ON DUPLICATE KEY UPDATE
  status = VALUES(status),
  amount = VALUES(amount);
```

Delta Lake / Databricks, which adds deletes:
```sql
MERGE INTO silver_orders t
USING staged_orders s ON t.order_id = s.order_id
WHEN MATCHED AND s.op = 'D' THEN DELETE
WHEN MATCHED AND s.op = 'U' THEN UPDATE SET *
WHEN NOT MATCHED AND s.op != 'D' THEN INSERT *;
```
`UPDATE SET *` and `INSERT *` map columns by name. They are convenient, but they fail silently when the source schema drifts, so spell out the columns in production.

**Runtime trap:** if the source has two rows with the same key, MERGE fails with "cannot perform merge as multiple source rows matched". Deduplicate the source first.

### Deduplication: the most-used query in data engineering

Keep the latest version per key:
```sql
SELECT order_id, customer_id, status, amount, updated_at
FROM (
  SELECT *,
         ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY updated_at DESC, _ingested_at DESC
         ) AS rn
  FROM bronze_orders
) x
WHERE rn = 1;
```

The shape: partition by the business key, order by the recency column descending, keep `rn = 1`.

Why ROW_NUMBER and not RANK: RANK gives ties the same number, so two rows updated at the same instant both come back as 1 and the duplicate survives. ROW_NUMBER always yields exactly one winner. Add a deterministic tiebreaker, such as `_ingested_at` or `_source_file`, so reruns pick the same row. Without one, the pipeline is not reproducible.

QUALIFY filters on a window function without the wrapping subquery (Snowflake, Databricks, DuckDB, BigQuery, Teradata):
```sql
SELECT order_id, customer_id, status, amount, updated_at
FROM bronze_orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1;
```

DISTINCT ON is Postgres shorthand for latest-per-group. Its ORDER BY must start with the DISTINCT ON columns. It is often faster than the window version because it can stop at the first row of each group.
```sql
SELECT DISTINCT ON (order_id) order_id, customer_id, status, amount, updated_at
FROM bronze_orders
ORDER BY order_id, updated_at DESC;
```

Exact-duplicate removal, when whole rows are identical and there is no recency column:
```sql
SELECT DISTINCT * FROM bronze_orders;
-- Spark / MySQL only, not ANSI:
SELECT * FROM bronze_orders GROUP BY order_id;
```

Find duplicates before deciding what to do:
```sql
SELECT order_id, COUNT(*) AS n
FROM bronze_orders
GROUP BY order_id
HAVING COUNT(*) > 1
ORDER BY n DESC;
```

### Slowly changing dimensions, Type 2

When a customer's tier changes, Type 1 overwrites and loses history. Type 2 closes the old row and inserts a new one, so a fact joined on its date sees the tier that applied at that time.

```sql
-- Step 1: close rows whose tracked attributes changed
MERGE INTO dim_customer t
USING staged_customers s
  ON t.customer_id = s.customer_id
 AND t.is_current = TRUE
WHEN MATCHED AND (
       t.tier    IS DISTINCT FROM s.tier
    OR t.country IS DISTINCT FROM s.country
    OR t.name    IS DISTINCT FROM s.name
  ) THEN UPDATE SET
       valid_to   = s.effective_at,
       is_current = FALSE;

-- Step 2: insert the new current version
INSERT INTO dim_customer
  (customer_sk, customer_id, name, tier, country, valid_from, valid_to, is_current)
SELECT
  hash(s.customer_id, s.effective_at),   -- or a sequence / identity column
  s.customer_id, s.name, s.tier, s.country,
  s.effective_at, TIMESTAMP '9999-12-31 00:00:00', TRUE
FROM staged_customers s
LEFT JOIN dim_customer d
       ON d.customer_id = s.customer_id AND d.is_current = TRUE
WHERE d.customer_id IS NULL               -- brand-new customer
   OR d.tier    IS DISTINCT FROM s.tier   -- or an attribute changed
   OR d.country IS DISTINCT FROM s.country
   OR d.name    IS DISTINCT FROM s.name;
```

`IS DISTINCT FROM` is the key. Plain `<>` returns NULL when either side is NULL, so a change from NULL to 'Gold' goes undetected and the history silently breaks. `IS DISTINCT FROM` treats NULL as a comparable value. MySQL uses `<=>` (null-safe equal, so negate it), and Spark supports both `<=>` and `IS DISTINCT FROM`.

Querying a Type 2 dimension joins on the key and the validity window:
```sql
SELECT o.order_id, o.amount, d.tier AS tier_at_order_time
FROM silver_orders o
JOIN dim_customer d
  ON d.customer_id = o.customer_id
 AND o.updated_at >= d.valid_from
 AND o.updated_at <  d.valid_to;
```

Use `9999-12-31` rather than NULL for the open end. It keeps the `<` comparison working without COALESCE and lets the optimizer use a range predicate.

Type 1, 2 and 3 compared: Type 1 overwrites with no history. Type 2 adds a row per version, so the dimension grows. Type 3 adds a column such as `previous_tier`, keeping one step of history.

### Incremental loads and watermarks

Load only what changed since the last successful run, rather than rescanning the source.

```sql
-- Read the high-water mark from the control table
SELECT COALESCE(MAX(watermark), TIMESTAMP '1900-01-01')
FROM etl_control
WHERE table_name = 'silver_orders';

-- Pull only new or changed source rows
SELECT * FROM bronze_orders
WHERE updated_at > :last_watermark
  AND updated_at <= :run_started_at;   -- upper bound

-- After a successful load, advance it
UPDATE etl_control
SET watermark = :run_started_at, updated_at = CURRENT_TIMESTAMP
WHERE table_name = 'silver_orders';
```

Three rules that prevent real incidents:
1. **Bound both ends.** Without an upper bound, rows written during the run can be consumed in a non-deterministic way.
2. **Be consistent about boundaries:** `>` on the lower bound and `<=` on the upper, so boundary rows are neither doubled nor lost.
3. **Advance the watermark only after the write commits.** If the load fails midway, the next run must re-read the same window. Make the whole load one transaction, or make the target write idempotent, which the MERGE above does.

Late-arriving data falls behind any watermark, by definition. The usual mitigation is a lookback window plus an idempotent MERGE, so reprocessing the overlap is harmless:
```sql
WHERE updated_at > :last_watermark - INTERVAL '3' DAY
```

Partition-based incremental loads, typical over Parquet or Delta on object storage:
```sql
SELECT * FROM bronze_orders
WHERE event_date >= DATE '2026-09-01'
  AND event_date <  DATE '2026-09-20';
```
Filter the partition column with a literal range. A function on the column, such as `WHERE YEAR(event_date) = 2026`, defeats partition pruning and forces a read of every file.

### Date spines and gap filling

A GROUP BY over event data returns no row for days with zero events, but reports need the zero.

```sql
-- Postgres / DuckDB
SELECT d::date AS day
FROM generate_series(DATE '2026-09-01', DATE '2026-09-30', INTERVAL '1 day') AS d;

-- Spark SQL / Databricks
SELECT explode(sequence(DATE '2026-09-01', DATE '2026-09-30', INTERVAL 1 DAY)) AS day;

-- Snowflake
SELECT DATEADD(day, SEQ4(), DATE '2026-09-01') AS day
FROM TABLE(GENERATOR(ROWCOUNT => 30));

-- BigQuery
SELECT day FROM UNNEST(GENERATE_DATE_ARRAY('2026-09-01','2026-09-30')) AS day;

-- ANSI fallback: recursive CTE (works wherever recursive CTEs are supported)
WITH RECURSIVE spine (day) AS (
  SELECT DATE '2026-09-01'
  UNION ALL
  SELECT day + INTERVAL '1' DAY FROM spine WHERE day < DATE '2026-09-30'
)
SELECT day FROM spine;
```

Daily revenue with zeros:
```sql
WITH spine AS (
  SELECT d::date AS day
  FROM generate_series(DATE '2026-09-01', DATE '2026-09-30', INTERVAL '1 day') AS d
)
SELECT s.day,
       COALESCE(SUM(o.amount), 0) AS revenue,
       COUNT(o.order_id)          AS order_count
FROM spine s
LEFT JOIN silver_orders o
       ON DATE_TRUNC('day', o.updated_at) = s.day
GROUP BY s.day
ORDER BY s.day;
```

The spine must be on the left of the LEFT JOIN. Reversing it drops the empty days again.

Forward-fill a sparse series, carrying the last known value into the gaps:
```sql
SELECT day,
       COALESCE(price,
                LAST_VALUE(price IGNORE NULLS) OVER (
                  ORDER BY day ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
       ) AS price_filled
FROM spine LEFT JOIN prices USING (day);
```
`IGNORE NULLS` is the key clause. It is supported in Spark, Snowflake, Oracle, BigQuery and DuckDB but not Postgres, where you emulate it with a running MAX over a partition built from a running COUNT.

### NULL ordering

```sql
SELECT order_id, amount FROM silver_orders ORDER BY amount DESC;
```

Where NULLs land depends on the engine:

| Engine | ASC default | DESC default |
|---|---|---|
| Postgres, Oracle | NULLs last | NULLs first |
| MySQL, SQLite, SQL Server | NULLs first | NULLs last |
| Spark SQL, Databricks | NULLs first | NULLs last |
| Snowflake | NULLs last | NULLs first |

So "top 10 by amount" can return ten NULL rows on one engine and none on another. Be explicit:
```sql
SELECT order_id, amount
FROM silver_orders
ORDER BY amount DESC NULLS LAST
LIMIT 10;
```
`NULLS FIRST` and `NULLS LAST` work in Postgres, Oracle, Spark, Snowflake, DuckDB and SQLite 3.30+. MySQL and SQL Server need an emulation:
```sql
ORDER BY (amount IS NULL), amount DESC;                              -- MySQL
ORDER BY CASE WHEN amount IS NULL THEN 1 ELSE 0 END, amount DESC;   -- portable
```
This matters inside `ROW_NUMBER() OVER (ORDER BY updated_at DESC)`: a NULL `updated_at` can win the deduplication and become the Silver row.

### Aggregating into strings and arrays

```sql
-- Postgres, Snowflake, SQL Server 2017+, DuckDB
SELECT customer_id, STRING_AGG(status, ',' ORDER BY updated_at) AS status_path
FROM silver_orders GROUP BY customer_id;

-- MySQL
SELECT customer_id, GROUP_CONCAT(status ORDER BY updated_at SEPARATOR ',')
FROM silver_orders GROUP BY customer_id;

-- Spark SQL / Databricks
SELECT customer_id, concat_ws(',', collect_list(status)) AS status_path
FROM silver_orders GROUP BY customer_id;
```

GROUP_CONCAT silently truncates at `group_concat_max_len`, which defaults to 1024 bytes in MySQL. That is a quiet data-loss trap.

Arrays:
```sql
-- Postgres / DuckDB
SELECT customer_id, ARRAY_AGG(DISTINCT status) AS statuses FROM silver_orders GROUP BY customer_id;
-- Spark
SELECT customer_id, collect_set(status) AS statuses FROM silver_orders GROUP BY customer_id;
```
`collect_set` deduplicates, and `collect_list` keeps order and duplicates. Neither guarantees order without an explicit sort, such as `sort_array(collect_list(x))`.

Exploding nested data is the Bronze-to-Silver flattening step:
```sql
-- Spark SQL: one row per array element
SELECT order_id, item.sku, item.qty
FROM bronze_orders
LATERAL VIEW explode(line_items) AS item;

-- ANSI / Postgres equivalent
SELECT order_id, item->>'sku' AS sku
FROM bronze_orders, LATERAL jsonb_array_elements(line_items) AS item;
```
`explode` drops rows whose array is empty or NULL. `explode_outer` keeps them with a NULL. The difference silently changes the row count. LATERAL is covered in the joins section.

Higher-order functions in Spark SQL, Databricks and Snowflake work on arrays without exploding them, which is far cheaper because the row count never grows:
```sql
SELECT order_id,
       transform(line_items, x -> x.qty * x.price)          AS line_totals,
       filter(line_items,   x -> x.qty > 1)                 AS multi_qty,
       aggregate(line_items, 0D, (acc, x) -> acc + x.price) AS order_total
FROM bronze_orders;
```

### Regular expressions

```sql
-- Match
SELECT * FROM bronze_orders WHERE currency ~ '^[A-Z]{3}$';          -- Postgres
SELECT * FROM bronze_orders WHERE currency REGEXP '^[A-Z]{3}$';     -- MySQL, Spark
SELECT * FROM bronze_orders WHERE RLIKE(currency, '^[A-Z]{3}$');    -- Spark, Snowflake

-- Extract
SELECT REGEXP_SUBSTR(_source_file, '[0-9]{4}-[0-9]{2}-[0-9]{2}') AS file_date FROM bronze_orders;
SELECT regexp_extract(_source_file, '(\\d{4}-\\d{2}-\\d{2})', 1)   AS file_date FROM bronze_orders;  -- Spark

-- Replace
SELECT REGEXP_REPLACE(phone, '[^0-9]', '', 'g') AS digits_only FROM customers;  -- Postgres; 'g' = global
```

Backslashes usually need doubling in string literals (`\\d`). Spark uses Java regex semantics and Postgres uses POSIX, so lookbehind support and lazy quantifiers differ between them.

Regex is the right tool for validation in quality checks. It is the wrong tool for parsing structured formats. Use the JSON functions or a proper parser upstream.

### GROUPING SETS, ROLLUP and CUBE

One pass produces several aggregation levels. The alternative, several queries joined with UNION ALL, rescans the table each time.

```sql
-- Subtotals by country, by country plus tier, and a grand total
SELECT country, tier, SUM(amount) AS revenue
FROM silver_orders o JOIN dim_customer d USING (customer_id)
GROUP BY ROLLUP (country, tier);
```

`ROLLUP (a, b)` produces (a, b), (a) and (). `CUBE (a, b)` produces every combination: (a, b), (a), (b) and (). `GROUPING SETS` names exactly the ones you want:
```sql
GROUP BY GROUPING SETS ((country, tier), (country), ());
```

Subtotal rows carry NULL in the rolled-up columns, which is ambiguous when the data also contains NULLs. `GROUPING()` returns 1 for a subtotal placeholder and 0 for a real value:
```sql
SELECT CASE WHEN GROUPING(country) = 1 THEN 'ALL COUNTRIES' ELSE country END AS country,
       CASE WHEN GROUPING(tier) = 1    THEN 'ALL TIERS'     ELSE tier    END AS tier,
       SUM(amount) AS revenue
FROM silver_orders o JOIN dim_customer d USING (customer_id)
GROUP BY ROLLUP (country, tier);
```
Supported in Postgres, Spark, Snowflake, Oracle, SQL Server and DuckDB. MySQL offers only `WITH ROLLUP`.

### Data-quality assertions

Each check returns rows only when something is wrong, so zero rows means pass. This is the pattern behind DLT expectations, dbt tests and Great Expectations.

```sql
-- 1. Primary key is unique
SELECT order_id, COUNT(*) AS n FROM silver_orders GROUP BY order_id HAVING COUNT(*) > 1;

-- 2. Required columns contain no NULLs
SELECT COUNT(*) AS null_customer_ids FROM silver_orders WHERE customer_id IS NULL HAVING COUNT(*) > 0;

-- 3. Referential integrity (the anti-join)
SELECT o.order_id, o.customer_id
FROM silver_orders o
LEFT JOIN dim_customer d ON d.customer_id = o.customer_id AND d.is_current = TRUE
WHERE d.customer_id IS NULL;

-- 4. Row count did not collapse versus the previous run
SELECT :today_count AS today, :yesterday_count AS yesterday
WHERE :today_count < :yesterday_count * 0.9;

-- 5. Domain and range checks
SELECT * FROM silver_orders
WHERE amount < 0
   OR status NOT IN ('pending','shipped','delivered','cancelled')
   OR updated_at > CURRENT_TIMESTAMP;

-- 6. SCD2 integrity: one current row per key, and no overlapping windows
SELECT customer_id, COUNT(*) AS current_rows
FROM dim_customer WHERE is_current = TRUE
GROUP BY customer_id HAVING COUNT(*) > 1;

SELECT a.customer_id, a.valid_from, a.valid_to, b.valid_from, b.valid_to
FROM dim_customer a JOIN dim_customer b
  ON a.customer_id = b.customer_id
 AND a.customer_sk <> b.customer_sk
 AND a.valid_from < b.valid_to
 AND b.valid_from < a.valid_to;   -- any row returned means overlapping history
```

A profiling query gives null rates and cardinality in one pass:
```sql
SELECT COUNT(*)                                       AS rows,
       COUNT(customer_id)                             AS non_null_customer,
       1.0 - COUNT(amount) * 1.0 / COUNT(*)           AS amount_null_rate,
       COUNT(DISTINCT customer_id)                    AS distinct_customers,
       MIN(updated_at)                                AS min_ts,
       MAX(updated_at)                                AS max_ts,
       APPROX_COUNT_DISTINCT(order_id)                AS approx_orders
FROM silver_orders;
```
`APPROX_COUNT_DISTINCT` (HyperLogLog) is much cheaper than `COUNT(DISTINCT)` on large tables and is accurate to about 2%. Use it for monitoring, not billing.

### Window functions on large partitions

A window function is a sort plus a scan, and its cost depends on partition size rather than table size. For `OVER (PARTITION BY k ORDER BY t)` the engine groups rows by k and orders them by t, which usually means a full sort on (k, t).

- **No PARTITION BY means one partition holding every row.** In Spark that is a single-task shuffle, so `ROW_NUMBER() OVER (ORDER BY ts)` over a billion rows is a classic out-of-memory failure.
- **Skewed keys are the same problem, localized.** If 80% of rows share one customer_id, one task does 80% of the work while the others sit idle, and the job takes as long as that task.
- **Too many partitions is also bad**, because millions of tiny partitions add sort overhead.

Diagnose skew before optimizing:
```sql
SELECT customer_id, COUNT(*) AS n
FROM silver_orders
GROUP BY customer_id
ORDER BY n DESC
LIMIT 20;
```
If the top keys hold orders of magnitude more rows than the median, you have skew.

Seven things that help:

1. **Filter before the window.** The window runs over everything that reaches it.
   ```sql
   -- Better: the predicate cuts the input first
   SELECT * FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) rn
                  FROM bronze_orders
                  WHERE updated_at >= DATE '2026-09-01') x
   WHERE rn = 1;
   ```
   Optimizers push some predicates through a window, but not predicates on the window's own output, and not reliably across partition boundaries. Place the filter yourself.
2. **Project only the columns you need before the window.** The sort spills to disk at a size set by row width, so dropping a wide JSON column can keep the sort in memory.
3. **Reuse one window definition.** Functions sharing an identical OVER clause are computed in a single sort. Different clauses each add a sort.
   ```sql
   SELECT order_id,
          ROW_NUMBER() OVER w AS rn,
          LAG(amount)  OVER w AS prev_amount,
          SUM(amount)  OVER w AS running_total
   FROM silver_orders
   WINDOW w AS (PARTITION BY customer_id ORDER BY updated_at);
   ```
   The named WINDOW clause (Postgres, Spark 3.x, DuckDB, Snowflake) makes the sharing explicit.
4. **State the frame.** The default is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. RANGE is slower than ROWS because it must look ahead for peer rows with equal ORDER BY values. For a true running total, use ROWS. With RANGE, rows sharing a timestamp all get the same total, which is rarely what anyone wants.
   ```sql
   SUM(amount) OVER (PARTITION BY customer_id ORDER BY updated_at
                     ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
   ```
5. **Prefer GROUP BY to a window when you only need the aggregate.** `MAX(x) OVER (PARTITION BY k)` sorts, while `GROUP BY k` can hash-aggregate, which is cheaper and parallelizes well. Use the window only when you need the per-row result next to the detail.
6. **For deduplication, consider alternatives.** `DISTINCT ON` in Postgres short-circuits per group. In Spark, a max over a struct avoids the sort:
   ```sql
   SELECT customer_id, max(struct(updated_at, order_id, amount)).*
   FROM bronze_orders GROUP BY customer_id;
   ```
   A max over a struct compares field by field from left to right, so this returns the whole row with the largest updated_at using a hash aggregate instead of a sort.
7. **Handle skew explicitly when nothing else works.** Salt the key, aggregate, then combine:
   ```sql
   WITH salted AS (
     SELECT *, CONCAT(customer_id, '-', CAST(FLOOR(RAND() * 16) AS INT)) AS salted_key
     FROM silver_orders
   )
   SELECT customer_id, SUM(partial) AS total
   FROM (SELECT customer_id, SUM(amount) AS partial FROM salted GROUP BY salted_key, customer_id) x
   GROUP BY customer_id;
   ```
   On Databricks, check whether Adaptive Query Execution (`spark.sql.adaptive.skewJoin.enabled`) already handles the skew before salting by hand.

**Reading the plan.** Look for the Window operator and the Sort or Exchange directly beneath it. `Exchange hashpartitioning(customer_id, 200)` shows the shuffle width. `Exchange SinglePartition` under a window is the red flag for a missing PARTITION BY. In Postgres, a WindowAgg over a Sort that reports `external merge Disk` has spilled, so raise work_mem or reduce the rows.

Indexes help windows in row stores. A B-tree on `(customer_id, updated_at DESC)` can supply rows already in order, so Postgres skips the sort. In Spark and Delta, the equivalent lever is file layout: `ZORDER BY (customer_id)` co-locates a key's rows in fewer files, so a window over that key reads less.

### Bulk loading

```sql
-- Postgres: the fastest route in
COPY silver_orders FROM '/data/orders.csv' WITH (FORMAT csv, HEADER true, NULL '');
COPY silver_orders TO   '/data/out.csv'    WITH (FORMAT csv, HEADER true);

-- DuckDB: reads Parquet, CSV and JSON directly, locally or from S3
CREATE TABLE silver_orders AS SELECT * FROM read_parquet('s3://bucket/orders/*.parquet');
COPY (SELECT * FROM silver_orders) TO 'out.parquet' (FORMAT parquet, COMPRESSION zstd);

-- Spark SQL / Databricks
CREATE TABLE silver_orders USING DELTA AS SELECT * FROM parquet.`s3://bucket/orders/`;
COPY INTO silver_orders FROM 's3://bucket/orders/' FILEFORMAT = PARQUET;

-- Snowflake
COPY INTO silver_orders FROM @my_stage/orders/ FILE_FORMAT = (TYPE = PARQUET);
```

`COPY INTO` in Databricks and Snowflake is idempotent by file. It tracks which files it has already ingested and skips them on rerun, which makes it safe under a retrying scheduler. That is the reason to prefer it over a plain `INSERT ... SELECT` over a path.

### Delta Lake and Databricks specifics

These are not ANSI SQL, but this is the dialect most pipelines run in.

```sql
-- Time travel
SELECT * FROM silver_orders VERSION AS OF 42;
SELECT * FROM silver_orders TIMESTAMP AS OF '2026-09-18T00:00:00';

-- What changed, and who changed it
DESCRIBE HISTORY silver_orders;

-- Restore after a bad load
RESTORE TABLE silver_orders TO VERSION AS OF 41;

-- File layout: compaction and co-location
OPTIMIZE silver_orders WHERE event_date >= '2026-09-01' ZORDER BY (customer_id);
VACUUM silver_orders RETAIN 168 HOURS;   -- deletes files older than the retention window

-- Change Data Feed: row-level changes between versions
SELECT * FROM table_changes('silver_orders', 41, 42);

-- Streaming table (Delta Live Tables)
CREATE OR REFRESH STREAMING TABLE silver_orders
AS SELECT * FROM STREAM(LIVE.bronze_orders)
WHERE order_id IS NOT NULL;

-- DLT expectations: the quality checks above, declared
CONSTRAINT valid_amount EXPECT (amount >= 0) ON VIOLATION DROP ROW
CONSTRAINT has_customer EXPECT (customer_id IS NOT NULL) ON VIOLATION FAIL UPDATE
```

VACUUM below the retention threshold breaks time travel and can break concurrent readers. The default seven-day retention exists for that reason.

### Dialect quick reference

| Task | Postgres | MySQL | Spark / Databricks | Snowflake | DuckDB |
|---|---|---|---|---|---|
| Upsert | ON CONFLICT | ON DUPLICATE KEY | MERGE INTO | MERGE INTO | ON CONFLICT |
| Filter on window | subquery | subquery | QUALIFY | QUALIFY | QUALIFY |
| Latest per group | DISTINCT ON | window | QUALIFY or max(struct) | QUALIFY | DISTINCT ON |
| String agg | STRING_AGG | GROUP_CONCAT | concat_ws + collect_list | LISTAGG | STRING_AGG |
| Array agg | ARRAY_AGG | none (use JSON) | collect_list / collect_set | ARRAY_AGG | LIST |
| Date series | generate_series | recursive CTE | sequence + explode | GENERATOR | generate_series |
| Null-safe compare | IS DISTINCT FROM | <=> | <=> | IS DISTINCT FROM | IS DISTINCT FROM |
| Null ordering | NULLs last (ASC) | NULLs first | NULLs first | NULLs last | NULLs last |
| Regex match | ~ | REGEXP | RLIKE | RLIKE | REGEXP_MATCHES |
| Approx distinct | hll extension | none | approx_count_distinct | APPROX_COUNT_DISTINCT | approx_count_distinct |
| Median | PERCENTILE_CONT | none | percentile_approx | MEDIAN | median |

### Interview questions this section answers

1. Write a query that keeps only the latest row per key from an append-only table. Why ROW_NUMBER and not RANK?
2. A MERGE fails with "multiple source rows matched". What happened, and how do you fix it?
3. Implement SCD Type 2. Why does `<>` break change detection, and what replaces it?
4. Design an incremental load. What are the two boundary conditions, and when do you advance the watermark?
5. How do you produce a daily report with zero rows for days that had no events?
6. A window-function job runs out of memory on one executor. Give three possible causes and a fix for each.
7. What is the difference between ROWS and RANGE in a window frame? Which one gives the correct running total?
8. ORDER BY amount DESC LIMIT 10 returns ten NULL rows. Explain why and fix it.
9. Write five data-quality assertions for a Silver table. What does a passing result look like?
10. How would you detect and handle key skew in a GROUP BY over a billion rows?
11. What makes COPY INTO safe to retry, and why is INSERT ... SELECT over a path not?
12. When is COUNT(DISTINCT x) the wrong choice, and what do you use instead?


---

# Classic Interview Queries and Query Patterns

Most of the problem types in the two classic-query files are already covered in the topic sections. This section lists where each one lives and keeps only the material that is new: the extra variants, the tricky-cases table, and the interview approach.

## Where each classic problem is covered

| Problem | Covered in |
|---|---|
| Highest and Nth highest value | Window functions (ROW_NUMBER, DENSE_RANK) and Top-N patterns |
| Find duplicates; delete duplicates, keep one | Aggregation (HAVING COUNT) and window functions (dedup with ROW_NUMBER) |
| Earns more than their manager (self-join) | Joins, self joins |
| Running total; rolling average | Window functions, running totals and moving averages |
| Gaps in ids or dates; active users, consecutive days | Window functions, gaps and islands |
| Year-over-year growth | Window functions, LEAD and LAG |
| Median; most frequent item | Window functions, PERCENTILE_CONT and mode |
| Hierarchy (org chart) | Subqueries and CTEs, recursive CTEs |
| First value per group | Window functions, FIRST_VALUE |
| Existence check | Subqueries, EXISTS vs IN |
| Upsert | Data engineering SQL, upserts |
| Anti-join | Joins, anti-join |
| Nth highest without window functions | Subqueries |
| Top N per group; group average comparison; filtering on aggregates | Window functions, Top-N patterns, aggregation (HAVING) |
| Conditional aggregation (pivot-style) | Window functions and analytics, pivot using CASE |

## Consecutive values (a value appearing three times in a row)

Compare each row with the rows after it using `LEAD`, ordered by id:

```sql
SELECT id, value,
       LEAD(value, 1) OVER (ORDER BY id) AS next_1,
       LEAD(value, 2) OVER (ORDER BY id) AS next_2
FROM logs;
-- a row starts a run of three when value = next_1 = next_2
```

Or use gaps and islands. Within a run of the same value, `id - ROW_NUMBER() OVER (PARTITION BY value ORDER BY id)` stays constant, so group by that result.

## Most frequent item, including ties

```sql
-- One most frequent item
SELECT item FROM sales GROUP BY item ORDER BY COUNT(*) DESC LIMIT 1;

-- Every item tied for first place
SELECT item
FROM (
  SELECT item, RANK() OVER (ORDER BY COUNT(*) DESC) AS rnk
  FROM sales
  GROUP BY item
) t
WHERE rnk = 1;
```

## Random sample

```sql
SELECT * FROM customers ORDER BY RANDOM() LIMIT 100;   -- or RAND() in MySQL
```

This is fine for small tables. On large tables, sorting everything is expensive, so use built-in sampling such as `TABLESAMPLE` instead.

## Text search

`LIKE '%word%'` works, but a leading `%` means a normal index cannot help. For a scalable search, use a full-text index.

## Pagination

`LIMIT` with `OFFSET` is simple, but deep pages get slower because the engine still reads and discards every skipped row. Keyset pagination stays fast:

```sql
SELECT id, name FROM customers
WHERE id > :last_seen_id
ORDER BY id
LIMIT 20;
```

## Mutual relationships (friends in both directions)

Self-join the relationship table on swapped columns:

```sql
SELECT a.user1, a.user2
FROM friendships a
JOIN friendships b
  ON a.user1 = b.user2
 AND a.user2 = b.user1;
```

## Integer division

`5 / 2` can return `2` when both operands are integers. Cast one side to a decimal type first:

```sql
SELECT CAST(5 AS DECIMAL(10,2)) / 2;   -- 2.50
```

## Tricky cases

| Situation | What to watch |
|---|---|
| `COUNT(*)` vs `COUNT(col)` | `COUNT(col)` skips NULLs |
| `NULL = NULL` | Not true. Use `IS NULL` |
| `NOT IN` with NULLs | Returns no rows. Prefer `NOT EXISTS` |
| `LEFT JOIN` plus `WHERE right.col = x` | Turns the join back into an inner join. Move the condition into `ON` |
| Ties | Choose `ROW_NUMBER`, `RANK` or `DENSE_RANK` on purpose |
| Integer division | `5/2` may give `2`. Cast to decimal |

## Reading order of a query

SQL is written as `SELECT … FROM … WHERE … GROUP BY … HAVING … ORDER BY … LIMIT`, but it is evaluated roughly as:

`FROM / JOIN → WHERE → GROUP BY → HAVING → window functions → SELECT → DISTINCT → ORDER BY → LIMIT`

This explains two common surprises. A column alias defined in SELECT usually cannot be used in WHERE. A window function cannot go in WHERE, so wrap it in a subquery.

## How to approach any of these in an interview

1. Restate the question and confirm the edge cases: ties, NULLs, empty results.
2. Name the pattern: self-join, anti-join, window function, gaps and islands, recursive CTE.
3. Write the simplest correct version first, then improve it.
4. Mention performance: indexes on join and filter columns, avoiding deep OFFSET, and EXISTS versus COUNT.


---

## Additional patterns

Techniques that were not covered in the topic sections. The examples use the practice schema (employees, departments, sales, customers). Each one is written from scratch.

### Overlapping date ranges

Two ranges `[s1, e1]` and `[s2, e2]` overlap when `s1 <= e2` AND `e1 >= s2`. Compare each row with every other row, excluding itself:

```sql
SELECT a.booking_id AS first_booking, b.booking_id AS second_booking
FROM bookings a
JOIN bookings b
  ON a.booking_id < b.booking_id          -- avoids self-pairs and mirrored duplicates
 AND a.start_date <= b.end_date
 AND a.end_date   >= b.start_date;
```

### Consecutive months

Reduce each customer's purchases to distinct months first, then self-join on a one-month offset:

```sql
WITH months AS (
  SELECT DISTINCT customer_id, DATE_TRUNC('month', order_date) AS month
  FROM sales
)
SELECT DISTINCT a.customer_id
FROM months a
JOIN months b
  ON b.customer_id = a.customer_id
 AND b.month = a.month + INTERVAL '1 month';
```

### Purchases on three consecutive days

The gaps-and-islands trick applied to dates. Subtracting ROW_NUMBER from a date gives a constant within each consecutive run:

```sql
WITH days AS (
  SELECT DISTINCT customer_id, CAST(order_date AS DATE) AS d
  FROM sales
),
runs AS (
  SELECT customer_id, d,
         d - (ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY d) * INTERVAL '1 day') AS grp
  FROM days
)
SELECT customer_id
FROM runs
GROUP BY customer_id, grp
HAVING COUNT(*) >= 3;
```

### Weekend filter

```sql
-- PostgreSQL: ISO day of week, where 6 = Saturday and 7 = Sunday
SELECT * FROM employees
WHERE EXTRACT(ISODOW FROM hire_date) IN (6, 7);
```

### Employees hired in the same month and year as someone else

```sql
SELECT id, name, join_date
FROM employees
WHERE (EXTRACT(YEAR FROM join_date), EXTRACT(MONTH FROM join_date)) IN (
  SELECT EXTRACT(YEAR FROM join_date), EXTRACT(MONTH FROM join_date)
  FROM employees
  GROUP BY EXTRACT(YEAR FROM join_date), EXTRACT(MONTH FROM join_date)
  HAVING COUNT(*) > 1
)
ORDER BY join_date;
```

### Employees hired after their manager

```sql
SELECT e.name AS employee, m.name AS manager
FROM employees e
JOIN employees m ON e.manager_id = m.id
WHERE e.join_date > m.join_date;
```

### Salary that appears exactly twice

```sql
SELECT *
FROM employees
WHERE salary IN (
  SELECT salary FROM employees
  GROUP BY salary
  HAVING COUNT(*) = 2
);
```

### Employees earning the same as someone else

Use a self-join or EXISTS. The `id <> id` condition stops a row matching itself:

```sql
SELECT e.*
FROM employees e
WHERE EXISTS (
  SELECT 1 FROM employees x
  WHERE x.salary = e.salary
    AND x.id <> e.id
);
```

### Employees earning more than the person immediately above them

Compare each row with the previous row in salary order using LAG:

```sql
SELECT name, salary
FROM (
  SELECT name, salary,
         LAG(salary) OVER (ORDER BY salary) AS prev_salary
  FROM employees
) t
WHERE salary > prev_salary;
```

### Largest jump between consecutive salary records

Put the LAG in a CTE, then keep the rows with the maximum difference:

```sql
WITH changes AS (
  SELECT employee_id, salary,
         salary - LAG(salary) OVER (PARTITION BY employee_id ORDER BY effective_date) AS increase
  FROM salary_history
)
SELECT employee_id, salary, increase
FROM changes
WHERE increase = (SELECT MAX(increase) FROM changes);
```

### Largest gap between purchases per customer

```sql
WITH gaps AS (
  SELECT customer_id,
         order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS gap
  FROM sales
)
SELECT customer_id, MAX(gap) AS longest_gap
FROM gaps
GROUP BY customer_id;
```

### First time a running total crosses a threshold

Compute the running total, then take the first row at or above the threshold per customer:

```sql
WITH running AS (
  SELECT customer_id, order_date, amount,
         SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date
                           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative
  FROM sales
),
ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS rn
  FROM running
  WHERE cumulative >= 100000
)
SELECT customer_id, order_date, cumulative
FROM ranked
WHERE rn = 1;
```

### First hire per department

```sql
SELECT *
FROM (
  SELECT e.*, ROW_NUMBER() OVER (PARTITION BY department_id ORDER BY join_date) AS rn
  FROM employees e
) t
WHERE rn = 1;
```

### Latest order above that customer's average

```sql
WITH ranked AS (
  SELECT *,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC) AS rn,
         AVG(amount)  OVER (PARTITION BY customer_id) AS avg_amount
  FROM orders
)
SELECT customer_id, order_id, amount, avg_amount
FROM ranked
WHERE rn = 1 AND amount > avg_amount;
```

### Products that make up the first 80% of sales

Compute a cumulative share of the total, then keep rows while the share is at most 80%. This form drops the row that crosses 80%. To keep that row too, filter on the previous row's cumulative share instead (`LAG(cumulative_share) OVER (ORDER BY sales DESC, product_id) < 0.80`, or NULL for the first row):

```sql
WITH product_sales AS (
  SELECT product_id, SUM(amount) AS sales
  FROM sales
  GROUP BY product_id
),
ranked AS (
  SELECT product_id, sales,
         SUM(sales) OVER (ORDER BY sales DESC) / SUM(sales) OVER () AS cumulative_share
  FROM product_sales
)
SELECT product_id, sales, cumulative_share
FROM ranked
WHERE cumulative_share <= 0.80;
```

### Top 3 products per category

```sql
WITH totals AS (
  SELECT product_id, category_id, SUM(amount) AS sales
  FROM sales
  GROUP BY product_id, category_id
),
ranked AS (
  SELECT product_id, category_id, sales,
         DENSE_RANK() OVER (PARTITION BY category_id ORDER BY sales DESC) AS rnk
  FROM totals
)
SELECT * FROM ranked WHERE rnk <= 3;
```

### Month with the highest revenue

```sql
SELECT DATE_TRUNC('month', sale_date) AS month, SUM(amount) AS revenue
FROM sales
GROUP BY DATE_TRUNC('month', sale_date)
ORDER BY revenue DESC
LIMIT 1;
```

### Customers whose spending rose every month

Compare each month's total with the previous month. `prev IS NULL` handles the first month:

```sql
WITH monthly AS (
  SELECT customer_id, DATE_TRUNC('month', order_date) AS month, SUM(amount) AS total
  FROM orders
  GROUP BY customer_id, DATE_TRUNC('month', order_date)
),
checks AS (
  SELECT customer_id, total,
         LAG(total) OVER (PARTITION BY customer_id ORDER BY month) AS prev_total
  FROM monthly
)
SELECT customer_id
FROM checks
GROUP BY customer_id
HAVING BOOL_AND(prev_total IS NULL OR total > prev_total);
```

### Departments where the salary range exceeds a limit

```sql
SELECT department_id
FROM employees
GROUP BY department_id
HAVING MAX(salary) - MIN(salary) > 50000;
```

### Departments whose average salary beats the company average

```sql
SELECT department_id, AVG(salary) AS avg_salary
FROM employees
GROUP BY department_id
HAVING AVG(salary) > (SELECT AVG(salary) FROM employees);
```

### Every employee in a department earns more than a threshold

`MIN` over the group answers "all rows pass" in one pass:

```sql
SELECT department_id
FROM employees
GROUP BY department_id
HAVING MIN(salary) > 50000;
```

### Customers who bought product A and product B

```sql
SELECT customer_id
FROM sales
WHERE product_id IN ('A', 'B')
GROUP BY customer_id
HAVING COUNT(DISTINCT product_id) = 2;
```

For "bought A but never B", use NOT IN with a subquery that cannot return NULL, or the NOT EXISTS form.

### Comparison operators with subqueries: ALL and ANY

```sql
-- Earns more than every employee in department 10
SELECT * FROM employees
WHERE salary > ALL (SELECT salary FROM employees WHERE department_id = 10);

-- Earns more than at least one employee in department 10
SELECT * FROM employees
WHERE salary > ANY (SELECT salary FROM employees WHERE department_id = 10);
```

ALL is true only when the comparison holds for every subquery row. ANY is true when it holds for at least one. An empty subquery makes ALL true and ANY false.

### Rows in one table but not another: EXCEPT

```sql
SELECT id FROM table_a
EXCEPT
SELECT id FROM table_b;
```

### Full row comparison between two tables

Match on the key with a FULL OUTER JOIN, then use IS DISTINCT FROM on each column so NULLs are compared correctly:

```sql
SELECT *
FROM table1 t1
FULL OUTER JOIN table2 t2 ON t1.id = t2.id
WHERE t1.col1 IS DISTINCT FROM t2.col1
   OR t1.col2 IS DISTINCT FROM t2.col2
   OR t1.col3 IS DISTINCT FROM t2.col3;
```

A plain `<>` returns NULL when either side is NULL, so it misses rows where one side is missing.

### Employees with the same letter at the start and end of their names

```sql
SELECT name
FROM employees
WHERE LEFT(name, 1) = RIGHT(name, 1);
```

### Days between two dates on the same row

```sql
SELECT id, end_date - start_date AS days_between
FROM projects;
-- MySQL: DATEDIFF(end_date, start_date)
```

### Salary as a percentage of the total

Aggregate first, then use a window over the aggregates:

```sql
SELECT department_id,
       SUM(salary) AS department_salary,
       ROUND(100.0 * SUM(salary) / SUM(SUM(salary)) OVER (), 2) AS pct_of_total
FROM employees
GROUP BY department_id;
```

### Distance from the department average

```sql
SELECT name, department_id, salary,
       salary - AVG(salary) OVER (PARTITION BY department_id) AS diff_from_dept_avg
FROM employees;
```

### Employees with the highest salary in their department, without GROUP BY

```sql
SELECT *
FROM (
  SELECT e.*, MAX(salary) OVER (PARTITION BY department_id) AS max_salary
  FROM employees e
) t
WHERE salary = max_salary;
```

### Salary quartiles

```sql
SELECT name, salary,
       NTILE(4) OVER (ORDER BY salary DESC) AS salary_quartile
FROM employees;
```

### Percentile rank and cumulative distribution

```sql
SELECT name, salary,
       PERCENT_RANK() OVER (ORDER BY salary) AS pct_rank,
       CUME_DIST()    OVER (ORDER BY salary) AS cum_dist
FROM employees;
```

### Department gap: highest minus lowest salary

```sql
SELECT department_id, MAX(salary) - MIN(salary) AS salary_gap
FROM employees
GROUP BY department_id;
```

### Share of headcount by department

```sql
SELECT department_id,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_headcount
FROM employees
GROUP BY department_id;
```

### Hires per month, and the busiest hiring month

```sql
SELECT DATE_TRUNC('month', join_date) AS month, COUNT(*) AS hires
FROM employees
GROUP BY DATE_TRUNC('month', join_date)
ORDER BY month;

-- Busiest calendar month across all years
SELECT EXTRACT(MONTH FROM join_date) AS month_number, COUNT(*) AS hires
FROM employees
GROUP BY EXTRACT(MONTH FROM join_date)
ORDER BY hires DESC
LIMIT 1;
```

### Customers inactive for 90 days

```sql
SELECT customer_id
FROM sales
GROUP BY customer_id
HAVING MAX(order_date) < CURRENT_DATE - INTERVAL '90 days';
```

### Customers whose first purchase was in 2026

```sql
SELECT customer_id, MIN(order_date) AS first_purchase
FROM sales
GROUP BY customer_id
HAVING MIN(order_date) >= DATE '2026-01-01'
   AND MIN(order_date) <  DATE '2027-01-01';
```

### Employees who joined this year, or completed exactly five years

```sql
-- Joined this calendar year
SELECT * FROM employees
WHERE join_date >= DATE_TRUNC('year', CURRENT_DATE);

-- Exactly five years of service today
SELECT * FROM employees
WHERE join_date = CURRENT_DATE - INTERVAL '5 years';
```

### Products that have never sold

```sql
SELECT p.product_id, p.product_name
FROM products p
LEFT JOIN sales s ON s.product_id = p.product_id
WHERE s.product_id IS NULL;
```

### Best-selling product in each category

```sql
WITH product_sales AS (
  SELECT product_id, SUM(amount) AS total_sales
  FROM sales
  GROUP BY product_id
)
SELECT *
FROM (
  SELECT p.category_id, p.product_id, ps.total_sales,
         RANK() OVER (PARTITION BY p.category_id ORDER BY ps.total_sales DESC) AS rnk
  FROM product_sales ps
  JOIN products p ON p.product_id = ps.product_id
) t
WHERE rnk = 1;
```

### Employees in the same department as the highest-paid employee

```sql
SELECT *
FROM employees
WHERE department_id = (
  SELECT department_id
  FROM employees
  ORDER BY salary DESC
  LIMIT 1
);
```

### Employees earning above the average of their own department but below its maximum

```sql
SELECT e.name, e.salary
FROM employees e
WHERE e.salary > (SELECT AVG(x.salary) FROM employees x WHERE x.department_id = e.department_id)
  AND e.salary < (SELECT MAX(x.salary) FROM employees x WHERE x.department_id = e.department_id);
```

### Average salary excluding the highest-paid employee

```sql
SELECT AVG(salary)
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```

### Running count of employees per department, in join order

```sql
SELECT id, name, department_id, join_date,
       COUNT(*) OVER (PARTITION BY department_id ORDER BY join_date
                      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS dept_running_count
FROM employees
ORDER BY department_id, join_date;
```

### Employees whose salary matches someone else's in their department

```sql
SELECT e.*
FROM employees e
WHERE EXISTS (
  SELECT 1 FROM employees x
  WHERE x.department_id = e.department_id
    AND x.salary = e.salary
    AND x.id <> e.id
);
```

### Join each employee to the names in their department as a JSON array

```sql
-- PostgreSQL
SELECT department_id, JSON_AGG(name) AS employee_names
FROM employees
GROUP BY department_id;

-- MySQL
SELECT department_id, JSON_ARRAYAGG(name) AS employee_names
FROM employees
GROUP BY department_id;
```

### Gap in an ID sequence, using LEAD

```sql
SELECT id + 1 AS gap_start, next_id - 1 AS gap_end
FROM (
  SELECT id, LEAD(id) OVER (ORDER BY id) AS next_id
  FROM employees
) t
WHERE next_id - id > 1;
```

### Missing IDs, using NOT EXISTS

```sql
SELECT e1.id + 1 AS missing_id
FROM employees e1
WHERE NOT EXISTS (SELECT 1 FROM employees e2 WHERE e2.id = e1.id + 1)
  AND e1.id < (SELECT MAX(id) FROM employees);
```

### Salary cumulative distribution

```sql
SELECT name, salary,
       CUME_DIST() OVER (ORDER BY salary) AS salary_cdf
FROM employees;
```

### Tie-aware ranking

```sql
SELECT name, salary,
       RANK()       OVER (ORDER BY salary DESC) AS salary_rank,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS dense_rank
FROM employees;
```

### Moving average over the previous three rows

```sql
SELECT name, hire_date, salary,
       AVG(salary) OVER (ORDER BY hire_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS moving_avg_3
FROM employees;
```

### Filter by prime salary

No built-in function is portable, so use a short, reviewed list of primes for the range you need:

```sql
SELECT id, name, salary
FROM employees
WHERE salary IN (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61);
```

Most engines have no prime function, so state the list's range in an interview answer.

---


# Interview Question Bank

*Not yet topic-merged; it is kept in its original order.*

---
title: SQL Interview Questions
topic: databases
source_type: interview-questions
---

# SQL Interview Questions — Complete Collection

Every interview question in this bank, organised and answered. Concepts are explained in the topic sections above; this section is the question bank.

## Contents

| Section | Set | Count |
|---------|--------|-------|
| **A** | 100 Questions — Basic → Optimization | 100 |
| **B** | 50 Rapid-Fire Questions | 50 |
| **C** | Real Interview Questions (10–20 LPA package) | 30 |
| **D** | 350 Practice Questions with Working Solutions | 350 |
| **E** | Questions on core topics | ~40 |
| **F** | Interview strategy and quick-revision sheet | — |

All queries in Section D are written against the practice schema documented at the end of the bank.

---

# SECTION A — 100 QUESTIONS (BASIC → OPTIMIZATION)

## A1. Basic Level (Q1–Q25)

**Q1. What is SQL?**
SQL (Structured Query Language) is a standard programming language used to interact with relational databases. It is used to store, retrieve, update and delete data, and to create and modify database structures such as tables, views and indexes.
```sql
SELECT * FROM Employees;
```

**Q2. What is a Database?**
An organized collection of data stored and managed electronically. It allows users to efficiently store, retrieve, update and manage data. Example: a customer database on an e-commerce website storing name, email, contact number and purchase history.

**Q3. What are the types of SQL commands?**
Five families:
1. **DDL** (Data Definition Language) — defines the structure: `CREATE`, `ALTER`, `DROP`, `TRUNCATE`
2. **DML** (Data Manipulation Language) — manages stored data: `SELECT`, `INSERT`, `UPDATE`, `DELETE`
3. **DCL** (Data Control Language) — controls access: `GRANT`, `REVOKE`
4. **TCL** (Transaction Control Language) — manages transactions: `COMMIT`, `ROLLBACK`, `SAVEPOINT`
5. **DQL** (Data Query Language) — retrieves data: `SELECT`

**Q4. What is a Primary Key?**
A column or combination of columns that uniquely identifies each row. Does not allow NULL, must be unique, only one per table.

**Q5. What is a Foreign Key?**
A column (or combination) in one table that refers to the Primary Key in another table, creating a relationship and enforcing referential integrity. Can contain duplicates and NULLs.

**Q6. What is a UNIQUE Key?**
A constraint ensuring all values in a column are distinct across all rows. Prevents duplicates but allows NULL (usually one). Multiple UNIQUE keys per table are allowed.

**Q7. Difference between Primary Key and UNIQUE Key?**

| Primary Key | UNIQUE Key |
|-------------|------------|
| Uniquely identifies each row | Ensures values in the column are unique |
| Does not allow NULL | Allows one NULL (in most databases) |
| Only one per table | Multiple allowed |
| Creates a unique clustered index | Creates a unique non-clustered index |
| Used to identify a record | Used to enforce uniqueness without being the primary identifier |

**Q8. What is the NOT NULL constraint?**
Ensures a column cannot have NULL values — every row must have a value there. Prevents insertion of NULL, ensures mandatory fields have data, can be applied to one or more columns.

**Q9. What is the Default Constraint?**
Provides a default value when no value is specified during insert. Helps avoid NULLs; can apply to any data type.
```sql
CREATE TABLE Employees (EmpID INT, Salary DECIMAL(10,2) DEFAULT 5000);
```

**Q10. Difference between DELETE, TRUNCATE and DROP?**

| Command | Function | Can Rollback | Affects Structure | Speed |
|---------|----------|--------------|-------------------|-------|
| DELETE | Removes specific rows based on a WHERE condition | Yes (with COMMIT/ROLLBACK) | No | Slow (row-by-row) |
| TRUNCATE | Removes all rows without a condition | No | No | Faster than DELETE |
| DROP | Deletes the entire table including data and structure | No | Yes (removes table structure) | Fastest |

**Q11. Difference between WHERE and HAVING?**

| Clause | Purpose | Used With | Filter Type | Execution Order |
|--------|---------|-----------|-------------|-----------------|
| WHERE | Filters rows before grouping | SELECT, UPDATE, DELETE | Row-level | Applied before GROUP BY |
| HAVING | Filters groups after grouping | SELECT with GROUP BY | Group-level | Applied after GROUP BY |

**Q12. What are Joins in SQL?**
Joins combine data from two or more tables based on a related column. Types: INNER, LEFT, RIGHT, FULL, SELF, CROSS.

**Q13. What is INNER JOIN?**
Combines rows from two or more tables based on a matching condition, returning only records where the condition is true in both tables.
```sql
SELECT e.Name, d.DepartmentName
FROM Employees e
INNER JOIN Departments d ON e.DepartmentID = d.DepartmentID;
```

**Q14. What is LEFT JOIN?**
Returns all records from the left table and matching records from the right. Non-matching right-side columns show NULL.

**Q15. What is RIGHT JOIN?**
Returns all records from the right table and matching records from the left. Non-matching left-side columns show NULL.

**Q16. What is FULL JOIN?**
Combines LEFT and RIGHT JOIN — returns all records from both tables, with NULLs where there is no match. Useful to find unmatched records on both sides.

**Q17. What is Self Join?**
A table joined with itself to compare rows within the same table. Requires table aliases. Used for hierarchical relationships.
```sql
SELECT e.Name AS Employee, m.Name AS Manager
FROM Employees e
JOIN Employees m ON e.ManagerID = m.EmpID;
```

**Q18. What is Cross Join?**
Returns the Cartesian product — every row of table 1 combined with every row of table 2. No condition required. Result rows = Rows(T1) × Rows(T2).

**Q19. What is UNION and UNION ALL?**
Both combine result sets of two or more SELECT statements. UNION removes duplicates; UNION ALL keeps them.

**Q20. Difference between UNION and UNION ALL?**

| Criteria | UNION | UNION ALL |
|----------|-------|-----------|
| Duplicates | Removes duplicate rows | Includes all duplicate rows |
| Performance | Slower (duplicate removal) | Faster |
| Sorting | Sorts the result set | Does not sort |
| Usage | When duplicates are not required | When duplicates must be preserved |

**Q21. What is Normalization?**
The process of organizing data to reduce redundancy and improve data integrity by dividing large tables into smaller related tables. Forms: 1NF (atomic values), 2NF (no partial dependency), 3NF (no transitive dependency), BCNF (every determinant is a candidate key).

**Q22. What is Denormalization?**
Combining tables or adding redundant data to improve read performance at the cost of redundancy. Opposite of normalization. Used in data warehouses and reporting systems.

**Q23. Difference between CHAR and VARCHAR?**
CHAR is fixed-length and pads with spaces; VARCHAR is variable-length and uses only what it needs plus a length byte or two. CHAR is faster for consistent-length data (PIN codes); VARCHAR suits varying data (names, addresses).

**Q24. Difference between SQL and MySQL?**
SQL is a *language* (a standard developed by ANSI, used across many databases). MySQL is a *software* — an RDBMS developed by Oracle Corporation that uses SQL.

**Q25. What is Auto Increment in SQL?**
A property that automatically generates a unique sequential number when a new row is inserted, typically used for primary keys. Starts at 1 by default and increments by 1.
```sql
CREATE TABLE Employees (EmployeeID INT AUTO_INCREMENT PRIMARY KEY, Name VARCHAR(50));
```

---

## A2. Intermediate Level (Q26–Q50)

**Q26. What is a Subquery?**
A query nested inside another query, used to fetch data the main query uses as a condition. Also called an inner/nested query. Executes before the main query. Types: single-row, multiple-row, correlated.

**Q27. What is a Nested Query?**
A query written inside another query to retrieve data based on the inner query's result. The inner query executes first and passes its result to the outer query. Can be used with WHERE, HAVING and FROM.

**Q28. What is a Correlated Subquery?**
A subquery that depends on values from the outer query, executing repeatedly for each row of the outer query — which makes it slower. It cannot be executed independently.
```sql
SELECT * FROM Employees e1
WHERE Salary > (SELECT AVG(Salary) FROM Employees e2 WHERE e2.DepartmentID = e1.DepartmentID);
```

**Q29. What is GROUP BY in SQL?**
Groups rows with the same values into summary rows, typically used with aggregate functions (COUNT, SUM, AVG, MAX, MIN). Used after WHERE and before ORDER BY.

**Q30. Difference between GROUP BY and ORDER BY?**
GROUP BY groups rows into summary rows and works with aggregate functions; ORDER BY sorts the final result and needs no aggregates. GROUP BY comes before ORDER BY.

**Q31. What is the use of LIMIT in SQL?**
Restricts the number of rows returned. Commonly used for Top N records and pagination.
```sql
SELECT * FROM Employees ORDER BY Salary DESC LIMIT 3;
```

**Q32. How to find the Second Highest Salary?**
```sql
SELECT MAX(Salary) FROM Employees
WHERE Salary < (SELECT MAX(Salary) FROM Employees);
```
The inner query gets the highest salary; the outer query finds the highest salary below it.

**Q33. How to find Duplicate Records in a table?**
```sql
SELECT Name, COUNT(*)
FROM Employees
GROUP BY Name
HAVING COUNT(*) > 1;
```
GROUP BY groups the same names; HAVING COUNT(*) > 1 keeps only duplicates.

**Q34. What is a CTE (Common Table Expression)?**
A temporary result set defined within the execution of a single SQL statement, using the WITH clause.
```sql
WITH IT_Employees AS (
    SELECT * FROM Employees WHERE Department = 'IT'
)
SELECT * FROM IT_Employees WHERE Salary > 50000;
```

**Q35. What is a Temporary Table?**
A table used to store temporary data during a session. Automatically deleted when the session ends. Prefixed with `#` in SQL Server, `TEMPORARY` in MySQL.

**Q36. What is a Window Function?**
A function that performs calculations across a set of table rows related to the current row without collapsing the result into a single value. Works with `OVER()`. Used for ranking, running totals and moving averages.

Types: `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, `NTILE(n)`, `SUM()`, `AVG()`, `MAX()`/`MIN()`, `LEAD()`, `LAG()`.

| Function | Purpose | Duplicates | Skips Numbers | Example Usage |
|----------|---------|------------|---------------|---------------|
| ROW_NUMBER | Unique Rank | No | No | Employee ranking |
| RANK | Rank with skips | Yes | Yes | Competition rank |
| DENSE_RANK | Rank without skips | Yes | No | Class rank |
| NTILE | Divide rows | No | No | Quartiles |
| SUM | Running total | No | No | Salary analysis |
| AVG | Running average | No | No | Salary average |
| LEAD | Next row value | No | No | Price trends |
| LAG | Previous row value | No | No | Sales trends |

**Q37. Difference between ROW_NUMBER(), RANK() and DENSE_RANK()?**

| Function | Purpose | Duplicates | Skips Numbers | Example |
|----------|---------|------------|---------------|---------|
| ROW_NUMBER() | Assigns unique sequential numbers to each row | No | No | 1, 2, 3, 4 |
| RANK() | Assigns the same rank to equal values | Yes | Yes | 1, 2, 2, 4 |
| DENSE_RANK() | Assigns rank without skipping numbers | Yes | No | 1, 2, 2, 3 |

**Q38. What is the CASE Statement?**
Applies conditional logic in SQL queries, similar to IF-ELSE.
```sql
SELECT Name, Salary,
       CASE WHEN Salary >= 70000 THEN 'High'
            WHEN Salary >= 40000 THEN 'Medium'
            ELSE 'Low' END AS Level
FROM Employee;
```

**Q39. What is COALESCE?**
Returns the first non-null value from a list of expressions. Used to handle NULLs; accepts multiple expressions.
```sql
SELECT COALESCE(phone, mobile, 'No contact') FROM Customers;
```

**Q40. What is the NVL Function?**
Replaces NULL values with a specified value (Oracle). MySQL equivalent: `IFNULL()`. SQL Server: `ISNULL()`.
```sql
SELECT NVL(Salary, 0) FROM Employees;
```

**Q41. What is Indexing?**
Creating a lookup structure that improves the speed of data retrieval. Speeds up SELECT, automatically maintained, can cover one or more columns — but slows down INSERT/UPDATE/DELETE.

**Q42. What is a Clustered Index?**
Sorts and stores the data physically in the table based on the indexed column. Only one per table. Automatically created on the Primary Key. Faster for retrieval.

**Q43. What is a Non-Clustered Index?**
Creates a separate structure from the table data, storing pointers to the actual rows. Multiple allowed per table. Does not affect the physical order of data.

**Q44. Difference between Clustered and Non-Clustered Index?**

| Clustered Index | Non-Clustered Index |
|-----------------|---------------------|
| Stores data physically sorted | Stores pointers to data |
| Only one per table | Multiple allowed |
| Faster for data retrieval | Slower than clustered |
| Automatically created on Primary Key | Manually created on any column |
| Affects physical order of table | Does not affect physical order |

**Q45. What is a View?**
A virtual table based on the result of a SQL query. Does not store data physically, simplifies complex queries, provides data security, and can be used like a table in SELECT queries.

**Q46. Difference between View and Table?**

| View | Table |
|------|-------|
| Virtual table | Physical table |
| Does not store data physically | Stores data physically |
| Based on SQL queries | Contains raw data |
| Provides security by restricting columns | No restriction unless applied |
| Automatically updates when base data changes | Needs manual updates |

**Q47. What is a Stored Procedure?**
A group of predefined SQL statements stored in the database that can be executed multiple times. Improves code reusability and performance, supports input/output parameters, and provides security by hiding SQL code.

**Q48. Difference between Function and Stored Procedure?**

| Function | Stored Procedure |
|----------|------------------|
| Returns a single value or table | May or may not return a value |
| Can be used in SELECT statements | Cannot be used in SELECT statements |
| Allows only input parameters | Allows input and output parameters |
| Cannot modify database state | Can modify database state (INSERT/UPDATE/DELETE) |
| Always returns a value | Does not always return a value |

**Q49. What is a Trigger?**
An automatic action executed when a specified event occurs in a table. Executes on INSERT/UPDATE/DELETE, used for data validation and logging, cannot be called manually, improves data integrity.

**Q50. What is a Cursor?**
A database object used to retrieve, manipulate and navigate row-by-row through a result set. Slower than set-based operations; not recommended for large datasets.

---

## A3. Advanced Level (Q51–Q75)

**Q51. What is the ACID Property?**

| Property | Description |
|----------|-------------|
| **A** — Atomicity | The transaction is all or nothing. If one part fails, the entire transaction fails and the database remains unchanged. |
| **C** — Consistency | The database must be in a consistent state before and after the transaction. |
| **I** — Isolation | Transactions execute independently, without interfering with each other. |
| **D** — Durability | Once committed, changes are permanent, even if the system crashes. |

**Q52. What is a Transaction?**
A group of SQL operations executed as a single unit to perform a specific task. Follows ACID properties. Commands: `BEGIN TRANSACTION`, `COMMIT`, `ROLLBACK`, `SAVEPOINT`.

**Q53. Difference between COMMIT and ROLLBACK?**

| COMMIT | ROLLBACK |
|--------|----------|
| Saves the transaction's changes permanently | Undoes all changes made by the transaction |
| Once executed, changes cannot be undone | Restores the database to its previous state |
| Used when all operations are successful | Used when an error occurs |
| Improves data durability | Helps maintain data consistency |

**Q54. What is a Savepoint?**
Temporarily saves a transaction at a specific point, allowing rollback of only part of the transaction. Enables partial rollback and better error handling.
```sql
SAVEPOINT sp1;
ROLLBACK TO sp1;
```

**Q55. Difference between IN and EXISTS?**

| IN | EXISTS |
|----|--------|
| Compares values from the main query with a list of values | Checks if a subquery returns any rows |
| Works with static values or subqueries | Only works with subqueries |
| Slower with large datasets | Faster for large datasets |
| Returns all matching rows | Stops checking after finding the first match |

**Q56. Difference between DELETE and TRUNCATE?**

| DELETE | TRUNCATE |
|--------|----------|
| Removes specific rows based on a WHERE condition | Removes all rows without any condition |
| Can be rolled back inside a transaction | Cannot be rolled back once executed |
| Slower — logs each row deletion | Faster — does not log individual row deletions |
| Maintains table structure and identity values | Resets identity column values to the initial seed |

**Q57. What is Index Fragmentation?**
When the logical order of index pages does not match the physical order of data on disk, making retrieval slower.
- **Internal Fragmentation** — unused space inside index pages due to deletions or updates.
- **External Fragmentation** — index pages stored in non-sequential order.
Fix with `OPTIMIZE TABLE` (MySQL), `ALTER INDEX REBUILD` (SQL Server), `REINDEX` (PostgreSQL).

**Q58. Difference between RANK() and DENSE_RANK()?**

| RANK() | DENSE_RANK() |
|--------|--------------|
| Assigns a unique rank but skips the next rank when there are duplicates | Assigns rank without skipping ranks for duplicates |
| Gaps are created in the ranking sequence | No gaps |
| Slower than DENSE_RANK() | Faster because it doesn't skip |

**Q59. How to fetch common records from two tables?**
Use INNER JOIN:
```sql
SELECT a.* FROM TableA a INNER JOIN TableB b ON a.id = b.id;
```

**Q60. Difference between UNION and JOIN?**

| UNION | JOIN |
|-------|------|
| Combines result sets vertically (rows) | Combines result sets horizontally (columns) |
| Removes duplicates by default | Does not remove duplicates |
| Tables must have the same number of columns and data types | Tables can have different numbers of columns |
| Used when tables have similar data | Used when tables have related data through a common column |

**Q61. What is a Pivot Table?**
Transforms row data into column data to give a summary report. Converts rows into columns, used for summary reports and data analysis, commonly used with SUM(), AVG(), COUNT().
```sql
SELECT region,
       SUM(CASE WHEN month='Jan' THEN amount ELSE 0 END) AS Jan,
       SUM(CASE WHEN month='Feb' THEN amount ELSE 0 END) AS Feb
FROM sales GROUP BY region;
```

**Q62. What is Case Sensitivity in SQL?**
Whether the database treats uppercase and lowercase letters as different.
- **Column names:** most databases are not case-sensitive (MySQL, SQL Server).
- **Table names:** depends on the database and operating system.
- **String values:** MySQL is case-insensitive by default.
Use `BINARY` in MySQL for case-sensitive matching:
```sql
SELECT * FROM Employee WHERE BINARY Name = 'Vinay';
```

**Q63. How to find the Nth Highest Salary?**
Method 1 — LIMIT with OFFSET (MySQL):
```sql
SELECT DISTINCT Salary FROM Employees ORDER BY Salary DESC LIMIT 1 OFFSET 2;  -- 3rd highest
```
- `ORDER BY Salary DESC` sorts descending
- `OFFSET 2` skips the top 2
- `LIMIT 1` selects the next one
Always use DISTINCT to remove duplicate salaries.

**Q64. How to get the First 3 Maximum Salaries?**
```sql
SELECT DISTINCT Salary FROM Employees ORDER BY Salary DESC LIMIT 3;
```

**Q65. Difference between DROP, DELETE and TRUNCATE?**

| Command | Purpose | Can Rollback | Speed | Structure Affected | Condition-Based |
|---------|---------|--------------|-------|--------------------|-----------------|
| DROP | Deletes the entire table with its structure | No | Fastest | Yes (removes structure) | No |
| DELETE | Removes specific rows based on condition | Yes (within a transaction) | Slow | No | Yes (with WHERE) |
| TRUNCATE | Removes all rows from the table | No | Fast | No (keeps structure) | No |

**Q66. How to calculate Age from Date of Birth?**
Method 1 — DATEDIFF (MySQL), accurate:
```sql
SELECT Name, FLOOR(DATEDIFF(CURDATE(), DOB) / 365.25) AS Age FROM Employees;
```
Method 2 — YEAR (MySQL), simple:
```sql
SELECT Name, YEAR(CURDATE()) - YEAR(DOB) AS Age FROM Employees;
```

**Q67. What is a Recursive Query?**
A query that refers to itself to perform repetitive operations until a condition is met. Used for hierarchical data (employee-manager relationships, org structures). Implemented with CTEs; recursion continues until the termination condition is satisfied.

**Q68. Difference between Temporary Table and CTE?**

| Temporary Table | CTE |
|-----------------|-----|
| Stores data physically in temporary memory | Stores data logically without physical storage |
| Needs to be explicitly created and dropped | Automatically disappears after query execution |
| Can be used multiple times within a session | Can be used only within the same query |
| Supports indexing and DDL operations | Does not support indexing or DDL |
| Slower for small datasets | Faster for small datasets |

**Q69. How to find Odd and Even records?**
Method 1 — MOD (MySQL):
```sql
SELECT * FROM Employee WHERE MOD(EmpID, 2) = 0;   -- Even
SELECT * FROM Employee WHERE MOD(EmpID, 2) = 1;   -- Odd
```
Method 2 — ROW_NUMBER (SQL Server, PostgreSQL):
```sql
SELECT * FROM (SELECT *, ROW_NUMBER() OVER (ORDER BY EmpID) rn FROM Employee) t
WHERE rn % 2 = 0;
```

**Q70. What is JSON in SQL?**
Used to store, retrieve and manipulate data in a structured, text-based format inside relational databases. Stores key-value pairs, lightweight, good for semi-structured data. Supported in MySQL, SQL Server and PostgreSQL.

**Q71. What is XML in SQL?**
Used to store, retrieve and manipulate structured data in a text-based hierarchical format using tags. Commonly used for data exchange between applications. Supported in SQL Server, MySQL and Oracle.

**Q72. How to handle NULL values?**
1. `IS NULL` — check if a column contains NULL
2. `IS NOT NULL` — check if it doesn't
3. `COALESCE()` — replace NULL with a default value
4. `IFNULL()` (MySQL) — replace NULL with a specified value
5. `NULLIF()` — returns NULL if two expressions are equal

**Q73. What is Dynamic SQL?**
Constructing and executing SQL statements at runtime instead of writing static queries. Allows flexible query creation, used in stored procedures — but increases security risks if not handled properly. Always use parameterized queries to prevent SQL injection.

**Q74. How to calculate Percentage in SQL?**
Using arithmetic expressions with aggregate functions:
```sql
SELECT DepartmentID,
       COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Employees) AS Percentage
FROM Employees GROUP BY DepartmentID;
```

**Q75. How to find Employees who earn more than their Manager?**
Use a self join:
```sql
SELECT e.Name AS Employee, e.Salary AS EmployeeSalary,
       m.Name AS Manager, m.Salary AS ManagerSalary
FROM Employees e
JOIN Employees m ON e.ManagerID = m.EmpID
WHERE e.Salary > m.Salary;
```

---

## A4. Real-Time Scenarios (Q76–Q90)

**Q76. How to find Duplicate Emails in the Employee Table?**
```sql
SELECT Email, COUNT(Email) FROM Employees GROUP BY Email HAVING COUNT(Email) > 1;
```

**Q77. How to get the Highest Salary in each Department?**
```sql
SELECT DepartmentID, MAX(Salary) FROM Employees GROUP BY DepartmentID;
```

**Q78. How to find Employees joined in the last 3 months?**
```sql
SELECT * FROM Employees WHERE DATEDIFF(CURDATE(), JoinDate) <= 90;
-- or
SELECT * FROM Employees WHERE JoinDate >= DATE_ADD(CURDATE(), INTERVAL -3 MONTH);
```

**Q79. How to Display the First 5 Records?**
```sql
SELECT * FROM Employees LIMIT 5;          -- MySQL
SELECT TOP 5 * FROM Employees;            -- SQL Server
```

**Q80. How to find the Number of Employees in each Department?**
```sql
SELECT DepartmentID, COUNT(*) FROM Employees GROUP BY DepartmentID;
```

**Q81. How to find the Last 3 Records?**
```sql
SELECT * FROM Employees ORDER BY EmpID DESC LIMIT 3;   -- MySQL
-- SQL Server / PostgreSQL with ROW_NUMBER:
SELECT * FROM (SELECT *, ROW_NUMBER() OVER (ORDER BY EmpID DESC) rn FROM Employees) t
WHERE rn <= 3;
```

**Q82. How to find Employees without Managers?**
```sql
SELECT * FROM Employees WHERE ManagerID IS NULL;
-- or with a LEFT JOIN
SELECT e.* FROM Employees e
LEFT JOIN Employees m ON e.ManagerID = m.EmpID
WHERE m.EmpID IS NULL;
```

**Q83. How to find First Names starting with 'A'?**
```sql
SELECT * FROM Employees WHERE FirstName LIKE 'A%';
```
`%` represents any number of characters after 'A'.

**Q84. How to fetch Alternate Rows from a table?**
```sql
-- MySQL, MOD
SELECT * FROM Employee WHERE MOD(EmpID, 2) = 1;   -- odd rows
SELECT * FROM Employee WHERE MOD(EmpID, 2) = 0;   -- even rows

-- SQL Server / PostgreSQL, ROW_NUMBER
SELECT * FROM (SELECT *, ROW_NUMBER() OVER (ORDER BY EmpID) rn FROM Employee) t
WHERE rn % 2 = 1;
```

**Q85. How to swap two columns in SQL?**
Use UPDATE with a temporary variable technique:
```sql
UPDATE Employees
SET ColumnA = ColumnB, ColumnB = ColumnA;   -- works in MySQL
-- Safer, explicit temp-variable form:
UPDATE Employees SET ColumnA = ColumnA + ColumnB;
UPDATE Employees SET ColumnB = ColumnA - ColumnB;
UPDATE Employees SET ColumnA = ColumnA - ColumnB;
```

**Q86. How to display Duplicate Records with their Count?**
```sql
SELECT Name, COUNT(*) AS Occurrences
FROM Employees GROUP BY Name HAVING COUNT(*) > 1;
```

**Q87. How to find the Highest Salary without using MAX()?**
```sql
-- Method 1: ORDER BY with LIMIT
SELECT Salary FROM Employees ORDER BY Salary DESC LIMIT 1;
-- Method 2: Subquery
SELECT Salary FROM Employees e1
WHERE 0 = (SELECT COUNT(*) FROM Employees e2 WHERE e2.Salary > e1.Salary);
-- Method 3: NOT IN
SELECT Salary FROM Employees
WHERE Salary NOT IN (SELECT Salary FROM Employees WHERE Salary < ALL (...));
```

**Q88. How to fetch common records from two tables without JOIN?**
```sql
-- Method 1: IN
SELECT col FROM Table1 WHERE col IN (SELECT col FROM Table2);
-- Method 2: INTERSECT (SQL Server, PostgreSQL, Oracle)
SELECT col FROM Table1 INTERSECT SELECT col FROM Table2;
```

**Q89. How to delete Duplicate Records from a table?**
```sql
-- Method 1: ROW_NUMBER (SQL Server, PostgreSQL)
WITH cte AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY Name, Email ORDER BY EmpID) rn FROM Employees
)
DELETE FROM cte WHERE rn > 1;

-- Method 2: GROUP BY with MIN (MySQL)
DELETE FROM Employees
WHERE EmpID NOT IN (SELECT MIN(EmpID) FROM (SELECT * FROM Employees) t GROUP BY Name, Email);

-- Method 3: DISTINCT into a temporary table, then swap
```
Always back up data before deleting duplicates.

**Q90. How to find the Department with the highest Employee Count?**
```sql
SELECT DepartmentID, COUNT(*) AS cnt
FROM Employees GROUP BY DepartmentID ORDER BY cnt DESC LIMIT 1;
```

---

## A5. Optimization Techniques (Q91–Q100)

**Q91. How to Optimize SQL Queries?**
1. **Use indexes** on columns in WHERE, JOIN and ORDER BY.
2. **Avoid `SELECT *`** — select only required columns.
3. **Use joins efficiently** — INNER JOIN instead of OUTER JOIN where possible.
4. **Use EXISTS instead of IN** — EXISTS performs better with large datasets.
5. **Use LIMIT or TOP** — fetch only required rows.
6. **Avoid functions in the WHERE clause.** Instead of `WHERE YEAR(order_date) = 2024`, use `WHERE order_date BETWEEN '2024-01-01' AND '2024-12-31'`.
7. **Optimize subqueries** — use JOIN instead of subqueries where possible.
8. **Partition large tables.**
9. **Use CTEs and temp tables** to store intermediate results.
10. **Analyze the execution plan** with EXPLAIN or Query Plan.

**Q92. What is a Query Execution Plan?**
A detailed roadmap used by the database engine to execute SQL queries efficiently. Shows how data will be retrieved, the order of operations (joins, scans, sorting), and information about indexes and filtering methods.
```sql
EXPLAIN SELECT ...;        -- MySQL / PostgreSQL
SET SHOWPLAN_ALL ON;       -- SQL Server
```
Use it to identify bottlenecks, check whether indexes or table scans are used, and understand how joins and filters are applied.

**Q93. How to Improve Query Performance?**
Same core list as Q91, plus: use WHERE instead of HAVING to filter rows early, limit results, use appropriate data types, and analyze execution plans with EXPLAIN or SHOWPLAN.

**Q94. What is Indexing?**
A technique to improve the speed of data retrieval by creating a lookup table for faster access — like a book index. Types: Primary Index, Unique Index, Clustered Index (one per table, sorts data physically), Non-Clustered Index (multiple allowed, stores pointers). Improves reads but increases the cost of INSERT/UPDATE/DELETE.

**Q95. What is Table Partitioning?**
Dividing large tables into smaller, more manageable pieces without changing the table structure. Improves query performance on large datasets and simplifies data management. Types: Range, List, Hash, Composite.

**Q96. How to Avoid Deadlocks?**
1. Access tables in the same order across transactions.
2. Minimize lock time — keep transactions short.
3. Use lower isolation levels (READ COMMITTED instead of SERIALIZABLE).
4. Avoid user interaction inside transactions.
5. Use NOLOCK / READ UNCOMMITTED for read-only operations.
6. Proper indexing to minimize the number of rows locked.
7. Break large transactions into smaller batches.

**Q97. What is the use of EXISTS?**
Checks whether a subquery returns any rows. Returns TRUE if at least one row is returned, FALSE otherwise. Faster than IN for large datasets.

**Q98. What is Query Optimization?**
The process of improving the efficiency and performance of SQL queries to retrieve data faster with minimal system resources. Reduces execution time, improves performance, minimizes CPU/memory/IO. Performed automatically by the Query Optimizer in most RDBMS, plus your own rewrites.

**Q99. Difference between Stored Procedure and Function?**

| Stored Procedure | Function |
|------------------|----------|
| Can return multiple values | Returns only one value (scalar or table) |
| Can perform DML (INSERT, UPDATE, DELETE) | Cannot perform DML |
| Supports input and output parameters | Only supports input parameters |
| Can call functions inside it | Cannot call stored procedures inside it |
| Used for business logic and complex operations | Used for calculations and returning values |

**Q100. Difference between OLTP and OLAP?**

| OLTP | OLAP |
|------|------|
| Used for day-to-day transactional operations | Used for data analysis and reporting |
| Focuses on data consistency and speed | Focuses on data aggregation and analysis |
| Stores detailed transactional data | Stores historical and summarized data |
| Supports INSERT, UPDATE, DELETE | Supports SELECT with complex queries |
| Small amounts of data per transaction | Large amounts processed at once |
| Example: banking systems, e-commerce websites | Example: data warehouses, BI tools |

---

# SECTION B — 50 RAPID-FIRE QUESTIONS

Short, definitional questions — the kind asked in the first ten minutes of a screening call.

**Q1. What is SQL?**
SQL stands for Structured Query Language. It is a programming language used for managing and manipulating relational databases.

**Q2. What is a database?**
An organized collection of data stored and accessed electronically. It provides a way to store, organize and retrieve large amounts of data efficiently.

**Q3. What is a primary key?**
A column or combination of columns that uniquely identifies each row in a table. It enforces the **entity integrity** rule in a relational database.

**Q4. What is a foreign key?**
A column or combination of columns that establishes a link between data in two tables. It ensures **referential integrity** by enforcing relationships between tables.

**Q5. Difference between a primary key and a unique key?**
A primary key uniquely identifies a row and must have a unique, non-NULL value. A unique key ensures a column (or combination) has unique values but does not necessarily identify the row, and typically allows a NULL.

**Q6. What is normalization?**
The process of organizing data in a database to minimize redundancy and dependency, by breaking a table into smaller tables and establishing relationships between them.

**Q7. What are the different types of normalization?**
- First Normal Form (1NF)
- Second Normal Form (2NF)
- Third Normal Form (3NF)
- Boyce-Codd Normal Form (BCNF)
- Fourth Normal Form (4NF)
- Fifth Normal Form (5NF) or Project-Join Normal Form (PJNF)

**Q8. What is a join in SQL?**
An operation used to combine rows from two or more tables based on related columns, allowing you to retrieve data from multiple tables simultaneously.

**Q9. Difference between DELETE and TRUNCATE?**
DELETE removes specific rows based on a condition, can be rolled back, and generates individual delete operations for each row. TRUNCATE removes all rows, cannot be rolled back, and is faster because it deallocates data pages instead of logging individual row deletions.

**Q10. Difference between UNION and UNION ALL?**
Both combine result sets of two or more SELECT statements. UNION removes duplicate rows from the combined result; UNION ALL includes all rows, including duplicates.

**Q11. Difference between the HAVING clause and the WHERE clause?**
WHERE filters rows based on a condition **before** the data is grouped or aggregated — it operates on individual rows. HAVING filters grouped rows **after** the data is grouped or aggregated using GROUP BY.

**Q12. What is a transaction in SQL?**
A sequence of SQL statements executed as a single logical unit of work. It ensures data consistency and integrity by either committing all changes or rolling them back if an error occurs.

**Q13. Difference between a clustered and a non-clustered index?**
A clustered index determines the physical order of data in a table — it changes how data is stored on disk, and a table can have only one. A non-clustered index does not affect the physical order; it is stored separately and contains a pointer to the actual data. A table can have multiple non-clustered indexes.

**Q14. What is ACID in the context of database transactions?**
ACID stands for Atomicity, Consistency, Isolation and Durability — a set of properties that guarantee reliable processing of database transactions.
- **Atomicity** ensures a transaction is treated as a single unit of work — either all or none of the changes are applied.
- **Consistency** ensures a transaction brings the database from one valid state to another.
- **Isolation** ensures concurrent transactions do not interfere with each other.
- **Durability** ensures that once a transaction is committed, its changes are permanent and survive system failures.

**Q15. What is a deadlock?**
When two or more transactions are waiting for each other to release resources, creating a circular dependency. None of the transactions can proceed, and the system may become unresponsive.

**Q16. Difference between a database and a schema?**
A database is a container holding multiple objects — tables, views, indexes, procedures — representing a logical grouping of related data. A schema is a container *within* a database that holds objects and defines their ownership, providing a way to organize and manage database objects.

**Q17. Difference between a temporary table and a table variable?**
A temporary table is created and exists only for the duration of a session or transaction; it can be explicitly dropped or is automatically dropped when the session/transaction ends. A table variable stores a table-like structure **in memory**, has limited scope within a batch, stored procedure or function, and is automatically deallocated when that scope ends.

**Q18. What is the purpose of the GROUP BY clause?**
To group rows based on one or more columns. Typically used with aggregate functions (SUM, AVG, COUNT, etc.) to perform calculations on grouped data.

**Q19. Difference between CHAR and VARCHAR data types?**
CHAR is a fixed-length string data type; VARCHAR is a variable-length string data type.

**Q20. What is a stored procedure?**
A set of SQL statements stored in the database that can be executed repeatedly. It provides code reusability and better performance.

**Q21. What is a subquery?**
A query nested inside another query, used to retrieve data based on the result of the inner query.

**Q22. What is a view?**
A virtual table based on the result of a SQL statement. It allows users to retrieve and manipulate data as if it were a real table.

**Q23. Difference between a cross join and an inner join?**
A cross join (Cartesian product) returns the combination of all rows from two or more tables. An inner join returns only the matching rows based on a join condition.

**Q24. What is the purpose of the COMMIT statement?**
To save changes made in a transaction permanently. It ends the transaction and makes the changes visible to other users.

**Q25. What is the purpose of the ROLLBACK statement?**
To undo changes made in a transaction, reverting the database to its previous state before the transaction started.

**Q26. What is the purpose of the NULL value in SQL?**
NULL represents the absence of a value, or an unknown value. It is different from zero and from an empty string, and requires special handling in queries (`IS NULL`, not `= NULL`).

**Q27. Difference between a view and a materialized view?**
A materialized view is a **physical copy** of the view's result set stored in the database and updated periodically. It improves query performance at the cost of data freshness.

**Q28. What is a correlated subquery?**
A subquery that refers to a column from the outer query. It executes once for each row processed by the outer query.

**Q29. What is the purpose of the DISTINCT keyword?**
To retrieve unique values from a column or combination of columns in a SELECT statement.

**Q30. Difference between the CHAR and VARCHAR data types?** *(asked twice in the original set)*
CHAR stores fixed-length character strings; VARCHAR stores variable-length character strings. The storage size of CHAR is constant, while VARCHAR adjusts dynamically.

**Q31. Difference between the IN and EXISTS operators?**
The IN operator checks for a value within a set of values or the result of a subquery. The EXISTS operator checks for the **existence** of rows returned by a subquery.

**Q32. What is the purpose of the TRIGGER statement?**
To associate a set of SQL statements with a specific event in the database. It executes automatically when the event occurs.

**Q33. Difference between a unique constraint and a unique index?**
A unique constraint ensures the uniqueness of values in one or more columns. A unique index enforces the uniqueness **and also improves query performance**.

**Q34. What is the purpose of the TOP or LIMIT clause?**
To limit the number of rows returned by a query — `TOP` in SQL Server, `LIMIT` in MySQL. Often used with an ORDER BY clause.

**Q35. Difference between the UNION and JOIN operators?**
UNION combines the result sets of two or more SELECT statements **vertically**. JOIN combines columns from two or more tables **horizontally** based on a join condition.

**Q36. What is a data warehouse?**
A large, centralized repository that stores and manages data from various sources. It is designed for efficient reporting, analysis and business intelligence.

**Q37. Difference between a primary key and a candidate key?**
A primary key is a **chosen** candidate key that uniquely identifies a row. A candidate key is a set of one or more columns that could potentially become the primary key.

**Q38. What is the purpose of the GRANT statement?**
To grant specific permissions or privileges to users or roles in a database.

**Q39. What is a correlated update?**
An UPDATE statement that refers to a column from the same table in a subquery. It updates values based on the subquery's result for each row.

**Q40. What is the purpose of the CASE statement?**
To perform conditional logic in SQL queries, returning different values based on specified conditions.

**Q41. What is the purpose of the COALESCE function?**
Returns the first non-null expression from a list of expressions. Often used to handle null values effectively.

**Q42. What is the purpose of the ROW_NUMBER() function?**
Assigns a unique incremental number to each row in the result set. Commonly used for pagination or ranking.

**Q43. Difference between a natural join and an inner join?**
A natural join is an inner join that matches rows based on columns with the **same name** in the joined tables — the columns are determined automatically by the database.

**Q44. What is the purpose of the CASCADE DELETE constraint?**
To automatically delete related rows in child tables when a row in the parent table is deleted.

**Q45. What is the purpose of the ALL keyword in SQL?**
`ALL` compares a value against **every** value returned by a subquery — the condition is true only if it holds for all of them. (`> ALL` is equivalent to greater than the maximum.)

**Q46. Difference between the EXISTS and NOT EXISTS operators?**
EXISTS returns true if a subquery returns **any** rows; NOT EXISTS returns true if a subquery returns **no** rows.

**Q47. What is the purpose of the CROSS APPLY operator?**
Used to invoke a table-valued function for each row of a table expression, returning the combined result set. (SQL Server's equivalent of PostgreSQL's `LATERAL`.)

**Q48. What is a self-join?**
A join operation where a table is joined with itself. Useful when you want to compare rows within the same table based on related columns. It requires table aliases.

**Q49. What is an ALIAS command?**
ALIAS is a name that can be given to any table or column. This alias name can be referred to in the WHERE clause to identify a particular table or column.

**Q50. Why are SQL functions used?**
- To perform some calculations on the data
- To modify individual data items
- To manipulate the output
- To format dates and numbers
- To convert data types

---

# SECTION C — REAL INTERVIEW QUESTIONS (10–20 LPA PACKAGE)

## C1. SQL Questions (Q1–Q20)

**Q1. Write a query to find employees with the second highest salary.**
```sql
SELECT MAX(salary) AS second_highest_salary
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```
The inner query finds the highest salary; the outer query then finds the maximum salary less than that.

> **Tip:** to handle ties or retrieve multiple employees with the same second-highest salary, use `DENSE_RANK()` with a CTE.

**Q2. Explain the difference between INNER JOIN and OUTER JOIN with examples.**

INNER JOIN — returns only matching records from both tables:
```sql
SELECT e.name, d.department_name
FROM employees e
INNER JOIN departments d ON e.department_id = d.department_id;
```
Output: only employees who belong to a department.

LEFT OUTER JOIN — all records from the left table, matching from the right; NULL if no match:
```sql
SELECT e.name, d.department_name
FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id;
```
Output: all employees, with department info where available.

RIGHT OUTER JOIN — all records from the right table, matching from the left.
FULL OUTER JOIN — all records from both tables, matching where possible.

**Key difference:** INNER JOIN = intersection (matched data only). OUTER JOIN = union + NULLs (matched + unmatched data).

**Q3. Write a query to fetch the second-highest salary from an employee table.**
```sql
-- Option 1: DISTINCT + ORDER BY + LIMIT (MySQL/PostgreSQL)
SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;

-- Option 2: subquery (generic SQL)
SELECT MAX(salary) FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```

**Q4. How do you use GROUP BY and HAVING together?**
Use GROUP BY to group data and HAVING to filter aggregated results (unlike WHERE, which filters raw rows).
```sql
SELECT department_id, COUNT(*) AS emp_count
FROM employees
GROUP BY department_id
HAVING COUNT(*) > 5;
```

**Q5. Write a query to find employees earning more than their managers.**
Assuming `employees(emp_id, name, salary, manager_id)`:
```sql
SELECT e.name AS employee_name, e.salary,
       m.name AS manager_name, m.salary AS manager_salary
FROM employees e
JOIN employees m ON e.manager_id = m.emp_id
WHERE e.salary > m.salary;
```
A self-join matches employees (`e`) with their managers (`m`), then filters where the employee's salary exceeds the manager's.

**Q6. What is a window function? Provide examples of ROW_NUMBER and RANK.**
A window function performs calculations across a set of table rows related to the current row — without collapsing rows like GROUP BY.
```sql
FUNCTION_NAME() OVER (PARTITION BY column ORDER BY column)
```
```sql
-- ROW_NUMBER: unique sequential number within a partition
SELECT name, department, salary,
       ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) AS row_num
FROM employees;

-- RANK: same rank for equal values, then skips
SELECT name, department, salary,
       RANK() OVER (PARTITION BY department ORDER BY salary DESC) AS rank_num
FROM employees;
```
If 2 employees have the same salary, both get rank 1 and the next gets rank 3.

**Q7. Write a query to fetch the top 3 performing products based on sales.**
```sql
SELECT product_id, product_name, total_sales
FROM sales_data
ORDER BY total_sales DESC
LIMIT 3;

-- Alternative using RANK() if ties matter:
SELECT product_id, product_name, total_sales
FROM (
  SELECT *, RANK() OVER (ORDER BY total_sales DESC) AS rank_num
  FROM sales_data
) ranked_sales
WHERE rank_num <= 3;
```

**Q8. Explain the difference between UNION and UNION ALL.**

| Feature | UNION | UNION ALL |
|---------|-------|-----------|
| Duplicates | Removes duplicates | Keeps all rows, including duplicates |
| Performance | Slower (because of sorting) | Faster (no de-duplication) |
| Use case | When you want distinct rows | When duplicates are meaningful |

```sql
SELECT city FROM customers UNION SELECT city FROM vendors;      -- unique list
SELECT city FROM customers UNION ALL SELECT city FROM vendors;  -- all, with duplicates
```

**Q9. How do you use a CASE statement?**
```sql
SELECT name, salary,
       CASE
           WHEN salary >= 100000 THEN 'High'
           WHEN salary >= 50000  THEN 'Medium'
           ELSE 'Low'
       END AS salary_category
FROM employees;
```
Works inside SELECT, WHERE, ORDER BY, etc.

**Q10. Write a query to calculate the cumulative sum of sales.**
```sql
SELECT order_date, product_id, sales_amount,
       SUM(sales_amount) OVER (PARTITION BY product_id ORDER BY order_date)
       AS cumulative_sales
FROM sales;
```
PARTITION BY groups by product; ORDER BY ensures the accumulation follows chronological order.

**Q11. What is a CTE, and how is it used?**
A CTE (Common Table Expression) is a temporary, named result set you can reference within a SQL query. It improves readability and simplifies complex subqueries or recursive logic.
```sql
WITH HighEarners AS (
    SELECT emp_id, name, salary
    FROM employees
    WHERE salary > 100000
)
SELECT * FROM HighEarners;
```
Benefits: reusable and readable; allows recursion (hierarchical data); avoids repeating subqueries.

**Q12. Write a query to identify customers who have made transactions above $5,000 multiple times.**
```sql
SELECT customer_id, COUNT(*) AS high_value_txns
FROM transactions
WHERE transaction_amount > 5000
GROUP BY customer_id
HAVING COUNT(*) > 1;
```

**Q13. Explain the difference between DELETE and TRUNCATE.**

| Feature | DELETE | TRUNCATE |
|---------|--------|----------|
| Removes rows | Yes (can use a WHERE condition) | Yes (removes all rows) |
| WHERE supported? | Yes | No |
| Logging | Logs each deleted row (slower) | Minimal logging (faster) |
| Rollback | Can be rolled back (within a transaction) | Can be rolled back in some RDBMS |
| Identity reset | Retains identity | Resets identity (in most DBs) |
| Use case | Partial deletion or audit trail needed | Full data wipe without audit needed |

**Q14. How do you optimize SQL queries for better performance?**
1. **Use SELECT with only required columns**
   ```sql
   -- Bad
   SELECT * FROM orders;
   -- Good
   SELECT order_id, customer_id FROM orders;
   ```
2. **Create proper indexes** — index frequently used columns in JOIN, WHERE, ORDER BY.
3. **Avoid functions on indexed columns**
   ```sql
   -- Slower (cannot use index)
   WHERE YEAR(order_date) = 2024
   -- Better
   WHERE order_date BETWEEN '2024-01-01' AND '2024-12-31'
   ```
4. **Use EXISTS instead of IN** for subqueries
   ```sql
   SELECT name FROM customers c
   WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id);
   ```
5. **Avoid unnecessary joins or nested subqueries.**
6. **Use appropriate data types and avoid implicit conversions.**
7. **Analyze execution plans** (`EXPLAIN` or `EXPLAIN ANALYZE`).

**Q15. Write a query to find all customers who have not made any purchases in the last 6 months.**
```sql
SELECT c.customer_id, c.name
FROM customers c
LEFT JOIN transactions t
  ON c.customer_id = t.customer_id
 AND t.transaction_date >= CURRENT_DATE - INTERVAL '6 months'
WHERE t.customer_id IS NULL;
```
LEFT JOIN includes all customers; `WHERE t.customer_id IS NULL` keeps only those with no purchase in the window.

**Q16. How do you handle NULL values in SQL?**
1. `IS NULL` / `IS NOT NULL`:
   ```sql
   SELECT * FROM employees WHERE manager_id IS NULL;
   ```
2. Replace NULL using `COALESCE()` or `IFNULL()` (MySQL):
   ```sql
   SELECT name, COALESCE(phone_number, 'Not Provided') AS contact FROM customers;
   ```
3. NULLs in aggregation — these functions ignore NULLs by default:
   ```sql
   SELECT AVG(salary) FROM employees;
   ```
4. Conditional checks:
   ```sql
   SELECT name,
          CASE WHEN salary IS NULL THEN 'Unknown' ELSE 'Known' END AS salary_status
   FROM employees;
   ```

**Q17. Write a query to transpose rows into columns.**
Using CASE:
```sql
SELECT region,
       SUM(CASE WHEN month = 'Jan' THEN sales_amount ELSE 0 END) AS Jan,
       SUM(CASE WHEN month = 'Feb' THEN sales_amount ELSE 0 END) AS Feb,
       SUM(CASE WHEN month = 'Mar' THEN sales_amount ELSE 0 END) AS Mar
FROM sales
GROUP BY region;
```
Using PIVOT (SQL Server / Oracle):
```sql
SELECT region, [Jan], [Feb], [Mar]
FROM (SELECT region, month, sales_amount FROM sales) AS src
PIVOT (SUM(sales_amount) FOR month IN ([Jan], [Feb], [Mar])) AS p;
```

**Q18. Explain indexing and how it improves query performance.**
An index is a data structure that improves the speed of data retrieval on a table, at the cost of additional space and write-time performance.

| Feature | With Index | Without Index |
|---------|-----------|---------------|
| Search performance | Fast (uses binary/tree search) | Slow (scans every row — full scan) |
| Used in | WHERE, JOIN, ORDER BY, GROUP BY | Inefficient for large datasets |
| Types | B-tree (default), Bitmap, Hash, etc. | — |

```sql
CREATE INDEX idx_customer_id ON transactions(customer_id);
-- helps: SELECT * FROM transactions WHERE customer_id = 101;
```

Important notes:
- Too many indexes can slow down INSERT/UPDATE.
- Avoid indexing columns with low cardinality (e.g. gender).
- Use composite indexes when querying multiple columns together.

**Q19. Write a query to fetch the maximum transaction amount for each customer.**
```sql
SELECT customer_id, MAX(amount) AS max_transaction
FROM transactions
GROUP BY customer_id;
```

**Q20. What is a self-join, and how is it used?**
A regular join where a table is joined with itself. Useful when rows in a table are related to other rows in the same table.

| emp_id | name | manager_id |
|--------|------|------------|
| 1 | Alice | NULL |
| 2 | Bob | 1 |
| 3 | Carol | 1 |
| 4 | David | 2 |

```sql
SELECT e.name AS employee_name, m.name AS manager_name
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.emp_id;
```
`e` is an alias for employees (as employee); `m` is another alias for the same table (as manager). The join links an employee to their manager using `manager_id = emp_id`.

---

## C2. Data Analysis / Scenario-Based Questions (Q21–Q30)

**Q21. How would you design a database to store credit card transaction data?**
Normalize the structure while keeping it scalable, secure and query-efficient.

Suggested schema:
1. **Customers Table** — `customer_id` (PK), name, email, phone, address
2. **Cards Table** — `card_id` (PK), `customer_id` (FK), card_number (masked), card_type, status, issued_date
3. **Merchants Table** — `merchant_id` (PK), name, category, location
4. **Transactions Table** — `transaction_id` (PK), `card_id` (FK), `merchant_id` (FK), transaction_date, amount, currency, status, location

Best practices:
- Mask sensitive fields (like card numbers).
- Store `card_number` encrypted or tokenized.
- Use partitioning on date fields for faster querying.
- Add indexes on `card_id`, `merchant_id`, `transaction_date`.

**Q22. Write a query to identify the most profitable regions based on transaction data.**
```sql
SELECT region, SUM(amount) AS total_revenue
FROM transactions
GROUP BY region
ORDER BY total_revenue DESC
LIMIT 3;
```
Optional: calculate profit by subtracting costs if a cost column is present.

**Q23. How would you analyze customer churn using SQL?**

**Step 1: Define churn.** Say a churned customer is one who hasn't transacted in the last 6 months.

**Step 2: Sample schema.** `customers(customer_id, name, signup_date)` and `transactions(customer_id, transaction_date, amount)`.

**Step 3: Query to identify churned customers**
```sql
SELECT c.customer_id, c.name
FROM customers c
LEFT JOIN transactions t
  ON c.customer_id = t.customer_id
 AND t.transaction_date >= CURRENT_DATE - INTERVAL '6 months'
WHERE t.transaction_id IS NULL;
```

**Step 4: Analyze churn metrics**
- Churn rate = (Churned Customers / Total Customers) × 100
- Monthly churn trend
- Compare churned vs active customers in terms of average spend

**Q24. Explain the difference between OLAP and OLTP databases.**

| Feature | OLTP (Online Transaction Processing) | OLAP (Online Analytical Processing) |
|---------|--------------------------------------|-------------------------------------|
| Purpose | Handles real-time transactional queries | Used for analytical/reporting queries |
| Operations | INSERT, UPDATE, DELETE | SELECT (aggregate, group, slice, dice) |
| Data Structure | Highly normalized (3NF) | De-normalized (star/snowflake schema) |
| Speed | Fast for read/write of single rows | Fast for complex analytical queries |
| Examples | Banking systems, e-commerce order processing | Business intelligence, dashboards, sales trends |
| Users | Clerks, DBAs | Analysts, data scientists |
| Backup/Recovery | Essential and frequent | Less frequent |

In short: OLTP = operational, fast, real-time transactions. OLAP = analytical, slow-changing, historical data.

**Q25. How would you determine the Average Revenue Per User (ARPU) from transaction data?**
ARPU = Total Revenue / Total Number of Users
```sql
SELECT SUM(amount) * 1.0 / COUNT(DISTINCT customer_id) AS ARPU
FROM transactions;
```
Multiply by 1.0 to ensure float division. Monthly ARPU:
```sql
SELECT DATE_TRUNC('month', transaction_date) AS month,
       SUM(amount) * 1.0 / COUNT(DISTINCT customer_id) AS monthly_arpu
FROM transactions
GROUP BY month
ORDER BY month;
```

**Q26. Describe a scenario where you would use a LEFT JOIN instead of an INNER JOIN.**
Use LEFT JOIN when you want all records from the left table, even if there's no matching record in the right table.

Real-life scenario — "List all customers and their transactions, even if they haven't made any":
```sql
SELECT c.customer_id, c.name, t.transaction_id, t.amount
FROM customers c
LEFT JOIN transactions t ON c.customer_id = t.customer_id;
```
This shows all customers, including those with no transactions (returning NULLs for those). Using INNER JOIN would exclude customers with zero activity.

**Q27. Write a query to calculate YoY (Year-over-Year) growth for a set of transactions.**

Step 1 — extract year-wise revenue:
```sql
SELECT EXTRACT(YEAR FROM transaction_date) AS year, SUM(amount) AS total_revenue
FROM transactions
GROUP BY EXTRACT(YEAR FROM transaction_date);
```

Step 2 — calculate YoY growth using a CTE and self-join:
```sql
WITH yearly_revenue AS (
    SELECT EXTRACT(YEAR FROM transaction_date) AS year, SUM(amount) AS total_revenue
    FROM transactions
    GROUP BY EXTRACT(YEAR FROM transaction_date)
)
SELECT curr.year AS current_year,
       curr.total_revenue,
       prev.total_revenue AS previous_year_revenue,
       ROUND(((curr.total_revenue - prev.total_revenue) / prev.total_revenue) * 100, 2)
         AS yoy_growth_percent
FROM yearly_revenue curr
LEFT JOIN yearly_revenue prev ON curr.year = prev.year + 1;
```

**Q28. How would you implement fraud detection using transactional data?**
Fraud detection involves pattern recognition, anomaly detection and rule-based filtering.

| Type | Rule |
|------|------|
| Unusual Amounts | Flag transactions > 3× the average amount of that user |
| Rapid Repeats | Detect multiple transactions from the same user within seconds |
| Location Mismatch | Transactions from different countries within a short time |
| Card Sharing | Same card used by different customers or IPs |

Example — unusually high amount per user:
```sql
WITH avg_txn AS (
    SELECT customer_id, AVG(amount) AS avg_amount
    FROM transactions
    GROUP BY customer_id
)
SELECT t.*
FROM transactions t
JOIN avg_txn a ON t.customer_id = a.customer_id
WHERE t.amount > 3 * a.avg_amount;
```

**Q29. Write a query to find customers who have used more than 2 credit cards for transactions in a given month.**
```sql
SELECT customer_id,
       TO_CHAR(transaction_date, 'YYYY-MM') AS txn_month,
       COUNT(DISTINCT card_id) AS cards_used
FROM transactions
GROUP BY customer_id, TO_CHAR(transaction_date, 'YYYY-MM')
HAVING COUNT(DISTINCT card_id) > 2;
```

**Q30. How would you approach a business problem where you need to analyze the spending patterns of premium customers?**

**Step 1: Understand the Objective**
- Clarify with stakeholders what "spending pattern" means — frequency, amount, category, channel, or timing?
- Define "premium customer" — based on credit score, card tier (Platinum, Centurion), monthly spend threshold, etc.

**Step 2: Data Collection**
- Customer table (ID, tier, demographics)
- Transactions table (amount, date, category, location)
- Cards table (card_type, limits, activation)

**Step 3: Data Cleaning & Preparation**
- Handle missing values and outliers.
- Filter to premium customers using the defined criteria.
- Enrich data (categorize merchant types or locations).

**Step 4: Exploratory Data Analysis**

| Focus Area | Example Analysis |
|------------|------------------|
| Spend Amount | Average monthly/yearly spend |
| Time Trends | Seasonality or weekly spending behavior |
| Categories | Where they spend most (Travel, Dining, Shopping) |
| Geography | City or region-wise behavior |
| Trends | Is their spend increasing/decreasing YoY? |

**Step 5: Segmentation**
- Use clustering or thresholds to group premium customers into high spenders, frequent spenders, category loyalists (e.g. only travel).
- Identify anomalies or subgroups with unique patterns.

**Step 6: Business Recommendations**
- Personalize rewards or offers based on their dominant categories.
- Enhance retention strategies for segments showing decline.
- Promote premium card upgrades based on usage patterns.

**Bonus SQL** — top 3 spending categories of premium customers monthly:
```sql
SELECT customer_id,
       DATE_TRUNC('month', transaction_date) AS txn_month,
       category,
       SUM(amount) AS total_spend
FROM transactions
WHERE customer_id IN (SELECT customer_id FROM customers WHERE tier = 'Premium')
GROUP BY customer_id, txn_month, category
ORDER BY customer_id, txn_month, total_spend DESC;
```

---

# SECTION D — 350 PRACTICE QUESTIONS WITH WORKING SOLUTIONS

> 350 real, scenario-based SQL problems with working query solutions — covering joins, aggregation, ranking, window functions, dates, subqueries, recursive CTEs, schema design, performance tuning, and the toughest senior-level interview favourites.
> **Level:** Beginner → Senior · **Topics:** 16 · **Dialect:** ANSI / PostgreSQL

## Index

| # | Section | Range |
|---|---------|-------|
| 01 | Basic Filtering & Aggregation | Q1–Q25 |
| 02 | Joins-Based Problems | Q26–Q54 |
| 03 | Duplicates, Ranking & Nth Value | Q55–Q83 |
| 04 | Window Functions in Practice | Q84–Q112 |
| 05 | Date & Time Problems | Q113–Q132 |
| 06 | GROUP BY / HAVING Puzzles | Q133–Q152 |
| 07 | Subqueries & CTEs | Q153–Q172 |
| 08 | String & Pattern Problems | Q173–Q187 |
| 09 | Real Interview Favorites / Hard | Q188–Q200 |
| 10 | Advanced Window Functions & Analytics | Q201–Q225 |
| 11 | Advanced Recursive CTEs & Hierarchies | Q226–Q245 |
| 12 | Complex JOIN Patterns | Q246–Q270 |
| 13 | Advanced Aggregation Pipelines | Q271–Q290 |
| 14 | Schema Modifications & DDL | Q291–Q315 |
| 15 | Performance Tuning & Query Optimization | Q316–Q335 |
| 16 | Senior-Level Interview Challenges | Q336–Q350 |

---

## D01 — Basic Filtering & Aggregation (Q1–Q25)

*Foundational SELECT, WHERE, GROUP BY and aggregate-function problems every SQL practitioner must master.*

**Q1. Find employees earning more than the company average salary.**
```sql
SELECT *
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);
```

**Q2. Count the number of employees in each department.**
```sql
SELECT department_id, COUNT(*) AS total_employees
FROM employees
GROUP BY department_id;
```

**Q3. Find employees who do not have a manager assigned.**
```sql
SELECT * FROM employees WHERE manager_id IS NULL;
```

**Q4. Find all employees whose email is missing (NULL).**
```sql
SELECT * FROM employees WHERE email IS NULL;
```

**Q5. Find employees hired in the current year.**
```sql
SELECT *
FROM employees
WHERE EXTRACT(YEAR FROM join_date) = EXTRACT(YEAR FROM CURRENT_DATE);
```

**Q6. Find the top 3 highest paid employees in each department.**
```sql
SELECT *
FROM (
  SELECT e.*,
         ROW_NUMBER() OVER (PARTITION BY department_id ORDER BY salary DESC) AS rnk
  FROM employees e
) ranked
WHERE rnk <= 3;
```

**Q7. Find employees whose name starts with 'A'.**
```sql
SELECT * FROM employees WHERE name LIKE 'A%';
```

**Q8. Find employees whose name ends with 'n'.**
```sql
SELECT * FROM employees WHERE name LIKE '%n';
```

**Q9. Find the total salary expense per department.**
```sql
SELECT department_id, SUM(salary) AS total_salary
FROM employees
GROUP BY department_id;
```

**Q10. Find the highest and lowest salary in the company.**
```sql
SELECT MAX(salary) AS highest_salary, MIN(salary) AS lowest_salary FROM employees;
```

**Q11. Find employees who earn between 40000 and 80000.**
```sql
SELECT * FROM employees WHERE salary BETWEEN 40000 AND 80000;
```

**Q12. Find the number of distinct job titles in the company.**
```sql
SELECT COUNT(DISTINCT job_title) AS distinct_titles FROM employees;
```

**Q13. Find employees whose salary is not NULL and greater than zero.**
```sql
SELECT * FROM employees WHERE salary IS NOT NULL AND salary > 0;
```

**Q14. Find all employees sorted by salary in descending order.**
```sql
SELECT * FROM employees ORDER BY salary DESC;
```

**Q15. Find the second lowest salary in the employees table.**
```sql
SELECT MIN(salary) AS second_lowest
FROM employees
WHERE salary > (SELECT MIN(salary) FROM employees);
```

**Q16. Find departments having an average salary above 50000.**
```sql
SELECT department_id, AVG(salary) AS avg_salary
FROM employees
GROUP BY department_id
HAVING AVG(salary) > 50000;
```

**Q17. Find employees whose job title is either 'Manager' or 'Director'.**
```sql
SELECT * FROM employees WHERE job_title IN ('Manager','Director');
```

**Q18. Find employees who joined between two given dates.**
```sql
SELECT * FROM employees WHERE join_date BETWEEN '2023-01-01' AND '2023-12-31';
```

**Q19. Count how many employees have a salary above 100000.**
```sql
SELECT COUNT(*) AS high_earners FROM employees WHERE salary > 100000;
```

**Q20. Find the average salary rounded to two decimal places.**
```sql
SELECT ROUND(AVG(salary), 2) AS avg_salary FROM employees;
```

**Q21. List unique department IDs from the employees table.**
```sql
SELECT DISTINCT department_id FROM employees;
```

**Q22. Find employees with a salary exactly equal to the maximum salary.**
```sql
SELECT * FROM employees WHERE salary = (SELECT MAX(salary) FROM employees);
```

**Q23. Find the total number of employees in the company.**
```sql
SELECT COUNT(*) AS total_employees FROM employees;
```

**Q24. Find employees whose name contains the substring 'an'.**
```sql
SELECT * FROM employees WHERE name LIKE '%an%';
```

**Q25. Find the 5 most recently hired employees.**
```sql
SELECT * FROM employees ORDER BY join_date DESC LIMIT 5;
```

---

## D02 — Joins-Based Problems (Q26–Q54)

*Multi-table problems testing INNER, LEFT, RIGHT and SELF joins on real-world schemas.*

**Q26. Find employees who are not assigned to any department.**
```sql
SELECT e.*
FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id
WHERE d.department_id IS NULL;
```

**Q27. Find customers who have never placed an order.**
```sql
SELECT c.*
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL;
```

**Q28. Find products that have never been sold.**
```sql
SELECT p.*
FROM products p
LEFT JOIN order_items oi ON p.product_id = oi.product_id
WHERE oi.product_id IS NULL;
```

**Q29. Display each employee along with their manager's name.**
```sql
SELECT e.name AS employee, m.name AS manager
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.id;
```

**Q30. Find departments along with their employee count, including departments with zero employees.**
```sql
SELECT d.department_name, COUNT(e.id) AS employee_count
FROM departments d
LEFT JOIN employees e ON d.department_id = e.department_id
GROUP BY d.department_name;
```

**Q31. Find students enrolled in more than 2 courses.**
```sql
SELECT student_id, COUNT(course_id) AS total_courses
FROM enrollments
GROUP BY student_id
HAVING COUNT(course_id) > 2;
```

**Q32. Find orphaned order_items rows whose product no longer exists.**
```sql
SELECT oi.*
FROM order_items oi
LEFT JOIN products p ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;
```

**Q33. Find pairs of employees who work in the same department.**
```sql
SELECT e1.name AS employee1, e2.name AS employee2, e1.department_id
FROM employees e1
JOIN employees e2
  ON e1.department_id = e2.department_id
 AND e1.id < e2.id;
```

**Q34. Find customers who placed orders in 2024 along with their total spend.**
```sql
SELECT c.customer_id, c.name, SUM(o.amount) AS total_spend
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE EXTRACT(YEAR FROM o.order_date) = 2024
GROUP BY c.customer_id, c.name;
```

**Q35. Find products along with the category name they belong to.**
```sql
SELECT p.product_name, c.category_name
FROM products p
JOIN categories c ON p.category_id = c.category_id;
```

**Q36. Find employees who work in departments located in 'New York'.**
```sql
SELECT e.*
FROM employees e
JOIN departments d ON e.department_id = d.department_id
WHERE d.location = 'New York';
```

**Q37. Find the manager with the most direct reports.**
```sql
SELECT manager_id, COUNT(*) AS direct_reports
FROM employees
WHERE manager_id IS NOT NULL
GROUP BY manager_id
ORDER BY direct_reports DESC
LIMIT 1;
```

**Q38. Find all orders along with customer name and product name.**
```sql
SELECT o.order_id, c.name AS customer, p.product_name
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id;
```

**Q39. Find employees who share the same job title as 'John'.**
```sql
SELECT e2.*
FROM employees e1
JOIN employees e2 ON e1.job_title = e2.job_title
WHERE e1.name = 'John' AND e2.name <> 'John';
```

**Q40. Find departments that have at least one employee earning above 90000.**
```sql
SELECT DISTINCT d.department_name
FROM departments d
JOIN employees e ON d.department_id = e.department_id
WHERE e.salary > 90000;
```

**Q41. Find customers who ordered every product in a given category.**
```sql
SELECT o.customer_id
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE p.category_id = 1
GROUP BY o.customer_id
HAVING COUNT(DISTINCT p.product_id) = (
  SELECT COUNT(*) FROM products WHERE category_id = 1
);
```

**Q42. Find employees and the total number of projects each is assigned to.**
```sql
SELECT e.name, COUNT(pa.project_id) AS total_projects
FROM employees e
LEFT JOIN project_assignments pa ON e.id = pa.employee_id
GROUP BY e.name;
```

**Q43. Find vendors who supply products that are currently out of stock.**
```sql
SELECT DISTINCT v.vendor_name
FROM vendors v
JOIN products p ON v.vendor_id = p.vendor_id
WHERE p.stock_quantity = 0;
```

**Q44. Find the department with the highest total salary expense.**
```sql
SELECT d.department_name, SUM(e.salary) AS total_salary
FROM departments d
JOIN employees e ON d.department_id = e.department_id
GROUP BY d.department_name
ORDER BY total_salary DESC
LIMIT 1;
```

**Q45. Find customers who have placed orders for products costing more than 500.**
```sql
SELECT DISTINCT c.customer_id, c.name
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE p.price > 500;
```

**Q46. Find employees who joined before their manager.**
```sql
SELECT e.name AS employee, m.name AS manager
FROM employees e
JOIN employees m ON e.manager_id = m.id
WHERE e.join_date < m.join_date;
```

**Q47. Find all combinations of employees and departments using a cross join (for testing).**
```sql
SELECT e.name, d.department_name
FROM employees e
CROSS JOIN departments d;
```

**Q48. Find suppliers who supply more than one category of product.**
```sql
SELECT vendor_id
FROM products
GROUP BY vendor_id
HAVING COUNT(DISTINCT category_id) > 1;
```

**Q49. Find the employee count for each manager, including managers with zero reports.**
```sql
SELECT m.id, m.name, COUNT(e.id) AS reports
FROM employees m
LEFT JOIN employees e ON e.manager_id = m.id
GROUP BY m.id, m.name;
```

**Q50. Find customers whose total order amount exceeds 10000.**
```sql
SELECT c.customer_id, c.name, SUM(o.amount) AS total_spend
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name
HAVING SUM(o.amount) > 10000;
```

**Q51. Find products purchased by the same customers who bought product X.**
```sql
SELECT DISTINCT oi2.product_id
FROM order_items oi1
JOIN orders o1 ON oi1.order_id = o1.order_id
JOIN orders o2 ON o1.customer_id = o2.customer_id
JOIN order_items oi2 ON o2.order_id = oi2.order_id
WHERE oi1.product_id = 'X' AND oi2.product_id <> 'X';
```

**Q52. Find employees who have never been assigned to any project.**
```sql
SELECT e.*
FROM employees e
LEFT JOIN project_assignments pa ON e.id = pa.employee_id
WHERE pa.employee_id IS NULL;
```

**Q53. Find the average order amount per customer along with customer name.**
```sql
SELECT c.name, AVG(o.amount) AS avg_order_amount
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.name;
```

**Q54. Find departments with more managers than regular employees.**
```sql
SELECT department_id
FROM employees
GROUP BY department_id
HAVING SUM(CASE WHEN job_title='Manager' THEN 1 ELSE 0 END) >
       SUM(CASE WHEN job_title<>'Manager' THEN 1 ELSE 0 END);
```

---

## D03 — Duplicates, Ranking & Nth Value (Q55–Q83)

*The most frequently asked interview pattern: finding duplicates and Nth highest/lowest values using several techniques.*

**Q55. Find the second highest salary from the employees table.**
```sql
SELECT MAX(salary) AS SecondHighestSalary
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
```

**Q56. Find the third highest salary using a window function.**
```sql
SELECT salary
FROM (
  SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
  FROM employees
) ranked
WHERE rnk = 3
LIMIT 1;
```

**Q57. Find the Nth highest salary using a generic, parameterised query.**
```sql
SELECT DISTINCT salary
FROM employees e1
WHERE (N - 1) = (
  SELECT COUNT(DISTINCT salary)
  FROM employees e2
  WHERE e2.salary > e1.salary
);
```

**Q58. Find duplicate records based on the employee name.**
```sql
SELECT name, COUNT(*) AS occurrences
FROM employees
GROUP BY name
HAVING COUNT(*) > 1;
```

**Q59. Delete duplicate rows keeping only one copy.**
```sql
DELETE FROM employees
WHERE id NOT IN (
  SELECT MIN(id)
  FROM employees
  GROUP BY name, email
);
```

**Q60. Find duplicate emails along with the number of times they occur.**
```sql
SELECT email, COUNT(*) AS total
FROM employees
GROUP BY email
HAVING COUNT(*) > 1;
```

**Q61. Rank employees by salary within each department.**
```sql
SELECT name, department_id, salary,
       RANK() OVER (PARTITION BY department_id ORDER BY salary DESC) AS dept_rank
FROM employees;
```

**Q62. Find ties in salary ranking using DENSE_RANK.**
```sql
SELECT name, salary,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
FROM employees;
```

**Q63. Find the lowest salary in each department.**
```sql
SELECT department_id, MIN(salary) AS lowest_salary
FROM employees
GROUP BY department_id;
```

**Q64. Find the second highest salary per department.**
```sql
SELECT department_id, salary
FROM (
  SELECT department_id, salary,
         DENSE_RANK() OVER (PARTITION BY department_id ORDER BY salary DESC) AS rnk
  FROM employees
) ranked
WHERE rnk = 2;
```

**Q65. Find rows that are exact duplicates across all columns.**
```sql
SELECT name, email, salary, department_id, COUNT(*)
FROM employees
GROUP BY name, email, salary, department_id
HAVING COUNT(*) > 1;
```

**Q66. Find employees with a unique (non-duplicated) salary value.**
```sql
SELECT salary
FROM employees
GROUP BY salary
HAVING COUNT(*) = 1;
```

**Q67. Assign a row number to each employee ordered by hire date.**
```sql
SELECT name, join_date,
       ROW_NUMBER() OVER (ORDER BY join_date) AS hire_sequence
FROM employees;
```

**Q68. Find the top 1 highest paid employee per job title using RANK.**
```sql
SELECT *
FROM (
  SELECT *, RANK() OVER (PARTITION BY job_title ORDER BY salary DESC) AS rnk
  FROM employees
) ranked
WHERE rnk = 1;
```

**Q69. Remove duplicate customer records keeping the most recently updated one.**
```sql
DELETE FROM customers
WHERE customer_id NOT IN (
  SELECT customer_id FROM (
    SELECT customer_id,
           ROW_NUMBER() OVER (PARTITION BY email ORDER BY updated_at DESC) AS rn
    FROM customers
  ) t
  WHERE rn = 1
);
```

**Q70. Find the Nth highest order amount per customer.**
```sql
SELECT customer_id, amount
FROM (
  SELECT customer_id, amount,
         DENSE_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS rnk
  FROM orders
) ranked
WHERE rnk = 2;
```

**Q71. Find duplicate phone numbers shared by multiple customers.**
```sql
SELECT phone, COUNT(*) AS total
FROM customers
GROUP BY phone
HAVING COUNT(*) > 1;
```

**Q72. Use NTILE to split employees into 4 salary quartiles.**
```sql
SELECT name, salary,
       NTILE(4) OVER (ORDER BY salary) AS quartile
FROM employees;
```

**Q73. Find the second most expensive product in each category.**
```sql
SELECT category_id, product_name, price
FROM (
  SELECT category_id, product_name, price,
         DENSE_RANK() OVER (PARTITION BY category_id ORDER BY price DESC) AS rnk
  FROM products
) ranked
WHERE rnk = 2;
```

**Q74. Find employees whose salary matches another employee's salary exactly.**
```sql
SELECT e1.name, e1.salary
FROM employees e1
JOIN employees e2
  ON e1.salary = e2.salary AND e1.id <> e2.id;
```

**Q75. Keep only the latest order per customer, deleting older duplicates of the same product.**
```sql
DELETE FROM orders
WHERE order_id NOT IN (
  SELECT order_id FROM (
    SELECT order_id,
           ROW_NUMBER() OVER (PARTITION BY customer_id, product_id ORDER BY order_date DESC) AS rn
    FROM orders
  ) t
  WHERE rn = 1
);
```

**Q76. Find the rank of a specific employee's salary within the company.**
```sql
SELECT name, salary,
       RANK() OVER (ORDER BY salary DESC) AS overall_rank
FROM employees
WHERE name = 'John';
```

**Q77. Find duplicate rows in a transactions table based on amount and date.**
```sql
SELECT amount, transaction_date, COUNT(*)
FROM transactions
GROUP BY amount, transaction_date
HAVING COUNT(*) > 1;
```

**Q78. Find the highest salary that is not unique (shared by more than one employee).**
```sql
SELECT salary
FROM employees
GROUP BY salary
HAVING COUNT(*) > 1
ORDER BY salary DESC
LIMIT 1;
```

**Q79. Find the bottom 3 performing products by total sales using ranking.**
```sql
SELECT product_id, total_sales
FROM (
  SELECT product_id, SUM(quantity * price) AS total_sales,
         RANK() OVER (ORDER BY SUM(quantity * price) ASC) AS rnk
  FROM order_items
  GROUP BY product_id
) ranked
WHERE rnk <= 3;
```

**Q80. Find duplicate combinations of student and course in an enrollments table.**
```sql
SELECT student_id, course_id, COUNT(*)
FROM enrollments
GROUP BY student_id, course_id
HAVING COUNT(*) > 1;
```

**Q81. Find the percentile rank of each employee's salary.**
```sql
SELECT name, salary,
       PERCENT_RANK() OVER (ORDER BY salary) AS percentile_rank
FROM employees;
```

**Q82. Find employees who have the same salary as the department's average.**
```sql
SELECT e.*
FROM employees e
JOIN (
  SELECT department_id, AVG(salary) AS avg_salary
  FROM employees
  GROUP BY department_id
) d ON e.department_id = d.department_id AND e.salary = d.avg_salary;
```

**Q83. Keep only the first occurrence of each duplicate invoice number.**
```sql
DELETE FROM invoices
WHERE invoice_id NOT IN (
  SELECT MIN(invoice_id)
  FROM invoices
  GROUP BY invoice_number
);
```

---

## D04 — Window Functions in Practice (Q84–Q112)

*Running totals, moving averages, gaps-and-islands, and other analytics-style problems solved with OVER().*

**Q84. Calculate a running total of sales ordered by date.**
```sql
SELECT sale_date, amount,
       SUM(amount) OVER (ORDER BY sale_date) AS running_total
FROM sales;
```

**Q85. Calculate a 3-order moving average of order amounts per customer.**
```sql
SELECT customer_id, order_date, amount,
       AVG(amount) OVER (
         PARTITION BY customer_id
         ORDER BY order_date
         ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ) AS moving_avg
FROM orders;
```

**Q86. Find the difference between each order amount and the previous order amount for the same customer.**
```sql
SELECT customer_id, order_date, amount,
       amount - LAG(amount) OVER (PARTITION BY customer_id ORDER BY order_date) AS diff
FROM orders;
```

**Q87. Find the first and last order date for each customer.**
```sql
SELECT customer_id,
       MIN(order_date) AS first_order,
       MAX(order_date) AS last_order
FROM orders
GROUP BY customer_id;
```

**Q88. Find the cumulative distribution of employee salaries.**
```sql
SELECT name, salary,
       CUME_DIST() OVER (ORDER BY salary) AS cum_dist
FROM employees;
```

**Q89. Calculate year-over-year revenue growth.**
```sql
SELECT year, revenue,
       revenue - LAG(revenue) OVER (ORDER BY year) AS yoy_growth
FROM annual_revenue;
```

**Q90. Find the running count of orders placed by each customer.**
```sql
SELECT customer_id, order_date,
       COUNT(*) OVER (PARTITION BY customer_id ORDER BY order_date) AS order_sequence
FROM orders;
```

**Q91. Find the next order amount for each customer using LEAD.**
```sql
SELECT customer_id, order_date, amount,
       LEAD(amount) OVER (PARTITION BY customer_id ORDER BY order_date) AS next_amount
FROM orders;
```

**Q92. Find the highest salary so far for each employee ordered by date of raise.**
```sql
SELECT employee_id, raise_date, salary,
       MAX(salary) OVER (PARTITION BY employee_id ORDER BY raise_date) AS highest_so_far
FROM salary_history;
```

**Q93. Calculate the percentage contribution of each product's sales to the total sales.**
```sql
SELECT product_id, total_sales,
       ROUND(100.0 * total_sales / SUM(total_sales) OVER (), 2) AS pct_of_total
FROM (
  SELECT product_id, SUM(quantity * price) AS total_sales
  FROM order_items
  GROUP BY product_id
) t;
```

**Q94. Find the 3rd highest salary per department using NTH_VALUE.**
```sql
SELECT department_id,
       NTH_VALUE(salary, 3) OVER (
         PARTITION BY department_id ORDER BY salary DESC
         ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS third_highest
FROM employees;
```

**Q95. Find the running maximum stock price per day.**
```sql
SELECT trade_date, price,
       MAX(price) OVER (ORDER BY trade_date) AS running_max
FROM stock_prices;
```

**Q96. Identify the rank of each customer based on total spend, without gaps.**
```sql
SELECT customer_id, total_spend,
       DENSE_RANK() OVER (ORDER BY total_spend DESC) AS spend_rank
FROM (
  SELECT customer_id, SUM(amount) AS total_spend
  FROM orders
  GROUP BY customer_id
) t;
```

**Q97. Find each employee's salary compared to the department average using window functions.**
```sql
SELECT name, department_id, salary,
       salary - AVG(salary) OVER (PARTITION BY department_id) AS diff_from_avg
FROM employees;
```

**Q98. Calculate the running total of expenses reset at the start of every month.**
```sql
SELECT expense_date, amount,
       SUM(amount) OVER (
         PARTITION BY DATE_TRUNC('month', expense_date)
         ORDER BY expense_date
       ) AS monthly_running_total
FROM expenses;
```

**Q99. Find the previous and next salary of each employee ordered by salary.**
```sql
SELECT name, salary,
       LAG(salary)  OVER (ORDER BY salary) AS prev_salary,
       LEAD(salary) OVER (ORDER BY salary) AS next_salary
FROM employees;
```

**Q100. Find the percentage change in monthly sales.**
```sql
SELECT month, total_sales,
       ROUND(100.0 * (total_sales - LAG(total_sales) OVER (ORDER BY month))
             / LAG(total_sales) OVER (ORDER BY month), 2) AS pct_change
FROM monthly_sales;
```

**Q101. Identify the first purchase made by each customer using window functions.**
```sql
SELECT *
FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS rn
  FROM orders
) t
WHERE rn = 1;
```

**Q102. Find a 7-day rolling average of daily website visits.**
```sql
SELECT visit_date, visits,
       AVG(visits) OVER (
         ORDER BY visit_date
         ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
       ) AS rolling_7day_avg
FROM daily_visits;
```

**Q103. Find the gap in days between consecutive orders for each customer.**
```sql
SELECT customer_id, order_date,
       order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS days_gap
FROM orders;
```

**Q104. Rank products within each category by total revenue and keep only the top 2.**
```sql
SELECT *
FROM (
  SELECT category_id, product_id, total_revenue,
         RANK() OVER (PARTITION BY category_id ORDER BY total_revenue DESC) AS rnk
  FROM (
    SELECT p.category_id, oi.product_id, SUM(oi.quantity * oi.price) AS total_revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.category_id, oi.product_id
  ) rev
) ranked
WHERE rnk <= 2;
```

**Q105. Find the salary growth of each employee compared to their first recorded salary.**
```sql
SELECT employee_id, raise_date, salary,
       salary - FIRST_VALUE(salary) OVER (
         PARTITION BY employee_id ORDER BY raise_date
       ) AS growth_since_start
FROM salary_history;
```

**Q106. Find the median order amount using PERCENTILE_CONT.**
```sql
SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY amount) AS median_amount
FROM orders;
```

**Q107. Find customers whose spending increased in every consecutive quarter.**
```sql
SELECT customer_id
FROM (
  SELECT customer_id, quarter, amount,
         LAG(amount) OVER (PARTITION BY customer_id ORDER BY quarter) AS prev_amount
  FROM quarterly_spend
) t
GROUP BY customer_id
HAVING SUM(CASE WHEN amount <= prev_amount THEN 1 ELSE 0 END) = 0;
```

**Q108. Find the average time gap between orders for each customer.**
```sql
SELECT customer_id, AVG(gap_days) AS avg_gap
FROM (
  SELECT customer_id,
         order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS gap_days
  FROM orders
) t
GROUP BY customer_id;
```

**Q109. Find the top performing salesperson for each month.**
```sql
SELECT *
FROM (
  SELECT month, salesperson_id, total_sales,
         RANK() OVER (PARTITION BY month ORDER BY total_sales DESC) AS rnk
  FROM monthly_sales_by_rep
) ranked
WHERE rnk = 1;
```

**Q110. Find the cumulative number of new customers acquired each month.**
```sql
SELECT signup_month, new_customers,
       SUM(new_customers) OVER (ORDER BY signup_month) AS cumulative_customers
FROM (
  SELECT DATE_TRUNC('month', signup_date) AS signup_month, COUNT(*) AS new_customers
  FROM customers
  GROUP BY DATE_TRUNC('month', signup_date)
) t;
```

**Q111. Calculate the variance of each employee's salary from the company average.**
```sql
SELECT name, salary,
       salary - AVG(salary) OVER () AS variance_from_company_avg
FROM employees;
```

**Q112. Find the last value of stock price in each trading day partitioned by stock symbol.**
```sql
SELECT symbol, trade_date, price,
       LAST_VALUE(price) OVER (
         PARTITION BY symbol, trade_date ORDER BY trade_time
         ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS closing_price
FROM stock_prices;
```

---

## D05 — Date & Time Problems (Q113–Q132)

*Handling temporal data: streaks, gaps, age calculations and time-bucketed aggregations.*

**Q113. Find employees who joined in the last 6 months.**
```sql
SELECT * FROM employees WHERE join_date >= CURRENT_DATE - INTERVAL '6 months';
```

**Q114. Find customers who logged in on consecutive days (a login streak).**
```sql
SELECT customer_id, login_date,
       login_date - ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY login_date)::INT
       AS streak_group
FROM logins;
```

**Q115. Find missing dates in a sequence of daily sales records.**
```sql
SELECT d.calendar_date
FROM calendar d
LEFT JOIN sales s ON d.calendar_date = s.sale_date
WHERE s.sale_date IS NULL
  AND d.calendar_date BETWEEN (SELECT MIN(sale_date) FROM sales)
                          AND (SELECT MAX(sale_date) FROM sales);
```

**Q116. Calculate each employee's age from their date of birth.**
```sql
SELECT name, dob,
       EXTRACT(YEAR FROM AGE(CURRENT_DATE, dob)) AS age
FROM employees;
```

**Q117. Find orders placed on weekends.**
```sql
SELECT * FROM orders WHERE EXTRACT(DOW FROM order_date) IN (0, 6);
```

**Q118. Find the number of monthly active users.**
```sql
SELECT DATE_TRUNC('month', activity_date) AS month,
       COUNT(DISTINCT user_id) AS active_users
FROM user_activity
GROUP BY DATE_TRUNC('month', activity_date);
```

**Q119. Find customers who have not placed an order in the last 90 days.**
```sql
SELECT c.*
FROM customers c
WHERE c.customer_id NOT IN (
  SELECT customer_id FROM orders
  WHERE order_date >= CURRENT_DATE - INTERVAL '90 days'
);
```

**Q120. Find the number of days between an employee's hire date and today.**
```sql
SELECT name, join_date, CURRENT_DATE - join_date AS days_employed
FROM employees;
```

**Q121. Find the busiest day of the week for orders.**
```sql
SELECT TO_CHAR(order_date,'Day') AS day_of_week, COUNT(*) AS total_orders
FROM orders
GROUP BY TO_CHAR(order_date,'Day')
ORDER BY total_orders DESC
LIMIT 1;
```

**Q122. Find employees whose work anniversary is this month.**
```sql
SELECT * FROM employees
WHERE EXTRACT(MONTH FROM join_date) = EXTRACT(MONTH FROM CURRENT_DATE);
```

**Q123. Find the total sales for each quarter of the year.**
```sql
SELECT EXTRACT(QUARTER FROM sale_date) AS quarter, SUM(amount) AS total_sales
FROM sales
GROUP BY EXTRACT(QUARTER FROM sale_date);
```

**Q124. Find the longest streak of consecutive days a user was active.**
```sql
SELECT user_id, MAX(streak_length) AS longest_streak
FROM (
  SELECT user_id, COUNT(*) AS streak_length
  FROM (
    SELECT user_id, activity_date,
           activity_date - ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY activity_date)::INT AS grp
    FROM user_activity
  ) t
  GROUP BY user_id, grp
) streaks
GROUP BY user_id;
```

**Q125. Find the average number of days between consecutive purchases for each customer.**
```sql
SELECT customer_id, AVG(days_between) AS avg_days_between
FROM (
  SELECT customer_id,
         order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS days_between
  FROM orders
) t
GROUP BY customer_id;
```

**Q126. Find all orders placed in the last 24 hours.**
```sql
SELECT * FROM orders WHERE order_timestamp >= NOW() - INTERVAL '24 hours';
```

**Q127. Find the month with the highest revenue.**
```sql
SELECT DATE_TRUNC('month', sale_date) AS month, SUM(amount) AS total_revenue
FROM sales
GROUP BY DATE_TRUNC('month', sale_date)
ORDER BY total_revenue DESC
LIMIT 1;
```

**Q128. Find employees who have completed exactly 5 years of service.**
```sql
SELECT * FROM employees WHERE join_date = CURRENT_DATE - INTERVAL '5 years';
```

**Q129. Convert a UTC timestamp column to a specific time zone.**
```sql
SELECT order_id, order_timestamp AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Kolkata' AS local_time
FROM orders;
```

**Q130. Find users who signed up but never logged in within 7 days.**
```sql
SELECT u.*
FROM users u
LEFT JOIN logins l ON u.user_id = l.user_id
  AND l.login_date BETWEEN u.signup_date AND u.signup_date + INTERVAL '7 days'
WHERE l.user_id IS NULL;
```

**Q131. Find the number of new customers acquired each week.**
```sql
SELECT DATE_TRUNC('week', signup_date) AS week, COUNT(*) AS new_customers
FROM customers
GROUP BY DATE_TRUNC('week', signup_date);
```

**Q132. Find orders that took more than 5 days to be shipped after being placed.**
```sql
SELECT * FROM orders WHERE shipped_date - order_date > 5;
```

---

## D06 — GROUP BY / HAVING Puzzles (Q133–Q152)

*Aggregation edge cases that frequently trip up candidates in real interviews.*

**Q133. Find departments having more than 5 employees.**
```sql
SELECT department_id, COUNT(*) AS num_employees
FROM employees
GROUP BY department_id
HAVING COUNT(*) > 5;
```

**Q134. Find products ordered by more than 10 distinct customers.**
```sql
SELECT oi.product_id, COUNT(DISTINCT o.customer_id) AS distinct_customers
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
GROUP BY oi.product_id
HAVING COUNT(DISTINCT o.customer_id) > 10;
```

**Q135. Find departments whose average salary is above the company average.**
```sql
SELECT department_id, AVG(salary) AS dept_avg
FROM employees
GROUP BY department_id
HAVING AVG(salary) > (SELECT AVG(salary) FROM employees);
```

**Q136. Find categories that have zero sales.**
```sql
SELECT c.category_id, c.category_name
FROM categories c
LEFT JOIN products p ON c.category_id = p.category_id
LEFT JOIN order_items oi ON p.product_id = oi.product_id
GROUP BY c.category_id, c.category_name
HAVING SUM(oi.quantity) IS NULL;
```

**Q137. Find customers who have placed orders worth more than 5000 in total.**
```sql
SELECT customer_id, SUM(amount) AS total_spent
FROM orders
GROUP BY customer_id
HAVING SUM(amount) > 5000;
```

**Q138. Find job titles held by more than one employee.**
```sql
SELECT job_title, COUNT(*) AS total
FROM employees
GROUP BY job_title
HAVING COUNT(*) > 1;
```

**Q139. Find departments where the maximum salary is less than 60000.**
```sql
SELECT department_id, MAX(salary) AS max_salary
FROM employees
GROUP BY department_id
HAVING MAX(salary) < 60000;
```

**Q140. Find students who have failed more than 2 subjects.**
```sql
SELECT student_id, COUNT(*) AS failed_subjects
FROM results
WHERE grade = 'F'
GROUP BY student_id
HAVING COUNT(*) > 2;
```

**Q141. Find customers who ordered the same product more than 3 times.**
```sql
SELECT customer_id, product_id, COUNT(*) AS times_ordered
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
GROUP BY customer_id, product_id
HAVING COUNT(*) > 3;
```

**Q142. Find departments with a total headcount between 10 and 20.**
```sql
SELECT department_id, COUNT(*) AS headcount
FROM employees
GROUP BY department_id
HAVING COUNT(*) BETWEEN 10 AND 20;
```

**Q143. Find vendors supplying products with an average price above 1000.**
```sql
SELECT vendor_id, AVG(price) AS avg_price
FROM products
GROUP BY vendor_id
HAVING AVG(price) > 1000;
```

**Q144. Find months where total sales dropped below 10000.**
```sql
SELECT DATE_TRUNC('month', sale_date) AS month, SUM(amount) AS total_sales
FROM sales
GROUP BY DATE_TRUNC('month', sale_date)
HAVING SUM(amount) < 10000;
```

**Q145. Find employees grouped by job title having a combined salary above 500000.**
```sql
SELECT job_title, SUM(salary) AS total_salary
FROM employees
GROUP BY job_title
HAVING SUM(salary) > 500000;
```

**Q146. Find product categories with fewer than 5 products listed.**
```sql
SELECT category_id, COUNT(*) AS total_products
FROM products
GROUP BY category_id
HAVING COUNT(*) < 5;
```

**Q147. Find customers with orders in more than 3 different months.**
```sql
SELECT customer_id, COUNT(DISTINCT DATE_TRUNC('month', order_date)) AS active_months
FROM orders
GROUP BY customer_id
HAVING COUNT(DISTINCT DATE_TRUNC('month', order_date)) > 3;
```

**Q148. Find regions where total revenue exceeds 1 million.**
```sql
SELECT region, SUM(amount) AS total_revenue
FROM sales
GROUP BY region
HAVING SUM(amount) > 1000000;
```

**Q149. Find suppliers providing only a single product.**
```sql
SELECT vendor_id, COUNT(*) AS total_products
FROM products
GROUP BY vendor_id
HAVING COUNT(*) = 1;
```

**Q150. Find departments where the salary range (max-min) exceeds 50000.**
```sql
SELECT department_id, MAX(salary) - MIN(salary) AS salary_range
FROM employees
GROUP BY department_id
HAVING MAX(salary) - MIN(salary) > 50000;
```

**Q151. Find customers whose average order value is below 100.**
```sql
SELECT customer_id, AVG(amount) AS avg_order_value
FROM orders
GROUP BY customer_id
HAVING AVG(amount) < 100;
```

**Q152. Find employees grouped by department who collectively worked more than 1000 overtime hours.**
```sql
SELECT department_id, SUM(overtime_hours) AS total_overtime
FROM employees
GROUP BY department_id
HAVING SUM(overtime_hours) > 1000;
```

---

## D07 — Subqueries & CTEs (Q153–Q172)

*Correlated subqueries, recursive CTEs for hierarchies, and statistical queries like median and mode.*

**Q153. Find employees who earn more than their manager.**
```sql
SELECT e.name AS Employee, e.salary, m.name AS Manager, m.salary AS ManagerSalary
FROM employees e
JOIN employees m ON e.manager_id = m.id
WHERE e.salary > m.salary;
```

**Q154. Build the full organizational hierarchy using a recursive CTE.**
```sql
WITH RECURSIVE org_chart AS (
  SELECT id, name, manager_id, 1 AS level
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.name, e.manager_id, oc.level + 1
  FROM employees e
  JOIN org_chart oc ON e.manager_id = oc.id
)
SELECT * FROM org_chart ORDER BY level;
```

**Q155. Find the median salary in the employees table.**
```sql
SELECT AVG(salary) AS median_salary
FROM (
  SELECT salary
  FROM employees
  ORDER BY salary
  LIMIT 2 - (SELECT COUNT(*) FROM employees) % 2
  OFFSET (SELECT (COUNT(*) - 1) / 2 FROM employees)
) AS median_subquery;
```

**Q156. Find the mode (most frequently occurring salary).**
```sql
SELECT salary
FROM employees
GROUP BY salary
ORDER BY COUNT(*) DESC
LIMIT 1;
```

**Q157. Find each employee's level/depth in the reporting hierarchy.**
```sql
WITH RECURSIVE hierarchy AS (
  SELECT id, name, manager_id, 0 AS depth
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.name, e.manager_id, h.depth + 1
  FROM employees e
  JOIN hierarchy h ON e.manager_id = h.id
)
SELECT * FROM hierarchy;
```

**Q158. Find customers whose total spend is greater than the average spend across all customers.**
```sql
SELECT customer_id, total_spend
FROM (
  SELECT customer_id, SUM(amount) AS total_spend
  FROM orders
  GROUP BY customer_id
) c
WHERE total_spend > (
  SELECT AVG(total_spend) FROM (
    SELECT SUM(amount) AS total_spend FROM orders GROUP BY customer_id
  ) avg_sub
);
```

**Q159. Use a CTE to simplify a multi-step sales summary report.**
```sql
WITH monthly_totals AS (
  SELECT DATE_TRUNC('month', sale_date) AS month, SUM(amount) AS total
  FROM sales
  GROUP BY DATE_TRUNC('month', sale_date)
)
SELECT month, total,
       total - LAG(total) OVER (ORDER BY month) AS month_over_month_change
FROM monthly_totals;
```

**Q160. Find products priced above the average price within their own category (correlated subquery).**
```sql
SELECT p1.*
FROM products p1
WHERE p1.price > (
  SELECT AVG(p2.price)
  FROM products p2
  WHERE p2.category_id = p1.category_id
);
```

**Q161. Find the total number of direct and indirect reports for each manager using a recursive CTE.**
```sql
WITH RECURSIVE reports AS (
  SELECT id, manager_id FROM employees
  WHERE manager_id IS NOT NULL
  UNION ALL
  SELECT e.id, r.manager_id
  FROM employees e
  JOIN reports r ON e.manager_id = r.id
)
SELECT manager_id, COUNT(*) AS total_reports
FROM reports
GROUP BY manager_id;
```

**Q162. Find employees who do not appear in the project_assignments table using NOT EXISTS.**
```sql
SELECT *
FROM employees e
WHERE NOT EXISTS (
  SELECT 1 FROM project_assignments pa WHERE pa.employee_id = e.id
);
```

**Q163. Find customers who bought a product also bought by customer 'Alice'.**
```sql
SELECT DISTINCT o2.customer_id
FROM orders o1
JOIN order_items oi1 ON o1.order_id = oi1.order_id
JOIN order_items oi2 ON oi1.product_id = oi2.product_id
JOIN orders o2 ON oi2.order_id = o2.order_id
WHERE o1.customer_id = (SELECT customer_id FROM customers WHERE name = 'Alice')
  AND o2.customer_id <> o1.customer_id;
```

**Q164. Use a CTE to find the top spender in each region.**
```sql
WITH regional_spend AS (
  SELECT region, customer_id, SUM(amount) AS total_spend,
         RANK() OVER (PARTITION BY region ORDER BY SUM(amount) DESC) AS rnk
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  GROUP BY region, customer_id
)
SELECT * FROM regional_spend WHERE rnk = 1;
```

**Q165. Find the percentage of employees earning above the median salary.**
```sql
WITH median_calc AS (
  SELECT AVG(salary) AS median_salary
  FROM (
    SELECT salary FROM employees ORDER BY salary
    LIMIT 2 - (SELECT COUNT(*) FROM employees) % 2
    OFFSET (SELECT (COUNT(*) - 1) / 2 FROM employees)
  ) sub
)
SELECT 100.0 * COUNT(*) / (SELECT COUNT(*) FROM employees) AS pct_above_median
FROM employees, median_calc
WHERE employees.salary > median_calc.median_salary;
```

**Q166. Find all subordinates (direct and indirect) of a given manager using a recursive CTE.**
```sql
WITH RECURSIVE subordinates AS (
  SELECT id, name, manager_id
  FROM employees
  WHERE manager_id = 101
  UNION ALL
  SELECT e.id, e.name, e.manager_id
  FROM employees e
  JOIN subordinates s ON e.manager_id = s.id
)
SELECT * FROM subordinates;
```

**Q167. Find departments where every employee earns above 50000 using NOT EXISTS.**
```sql
SELECT DISTINCT department_id
FROM employees e1
WHERE NOT EXISTS (
  SELECT 1 FROM employees e2
  WHERE e2.department_id = e1.department_id AND e2.salary <= 50000
);
```

**Q168. Find the cumulative count of orders using a CTE combined with a window function.**
```sql
WITH daily_orders AS (
  SELECT order_date, COUNT(*) AS daily_count
  FROM orders
  GROUP BY order_date
)
SELECT order_date, daily_count,
       SUM(daily_count) OVER (ORDER BY order_date) AS cumulative_orders
FROM daily_orders;
```

**Q169. Find products that have never appeared together in the same order.**
```sql
SELECT p1.product_id AS product_a, p2.product_id AS product_b
FROM products p1
CROSS JOIN products p2
WHERE p1.product_id < p2.product_id
  AND NOT EXISTS (
    SELECT 1 FROM order_items oi1
    JOIN order_items oi2 ON oi1.order_id = oi2.order_id
    WHERE oi1.product_id = p1.product_id AND oi2.product_id = p2.product_id
  );
```

**Q170. Find the average tenure (in years) of employees per department using a CTE.**
```sql
WITH tenure AS (
  SELECT department_id,
         EXTRACT(YEAR FROM AGE(CURRENT_DATE, join_date)) AS years_employed
  FROM employees
)
SELECT department_id, AVG(years_employed) AS avg_tenure
FROM tenure
GROUP BY department_id;
```

**Q171. Find employees earning the maximum salary within their reporting chain (their own subtree) using recursion.**
```sql
WITH RECURSIVE chain AS (
  SELECT id, name, manager_id, salary, id AS root_manager
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.name, e.manager_id, e.salary, c.root_manager
  FROM employees e
  JOIN chain c ON e.manager_id = c.id
)
SELECT root_manager, MAX(salary) AS max_salary_in_tree
FROM chain
GROUP BY root_manager;
```

**Q172. Find customers whose most recent order amount is greater than their average order amount.**
```sql
WITH customer_orders AS (
  SELECT customer_id, amount, order_date,
         AVG(amount) OVER (PARTITION BY customer_id) AS avg_amount,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC) AS rn
  FROM orders
)
SELECT customer_id, amount, avg_amount
FROM customer_orders
WHERE rn = 1 AND amount > avg_amount;
```

---

## D08 — String & Pattern Problems (Q173–Q187)

*Text manipulation: extracting, transforming, and matching string-based data.*

**Q173. Find employees with duplicate names (case-insensitive).**
```sql
SELECT LOWER(name) AS name_lower, COUNT(*)
FROM employees
GROUP BY LOWER(name)
HAVING COUNT(*) > 1;
```

**Q174. Extract the domain name from each employee's email address.**
```sql
SELECT email, SUBSTRING(email FROM POSITION('@' IN email) + 1) AS domain
FROM employees;
```

**Q175. Find employees whose name contains only alphabetic characters.**
```sql
SELECT * FROM employees WHERE name ~ '^[A-Za-z ]+$';
```

**Q176. Concatenate first and last name into a single full name column.**
```sql
SELECT first_name || ' ' || last_name AS full_name FROM employees;
```

**Q177. Find the employee with the longest name.**
```sql
SELECT name, LENGTH(name) AS name_length
FROM employees
ORDER BY LENGTH(name) DESC
LIMIT 1;
```

**Q178. Find the employee with the shortest name.**
```sql
SELECT name, LENGTH(name) AS name_length
FROM employees
ORDER BY LENGTH(name) ASC
LIMIT 1;
```

**Q179. Convert all employee names to uppercase.**
```sql
SELECT UPPER(name) AS name_upper FROM employees;
```

**Q180. Find employees whose email does not contain '@'.**
```sql
SELECT * FROM employees WHERE email NOT LIKE '%@%';
```

**Q181. Find the count of vowels in each employee's name.**
```sql
SELECT name,
       LENGTH(name) -
       LENGTH(REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(
         LOWER(name),
         'a',''),'e',''),'i',''),'o',''),'u','')) AS vowel_count
FROM employees;
```

**Q182. Find customers whose phone number does not match a 10-digit numeric pattern.**
```sql
SELECT * FROM customers WHERE phone !~ '^[0-9]{10}$';
```

**Q183. Trim leading and trailing spaces from product names.**
```sql
SELECT TRIM(product_name) AS cleaned_name FROM products;
```

**Q184. Find the position of the substring 'mail' within each email address.**
```sql
SELECT email, POSITION('mail' IN email) AS position_in_string FROM employees;
```

**Q185. Replace all spaces in product names with underscores.**
```sql
SELECT product_name, REPLACE(product_name,' ','_') AS slug FROM products;
```

**Q186. Find employees whose name has more than one word.**
```sql
SELECT * FROM employees WHERE name LIKE '% %';
```

**Q187. Reverse each customer's name.**
```sql
SELECT name, REVERSE(name) AS reversed_name FROM customers;
```

---

## D09 — Real Interview Favorites / Hard (Q188–Q200)

*Tricky, high-frequency interview puzzles: gaps-and-islands, pivoting, and complex existence checks.*

**Q188. Find the 3 consecutive numbers that are missing from an ID sequence.**
```sql
SELECT id + 1 AS missing_start
FROM sequence_table s1
WHERE NOT EXISTS (SELECT 1 FROM sequence_table s2 WHERE s2.id = s1.id + 1)
  AND NOT EXISTS (SELECT 1 FROM sequence_table s3 WHERE s3.id = s1.id + 2)
  AND NOT EXISTS (SELECT 1 FROM sequence_table s4 WHERE s4.id = s1.id + 3);
```

**Q189. Pivot monthly sales rows into columns (one column per month).**
```sql
SELECT product_id,
       SUM(CASE WHEN month = 'Jan' THEN amount END) AS Jan,
       SUM(CASE WHEN month = 'Feb' THEN amount END) AS Feb,
       SUM(CASE WHEN month = 'Mar' THEN amount END) AS Mar
FROM monthly_sales
GROUP BY product_id;
```

**Q190. Unpivot columns (Jan, Feb, Mar) back into rows.**
```sql
SELECT product_id,'Jan' AS month, jan_sales AS amount
FROM sales_wide
UNION ALL
SELECT product_id,'Feb', feb_sales FROM sales_wide
UNION ALL
SELECT product_id,'Mar', mar_sales FROM sales_wide;
```

**Q191. Find employees who never took a single day of leave.**
```sql
SELECT e.*
FROM employees e
LEFT JOIN leave_records l ON e.id = l.employee_id
WHERE l.employee_id IS NULL;
```

**Q192. Find the top N products per category using window functions.**
```sql
SELECT *
FROM (
  SELECT p.category_id, p.product_name, s.total_sales,
         ROW_NUMBER() OVER (PARTITION BY p.category_id ORDER BY s.total_sales DESC) AS rnk
  FROM products p
  JOIN (
    SELECT product_id, SUM(quantity * price) AS total_sales
    FROM order_items
    GROUP BY product_id
  ) s ON p.product_id = s.product_id
) ranked
WHERE rnk <= 3;
```

**Q193. Find customers who bought every single product in a given category.**
```sql
SELECT o.customer_id
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE p.category_id = 5
GROUP BY o.customer_id
HAVING COUNT(DISTINCT p.product_id) = (
  SELECT COUNT(*) FROM products WHERE category_id = 5
);
```

**Q194. Find consecutive groups of dates (islands) where a machine was continuously active.**
```sql
SELECT machine_id, MIN(active_date) AS island_start, MAX(active_date) AS island_end
FROM (
  SELECT machine_id, active_date,
         active_date - ROW_NUMBER() OVER (PARTITION BY machine_id ORDER BY active_date)::INT AS grp
  FROM machine_activity
) t
GROUP BY machine_id, grp;
```

**Q195. Find the longest consecutive run of login days for any single user.**
```sql
SELECT user_id, COUNT(*) AS streak_length
FROM (
  SELECT user_id, login_date,
         login_date - ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date)::INT AS grp
  FROM logins
) t
GROUP BY user_id, grp
ORDER BY streak_length DESC
LIMIT 1;
```

**Q196. Transpose a table of exam scores so each subject becomes its own column per student.**
```sql
SELECT student_id,
       MAX(CASE WHEN subject = 'Math'    THEN score END) AS Math,
       MAX(CASE WHEN subject = 'Science' THEN score END) AS Science,
       MAX(CASE WHEN subject = 'English' THEN score END) AS English
FROM exam_scores
GROUP BY student_id;
```

**Q197. Find employees who have an identical set of skills as another employee.**
```sql
SELECT e1.employee_id, e2.employee_id AS matching_employee
FROM employee_skills e1
JOIN employee_skills e2
  ON e1.skill_id = e2.skill_id AND e1.employee_id <> e2.employee_id
GROUP BY e1.employee_id, e2.employee_id
HAVING COUNT(*) = (SELECT COUNT(*) FROM employee_skills WHERE employee_id = e1.employee_id)
   AND COUNT(*) = (SELECT COUNT(*) FROM employee_skills WHERE employee_id = e2.employee_id);
```

**Q198. Find the three most recently registered customers in each country.**
```sql
SELECT *
FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY country ORDER BY signup_date DESC) AS rnk
  FROM customers
) ranked
WHERE rnk <= 3;
```

**Q199. Find products whose sales dropped for two consecutive months in a row.**
```sql
SELECT product_id, month
FROM (
  SELECT product_id, month, total_sales,
         LAG(total_sales, 1) OVER (PARTITION BY product_id ORDER BY month) AS prev1,
         LAG(total_sales, 2) OVER (PARTITION BY product_id ORDER BY month) AS prev2
  FROM monthly_product_sales
) t
WHERE total_sales < prev1 AND prev1 < prev2;
```

**Q200. Find the employee-manager pair with the largest salary gap.**
```sql
SELECT e.name AS employee, m.name AS manager, (m.salary - e.salary) AS salary_gap
FROM employees e
JOIN employees m ON e.manager_id = m.id
ORDER BY salary_gap DESC
LIMIT 1;
```

---

## D10 — Advanced Window Functions & Analytics (Q201–Q225)

*Deeper OVER() patterns: weighted averages, centered windows, cohort ratios, and multi-period comparisons.*

**Q201. Calculate a weighted moving average of sales using quantity as the weight.**
```sql
SELECT sale_date,
       SUM(amount * quantity) OVER (ORDER BY sale_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
       / NULLIF(SUM(quantity) OVER (ORDER BY sale_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0)
       AS weighted_moving_avg
FROM sales;
```

**Q202. Find the rank of each order within its own month by amount.**
```sql
SELECT order_id, order_date, amount,
       RANK() OVER (PARTITION BY DATE_TRUNC('month', order_date) ORDER BY amount DESC) AS month_rank
FROM orders;
```

**Q203. Compute the difference between each order and the customer's first order amount.**
```sql
SELECT customer_id, order_date, amount,
       amount - FIRST_VALUE(amount) OVER (
         PARTITION BY customer_id ORDER BY order_date
       ) AS diff_from_first
FROM orders;
```

**Q204. Find a running total of revenue per product that resets at the start of each year.**
```sql
SELECT product_id, sale_date, amount,
       SUM(amount) OVER (
         PARTITION BY product_id, EXTRACT(YEAR FROM sale_date)
         ORDER BY sale_date
       ) AS yearly_running_total
FROM product_sales;
```

**Q205. Compute the ratio of each employee's salary to the maximum salary in their department.**
```sql
SELECT name, department_id, salary,
       ROUND(salary::NUMERIC / MAX(salary) OVER (PARTITION BY department_id), 2) AS pct_of_dept_max
FROM employees;
```

**Q206. Find the second and third highest salaries in a single query using DENSE_RANK.**
```sql
SELECT salary, rnk
FROM (
  SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk
  FROM employees
) ranked
WHERE rnk IN (2, 3);
```

**Q207. Compute a centered 5-day moving average of daily sales (2 preceding, 2 following).**
```sql
SELECT sale_date, amount,
       AVG(amount) OVER (
         ORDER BY sale_date
         ROWS BETWEEN 2 PRECEDING AND 2 FOLLOWING
       ) AS centered_avg
FROM sales;
```

**Q208. Find the first order date on which a customer's running total exceeded 1000.**
```sql
SELECT customer_id, order_date, running_total
FROM (
  SELECT customer_id, order_date,
         SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date) AS running_total,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS rn
  FROM orders
) t
WHERE running_total > 1000
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) = 1;
```

**Q209. Compute a 2-period lag of stock prices for each symbol.**
```sql
SELECT symbol, trade_date, price,
       LAG(price, 2) OVER (PARTITION BY symbol ORDER BY trade_date) AS price_2_days_ago
FROM stock_prices;
```

**Q210. Find each customer's spend-rank change between the current and previous month.**
```sql
WITH monthly_rank AS (
  SELECT customer_id, month, SUM(amount) AS total,
         RANK() OVER (PARTITION BY month ORDER BY SUM(amount) DESC) AS rnk
  FROM monthly_customer_spend
  GROUP BY customer_id, month
)
SELECT customer_id, month, rnk,
       rnk - LAG(rnk) OVER (PARTITION BY customer_id ORDER BY month) AS rank_change
FROM monthly_rank;
```

**Q211. Compute the cumulative count of distinct products purchased by each customer over time.**
```sql
SELECT customer_id, order_date, product_id,
       COUNT(DISTINCT product_id) OVER (
         PARTITION BY customer_id ORDER BY order_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS distinct_products_so_far
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id;
```

**Q212. Find the employee in each department whose salary is closest to the department median.**
```sql
WITH dept_median AS (
  SELECT department_id,
         PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary) AS median_salary
  FROM employees
  GROUP BY department_id
)
SELECT e.name, e.department_id, e.salary
FROM employees e
JOIN dept_median d ON e.department_id = d.department_id
QUALIFY ROW_NUMBER() OVER (
  PARTITION BY e.department_id ORDER BY ABS(e.salary - d.median_salary)
) = 1;
```

**Q213. Compute the z-score of each employee's salary within the company.**
```sql
SELECT name, salary,
       (salary - AVG(salary) OVER ()) / NULLIF(STDDEV(salary) OVER (), 0) AS z_score
FROM employees;
```

**Q214. Find the first and last order amount per customer using an unbounded window frame.**
```sql
SELECT DISTINCT customer_id,
       FIRST_VALUE(amount) OVER (
         PARTITION BY customer_id ORDER BY order_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS first_amount,
       LAST_VALUE(amount) OVER (
         PARTITION BY customer_id ORDER BY order_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS last_amount
FROM orders;
```

**Q215. Compute a 30-day trailing sum of daily revenue.**
```sql
SELECT sale_date, amount,
       SUM(amount) OVER (
         ORDER BY sale_date
         RANGE BETWEEN INTERVAL '29 days' PRECEDING AND CURRENT ROW
       ) AS trailing_30day_sum
FROM daily_revenue;
```

**Q216. Rank customers into deciles (10 buckets) based on lifetime spend.**
```sql
SELECT customer_id, total_spend,
       NTILE(10) OVER (ORDER BY total_spend) AS spend_decile
FROM (
  SELECT customer_id, SUM(amount) AS total_spend
  FROM orders
  GROUP BY customer_id
) t;
```

**Q217. Find the difference between each employee's salary and the next lower salary in the company.**
```sql
SELECT name, salary,
       salary - LEAD(salary) OVER (ORDER BY salary DESC) AS gap_to_next_lower
FROM employees;
```

**Q218. Compute each department's share of total company headcount.**
```sql
SELECT department_id, COUNT(*) AS headcount,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_company
FROM employees
GROUP BY department_id;
```

**Q219. Find products whose sales rank improved from Q1 to Q2.**
```sql
WITH quarter_rank AS (
  SELECT product_id, quarter, total_sales,
         RANK() OVER (PARTITION BY quarter ORDER BY total_sales DESC) AS rnk
  FROM quarterly_product_sales
)
SELECT q1.product_id, q1.rnk AS q1_rank, q2.rnk AS q2_rank
FROM quarter_rank q1
JOIN quarter_rank q2 ON q1.product_id = q2.product_id
WHERE q1.quarter = 'Q1' AND q2.quarter = 'Q2' AND q2.rnk < q1.rnk;
```

**Q220. Compute a running average of order amount that excludes the current row.**
```sql
SELECT customer_id, order_date, amount,
       AVG(amount) OVER (
         PARTITION BY customer_id ORDER BY order_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
       ) AS avg_excluding_current
FROM orders;
```

**Q221. Compare ROW_NUMBER, RANK and DENSE_RANK side by side for the top earners.**
```sql
SELECT name, salary,
       ROW_NUMBER() OVER (ORDER BY salary DESC) AS row_num,
       RANK()       OVER (ORDER BY salary DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS dense_rnk
FROM employees;
```

**Q222. Compute, for each employee, the count of employees earning a higher salary (inverse rank).**
```sql
SELECT name, salary,
       COUNT(*) OVER (ORDER BY salary DESC ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
       AS higher_earners
FROM employees;
```

**Q223. Find the largest single-day drop in stock price for each symbol.**
```sql
SELECT symbol, trade_date,
       price - LAG(price) OVER (PARTITION BY symbol ORDER BY trade_date) AS daily_change
FROM stock_prices
QUALIFY daily_change = MIN(price - LAG(price) OVER (PARTITION BY symbol ORDER BY trade_date))
  OVER (PARTITION BY symbol);
```

**Q224. Compute a 3-month rolling customer retention rate.**
```sql
SELECT month,
       COUNT(DISTINCT CASE WHEN active_this_month AND active_last_month THEN customer_id END)::NUMERIC
       / NULLIF(COUNT(DISTINCT CASE WHEN active_last_month THEN customer_id END), 0) AS retention_rate
FROM customer_month_activity
GROUP BY month;
```

**Q225. Find login gaps larger than 30 days between consecutive logins per user.**
```sql
SELECT user_id, login_date,
       login_date - LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date) AS gap_days
FROM logins
QUALIFY gap_days > 30;
```

---

## D11 — Advanced Recursive CTEs & Hierarchies (Q226–Q245)

*Multi-level trees, bill-of-materials explosions, path strings, and cycle-safe recursion.*

**Q226. Generate a series of dates between two dates using a recursive CTE.**
```sql
WITH RECURSIVE date_series AS (
  SELECT DATE '2024-01-01' AS d
  UNION ALL
  SELECT d + 1 FROM date_series WHERE d + 1 <= DATE '2024-01-31'
)
SELECT d FROM date_series;
```

**Q227. Build a materialized path string for each node in an org chart.**
```sql
WITH RECURSIVE paths AS (
  SELECT id, name, manager_id, name::TEXT AS path
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.name, e.manager_id, p.path || ' > ' || e.name
  FROM employees e
  JOIN paths p ON e.manager_id = p.id
)
SELECT * FROM paths ORDER BY path;
```

**Q228. Explode a bill-of-materials to find all sub-components of a product.**
```sql
WITH RECURSIVE bom AS (
  SELECT parent_product_id, component_id, quantity, 1 AS level
  FROM product_components
  WHERE parent_product_id = 500
  UNION ALL
  SELECT pc.parent_product_id, pc.component_id, pc.quantity, b.level + 1
  FROM product_components pc
  JOIN bom b ON pc.parent_product_id = b.component_id
)
SELECT * FROM bom ORDER BY level;
```

**Q229. Detect a cycle in a manager-report relationship using a recursive CTE guard.**
```sql
WITH RECURSIVE chain AS (
  SELECT id, manager_id, ARRAY[id] AS visited, FALSE AS is_cycle
  FROM employees
  UNION ALL
  SELECT e.id, c.manager_id, c.visited || e.id, e.id = ANY(c.visited)
  FROM employees e
  JOIN chain c ON e.manager_id = c.id
  WHERE NOT c.is_cycle
)
SELECT DISTINCT id FROM chain WHERE is_cycle;
```

**Q230. Find the total budget of a department including all of its child departments.**
```sql
WITH RECURSIVE dept_tree AS (
  SELECT department_id, parent_department_id, budget
  FROM departments
  WHERE department_id = 10
  UNION ALL
  SELECT d.department_id, d.parent_department_id, d.budget
  FROM departments d
  JOIN dept_tree t ON d.parent_department_id = t.department_id
)
SELECT SUM(budget) AS total_budget FROM dept_tree;
```

**Q231. Compute the number of direct reports at each level of the hierarchy.**
```sql
WITH RECURSIVE levels AS (
  SELECT id, manager_id, 0 AS lvl
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.manager_id, l.lvl + 1
  FROM employees e
  JOIN levels l ON e.manager_id = l.id
)
SELECT lvl, COUNT(*) AS employees_at_level
FROM levels
GROUP BY lvl
ORDER BY lvl;
```

**Q232. Find the shortest reporting-chain path between two employees.**
```sql
WITH RECURSIVE path AS (
  SELECT id, manager_id, ARRAY[id] AS chain, 0 AS steps
  FROM employees
  WHERE id = 55
  UNION ALL
  SELECT e.id, e.manager_id, p.chain || e.id, p.steps + 1
  FROM employees e
  JOIN path p ON e.id = p.manager_id
)
SELECT * FROM path WHERE id = 1 ORDER BY steps LIMIT 1;
```

**Q233. Generate a numbered sequence from 1 to 100 without a numbers table.**
```sql
WITH RECURSIVE seq AS (
  SELECT 1 AS n
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 100
)
SELECT n FROM seq;
```

**Q234. Find all categories and their nested sub-categories using a recursive CTE.**
```sql
WITH RECURSIVE cat_tree AS (
  SELECT category_id, category_name, parent_category_id, 1 AS depth
  FROM categories
  WHERE parent_category_id IS NULL
  UNION ALL
  SELECT c.category_id, c.category_name, c.parent_category_id, ct.depth + 1
  FROM categories c
  JOIN cat_tree ct ON c.parent_category_id = ct.category_id
)
SELECT * FROM cat_tree ORDER BY depth, category_name;
```

**Q235. Compute the total headcount under each director, including all indirect reports.**
```sql
WITH RECURSIVE org AS (
  SELECT id, manager_id, id AS director_id
  FROM employees
  WHERE job_title = 'Director'
  UNION ALL
  SELECT e.id, e.manager_id, o.director_id
  FROM employees e
  JOIN org o ON e.manager_id = o.id
)
SELECT director_id, COUNT(*) AS total_headcount
FROM org
GROUP BY director_id;
```

**Q236. Find the maximum depth of the organizational hierarchy.**
```sql
WITH RECURSIVE depth AS (
  SELECT id, manager_id, 1 AS lvl
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.manager_id, d.lvl + 1
  FROM employees e
  JOIN depth d ON e.manager_id = d.id
)
SELECT MAX(lvl) AS max_depth FROM depth;
```

**Q237. Compute a running Fibonacci-style forecast sequence using a recursive CTE.**
```sql
WITH RECURSIVE fib AS (
  SELECT 1 AS a, 1 AS b, 1 AS step
  UNION ALL
  SELECT b, a + b, step + 1 FROM fib WHERE step < 20
)
SELECT step, a AS fib_value FROM fib;
```

**Q238. Find all leaf-level employees (those with no direct reports).**
```sql
SELECT e.*
FROM employees e
WHERE NOT EXISTS (SELECT 1 FROM employees x WHERE x.manager_id = e.id);
```

**Q239. Compute the total sales rolled up through a product category tree.**
```sql
WITH RECURSIVE cat_tree AS (
  SELECT category_id, parent_category_id FROM categories
  WHERE category_id = 1
  UNION ALL
  SELECT c.category_id, c.parent_category_id
  FROM categories c
  JOIN cat_tree ct ON c.parent_category_id = ct.category_id
)
SELECT SUM(oi.quantity * oi.price) AS rolled_up_sales
FROM cat_tree ct
JOIN products p ON p.category_id = ct.category_id
JOIN order_items oi ON oi.product_id = p.product_id;
```

**Q240. Find employees who are more than 3 levels deep in the reporting hierarchy.**
```sql
WITH RECURSIVE hierarchy AS (
  SELECT id, manager_id, 0 AS depth
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.manager_id, h.depth + 1
  FROM employees e
  JOIN hierarchy h ON e.manager_id = h.id
)
SELECT e.*
FROM employees e
JOIN hierarchy h ON e.id = h.id
WHERE h.depth > 3;
```

**Q241. Traverse a friend-of-friend social graph up to 2 hops using recursion.**
```sql
WITH RECURSIVE network AS (
  SELECT user_id, friend_id, 1 AS hops
  FROM friendships
  WHERE user_id = 1
  UNION ALL
  SELECT n.user_id, f.friend_id, n.hops + 1
  FROM friendships f
  JOIN network n ON f.user_id = n.friend_id
  WHERE n.hops < 2
)
SELECT DISTINCT friend_id FROM network;
```

**Q242. Find all ancestor categories of a given leaf category (walking upward).**
```sql
WITH RECURSIVE ancestors AS (
  SELECT category_id, parent_category_id
  FROM categories
  WHERE category_id = 42
  UNION ALL
  SELECT c.category_id, c.parent_category_id
  FROM categories c
  JOIN ancestors a ON c.category_id = a.parent_category_id
)
SELECT * FROM ancestors;
```

**Q243. Compute the cumulative project budget across a multi-level project/sub-project tree.**
```sql
WITH RECURSIVE proj_tree AS (
  SELECT project_id, parent_project_id, budget
  FROM projects
  WHERE parent_project_id IS NULL
  UNION ALL
  SELECT p.project_id, p.parent_project_id, p.budget
  FROM projects p
  JOIN proj_tree t ON p.parent_project_id = t.project_id
)
SELECT SUM(budget) AS total_budget FROM proj_tree;
```

**Q244. Find the reporting chain (top to bottom) as a single readable string for one employee.**
```sql
WITH RECURSIVE chain AS (
  SELECT id, name, manager_id, name::TEXT AS path
  FROM employees
  WHERE id = 5
  UNION ALL
  SELECT e.id, e.name, e.manager_id, e.name || ' -> ' || c.path
  FROM employees e
  JOIN chain c ON e.id = c.manager_id
)
SELECT path FROM chain ORDER BY LENGTH(path) DESC LIMIT 1;
```

**Q245. Flatten a threaded comments table into ordered conversation order using recursion.**
```sql
WITH RECURSIVE thread AS (
  SELECT comment_id, parent_comment_id, comment_text, 1 AS depth,
         LPAD(comment_id::TEXT, 5, '0') AS sort_path
  FROM comments
  WHERE parent_comment_id IS NULL
  UNION ALL
  SELECT c.comment_id, c.parent_comment_id, c.comment_text, t.depth + 1,
         t.sort_path || '.' || LPAD(c.comment_id::TEXT, 5, '0')
  FROM comments c
  JOIN thread t ON c.parent_comment_id = t.comment_id
)
SELECT * FROM thread ORDER BY sort_path;
```

---

## D12 — Complex JOIN Patterns (Q246–Q270)

*Multi-key joins, anti-joins, lateral joins, self-joins, and set-based comparisons across tables.*

**Q246. Find customers who bought product A but never bought product B.**
```sql
SELECT DISTINCT o.customer_id
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE oi.product_id = 'A'
  AND o.customer_id NOT IN (
    SELECT o2.customer_id
    FROM orders o2
    JOIN order_items oi2 ON o2.order_id = oi2.order_id
    WHERE oi2.product_id = 'B'
  );
```

**Q247. Join two tables on multiple columns to find matching shipment records.**
```sql
SELECT s.*
FROM shipments s
JOIN manifests m
  ON s.order_id     = m.order_id
 AND s.warehouse_id = m.warehouse_id
 AND s.ship_date    = m.ship_date;
```

**Q248. Use a LATERAL join to get each customer's 3 most recent orders.**
```sql
SELECT c.customer_id, c.name, recent.*
FROM customers c
CROSS JOIN LATERAL (
  SELECT order_id, order_date, amount
  FROM orders o
  WHERE o.customer_id = c.customer_id
  ORDER BY order_date DESC
  LIMIT 3
) recent;
```

**Q249. Find employees and departments using a FULL OUTER JOIN to spot mismatches both ways.**
```sql
SELECT e.name, d.department_name
FROM employees e
FULL OUTER JOIN departments d ON e.department_id = d.department_id
WHERE e.id IS NULL OR d.department_id IS NULL;
```

**Q250. Find pairs of orders from the same customer placed within 1 hour of each other.**
```sql
SELECT o1.order_id AS order1, o2.order_id AS order2, o1.customer_id
FROM orders o1
JOIN orders o2
  ON o1.customer_id = o2.customer_id
 AND o1.order_id < o2.order_id
 AND ABS(EXTRACT(EPOCH FROM (o1.order_timestamp - o2.order_timestamp))) <= 3600;
```

**Q251. Find products that appear in every warehouse's inventory (a relational-division join).**
```sql
SELECT product_id
FROM inventory
GROUP BY product_id
HAVING COUNT(DISTINCT warehouse_id) = (SELECT COUNT(*) FROM warehouses);
```

**Q252. Join a sales fact table to a date dimension to label each sale with its fiscal quarter.**
```sql
SELECT s.sale_id, s.amount, d.fiscal_quarter, d.fiscal_year
FROM sales s
JOIN date_dim d ON s.sale_date = d.calendar_date;
```

**Q253. Find customers whose shipping address differs from their billing address.**
```sql
SELECT c.customer_id, a1.address AS billing, a2.address AS shipping
FROM customers c
JOIN addresses a1 ON c.customer_id = a1.customer_id AND a1.type = 'billing'
JOIN addresses a2 ON c.customer_id = a2.customer_id AND a2.type = 'shipping'
WHERE a1.address <> a2.address;
```

**Q254. Find the closest warehouse to each customer using a LATERAL join with distance calculation.**
```sql
SELECT c.customer_id, nearest.warehouse_id, nearest.distance
FROM customers c
CROSS JOIN LATERAL (
  SELECT w.warehouse_id,
         SQRT(POWER(w.lat - c.lat, 2) + POWER(w.lon - c.lon, 2)) AS distance
  FROM warehouses w
  ORDER BY distance ASC
  LIMIT 1
) nearest;
```

**Q255. Find employees assigned to a project but missing from the timesheets table (anti-join).**
```sql
SELECT pa.employee_id, pa.project_id
FROM project_assignments pa
WHERE NOT EXISTS (
  SELECT 1 FROM timesheets t
  WHERE t.employee_id = pa.employee_id AND t.project_id = pa.project_id
);
```

**Q256. Join three tables to compute each salesperson's commission for the month.**
```sql
SELECT r.rep_name, SUM(o.amount) AS total_sales,
       SUM(o.amount) * c.commission_rate AS commission
FROM sales_reps r
JOIN orders o ON r.rep_id = o.rep_id
JOIN commission_rates c ON r.rep_id = c.rep_id
WHERE DATE_TRUNC('month', o.order_date) = DATE_TRUNC('month', CURRENT_DATE)
GROUP BY r.rep_name, c.commission_rate;
```

**Q257. Find customers who have orders in EVERY month of the current year (relational division).**
```sql
SELECT customer_id
FROM orders
WHERE EXTRACT(YEAR FROM order_date) = EXTRACT(YEAR FROM CURRENT_DATE)
GROUP BY customer_id
HAVING COUNT(DISTINCT EXTRACT(MONTH FROM order_date)) = 12;
```

**Q258. Find overlapping date-range bookings for the same meeting room using a range join.**
```sql
SELECT b1.booking_id AS booking1, b2.booking_id AS booking2
FROM bookings b1
JOIN bookings b2
  ON b1.room_id = b2.room_id
 AND b1.booking_id < b2.booking_id
 AND b1.start_time < b2.end_time
 AND b2.start_time < b1.end_time;
```

**Q259. Join employees to their most recent performance review using a LATERAL subquery.**
```sql
SELECT e.name, r.review_date, r.rating
FROM employees e
CROSS JOIN LATERAL (
  SELECT review_date, rating
  FROM performance_reviews pr
  WHERE pr.employee_id = e.id
  ORDER BY review_date DESC
  LIMIT 1
) r;
```

**Q260. Find products sold in one store but not in another, using an anti-join on a multi-column key.**
```sql
SELECT p.product_id
FROM store_inventory p
WHERE p.store_id = 'A'
  AND NOT EXISTS (
    SELECT 1 FROM store_inventory q
    WHERE q.store_id = 'B' AND q.product_id = p.product_id
  );
```

**Q261. Join a transactions table to itself to find refund transactions matching an original sale.**
```sql
SELECT t1.transaction_id AS sale_id, t2.transaction_id AS refund_id
FROM transactions t1
JOIN transactions t2
  ON t1.order_id = t2.order_id
 AND t1.type = 'sale' AND t2.type = 'refund'
 AND t1.amount = -t2.amount;
```

**Q262. Find employees working on projects outside their own department.**
```sql
SELECT e.name, pr.project_name, pr.department_id AS project_department
FROM employees e
JOIN project_assignments pa ON e.id = pa.employee_id
JOIN projects pr ON pa.project_id = pr.project_id
WHERE e.department_id <> pr.department_id;
```

**Q263. Find the best-selling product in each store using a LATERAL join with TOP-1 semantics.**
```sql
SELECT s.store_id, top_product.product_id, top_product.total_qty
FROM stores s
CROSS JOIN LATERAL (
  SELECT product_id, SUM(quantity) AS total_qty
  FROM store_sales ss
  WHERE ss.store_id = s.store_id
  GROUP BY product_id
  ORDER BY total_qty DESC
  LIMIT 1
) top_product;
```

**Q264. Find pairs of products frequently bought together (market-basket self-join).**
```sql
SELECT oi1.product_id AS product_a, oi2.product_id AS product_b, COUNT(*) AS times_together
FROM order_items oi1
JOIN order_items oi2
  ON oi1.order_id = oi2.order_id AND oi1.product_id < oi2.product_id
GROUP BY oi1.product_id, oi2.product_id
ORDER BY times_together DESC;
```

**Q265. Join employees with their department and a lookup of the department's building floor.**
```sql
SELECT e.name, d.department_name, f.floor_number
FROM employees e
JOIN departments d ON e.department_id = d.department_id
JOIN building_floors f ON d.location = f.location;
```

**Q266. Find customers whose order history exactly matches another customer's order history.**
```sql
SELECT o1.customer_id, o2.customer_id AS matching_customer
FROM (SELECT DISTINCT customer_id, product_id
      FROM order_items oi JOIN orders o ON oi.order_id = o.order_id) o1
JOIN (SELECT DISTINCT customer_id, product_id
      FROM order_items oi JOIN orders o ON oi.order_id = o.order_id) o2
  ON o1.product_id = o2.product_id AND o1.customer_id < o2.customer_id
GROUP BY o1.customer_id, o2.customer_id
HAVING COUNT(*) = (SELECT COUNT(*) FROM order_items oi JOIN orders o ON oi.order_id = o.order_id
                   WHERE o.customer_id = o1.customer_id)
   AND COUNT(*) = (SELECT COUNT(*) FROM order_items oi JOIN orders o ON oi.order_id = o.order_id
                   WHERE o.customer_id = o2.customer_id);
```

**Q267. Find managers who share at least one direct report's department with another manager.**
```sql
SELECT DISTINCT m1.id AS manager1, m2.id AS manager2, e1.department_id
FROM employees e1
JOIN employees m1 ON e1.manager_id = m1.id
JOIN employees e2 ON e1.department_id = e2.department_id AND e1.manager_id <> e2.manager_id
JOIN employees m2 ON e2.manager_id = m2.id
WHERE m1.id < m2.id;
```

**Q268. Join orders to a currency-rates table to convert every order amount to USD as of the order date.**
```sql
SELECT o.order_id, o.amount, o.currency, o.amount * r.usd_rate AS amount_usd
FROM orders o
JOIN currency_rates r
  ON o.currency = r.currency AND o.order_date = r.rate_date;
```

**Q269. Find employees who share the exact same set of project assignments as another employee.**
```sql
SELECT pa1.employee_id, pa2.employee_id AS matching_employee
FROM project_assignments pa1
JOIN project_assignments pa2
  ON pa1.project_id = pa2.project_id AND pa1.employee_id < pa2.employee_id
GROUP BY pa1.employee_id, pa2.employee_id
HAVING COUNT(*) = (SELECT COUNT(*) FROM project_assignments WHERE employee_id = pa1.employee_id)
   AND COUNT(*) = (SELECT COUNT(*) FROM project_assignments WHERE employee_id = pa2.employee_id);
```

**Q270. Join a returns table back to the original order_items to compute the net quantity sold per product.**
```sql
SELECT oi.product_id,
       SUM(oi.quantity) - COALESCE(SUM(r.quantity_returned), 0) AS net_quantity_sold
FROM order_items oi
LEFT JOIN returns r
  ON oi.order_id = r.order_id AND oi.product_id = r.product_id
GROUP BY oi.product_id;
```

---

## D13 — Advanced Aggregation Pipelines (Q271–Q290)

*Multi-stage GROUP BY pipelines, conditional aggregation, rollups, and cube-style summaries.*

**Q271. Build a sales summary with subtotals per region and a grand total using ROLLUP.**
```sql
SELECT region, product_category, SUM(amount) AS total_sales
FROM sales
GROUP BY ROLLUP (region, product_category);
```

**Q272. Build a cross-tabulation of headcount by department and job title using CUBE.**
```sql
SELECT department_id, job_title, COUNT(*) AS headcount
FROM employees
GROUP BY CUBE (department_id, job_title);
```

**Q273. Compute conditional aggregates: total revenue split by online vs in-store channel per month.**
```sql
SELECT DATE_TRUNC('month', sale_date) AS month,
       SUM(CASE WHEN channel = 'online'   THEN amount ELSE 0 END) AS online_revenue,
       SUM(CASE WHEN channel = 'in_store' THEN amount ELSE 0 END) AS in_store_revenue
FROM sales
GROUP BY DATE_TRUNC('month', sale_date);
```

**Q274. Find the funnel conversion rate from signup to first purchase using staged aggregation.**
```sql
WITH signups    AS (SELECT COUNT(*) AS total_signups FROM customers),
     purchasers AS (SELECT COUNT(DISTINCT customer_id) AS total_purchasers FROM orders)
SELECT p.total_purchasers, s.total_signups,
       ROUND(100.0 * p.total_purchasers / s.total_signups, 2) AS conversion_rate
FROM signups s, purchasers p;
```

**Q275. Compute a multi-level aggregation pipeline: daily totals, then monthly averages of those daily totals.**
```sql
WITH daily AS (
  SELECT sale_date, SUM(amount) AS daily_total
  FROM sales
  GROUP BY sale_date
)
SELECT DATE_TRUNC('month', sale_date) AS month, AVG(daily_total) AS avg_daily_sales
FROM daily
GROUP BY DATE_TRUNC('month', sale_date);
```

**Q276. Find the top 3 revenue-generating categories, with all others rolled into an 'Other' bucket.**
```sql
WITH cat_totals AS (
  SELECT category_name, SUM(amount) AS total,
         RANK() OVER (ORDER BY SUM(amount) DESC) AS rnk
  FROM sales s JOIN categories c ON s.category_id = c.category_id
  GROUP BY category_name
)
SELECT CASE WHEN rnk <= 3 THEN category_name ELSE 'Other' END AS category,
       SUM(total) AS total
FROM cat_totals
GROUP BY CASE WHEN rnk <= 3 THEN category_name ELSE 'Other' END;
```

**Q277. Compute distinct customer counts per channel using FILTER-style conditional counting.**
```sql
SELECT COUNT(*) FILTER (WHERE channel = 'online')   AS online_customers,
       COUNT(*) FILTER (WHERE channel = 'in_store') AS in_store_customers
FROM (SELECT DISTINCT customer_id, channel FROM orders) t;
```

**Q278. Build a summary table showing min, max, avg and stddev of order amount per customer segment.**
```sql
SELECT segment,
       MIN(amount) AS min_amount,
       MAX(amount) AS max_amount,
       ROUND(AVG(amount), 2)    AS avg_amount,
       ROUND(STDDEV(amount), 2) AS stddev_amount
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY segment;
```

**Q279. Compute year-over-year comparison of quarterly revenue in a single pivoted result set.**
```sql
SELECT quarter,
       SUM(CASE WHEN year = 2024 THEN revenue END) AS revenue_2024,
       SUM(CASE WHEN year = 2025 THEN revenue END) AS revenue_2025
FROM quarterly_revenue
GROUP BY quarter
ORDER BY quarter;
```

**Q280. Find the average basket size (items per order) segmented by customer loyalty tier.**
```sql
SELECT c.loyalty_tier, AVG(item_count) AS avg_basket_size
FROM (
  SELECT order_id, customer_id, COUNT(*) AS item_count
  FROM order_items oi JOIN orders o ON oi.order_id = o.order_id
  GROUP BY order_id, customer_id
) basket
JOIN customers c ON basket.customer_id = c.customer_id
GROUP BY c.loyalty_tier;
```

**Q281. Compute a two-stage aggregation: total per employee per project, then average per department.**
```sql
WITH emp_project_hours AS (
  SELECT e.department_id, t.employee_id, SUM(t.hours) AS total_hours
  FROM timesheets t
  JOIN employees e ON t.employee_id = e.id
  GROUP BY e.department_id, t.employee_id
)
SELECT department_id, AVG(total_hours) AS avg_hours_per_employee
FROM emp_project_hours
GROUP BY department_id;
```

**Q282. Find the percentage of total revenue contributed by each sales channel.**
```sql
SELECT channel, SUM(amount) AS channel_revenue,
       ROUND(100.0 * SUM(amount) / SUM(SUM(amount)) OVER (), 2) AS pct_of_total
FROM sales
GROUP BY channel;
```

**Q283. Build a GROUPING SETS report combining totals by region alone, by product alone, and by both.**
```sql
SELECT region, product_category, SUM(amount) AS total_sales
FROM sales
GROUP BY GROUPING SETS ((region), (product_category), (region, product_category));
```

**Q284. Compute a customer cohort retention matrix (signup month vs activity month).**
```sql
SELECT DATE_TRUNC('month', c.signup_date) AS cohort_month,
       DATE_TRUNC('month', o.order_date)  AS activity_month,
       COUNT(DISTINCT o.customer_id) AS active_customers
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY DATE_TRUNC('month', c.signup_date), DATE_TRUNC('month', o.order_date)
ORDER BY cohort_month, activity_month;
```

**Q285. Find the incremental revenue contribution of each new product launched this year versus last year's baseline.**
```sql
SELECT p.product_id,
       SUM(CASE WHEN EXTRACT(YEAR FROM o.order_date) = EXTRACT(YEAR FROM CURRENT_DATE)
                THEN oi.quantity*oi.price ELSE 0 END) AS this_year,
       SUM(CASE WHEN EXTRACT(YEAR FROM o.order_date) = EXTRACT(YEAR FROM CURRENT_DATE) - 1
                THEN oi.quantity*oi.price ELSE 0 END) AS last_year
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
JOIN orders o ON oi.order_id = o.order_id
GROUP BY p.product_id;
```

**Q286. Compute an aging report bucketing outstanding invoices into 0-30, 31-60, 61-90 and 90+ days.**
```sql
SELECT
  CASE
    WHEN CURRENT_DATE - due_date <= 30 THEN '0-30'
    WHEN CURRENT_DATE - due_date <= 60 THEN '31-60'
    WHEN CURRENT_DATE - due_date <= 90 THEN '61-90'
    ELSE '90+'
  END AS aging_bucket,
  SUM(amount_due) AS total_due
FROM invoices
WHERE paid = FALSE
GROUP BY 1;
```

**Q287. Compute the percentage of orders that are first-time versus repeat purchases, per month.**
```sql
WITH first_orders AS (
  SELECT customer_id, MIN(order_date) AS first_order_date
  FROM orders
  GROUP BY customer_id
)
SELECT DATE_TRUNC('month', o.order_date) AS month,
       COUNT(*) FILTER (WHERE o.order_date =  f.first_order_date) AS first_time_orders,
       COUNT(*) FILTER (WHERE o.order_date <> f.first_order_date) AS repeat_orders
FROM orders o
JOIN first_orders f ON o.customer_id = f.customer_id
GROUP BY DATE_TRUNC('month', o.order_date);
```

**Q288. Build a summary of average discount percentage applied, grouped by product category and customer tier.**
```sql
SELECT p.category_id, c.loyalty_tier,
       ROUND(AVG(100.0 * (p.price - oi.price) / NULLIF(p.price, 0)), 2) AS avg_discount_pct
FROM order_items oi
JOIN products p  ON oi.product_id = p.product_id
JOIN orders o    ON oi.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY p.category_id, c.loyalty_tier;
```

**Q289. Compute total, average and median order value together in a single aggregation query.**
```sql
SELECT COUNT(*) AS total_orders,
       SUM(amount) AS total_revenue,
       ROUND(AVG(amount), 2) AS avg_order_value,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY amount) AS median_order_value
FROM orders;
```

**Q290. Find the percentage of employees in each department who received a raise in the last 12 months.**
```sql
SELECT e.department_id,
       ROUND(100.0 * COUNT(DISTINCT sh.employee_id) / COUNT(DISTINCT e.id), 2) AS pct_received_raise
FROM employees e
LEFT JOIN salary_history sh
  ON e.id = sh.employee_id AND sh.raise_date >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY e.department_id;
```

---

## D14 — Schema Modifications & DDL (Q291–Q315)

*ALTER, CREATE, constraints, indexes, views, and other data-definition tasks a senior engineer is expected to know.*

**Q291. Create a new table for storing customer addresses with proper primary and foreign keys.**
```sql
CREATE TABLE addresses (
  address_id   SERIAL PRIMARY KEY,
  customer_id  INT NOT NULL REFERENCES customers(customer_id),
  address_line VARCHAR(255) NOT NULL,
  city         VARCHAR(100),
  country      VARCHAR(100),
  type         VARCHAR(20) CHECK (type IN ('billing','shipping'))
);
```

**Q292. Add a new NOT NULL column with a default value to an existing large table.**
```sql
ALTER TABLE employees
ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE;
```

**Q293. Rename a column without breaking existing views that reference it.**
```sql
ALTER TABLE customers
RENAME COLUMN phone TO phone_number;
```

**Q294. Add a foreign key constraint to an existing column after cleaning up orphaned rows.**
```sql
DELETE FROM orders
WHERE customer_id NOT IN (SELECT customer_id FROM customers);

ALTER TABLE orders
ADD CONSTRAINT fk_orders_customer
FOREIGN KEY (customer_id) REFERENCES customers(customer_id);
```

**Q295. Create a composite index to speed up a common two-column filter.**
```sql
CREATE INDEX idx_orders_customer_date
ON orders (customer_id, order_date);
```

**Q296. Create a partial index that only covers active (non-deleted) rows.**
```sql
CREATE INDEX idx_active_employees
ON employees (department_id)
WHERE is_active = TRUE;
```

**Q297. Add a CHECK constraint to enforce that salary is always positive.**
```sql
ALTER TABLE employees
ADD CONSTRAINT chk_salary_positive CHECK (salary > 0);
```

**Q298. Create a view that exposes only non-sensitive employee columns.**
```sql
CREATE VIEW employee_directory AS
SELECT id, name, department_id, job_title, email
FROM employees;
```

**Q299. Create a materialized view for a slow-to-compute monthly sales summary and refresh it.**
```sql
CREATE MATERIALIZED VIEW monthly_sales_summary AS
SELECT DATE_TRUNC('month', sale_date) AS month, SUM(amount) AS total_sales
FROM sales
GROUP BY DATE_TRUNC('month', sale_date);

REFRESH MATERIALIZED VIEW monthly_sales_summary;
```

**Q300. Alter a column's data type from VARCHAR(50) to VARCHAR(255).**
```sql
ALTER TABLE products
ALTER COLUMN product_name TYPE VARCHAR(255);
```

**Q301. Add a unique constraint on a column that should never have duplicate values.**
```sql
ALTER TABLE employees
ADD CONSTRAINT uq_employee_email UNIQUE (email);
```

**Q302. Drop a column that is no longer used by the application.**
```sql
ALTER TABLE products
DROP COLUMN legacy_sku;
```

**Q303. Create a table partitioned by range on the order_date column.**
```sql
CREATE TABLE orders (
  order_id    SERIAL,
  customer_id INT,
  order_date  DATE NOT NULL,
  amount      DECIMAL(10,2)
) PARTITION BY RANGE (order_date);

CREATE TABLE orders_2025 PARTITION OF orders
FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');
```

**Q304. Create a sequence and use it to backfill an existing ID column.**
```sql
CREATE SEQUENCE invoice_seq START 10000;

UPDATE invoices
SET invoice_number = nextval('invoice_seq')
WHERE invoice_number IS NULL;
```

**Q305. Add a self-referencing foreign key to support a manager hierarchy.**
```sql
ALTER TABLE employees
ADD CONSTRAINT fk_manager
FOREIGN KEY (manager_id) REFERENCES employees(id);
```

**Q306. Create a table with a generated (computed) column for total line-item value.**
```sql
CREATE TABLE order_items (
  order_id   INT,
  product_id INT,
  quantity   INT,
  price      DECIMAL(10,2),
  line_total DECIMAL(10,2) GENERATED ALWAYS AS (quantity * price) STORED
);
```

**Q307. Rename a table safely while keeping a backward-compatible view under the old name.**
```sql
ALTER TABLE clients RENAME TO customers;
CREATE VIEW clients AS SELECT * FROM customers;
```

**Q308. Add an ON DELETE CASCADE behavior to an existing foreign key.**
```sql
ALTER TABLE order_items
DROP CONSTRAINT fk_order_items_order,
ADD CONSTRAINT fk_order_items_order
FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE;
```

**Q309. Create a lookup table for status codes and migrate an existing free-text status column to reference it.**
```sql
CREATE TABLE order_statuses (
  status_id   SERIAL PRIMARY KEY,
  status_name VARCHAR(30) UNIQUE NOT NULL
);

INSERT INTO order_statuses (status_name)
SELECT DISTINCT status FROM orders;

ALTER TABLE orders ADD COLUMN status_id INT REFERENCES order_statuses(status_id);

UPDATE orders o
SET status_id = s.status_id
FROM order_statuses s
WHERE o.status = s.status_name;
```

**Q310. Create a trigger that automatically updates an updated_at timestamp on row modification.**
```sql
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_customers_updated_at
BEFORE UPDATE ON customers
FOR EACH ROW EXECUTE FUNCTION set_updated_at();
```

**Q311. Add a composite primary key to a many-to-many junction table.**
```sql
ALTER TABLE enrollments
ADD CONSTRAINT pk_enrollments PRIMARY KEY (student_id, course_id);
```

**Q312. Create a schema and move a set of reporting tables into it.**
```sql
CREATE SCHEMA reporting;
ALTER TABLE monthly_sales_summary SET SCHEMA reporting;
```

**Q313. Add a default expression that auto-populates a created_at column with the current timestamp.**
```sql
ALTER TABLE orders
ADD COLUMN created_at TIMESTAMP NOT NULL DEFAULT NOW();
```

**Q314. Safely drop a table only if no foreign keys reference it.**
```sql
DROP TABLE IF EXISTS temp_staging_orders;
```

**Q315. Add a table-level exclusion constraint to prevent overlapping room bookings.**
```sql
ALTER TABLE bookings
ADD CONSTRAINT no_overlapping_bookings
EXCLUDE USING gist (
  room_id WITH =,
  tsrange(start_time, end_time) WITH &&
);
```

---

## D15 — Performance Tuning & Query Optimization (Q316–Q335)

*Reading execution plans, indexing strategy, and rewriting slow queries for large tables.*

**Q316. Use EXPLAIN ANALYZE to inspect how a slow customer-order query is being executed.**
```sql
EXPLAIN ANALYZE
SELECT c.name, SUM(o.amount)
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.name;
```

**Q317. Rewrite a NOT IN subquery as a NOT EXISTS to avoid NULL-related performance traps.**
```sql
-- Slow / risky with NULLs:
-- SELECT * FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders);

-- Faster and NULL-safe:
SELECT c.*
FROM customers c
WHERE NOT EXISTS (
  SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id
);
```

**Q318. Rewrite a query that applies a function to an indexed column so the index can still be used.**
```sql
-- Prevents index usage:
-- SELECT * FROM orders WHERE EXTRACT(YEAR FROM order_date) = 2025;

-- Index-friendly range scan instead:
SELECT *
FROM orders
WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01';
```

**Q319. Add a covering index so a common SELECT can be satisfied entirely from the index.**
```sql
CREATE INDEX idx_orders_covering
ON orders (customer_id, order_date) INCLUDE (amount);
```

**Q320. Rewrite a correlated subquery used for existence checks into a JOIN for large tables.**
```sql
-- Correlated subquery (can be slow row-by-row):
-- SELECT * FROM employees e WHERE EXISTS (SELECT 1 FROM project_assignments p WHERE p.employee_id = e.id);

-- Semi-join rewrite:
SELECT DISTINCT e.*
FROM employees e
JOIN project_assignments p ON p.employee_id = e.id;
```

**Q321. Use a CTE with MATERIALIZED hint to avoid re-computing an expensive aggregation multiple times.**
```sql
WITH monthly_totals AS MATERIALIZED (
  SELECT DATE_TRUNC('month', sale_date) AS month, SUM(amount) AS total
  FROM sales
  GROUP BY DATE_TRUNC('month', sale_date)
)
SELECT * FROM monthly_totals WHERE total > 100000
UNION ALL
SELECT * FROM monthly_totals WHERE total < 1000;
```

**Q322. Batch a large DELETE into smaller chunks to avoid long lock times.**
```sql
DELETE FROM logs
WHERE ctid IN (
  SELECT ctid FROM logs
  WHERE log_date < CURRENT_DATE - INTERVAL '1 year'
  LIMIT 10000
);
-- Repeat in a loop until zero rows are affected.
```

**Q323. Identify unused indexes that can be dropped to speed up writes.**
```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan
FROM pg_stat_user_indexes
WHERE idx_scan = 0
ORDER BY relname;
```

**Q324. Rewrite a query using multiple OR conditions on the same column as an IN list.**
```sql
-- Harder to optimize:
-- SELECT * FROM orders WHERE status = 'pending' OR status = 'processing' OR status = 'shipped';

-- Cleaner and equally indexable:
SELECT *
FROM orders
WHERE status IN ('pending', 'processing', 'shipped');
```

**Q325. Use a window function instead of a self-join to avoid a quadratic execution plan.**
```sql
-- Slower self-join approach:
-- SELECT a.*, (SELECT MAX(amount) FROM orders b WHERE b.customer_id = a.customer_id) FROM orders a;

-- Single-pass window function instead:
SELECT customer_id, amount,
       MAX(amount) OVER (PARTITION BY customer_id) AS max_amount
FROM orders;
```

**Q326. Estimate table and index bloat to decide when a VACUUM/REINDEX is needed.**
```sql
SELECT relname, n_dead_tup, n_live_tup,
       ROUND(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 2) AS dead_pct
FROM pg_stat_user_tables
ORDER BY dead_pct DESC;
```

**Q327. Analyze a query plan to confirm a sequential scan is being replaced by an index scan after adding an index.**
```sql
CREATE INDEX idx_customers_email ON customers (email);

EXPLAIN ANALYZE
SELECT * FROM customers WHERE email = 'alice@example.com';
```

**Q328. Rewrite a SELECT * query to only fetch needed columns for a high-traffic endpoint.**
```sql
-- Avoid over-fetching:
-- SELECT * FROM products WHERE category_id = 3;

-- Fetch only what the endpoint needs:
SELECT product_id, product_name, price
FROM products
WHERE category_id = 3;
```

**Q329. Use LIMIT with an indexed ORDER BY to efficiently paginate a large orders table (keyset pagination).**
```sql
SELECT order_id, order_date, amount
FROM orders
WHERE order_date < '2025-06-01'
ORDER BY order_date DESC
LIMIT 20;
```

**Q330. Use EXPLAIN to compare a query before and after adding a partial index for frequently filtered active rows.**
```sql
CREATE INDEX idx_active_orders ON orders (order_date) WHERE status = 'active';

EXPLAIN ANALYZE
SELECT * FROM orders WHERE status = 'active' ORDER BY order_date DESC LIMIT 50;
```

**Q331. Break a single massive multi-join query into staged temp tables for readability and speed.**
```sql
CREATE TEMP TABLE tmp_customer_orders AS
SELECT customer_id, SUM(amount) AS total_spend
FROM orders
GROUP BY customer_id;

SELECT c.name, t.total_spend
FROM customers c
JOIN tmp_customer_orders t ON c.customer_id = t.customer_id
WHERE t.total_spend > 5000;
```

**Q332. Use ANALYZE to refresh table statistics after a large bulk load so the planner picks good plans.**
```sql
COPY orders FROM '/data/orders_bulk.csv' WITH (FORMAT csv, HEADER true);
ANALYZE orders;
```

**Q333. Detect and resolve a query that is blocked waiting on a lock from another session.**
```sql
SELECT blocked.pid AS blocked_pid, blocking.pid AS blocking_pid, blocked.query AS blocked_query
FROM pg_stat_activity blocked
JOIN pg_locks bl ON blocked.pid = bl.pid AND NOT bl.granted
JOIN pg_locks kl ON bl.locktype = kl.locktype AND bl.relation = kl.relation AND kl.granted
JOIN pg_stat_activity blocking ON kl.pid = blocking.pid
WHERE blocked.pid <> blocking.pid;
```

**Q334. Rewrite a query that uses DISTINCT to mask a join fan-out bug, replacing it with a pre-aggregated subquery.**
```sql
-- Masking symptom, not the cause:
-- SELECT DISTINCT c.customer_id, c.name FROM customers c JOIN orders o ON c.customer_id = o.customer_id;

-- Pre-aggregate before joining to avoid the fan-out entirely:
SELECT c.customer_id, c.name, o.order_count
FROM customers c
JOIN (
  SELECT customer_id, COUNT(*) AS order_count
  FROM orders
  GROUP BY customer_id
) o ON c.customer_id = o.customer_id;
```

**Q335. Use a hash-friendly equality rewrite to replace a slow range-based join condition where possible.**
```sql
-- Range join can be costly at scale:
-- SELECT * FROM events e JOIN sessions s ON e.event_time BETWEEN s.start_time AND s.end_time;

-- Pre-bucket into a shared key when granularity allows an equality join:
SELECT *
FROM events e
JOIN sessions s ON DATE_TRUNC('hour', e.event_time) = DATE_TRUNC('hour', s.start_time);
```

---

## D16 — Senior-Level Interview Challenges (Q336–Q350)

*Capstone problems that combine window functions, recursion, joins and aggregation in a single query.*

**Q336. Find the top 2 highest-paid employees per department, tie-broken by earliest join date, and show the department average alongside.**
```sql
SELECT *
FROM (
  SELECT e.*, d.avg_salary,
         ROW_NUMBER() OVER (
           PARTITION BY e.department_id
           ORDER BY e.salary DESC, e.join_date ASC
         ) AS rnk
  FROM employees e
  JOIN (
    SELECT department_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY department_id
  ) d ON e.department_id = d.department_id
) ranked
WHERE rnk <= 2;
```

**Q337. Build a full customer RFM (Recency, Frequency, Monetary) segmentation in one query.**
```sql
WITH rfm AS (
  SELECT customer_id,
         CURRENT_DATE - MAX(order_date) AS recency_days,
         COUNT(*)   AS frequency,
         SUM(amount) AS monetary
  FROM orders
  GROUP BY customer_id
),
scored AS (
  SELECT customer_id,
         NTILE(5) OVER (ORDER BY recency_days ASC) AS r_score,
         NTILE(5) OVER (ORDER BY frequency DESC)   AS f_score,
         NTILE(5) OVER (ORDER BY monetary DESC)    AS m_score
  FROM rfm
)
SELECT *, (r_score + f_score + m_score) AS rfm_total
FROM scored
ORDER BY rfm_total DESC;
```

**Q338. Find, for each department, the longest gap in months between any two consecutive employee hires.**
```sql
WITH hire_gaps AS (
  SELECT department_id, join_date,
         join_date - LAG(join_date) OVER (PARTITION BY department_id ORDER BY join_date) AS gap
  FROM employees
)
SELECT department_id, MAX(gap) AS longest_hiring_gap
FROM hire_gaps
GROUP BY department_id;
```

**Q339. Combine a recursive CTE and window function to rank each employee's salary among their entire management chain.**
```sql
WITH RECURSIVE chain AS (
  SELECT id, name, manager_id, salary, id AS root
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.name, e.manager_id, e.salary, c.root
  FROM employees e
  JOIN chain c ON e.manager_id = c.id
)
SELECT id, name, root, salary,
       RANK() OVER (PARTITION BY root ORDER BY salary DESC) AS rank_in_chain
FROM chain;
```

**Q340. Find customers whose order frequency in the last 90 days has doubled compared to the previous 90 days.**
```sql
WITH periods AS (
  SELECT customer_id,
         COUNT(*) FILTER (WHERE order_date >= CURRENT_DATE - INTERVAL '90 days') AS recent_count,
         COUNT(*) FILTER (WHERE order_date >= CURRENT_DATE - INTERVAL '180 days'
                            AND order_date <  CURRENT_DATE - INTERVAL '90 days') AS prior_count
  FROM orders
  GROUP BY customer_id
)
SELECT customer_id, recent_count, prior_count
FROM periods
WHERE prior_count > 0 AND recent_count >= 2 * prior_count;
```

**Q341. Compute a full gaps-and-islands report of active subscription periods per user, merging overlapping ranges.**
```sql
WITH ordered AS (
  SELECT user_id, start_date, end_date,
         MAX(end_date) OVER (
           PARTITION BY user_id ORDER BY start_date
           ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
         ) AS prev_max_end
  FROM subscriptions
),
flagged AS (
  SELECT *, CASE WHEN start_date > prev_max_end OR prev_max_end IS NULL THEN 1 ELSE 0 END
            AS is_new_island
  FROM ordered
),
grouped AS (
  SELECT *, SUM(is_new_island) OVER (PARTITION BY user_id ORDER BY start_date) AS island_id
  FROM flagged
)
SELECT user_id, island_id, MIN(start_date) AS period_start, MAX(end_date) AS period_end
FROM grouped
GROUP BY user_id, island_id;
```

**Q342. Find the single day with the largest week-over-week percentage change in total revenue.**
```sql
WITH daily AS (
  SELECT sale_date, SUM(amount) AS total
  FROM sales
  GROUP BY sale_date
),
wow AS (
  SELECT sale_date, total,
         LAG(total, 7) OVER (ORDER BY sale_date) AS total_last_week
  FROM daily
)
SELECT sale_date, total, total_last_week,
       ROUND(100.0 * (total - total_last_week) / NULLIF(total_last_week, 0), 2) AS pct_change
FROM wow
ORDER BY ABS(pct_change) DESC
LIMIT 1;
```

**Q343. Design a query to detect potential duplicate customer accounts using fuzzy matching on name and phone.**
```sql
SELECT c1.customer_id AS customer_a, c2.customer_id AS customer_b
FROM customers c1
JOIN customers c2
  ON c1.customer_id < c2.customer_id
 AND (
   SOUNDEX(c1.name) = SOUNDEX(c2.name)
   OR c1.phone = c2.phone
 )
WHERE c1.email <> c2.email;
```

**Q344. Build a query that identifies employees eligible for a 'long service' award: 5+ years tenure, no more than 1 manager change, and above-median department performance.**
```sql
WITH tenure AS (
  SELECT id, department_id,
         EXTRACT(YEAR FROM AGE(CURRENT_DATE, join_date)) AS years_service
  FROM employees
),
mgr_changes AS (
  SELECT employee_id, COUNT(*) AS changes
  FROM manager_change_log
  GROUP BY employee_id
),
dept_perf AS (
  SELECT department_id,
         PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY performance_score) AS median_score
  FROM performance_reviews pr
  JOIN employees e ON pr.employee_id = e.id
  GROUP BY department_id
)
SELECT e.id, e.name
FROM employees e
JOIN tenure t ON e.id = t.id
LEFT JOIN mgr_changes m ON e.id = m.employee_id
JOIN dept_perf dp ON e.department_id = dp.department_id
JOIN performance_reviews pr ON pr.employee_id = e.id
WHERE t.years_service >= 5
  AND COALESCE(m.changes, 0) <= 1
  AND pr.performance_score > dp.median_score;
```

**Q345. Find the shortest path (fewest hops) between two products based on a 'frequently bought together' graph, using recursive CTEs.**
```sql
WITH RECURSIVE graph AS (
  SELECT product_a AS start_product, product_b AS current_product,
         ARRAY[product_a, product_b] AS path, 1 AS hops
  FROM product_pairs
  WHERE product_a = 'P100'
  UNION ALL
  SELECT g.start_product, pp.product_b, g.path || pp.product_b, g.hops + 1
  FROM product_pairs pp
  JOIN graph g ON pp.product_a = g.current_product
  WHERE NOT pp.product_b = ANY(g.path) AND g.hops < 5
)
SELECT * FROM graph WHERE current_product = 'P250' ORDER BY hops LIMIT 1;
```

**Q346. Compute a complete customer lifetime value (CLV) forecast combining historical average order value, purchase frequency, and estimated retention.**
```sql
WITH customer_stats AS (
  SELECT customer_id,
         AVG(amount) AS avg_order_value,
         COUNT(*)::NUMERIC
         / NULLIF(EXTRACT(YEAR FROM AGE(MAX(order_date), MIN(order_date))) + 1, 0)
         AS orders_per_year
  FROM orders
  GROUP BY customer_id
)
SELECT customer_id, avg_order_value, orders_per_year,
       ROUND(avg_order_value * orders_per_year * 3, 2) AS estimated_3yr_clv
FROM customer_stats
ORDER BY estimated_3yr_clv DESC;
```

**Q347. Write a single query to reconcile two ledgers (system A and system B) and report unmatched transactions on both sides.**
```sql
SELECT 'missing_in_b' AS discrepancy, a.transaction_id, a.amount
FROM ledger_a a
WHERE NOT EXISTS (SELECT 1 FROM ledger_b b
                  WHERE b.transaction_id = a.transaction_id AND b.amount = a.amount)
UNION ALL
SELECT 'missing_in_a' AS discrepancy, b.transaction_id, b.amount
FROM ledger_b b
WHERE NOT EXISTS (SELECT 1 FROM ledger_a a
                  WHERE a.transaction_id = b.transaction_id AND a.amount = b.amount);
```

**Q348. Design a query that flags potential salary-band inversions across an entire multi-level reporting chain.**
```sql
WITH RECURSIVE chain AS (
  SELECT id, name, manager_id, salary
  FROM employees
  WHERE manager_id IS NULL
  UNION ALL
  SELECT e.id, e.name, e.manager_id, e.salary
  FROM employees e
  JOIN chain c ON e.manager_id = c.id
)
SELECT e.id AS employee_id, e.name AS employee, e.salary AS employee_salary,
       m.id AS manager_id,  m.name AS manager,  m.salary AS manager_salary
FROM employees e
JOIN employees m ON e.manager_id = m.id
WHERE e.salary > m.salary;
```

**Q349. Build a single report combining top product per category, category revenue share, and month-over-month growth.**
```sql
WITH cat_month AS (
  SELECT p.category_id, DATE_TRUNC('month', o.order_date) AS month,
         SUM(oi.quantity * oi.price) AS revenue
  FROM order_items oi
  JOIN orders o   ON oi.order_id = o.order_id
  JOIN products p ON oi.product_id = p.product_id
  GROUP BY p.category_id, DATE_TRUNC('month', o.order_date)
),
growth AS (
  SELECT category_id, month, revenue,
         revenue - LAG(revenue) OVER (PARTITION BY category_id ORDER BY month) AS mom_growth,
         ROUND(100.0 * revenue / SUM(revenue) OVER (PARTITION BY month), 2) AS pct_share
  FROM cat_month
)
SELECT * FROM growth ORDER BY month, category_id;
```

**Q350. Design a single query that detects employees whose salary, title and department changed simultaneously in a way that looks like a data-entry error rather than a real promotion.**
```sql
WITH changes AS (
  SELECT employee_id, change_date,
         salary - LAG(salary) OVER (PARTITION BY employee_id ORDER BY change_date) AS salary_delta,
         title <> LAG(title) OVER (PARTITION BY employee_id ORDER BY change_date) AS title_changed,
         department_id <> LAG(department_id) OVER (PARTITION BY employee_id ORDER BY change_date) AS dept_changed
  FROM employee_change_log
)
SELECT *
FROM changes
WHERE salary_delta < 0 AND title_changed AND dept_changed;
```

---

# SECTION E — QUESTIONS ON CORE TOPICS

These are core-topic interview questions. Answers are in the topic sections above.

## E1. DDL & DML Commands (Page 2)
1. What is the difference between DROP, TRUNCATE and DELETE? 
2. What is the difference between DDL, DML, DCL, TCL and DQL? 
3. How will you add a new column in an existing table? 
4. Can we rollback after a TRUNCATE command? Why or why not? 

## E2. DCL, TCL & Constraints (Page 3)

**DCL**
1. What is GRANT and REVOKE? 
2. How do you give SELECT privilege on a table? — `GRANT SELECT ON Student TO john;`
3. How can you revoke all privileges from a user? — `REVOKE ALL PRIVILEGES ON <object> FROM <user>;`

**TCL**
4. What is the difference between COMMIT and ROLLBACK? 
5. What is SAVEPOINT and how is it used? 
6. Can we COMMIT a partial transaction? *(No — COMMIT commits everything since the transaction began. For partial undo use SAVEPOINT + ROLLBACK TO.)*

**Constraints**
7. What is the difference between PRIMARY KEY and UNIQUE? 
8. When would you use a CHECK constraint? 
9. Can a table have multiple FOREIGN KEYs? *(Yes — one per relationship to a parent table.)*

**General**
10. What is the ACID property? 
11. Why are constraints important in database design? 
12. Give an example of a parent–child relationship in SQL. *(Department (parent) → Student (child) via `dept_id`.)*

**Key takeaway:** DCL secures data, TCL manages transactions, constraints ensure integrity.

## E3. SQL Functions (Page 4)
1. What is the difference between `COUNT(*)` and `COUNT(column)`? *(`COUNT(*)` counts all rows; `COUNT(column)` counts non-NULL values only.)*
2. How does `COUNT(column)` behave with NULL values? *(It skips them.)*
3. What is the difference between `WHERE 'IT'` and `Department = 'IT'`? *(The first is not a valid predicate; a filter must compare a column to a value.)*
4. How does `DATEDIFF()` work? Give an example. *(returns the difference between two dates: `DATEDIFF('2025-05-28','2025-05-01')` → 27.)*
5. How can you get the last 3 characters of a string? *(`RIGHT(name, 3)`, or `SUBSTRING(name, LENGTH(name)-2, 3)`.)*

**Key takeaway:** functions make SQL powerful and expressive — master them to write clean, efficient queries.

## E4. Filtering, Sorting & Clauses (Page 5)
1. What is the difference between WHERE and HAVING? 
2. Explain the use of BETWEEN, IN and LIKE with examples. 
3. How do you handle NULL values in SQL? 
4. Why is ORDER BY applied after the WHERE clause? 

**Key takeaway:** use filtering, sorting and clauses to get the exact results you need — fast and accurate.

## E5. Joins in SQL (Page 6)
1. What is the difference between INNER JOIN and LEFT JOIN? 
2. What is the result of a CROSS JOIN? 
3. When would you use a SELF JOIN? Give an example. 
4. Explain the difference between WHERE and ON in JOINs. 

**Common mistakes / tips:** always specify the join condition using ON; missing ON leads to a CROSS JOIN (a huge result); be careful with duplicate rows (one-to-many); use table aliases for readability.

## E6. GROUP BY, HAVING & CASE (Page 7)
1. What is the difference between WHERE and HAVING? Give an example. 
2. Write a query to find departments with more than 2 employees.
   ```sql
   SELECT Dept, COUNT(*) FROM Employee GROUP BY Dept HAVING COUNT(*) > 2;
   ```
3. Write a query to show employee name, salary and salary level (High/Medium/Low) using CASE WHEN. 
4. Write a query to find the department with the highest average salary.
   ```sql
   SELECT Dept, AVG(Salary) AS avg_sal
   FROM Employee GROUP BY Dept ORDER BY avg_sal DESC LIMIT 1;
   ```

**Best practices:** every non-aggregated column in SELECT must appear in GROUP BY; WHERE filters rows, HAVING filters groups; use meaningful aliases; CASE is powerful inside SELECT, ORDER BY and aggregate expressions.

## E7. Subqueries, CTEs & Set Operators (Page 8)
1. What is a subquery? What are the types of subqueries, with examples? 
2. What is the difference between EXISTS and IN? When would you use each? 
3. What is a CTE? Write a query using a CTE to find the top 3 highest paid employees in each department. 
4. Explain UNION, UNION ALL, INTERSECT and EXCEPT with examples. What is the difference between UNION and UNION ALL? 

**Common mistakes:** mismatched column count in UNION/INTERSECT; using UNION when duplicates are required; forgetting the correlated reference in a correlated subquery (`e2.col = e1.col`); using a subquery in the SELECT list that returns multiple rows; ORDER BY inside a subquery without LIMIT/FETCH (may not work in all DBs); placing ORDER BY before UNION instead of at the end.

## E8. Views, Indexes & Window Functions (Page 9)
1. What is the difference between a VIEW and a TABLE? Give one example. 
2. What is an INDEX? How does it improve query performance? Explain with an example. 
3. Explain the difference between ROW_NUMBER(), RANK() and DENSE_RANK() with an example. 
4. What is the use of LEAD() and LAG() functions? Give one practical example. 

**Best practices:** use indexes on frequently searched, joined or filtered columns; do not over-index (it slows writes); use views to simplify complex or repeated queries and to control data access; window functions are powerful for ranking, running totals and moving averages.

**Key takeaway:** use Views for simplicity, Indexes for speed, and Window Functions for deep analysis.

## E9. Interview Master Sheet (Page 10) — 23 rapid questions with hints

| # | Question | Hint |
|---|----------|------|
| 1 | What is SQL? | Language to communicate with RDBMS |
| 2 | What are different types of SQL commands? | DDL, DML, DCL, TCL, DQL |
| 3 | Difference between DBMS and RDBMS? | Relational, tables, keys, relations |
| 4 | DELETE vs TRUNCATE vs DROP? | Delete: rows \| Truncate: all rows \| Drop: table |
| 5 | WHERE vs HAVING? | WHERE: rows filter \| HAVING: group filter |
| 6 | CHAR vs VARCHAR? | CHAR: fixed length \| VARCHAR: variable length |
| 7 | What is NULL? | Unknown / missing value (not 0 or ' ') |
| 8 | Primary Key vs Foreign Key? | PK: unique & not null \| FK: references another key |
| 9 | What is a JOIN? | Combines rows from two tables |
| 10 | Subquery vs Correlated Subquery? | Independent subquery vs row-dependent |
| 11 | What is a Subquery? | Query inside another query |
| 12 | What is a View? | Virtual table based on a query |
| 13 | What are Window Functions? | OVER(), PARTITION BY, RANK(), SUM() OVER |
| 14 | What is Normalization? | Organising data to reduce redundancy |
| 15 | What is Indexing? | Speeds up search; created on columns |
| 16 | What is the ACID property? | Atomicity, Consistency, Isolation, Durability |
| 17 | What is a CTE? | Common Table Expression (WITH clause) |
| 18 | What is a Transaction? | Unit of work (COMMIT / ROLLBACK) |
| 19 | What is the use of GROUP BY? | Groups rows to apply aggregate functions |
| 20 | What is DISTINCT? | Returns unique rows |
| 21 | What is UNION vs UNION ALL? | UNION: unique \| UNION ALL: keeps duplicates |
| 22 | What is a Constraint? | Rules for data integrity (PK, FK, UNIQUE) |
| 23 | What is a Sequence? | Generates unique numbers |

**Common interview scenarios (write smart queries):**

| Scenario | Approach |
|----------|----------|
| Find the second highest salary | Use `ORDER BY` with `LIMIT`/`OFFSET` |
| Find duplicate rows in a table | `GROUP BY` + `HAVING COUNT(*) > 1` |
| Find running total of salary by dept | `SUM() OVER (PARTITION BY ... ORDER BY ...)` |
| Find Nth highest salary | `LIMIT`/`OFFSET` or `DENSE_RANK()` |
| Delete duplicate rows keeping one | `ROW_NUMBER() OVER (PARTITION BY ...)` |
| Top N salaries in each department | `RANK()` / `DENSE_RANK()` by partition |

**Sample interview tasks:**
1. List all employees with their department name.
2. Find employees whose salary is greater than the average salary in their department.
3. Find the number of employees in each department.
4. Show departments having more than 5 employees.
5. Find the top 3 expensive products in each category.

---

# SECTION F — INTERVIEW STRATEGY & QUICK REVISION

## Interview pro tips

- **Think out loud, explain your steps.** Interviewers score your reasoning, not just the final query.
- **Start with a simple solution, then optimize.** A working query you then improve beats a clever query that doesn't run.
- **Ask clarifying questions if unsure.** "Should ties be included in the top 3?" is a *good* question — it shows you think about edge cases.
- **Handle edge cases:** NULLs, duplicates, empty result sets, ties.
- **Write readable, maintainable queries.** Use aliases and CTEs; format consistently.
- **Test with small data, then scale.**
- **Stay calm, be confident.**

## The five patterns that cover most SQL interviews

If you have limited time, drill these until they are automatic:

1. **Nth highest / Top N per group** — `DENSE_RANK()` or `ROW_NUMBER()` inside a subquery, filtered outside. Know the LIMIT/OFFSET version too, and know why `WHERE rnk = 2` fails without the subquery.
2. **Finding duplicates and deleting them** — `GROUP BY ... HAVING COUNT(*) > 1` to find; `ROW_NUMBER()` keeping `rn = 1` to delete.
3. **Anti-join** — "customers with no orders", "products never sold". `LEFT JOIN ... WHERE right.key IS NULL`, or `NOT EXISTS`.
4. **Self join on a hierarchy** — employees vs managers. Know why you need `LEFT JOIN` to keep the CEO, and the `a.id < b.id` trick for pairs.
5. **Running totals and period-over-period** — `SUM() OVER (PARTITION BY ... ORDER BY ...)` and `LAG()`.

## Concept questions that come up almost every time

- DELETE vs TRUNCATE vs DROP
- WHERE vs HAVING
- INNER vs LEFT JOIN
- UNION vs UNION ALL
- ROW_NUMBER vs RANK vs DENSE_RANK
- Primary Key vs Unique Key
- Clustered vs Non-clustered index
- ACID properties
- Normalization forms
- What indexes cost you (writes, space)

## Common mistakes to avoid

- Using `= NULL` instead of `IS NULL`.
- Forgetting that `NOT IN` returns nothing if the subquery contains a NULL — use `NOT EXISTS`.
- Putting a filter on the right table in the `WHERE` of a `LEFT JOIN`, silently making it an inner join.
- Forgetting the `ON` clause and producing a Cartesian product.
- Trying to filter a window function in `WHERE` instead of wrapping it in a subquery.
- Using `LAST_VALUE` without an explicit frame.
- Non-aggregated columns in `SELECT` that aren't in `GROUP BY`.
- `ORDER BY` inside a `UNION` branch instead of at the end.
- Integer division (`100 / 3` = 33) when you wanted a percentage — use `100.0`.
- Reaching for `DISTINCT` to hide a join fan-out instead of fixing the join.

## Final mantra

**Write → Test → Optimize → Repeat → Excel.**

