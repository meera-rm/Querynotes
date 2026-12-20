---
title: Python Notes — Merged
topic: python
note_kind: study-notes
source_type: my-notes
source_file: studynotes/python-notes-merged.md
---

# Python Notes — Merged

# Part 1 — Python core concepts

## Comments and type conversion

- `#` for single-line comments; triple-quoted strings at the top of a function are **docstrings** (shown by `help()`).
- Conversion: `int("42")`, `float("3.5")`, `str(10)`, `list("abc")`, `bool(0)` → `False`.
- Falsy values: `0`, `0.0`, `""`, `[]`, `{}`, `set()`, `None`. Everything else is truthy.

## Functions

```python
def greet(name, greeting="Hello", *args, **kwargs):
    return f"{greeting}, {name}!"
```

- **Default arguments** are evaluated once — never use a mutable default like `def f(items=[])`; use `None` and create the list inside.
- `*args` collects extra positional arguments into a tuple; `**kwargs` collects extra keyword arguments into a dict.
- `lambda x: x * 2` is a small anonymous function, often used with `sorted(key=...)`, `map`, `filter`.

## Modules and packages

- A **module** is a `.py` file; a **package** is a folder of modules.
- `import math`, `from pathlib import Path`, `import pandas as pd`.
- `if __name__ == "__main__":` runs code only when the file is executed directly, not when imported.

## File handling

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("first line\n")

with open("notes.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```

- Modes: `"r"` read, `"w"` write (overwrites), `"a"` append, `"b"` binary.
- `with` closes the file automatically, even on errors.
- CSV: the `csv` module (`csv.reader`, `csv.DictWriter`), or pandas for real analysis.

## Exceptions

```python
try:
    value = int(user_input)
except ValueError:
    print("Not a number")
else:
    print("Parsed fine")       # runs only if no exception
finally:
    print("Always runs")
```

Custom exceptions subclass `Exception`:

```python
class InvalidAgeError(Exception):
    pass

if age < 0:
    raise InvalidAgeError("age cannot be negative")
```

Catch specific exceptions; a bare `except:` hides bugs.

## Object-oriented Python

```python
class Account:
    bank_name = "Example Bank"          # class attribute (shared)

    def __init__(self, owner, balance=0):
        self.owner = owner               # instance attribute
        self._balance = balance          # "internal" by convention

    def deposit(self, amount):           # instance method
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._balance += amount

    @property
    def balance(self):                   # read-only access
        return self._balance

    @classmethod
    def from_dict(cls, data):            # alternative constructor
        return cls(data["owner"], data.get("balance", 0))

    @staticmethod
    def is_valid_amount(x):              # utility, no self/cls
        return x > 0
```

- **Encapsulation**: Python uses conventions — `_name` means internal, `__name` triggers name mangling.
- **Inheritance and overriding**: `class Savings(Account):` and redefine `deposit`; call the parent with `super().deposit(amount)`.
- **Abstraction**: `from abc import ABC, abstractmethod` defines methods subclasses must implement.
- **Dunder methods**: `__str__`, `__repr__`, `__len__`, `__eq__` customise built-in behaviour.

## Decorators

A decorator wraps a function to add behaviour without changing its code.

```python
import time
from functools import wraps

def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.3f}s")
        return result
    return wrapper

@timed
def slow_sum(n):
    return sum(range(n))
```

Real-world uses: logging, timing, caching (`functools.lru_cache`), access checks, route registration in web frameworks.

## Closures

An inner function that remembers variables from the enclosing function, even after the outer function returns.

```python
def make_multiplier(factor):
    def multiply(x):
        return x * factor
    return multiply

double = make_multiplier(2)
double(5)   # 10
```

## Shallow vs deep copy

```python
import copy
original = [[1, 2], [3, 4]]
shallow = copy.copy(original)     # new outer list, same inner lists
deep = copy.deepcopy(original)    # everything copied
original[0].append(99)
# shallow[0] is now [1, 2, 99]; deep[0] is still [1, 2]
```

Assignment (`b = a`) copies nothing — both names point to the same object.

## Memory management

- Every value is an object; variables are names pointing to objects.
- CPython uses **reference counting**: an object is freed when no references remain.
- A **cyclic garbage collector** cleans up reference cycles (objects pointing to each other).
- Mutable (list, dict, set) vs immutable (int, str, tuple) matters for copying and default arguments.

## Useful standard-library modules

| Module | Use |
| --- | --- |
| `os` | Environment variables (`os.environ`), file system operations |
| `sys` | Command-line args (`sys.argv`), interpreter info, `sys.path` |
| `time` / `datetime` | Timing, sleeping, dates |
| `pathlib` | Object-oriented file paths |
| `re` | Regular expressions |
| `json` | Read/write JSON |
| `collections` | `Counter`, `defaultdict`, `deque`, `namedtuple` |

## Regular expressions

```python
import re
re.search(r"\d+", "order 1043 shipped")     # first match anywhere → "1043"
re.match(r"\d+", "order 1043")              # only at the start → None
re.findall(r"#(\w+)", "#sql and #python")   # ["sql", "python"]
re.sub(r"\s+", " ", "too    many   spaces")  # collapse whitespace
```

Simple validation patterns:
- Email (basic): `r"^[\w.+-]+@[\w-]+\.[\w.]+$"`
- Strong password: at least 8 chars with a digit, lowercase and uppercase — lookaheads: `r"^(?=.*\d)(?=.*[a-z])(?=.*[A-Z]).{8,}$"`

Use raw strings (`r"..."`) so backslashes aren't interpreted by Python first.

## Talking to MySQL

```python
import mysql.connector

conn = mysql.connector.connect(host="localhost", user="app", password=os.environ["DB_PASS"], database="shop")
cur = conn.cursor()
cur.execute("INSERT INTO products (name, price) VALUES (%s, %s)", ("Pen", 1.5))
conn.commit()
cur.execute("SELECT id, name FROM products WHERE price < %s", (5,))
for row in cur.fetchall():
    print(row)
conn.close()
```

Always use placeholders (`%s`) instead of string formatting to avoid SQL injection, and `commit()` after writes.

---

# Part 2 — Python syntax reference

---

# Chapter 1: Introduction to Python

## What is Python?
Python is a popular, high-level, interpreted programming language known for its simplicity and readability. It is used for web development, data science, AI, automation, and more.

## History
| Year | Event |
|---|---|
| 1989 | Created by Guido van Rossum at CWI, Netherlands |
| 1991 | Python 0.9.0 released, with classes and functions |
| 2000 | Python 2.0 released, added list comprehensions and garbage collection |
| 2008 | Python 3.0 released, improved language constructs and better Unicode support |

## Features
- **Easy to learn:** simple, easy-to-understand syntax.
- **Readable:** code is clear and reads like English.
- **Interpreted:** executes code line by line, with no separate compile step.
- **Cross-platform:** runs on Windows, Mac and Linux.
- **Large standard library:** a rich set of modules and functions for many tasks.
- **Dynamically typed:** you don't declare variable types explicitly.
- **Open source:** free, with a large community.

## Advantages and disadvantages
| Advantages | Disadvantages |
|---|---|
| Simple and easy to learn: reads like English | Slower execution: interpretation is slower than compiled languages |
| Extensive libraries for many tasks | Memory consumption: high usage due to dynamic nature |
| Versatile: web, data science, AI | Not ideal for mobile apps |
| Great community support | GIL (Global Interpreter Lock) limits performance in multi-threaded environments |
| Cross-platform | |
| High-level: easy to write and understand | |

## Python vs other languages
Python has simpler, easy-to-learn syntax, is interpreted with dynamic typing, has a large standard library, and has great libraries for AI, data science and web. Other languages (C, C++, Java) offer faster execution, static typing, better mobile development, and more control over memory.

## Applications
- **Web development:** websites and web apps with Django and Flask.
- **Data science:** analysis and visualization with Pandas, NumPy, Matplotlib.
- **AI and ML:** models and algorithms with TensorFlow, Keras, Scikit-learn.
- **Automation:** repetitive tasks, scripting, task scheduling.
- **Game development:** games and graphical apps with Pygame and Panda3D.

---

# Chapter 2: Installation and Setup

## Installing Python
**Windows:**
1. Download the installer from python.org (latest version).
2. Run the downloaded file and follow the setup wizard.
3. Tick **"Add Python to PATH"** during installation.

**Linux:** use the package manager.
```bash
sudo apt-get update            # Debian/Ubuntu
sudo apt-get install python
sudo dnf install python3       # Red Hat/Fedora
```

## Python interpreter
The interpreter is a program that executes Python code. It converts Python scripts into machine-readable code. Running `python` opens an interactive shell with the `>>>` prompt:
```
>>> print("Hello, Python!")
```

## Running Python programs
Programs are run by an interpreter that reads and executes the code. An IDE (Integrated Development Environment) is software that provides tools to write, edit and run Python code. Three popular ones:
- **IDLE:** basic and simple, comes with Python by default.
- **VS Code:** lightweight and customizable, with many extensions for Python.
- **PyCharm:** professional IDE by JetBrains, feature-rich with code suggestions, debugging and more.

## First program
```python
# First Python Program
print("Hello, World!")        # Output: Hello, World!
```
`print()` displays text in the output.

## Comments
Comments are lines that are not executed. They explain the code and make it more readable.
```python
# This is a single-line comment

"""
Triple-quoted strings can be used for
multi-line comments.
"""
```

---

# Chapter 3: Python Basics

## Keywords and identifiers
- **Keywords** are reserved words that cannot be used as identifiers: `if, else, for, while, def, import, class, None ...`. They cover conditionals, loops, function definitions and more.
- **Identifiers** are user-defined names for variables, functions, classes and more.

Naming rules:
- Start with a letter (a-z, A-Z) or an underscore `_`.
- No spaces.
- No special characters (`$ @ % &`).
- Identifiers are case-sensitive.

```python
# Valid
my_variable, count123, data, sum_total
# Invalid
2nd_name, my-var, for*count
```

## Variables
Variables store data values (numbers, strings, lists, etc.) in memory. You don't declare the type, because Python is dynamically typed.
```python
name = "Alice"
age = 25
height = 5.7
```

## Data types overview
A data type classifies the kind of value a variable holds.
```python
x = 10                       # int
y = 3.14                     # float
name = "Alice"               # str
numbers = [1, 2, 3]          # list
point = (3, 4)               # tuple
person = {"name": "Bob", "age": 30}   # dict
```
**[Fix]** The original labels the dict example as a tuple.

## Type casting
Type casting converts a value from one data type to another with built-in functions `int()`, `float()`, `str()`. It is useful when you need to operate between different data types.
```python
original_str = "123"
number = int(original_str)    # 123

age = 25
age_str = str(age)            # "25"

float("3.14")                 # 3.14
```

## Input and output
**`print()`** outputs data to the screen. It can print strings, numbers and more.
```python
print("Hello, Python!")           # Hello, Python!
print("The answer is", 42)        # The answer is 42   (commas separate items)
name = "Alice"
print(f"Hello, {name}!")          # f-string formatting
```

## Indentation
Indentation defines the structure of code. Python uses four spaces to indicate code blocks. It is essential for loops, conditionals and function definitions. Incorrect indentation causes errors.
```python
# Correct
if age >= 18:
    print("Adult")
else:
    print("Minor")

# Incorrect
if age >= 18:
print("Adult")      # IndentationError: expected an indented block
```

---

# Chapter 4: Python Data Types

## Built-in data types
The main numeric types are `int`, `float` and `complex`. There is also a Boolean type.

| Type | Meaning | Example |
|---|---|---|
| `int` | integer values | `a = 10`, `b = -25` |
| `float` | floating-point numbers (decimals) | `c = 3.14`, `d = 0.5` |
| `complex` | complex numbers with a real and imaginary part | `z = 2+3j`, `w = -0.5-1.5j` |
| `bool` | true or false values | `p = True`, `q = False` |
| `str` | a sequence of characters in quotes, stores text | `"Alice"`, `"Hello, World!"` |
| `NoneType` | absence of a value, single value `None` | `x = None` |

---

# Chapter 5: Operators

## Arithmetic operators
They perform basic mathematical operations.

| Operator | Description | Example (x=7, y=5) | Result |
|---|---|---|---|
| `+` | Addition | `x + y` | 12 |
| `-` | Subtraction | `x - y` | 2 |
| `*` | Multiplication | `x * y` | 35 |
| `/` | Division | `x / y` | 1.4 |
| `%` | Modulus (remainder) | `x % y` | 2 |
| `**` | Exponentiation | `x ** y` | 16807 |
| `//` | Floor division | `x // y` | 1 |

## Relational (comparison) operators
They compare two values and return a Boolean (`True` or `False`).

| Operator | Description | Example (x=7, y=5) | Result |
|---|---|---|---|
| `==` | Equal to | `x == y` | False |
| `!=` | Not equal to | `x != y` | True |
| `>` | Greater than | `x > y` | True |
| `<` | Less than | `x < y` | False |
| `>=` | Greater than or equal | `x >= y` | True |
| `<=` | Less than or equal | `x <= y` | False |

**[Fix]** The original prints `False` for `x >= y`, but with x=7, y=5 it is `True`.

## Logical operators
They combine conditional statements.

| Operator | Example (a=5, b=10) | Result |
|---|---|---|
| `and` | `a < 5 and b > 10` | False |
| `or` | `a < 5 or b > 10` | False |
| `not` | `not a == 5` | False |

## Assignment operators
They assign values to variables.

| Operator | Meaning | Example |
|---|---|---|
| `=` | assign | `x = 5` |
| `+=` | add | `x += 3` is `x = x + 3` |
| `-=` | subtract | `x -= 2` |
| `*=` | multiply | `x *= 4` |
| `/=` | divide | `x /= 5` |
| `%=` | modulus | `x %= 2` |
| `**=` | exponent | `x **= 3` |
| `//=` | floor divide | `x //= 3` |

## Bitwise operators
They operate on the bits of integers, bit by bit.

| Operator | Meaning | Example |
|---|---|---|
| `&` | AND | `5 & 3 = 1` |
| `\|` | OR | `5 \| 3 = 7` |
| `^` | XOR | `5 ^ 3 = 6` |
| `~` | NOT | `~5 = -6` |
| `<<` | Left shift | `5 << 1 = 10` |
| `>>` | Right shift | `5 >> 1 = 2` |

## Membership operators
They test whether a value is present in a sequence (list, string, etc.).
- `in`: True if the value is found. `'a' in "apple"` gives True.
- `not in`: True if the value is not found. `'x' not in [1, 2, 3]` gives True.

## Identity operators
They compare the memory location of two objects.
- `is`: True if both variables refer to the same object.
- `is not`: True if they do not refer to the same object.
```python
x = [1, 2, 3]
y = x
x is y            # True
a = [1, 2, 3]
b = [1, 2, 3]
a is not b        # True (equal values, different objects)
```
**[Fix]** The original's identity table has copy-pasted arithmetic rows.

## Operator precedence
Precedence determines the order of operations. Higher precedence is evaluated first. From high to low:
1. `**` exponentiation
2. `* / // %` multiplication, division, floor division, modulus
3. `+ -` addition, subtraction
4. Comparisons and identity (`== != < > <= >= is`), then assignment

Example: `10 - 3*2 // 5` is evaluated as `10 - ((3*2) // 5) = 10 - (6//5) = 10 - 1 = 9`.

---

# Chapter 6: Control Flow

## Conditional statements
They let you make decisions based on conditions.

**`if`** runs a block only when the condition is True.
```python
age = 18
if age >= 18:
    print("You are an adult.")
```

**`if-else`** runs one block if the condition is True and another if it is False.
```python
if age >= 18:
    print("Adult")
else:
    print("Minor")
```

**Nested `if`** is an `if` inside another `if`, to check multiple conditions.
```python
num = 15
if num > 10:
    print("Value is greater than 10.")
    if num > 5:
        print("Value is also greater than 5.")
else:
    print("Value is 5 or less.")
```
(`elif` is standard Python for chaining conditions: `if ... elif ... else`.)

## Loops
**`for` loop** iterates over a sequence (list, tuple, string).
```python
for i in range(5):        # 0, 1, 2, 3, 4
    print(i)
```

**`while` loop** executes a block while the condition remains True.
```python
count = 0
while count < 3:
    print(count)          # 0 1 2
    count += 1
```

**Nested loops** are a loop inside another loop.

## Loop control statements
- **`break`** terminates the loop early.
- **`continue`** skips the rest of the current iteration and goes to the next.
- **`pass`** is a placeholder for code to be added later. It does nothing.

```python
for i in range(5):
    if i == 3:
        break
    print(i)              # 0 1 2

for i in range(5):
    if i == 3:
        continue
    print(i)              # 0 1 2 4

for i in range(5):
    if i == 3:
        pass              # does nothing, loop carries on
    print(i)              # 0 1 2 3 4
```

---

# Chapter 7: Strings

## Creation
A string is a sequence of characters enclosed in quotes. Single, double or triple quotes work. Triple quotes allow multi-line strings.
```python
name = "Alice"
greeting = 'Hello, World!'
text = """This is
multi-line"""
```

## Indexing and slicing
Strings are indexed from 0. Negative indices count from the end.
```python
text = "Python"
text[0]       # 'P'       first character
text[-1]      # 'n'       last character
text[0:2]     # 'Py'      index 0 up to 2 (exclusive)
text[1:]      # 'ython'   from index 1 to the end
text[-3:]     # 'hon'     last three characters
text[::2]     # 'Pto'     whole string with step 2
```
**[Fix]** The original's `text[:2]` row describes "step 2". That is `text[::2]`.

## String methods
Built-in functions that manipulate string data: change case, remove whitespace, replace parts.
```python
"hello world".upper()            # "HELLO WORLD"
"Hello World".lower()            # "hello world"
"  python  ".strip()             # "python"
"bananas".replace("ban", "man")  # "mananas"
```

## String formatting
Formatting builds strings by inserting variables into templates.
```python
name = "Alice"; age = 25

# format() method
"My name is {} and I am {} years old.".format(name, age)

# f-string
f"My name is {name} and I am {age} years old."
# Output: My name is Alice and I am 25 years old.
```

## Escape characters
Special characters that start with a backslash `\`.

| Character | Description |
|---|---|
| `\n` | new line |
| `\t` | tab |
| `\'` | single quote |
| `\"` | double quote |

```python
text = "Hello,\nThis is a new line."
print(text)
# Hello,
# This is a new line.
```

## String functions
Built-in functions that operate on string data.
```python
amt = "Simple123"
length = len(amt)       # 9
```

## Immutability
Strings are immutable: they cannot be changed after creation. To modify one, create a new string.
```python
greeting = "Hello"
greeting[0] = "J"       # TypeError
greeting = "J" + greeting[1:]   # "Jello" (new string)
```
**[Fix]** The original shows "Jello" as the output of the failing line. The assignment raises an error.

---

# Chapter 8: Lists

## Creating lists
Lists are created with square brackets `[]` and can store items of any data type.
```python
numbers = [1, 2, 3, 4, 5]
mixed_list = ["Python", 42, 3.14, True]     # str, int, float, bool
fruits = ["apple", "banana", "cherry"]
```

## Indexing and slicing
Lists use zero-based indexing. Slicing accesses a range. Negative indices start at -1 for the last element. `list[start:stop]` stops at the index before `stop`.
```python
colors = ["red", "green", "blue", "yellow", "purple"]
colors[0]       # "red"
colors[1:4]     # ["green", "blue", "yellow"]
colors[-1]      # "purple"
```

## List methods
```python
fruits = ["apple", "banana"]
fruits.append("cherry")     # add to end -> ["apple", "banana", "cherry"]

fruits = ["apple", "orange", "banana", "cherry"]
fruits.remove("orange")     # remove by value -> ["apple", "banana", "cherry"]

fruits = ["apple", "banana", "cherry"]
fruits.index("banana")      # 1  (position of a value)
```

## Nested lists
Lists can contain other lists (lists within lists).
```python
matrix = [[1, 2, 3], [4, 5, 6]]
matrix[1]       # [4, 5, 6]
matrix[1][2]    # 6
```

## List comprehension
A concise way to create lists, useful for transforming or filtering elements.
```python
squares = [x**2 for x in range(5)]                 # [0, 1, 4, 9, 16]
evens = [x for x in range(10) if x % 2 == 0]       # [0, 2, 4, 6, 8]
```

## List vs array
| Aspect | List | Array (NumPy) |
|---|---|---|
| Availability | Implemented in Python natively | Requires the NumPy package |
| Data types | Flexible, can store different types | Fixed data type for all elements |
| Use | General-purpose | Efficient for numerical operations |

```python
import numpy as np
a = np.array([1, 2, 3, 4, 5])
print(a)       # [1 2 3 4 5]
```

---

# Chapter 9: Tuples

## Creating tuples
Tuples are ordered, **immutable** collections, created with parentheses.
```python
numbers = (1, 2, 3, 4, 5)
single_element = (42,)       # a comma is required for a single-element tuple
```
**[Fix]** The original's first tuple example is an invalid list comprehension.

## Tuple operations
Tuples support indexing and slicing like lists, and can be combined. They are immutable, so they cannot be changed after creation. They can be used as dictionary keys (lists can't).

## Tuple methods
Tuples have only two methods, used to gather information.

| Method | Description |
|---|---|
| `count()` | returns the number of occurrences of a value |
| `index()` | returns the index of the first occurrence of a value |

```python
numbers = (1, 2, 3, 3, 2, 4, 2)
numbers.count(2)         # 3

numbers = (10, 20, 30, 40, 50)
numbers.index(40)        # 3
```

## Packing and unpacking
```python
packed = 1, 2, 3, 4, 5          # packing -> (1, 2, 3, 4, 5)
a, b, c, d, e = packed          # unpacking
first, *rest = (1, 2, 3, 4, 5)  # first = 1, rest = [2, 3, 4, 5]  (*rest collects the remainder)
```

## Tuple vs list
| Feature | Tuple | List |
|---|---|---|
| Definition | `tuple1 = (1, 2, 3)` | `list1 = [1, 2, 3]` |
| Mutability | Immutable | Mutable |
| Methods | `count()`, `index()` | `append()`, `extend()`, `pop()` |
| Usage | Generally for fixed or read-only collections | Dynamic collections |

```python
tuple1 = (1, 2, 3)
tuple1.append(4)      # AttributeError: 'tuple' object has no attribute 'append'

list1 = [1, 2, 3]
list1.append(4)       # [1, 2, 3, 4]
```

---

# Chapter 10: Sets

## Creating sets
A set is a collection of **unique, unordered** elements. Create with `set()` or curly braces `{}`.
```python
set1 = set([1, 2, 3, 4])    # using set()
set2 = {5, 6, 7, 8}         # using braces
```

## Properties
- Elements are unordered. Duplicates are not allowed.
- Sets are mutable: you can add or remove elements.
- `len()` gives the number of elements: `len(set2)` is 4.

## Methods
- `add(x)` adds element `x`.
- `remove(x)` removes `x`. Raises `KeyError` if not found.
- `union(set2)` returns a new set with elements from both.
- `intersection(set2)` returns a new set with elements common to both.

## Set operations
```python
set1 = {1, 2, 3, 4}
set2 = {3, 4, 5, 6}

set1 | set2      # union: all unique elements       -> {1, 2, 3, 4, 5, 6}
set1 & set2      # intersection: common elements    -> {3, 4}
set1 - set2      # difference: in set1, not set2    -> {1, 2}
```

## Frozenset
An immutable version of a set. It acts like a set but cannot be modified.
```python
fs = frozenset([1, 2, 3, 4])
```

---

# Chapter 11: Dictionaries

## What is a dictionary?
A collection of **key-value pairs** that is mutable. It is defined with curly braces `{}`, with keys and values separated by colons and pairs separated by commas.

## Creating and accessing
```python
my_dict = {
    "name": "Alice",
    "age": 25,
    "city": "New York"
}
student_scores = {"Math": 85, "English": 92, "History": 78}

print(my_dict["name"])              # Alice
print(student_scores["Math"])       # 85
```

## Methods: keys, values, items
```python
student = {"name": "Alice", "age": 25, "city": "New York"}

student.keys()     # dict_keys(['name', 'age', 'city'])        all keys
student.values()   # dict_values(['Alice', 25, 'New York'])    all values
student.items()    # dict_items([('name','Alice'), ('age',25), ('city','New York')])   key-value tuples
```

## Nested dictionaries
Dictionaries within dictionaries, useful for complex data hierarchies.
```python
classrooms = {
    "class1": {
        "teacher": "Mr. Smith",
        "students": ["Alice", "Bob", "Charlie"]
    },
    "class2": {
        "teacher": "Ms. Johnson",
        "students": ["David", "Eva", "Frank"]
    }
}
print(classrooms["class1"]["teacher"])               # Mr. Smith
classrooms["class2"]["students"].append("Grace")     # update nested list
```

## Dictionary comprehension
Creates dictionaries concisely by iterating over an iterable and applying an expression.
```python
squares = {x: x**2 for x in range(1, 6)}
# {1: 1, 2: 4, 3: 9, 4: 16, 5: 25}

# Conditional dictionary comprehension
evens = {x: x**2 for x in range(1, 11) if x % 2 == 0}
# {2: 4, 4: 16, 6: 36, 8: 64, 10: 100}
```

---

# Chapter 12: Functions

## What is a function?
A reusable block of code that performs a specific task. Functions break a program into smaller, manageable, reusable parts.

## Defining and calling
Use `def`, the function name, parentheses, and a colon.
```python
def greet():
    print("Hello, world!")

greet()                   # Hello, world!

def add(a, b):
    return a + b

result = add(5, 7)
print(result)             # 12
```

## Function arguments
**Positional:** arguments are matched by their position in the call.
```python
def greet(name, age):
    print(f"Hello {name}, you are {age} years old.")
greet("Alice", 25)        # Hello Alice, you are 25 years old.
```

**Keyword:** arguments are passed by name, in any order.
```python
greet(age=30, name="Bob")  # Hello Bob, you are 30 years old.
```

**Default:** a parameter has a fallback value if none is passed.
```python
def greet(name, age=20):
    print(f"Hello {name}, you are {age} years old.")
greet("Charlie")           # Hello Charlie, you are 20 years old.
greet("Dana", 35)          # Hello Dana, you are 35 years old.
```

**Variable-length:**
- `*args`: lets a function accept an arbitrary number of non-keyword (positional) arguments.
- `**kwargs`: lets a function accept an arbitrary number of keyword arguments.
```python
def greet(*names):
    for name in names:
        print(f"Hello {name}")
greet("Alice", "Bob", "Charlie")

def describe(**kwargs):
    for key, value in kwargs.items():
        print(f"{key}: {value}")
describe(name="Alice", age=25, city="New York")
# name: Alice / age: 25 / city: New York
```

## Return statement
`return` exits the function and sends a value back to the caller. A function can return multiple values, packed as a tuple.
```python
def add(a, b):
    return a + b
result = add(3, 5)         # 8

def get_stats(numbers):
    return len(numbers), sum(numbers), min(numbers)

length, total, minimum = get_stats([4, 8, 6, 2])
# length: 4, total: 20, minimum: 2
```

## Lambda functions
Small, anonymous, single-line functions defined with the `lambda` keyword. They have no name and are used for short, simple operations.
```python
add = lambda a, b: a + b
add(3, 5)                  # 8

numbers = [1, 2, 3, 4, 5]
squared = list(map(lambda x: x**2, numbers))   # [1, 4, 9, 16, 25]
```

## Recursion
A function calling itself to solve a problem. Each call addresses a smaller subproblem, converging on a **base case**, the condition that stops the recursion.
```python
def factorial(n):
    if n == 0:             # base case
        return 1
    else:
        return n * factorial(n - 1)

factorial(5)               # 120
```

## Docstrings
Triple-quoted strings that document a function, method or class. They explain what it does. Use triple double quotes for multi-line docstrings.
```python
def greet(name):
    """This function greets a person by name."""
    return f"Hello {name}!"

print(greet.__doc__)       # This function greets a person by name.
```

---

# Chapter 13: Modules and Packages

## What is a module?
A file containing Python code (functions, variables, classes). Modules organize code and allow reuse.

## Importing
```python
import math                     # import the entire module
from math import sqrt, pi       # import only specific names
import random as rnd            # import with an alias

print(math.sqrt(16))            # 4.0
print(sqrt(25))                 # 5.0
print(rnd.randint(1, 10))       # random integer between 1 and 10
```

## Built-in modules
Python ships with many modules that extend its functionality (`math`, `random`, `os`, `sys`, `datetime`, `re`, etc.).

## User-defined modules
Write Python code and save it as a `.py` file.
```python
# greetings.py
def hello(name):
    print(f"Hello, {name}!")
```
```python
import greetings
greetings.hello("Alice")        # Hello, Alice!
```

## Packages
A package is a collection of modules in a directory that includes a special `__init__.py` file.
```
mypackage/
├── __init__.py
├── module1.py
└── module2.py
```
```python
import mypackage.module1
mypackage.module1.hello()
```

## `__name__ == "__main__"`
`__name__` is set to `"__main__"` when the file is executed directly, not imported. This lets a module run code only when run as a script.
```python
# mymodule.py
def main():
    print("This is the main function.")

if __name__ == "__main__":
    main()
```

---

# Chapter 14: File Handling

## Overview
Reading from and writing to files. File types:

| Type | Description |
|---|---|
| Text files (`.txt`) | plain text data |
| Binary files (`.bin`, `.dat`) | binary data (images, videos, executables) |

## Opening and closing
```python
file = open("example.txt", "r")    # open in read mode
content = file.read()              # read the content
file.close()                       # close the file
```

## File modes
| Mode | Meaning |
|---|---|
| `r` | Read (default) |
| `w` | Write. Creates the file if missing, **truncates** it if it exists |
| `a` | Append, writes at the end |
| `x` | Create new file, fails if it exists |
| `r+` | Read and write |
| `w+` | Write and read (truncates) |
| `b` | Binary mode (combine, e.g. `rb`) |

## Reading and writing
```python
# Reading
with open("file.txt", "r") as file:
    content = file.read()
    print(content)

# Writing
with open("file.txt", "w") as file:
    file.write("Hello, World!\n")
```

## The `with` statement
Used for resource management. It ensures a resource (like a file) is properly closed after its block, even if an error occurs.
```python
with open("file.txt", "r") as file:
    content = file.read()
    print(content)
```

## CSV and text files
```python
# Reading a CSV (csv module)
import csv
with open("data.csv", "r") as file:
    reader = csv.reader(file)
    for row in reader:
        print(row)            # each row as a list

# Writing a text file line by line
lines = ["First line", "Second line", "Third line"]
with open("file.txt", "w") as file:
    for line in lines:
        file.write(line + "\n")
```

---

# Chapter 15: Exception Handling

## Errors vs exceptions
- **Errors** are problems that make a program stop unexpectedly.
- **Exceptions** are events that can be detected and handled by the program.

## Types of errors
- **Syntax errors:** mistakes in the code itself, found before it runs.
- **Runtime errors:** occur during execution.
```python
x = 5
y = 0
print(x / y)          # ZeroDivisionError (runtime error)
```

## try-except
Catches and handles exceptions.
```python
try:
    x = 5 / 0
except ZeroDivisionError:
    print("Cannot divide by zero.")

# Handling a specific exception type
try:
    num = int(input("Enter a number: "))
    print("You entered:", num)
except ValueError:
    print("Invalid input. Please enter a number.")
```

## else
Runs if **no exception** was raised in the `try` block.
```python
try:
    result = 10 / 2
except ZeroDivisionError:
    print("Cannot divide by zero.")
else:
    print("Division successful:", result)     # 5.0
```

## finally
Runs **regardless** of whether an exception occurred. Typically used for cleanup.
```python
try:
    file = open("example.txt", "r")
    content = file.read()
except FileNotFoundError:
    print("File not found.")
finally:
    print("File closed")
```

## Custom exceptions
Define your own by creating a class that inherits from `Exception`.
```python
class MyCustomError(Exception):
    pass

def check_value(x):
    if x < 0:
        raise MyCustomError("Value cannot be negative")

try:
    check_value(-5)
except MyCustomError as e:
    print(e)            # Value cannot be negative
```

---

# Chapter 16: Object-Oriented Programming

## Class and object
OOP is a paradigm based on **objects** that contain data and functions. A **class** is the blueprint. An **object** is an instance of a class.
```python
class Car:
    def __init__(self, brand, model):
        self.brand = brand
        self.model = model

car1 = Car("Toyota", "Corolla")     # creating an object
```
- A class is defined with the `class` keyword.
- `__init__` is the constructor and initializes the object's attributes.
- An object is created by calling the class name with arguments.

## Constructor (`__init__`)
A special method that is called automatically when a new object is created. It initializes the object's attributes. `self` refers to the instance being created and is used to access its attributes and methods.
```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

dog1 = Dog("Buddy", 3)
dog2 = Dog("Max", 5)
```

## Instance variables and methods
Tied to a specific instance. They operate on the instance and access its unique data.
```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def bark(self):
        print(f"{self.name} barks!")

my_dog = Dog("Buddy", 3)
my_dog.bark()            # Buddy barks!
```

## Static and class methods
Bound to the class, not the instance.
```python
# Static method: no self or cls, a utility function
class MathUtils:
    @staticmethod
    def add(x, y):
        return x + y

MathUtils.add(5, 7)      # 12

# Class method: receives the class (cls), can modify class variables
class Dog:
    species = "Canine"

    @classmethod
    def set_species(cls, species):
        cls.species = species

Dog.set_species("Wolf")
print(Dog.species)       # Wolf
```

## Encapsulation
Restricts direct access to an object's data, promoting controlled access and data hiding. A double underscore marks an attribute as private.
```python
class BankAccount:
    def __init__(self, balance=0):
        self.__balance = balance

    def deposit(self, amount):
        self.__balance += amount

    def get_balance(self):
        return self.__balance

account = BankAccount(1000)
account.deposit(500)
print(account.get_balance())     # 1500
```

## Inheritance
A child class inherits attributes and methods from a parent class. It allows code reuse and extension.
```python
class Animal:
    def __init__(self, name):
        self.name = name
    def make_sound(self):
        print(f"{self.name} makes a sound.")

class Dog(Animal):
    def make_sound(self):
        print(f"{self.name} barks!")

my_dog = Dog("Buddy")
my_dog.make_sound()      # Buddy barks!
```

## Abstraction
Hides details and shows only essential features. It provides a template for other classes.
```python
from abc import ABC, abstractmethod

class Animal(ABC):
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def make_sound(self):
        pass

class Dog(Animal):
    def make_sound(self):
        print("Woof")
```
`@abstractmethod` marks a method that child classes must implement.

## Method overriding
A child class provides its own implementation of a method already defined in the parent.
```python
class Animal:
    def make_sound(self):
        print("Animal makes a sound.")

class Dog(Animal):
    def make_sound(self):
        print("Dog barks.")

Dog().make_sound()       # Dog barks.
```

---

# Chapter 17: Advanced Python Concepts

## Iterators
Objects that let you traverse all elements in a collection. An iterator implements two special methods:
- `__iter__()` returns the iterator object itself.
- `__next__()` returns the next value, or raises `StopIteration` when none are left.
```python
numbers = [1, 2, 3]
my_iter = iter(numbers)      # create an iterator
print(next(my_iter))         # 1
print(next(my_iter))         # 2
print(next(my_iter))         # 3
```
`iter()` creates an iterator from a collection. `next()` retrieves the next item or raises `StopIteration`.

## Generators
A simple way to create iterators using functions. They generate values on the fly without storing them in memory. They use `yield`.
```python
def square_numbers(n):
    for i in range(n):
        yield i * i

gen = square_numbers(3)
print(next(gen))     # 0
print(next(gen))     # 1
print(next(gen))     # 4
```
- `yield` is used instead of `return` to produce values over time.
- When `yield` runs, the function's state is saved and the value returned.
- The next value is produced when `next()` is called.
- Generators are memory efficient for large data sets.

## Decorators
Functions that modify the behavior of another function, often to add functionality to existing functions. The `@` syntax applies one.
```python
def my_decorator(func):
    def wrapper():
        print("Something is happening before the function is called.")
        func()
        print("Something is happening after the function is called.")
    return wrapper

@my_decorator
def say_hello():
    print("Hello")

say_hello()
```

## Closures
An inner function that remembers and can access variables from an enclosing function, even after the outer function has finished.
```python
def outer_func(msg):
    def inner_func():
        print(msg)
    return inner_func

greet = outer_func("Hello!")
greet()                      # Hello!
```

## Shallow copy vs deep copy
- A **shallow copy** creates a new object but inserts references to the objects found in the original.
- A **deep copy** creates a new object and recursively copies nested objects.
```python
import copy
original = [1, [2, 3], 4]
shallow_copied = copy.copy(original)
deep_copied = copy.deepcopy(original)

original[1][0] = "changed"
# shallow_copied[1][0] is also "changed" (shares nested objects)
# deep_copied stays [1, [2, 3], 4]
```

## Memory management
Python allocates and deallocates memory efficiently so programs run smoothly. It uses **reference counting**: memory isn't freed until all references are deleted.
```python
data = [1, 2, 3]
ref = data           # ref points to the same list
del data
print(ref)           # [1, 2, 3], still works
```

## Garbage collection
Python automatically reclaims memory by disposing of objects no longer in use.
```python
import gc

class MyClass:
    def __del__(self):
        print("Object deleted")

obj = MyClass()
del obj              # Object deleted
gc.collect()         # force garbage collection
```

---

# Chapter 18: Core Libraries

## math
Mathematical functions.
```python
import math
math.sqrt(16)                      # 4.0     square root
math.factorial(5)                  # 120     factorial
math.pi                            # 3.14159265358979...
math.sin(math.radians(90))         # 1.0     sine takes radians; radians() converts from degrees
```

## random
Random numbers and selections.
```python
import random
random.randint(1, 10)                  # random integer 1..10 inclusive
random.choice(["red", "blue", "green"])  # random item from a list
random.random()                        # random float between 0 and 1
random.sample(range(1, 50), 5)         # 5 unique random numbers between 1 and 49
```

## datetime
Dates and times.
```python
from datetime import datetime, timedelta
now = datetime.now()                          # current date and time
now.strftime("%Y-%m-%d %H:%M:%S")             # formatted string
future_date = now + timedelta(days=5)         # date 5 days from now
```
`strftime()` formats a date as a string. `timedelta` is a duration that can be added to or subtracted from a date.

## os
Interacts with the operating system.
```python
import os
print(os.getcwd())        # current working directory
os.chdir("..")            # change to parent directory
os.mkdir("new_folder")    # create a folder
```

## sys
Access to variables and functions related to the Python interpreter.
```python
import sys
print(sys.version)        # Python version
print(sys.argv)           # command-line arguments, e.g. ['script.py']
```

## time
Time-related functions.
```python
import time
print(time.time())        # current time in seconds since the epoch
time.sleep(2)             # pause for 2 seconds
```

## re
Support for regular expressions (see Chapter 19).
```python
import re
pattern = r"\bhello\b"                  # match "hello" as a whole word
text = "hello world, hello python"
re.findall(pattern, text)               # ['hello', 'hello']
```

---

# Chapter 19: Regular Expressions

## Pattern matching
The `re` module works with regular expressions.
```python
import re
text = "The rain in Spain"
match = re.search(r"rain", text)
if match:
    print("Found:", match.group())      # Found: rain
```
- `re.search(pattern, string)` finds the first occurrence anywhere. Returns a match object or `None`.
- `re.match(pattern, string)` matches only at the **start** of the string.
- `re.findall(pattern, string)` returns a list of all non-overlapping matches.
- `re.sub(pattern, repl, string)` replaces matches with `repl`.

## Meta characters
Special characters with a unique meaning in regex.

| Character | Description | Example |
|---|---|---|
| `.` | any character except newline | `r"a.c"` matches "abc", "a1c" |
| `^` | start of a string | `r"^hello"` matches "hello world" |
| `$` | end of a string | `r"world$"` matches "hello world" |
| `[ ]` | character class, any one enclosed character | `r"[A-Za-z]"` matches "c" or "D" |
| `\|` | OR | `r"cat\|dog"` matches "I have a cat" or "I have a dog" |
| `*` | zero or more of the preceding | `r"cat*"` matches "ca", "cat", "catt" |
| `+` | one or more of the preceding | `r"cat+"` matches "cat", "catt" |
| `?` | zero or one of the preceding | `r"colou?r"` matches "color" and "colour" |
| `{n}` | exactly n repetitions | `r"\d{3}"` matches "123" |

**[Fix]** The original describes `*` as "zero or more" and `?` as "one or more". The correct meaning of `?` is zero or one.

## Regex functions: search, match, findall
```python
import re
re.search(r"\d+", "123abc456").group()    # '123'   first match anywhere
re.match(r"\d+", "123abc").group()        # '123'   must match at the start
re.findall(r"\d+", "123abc456")           # ['123', '456']
```

## Email and password validation
Regex can validate email addresses and passwords against defined rules.
```python
import re
def validate_email(email):
    pattern = r"^\S+@\S+\.\S+$"
    return re.match(pattern, email) is not None
```
(The notes mention a `validate_password` for password complexity but the code is not legible in the scan.)

---

# Chapter 20: Python with Databases

## Introduction
Databases manage and organize large amounts of data efficiently. They let you store, retrieve and manipulate data.
- **Table:** stores data in rows and columns, like a spreadsheet.
- **Query:** a request to retrieve specific data.
- **CRUD:** Create, Read, Update, Delete, the basic data operations.

## SQLite with Python
SQLite is a lightweight, embedded database library included with Python, ideal for small to medium applications.
```python
import sqlite3
conn = sqlite3.connect("example.db")    # creates example.db if it doesn't exist
cursor = conn.cursor()                  # cursor object executes SQL commands

cursor.execute("""
    CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        name TEXT,
        age INTEGER
    )
""")
```
- `id INTEGER PRIMARY KEY`: integer column that uniquely identifies each row.
- `name TEXT`: text column.
- `age INTEGER`: integer column.

## MySQL with Python
MySQL is a popular relational database.
```python
import mysql.connector
conn = mysql.connector.connect(
    host="localhost",
    user="yourusername",
    password="yourpassword"
)
if conn.is_connected():
    print("Connected to MySQL")
```

## CRUD operations
```python
cursor = conn.cursor()

# Create
cursor.execute("INSERT INTO users (name, age) VALUES (%s, %s)", ("John", 25))
conn.commit()                       # commit saves the transaction

# Read
cursor.execute("SELECT * FROM users")
rows = cursor.fetchall()            # fetch all result rows

# Update
cursor.execute("UPDATE users SET age = %s WHERE name = %s", (26, "John"))
conn.commit()

# Delete
cursor.execute("DELETE FROM users WHERE name = %s", ("John",))
conn.commit()
```
Always use `%s` placeholders with a values tuple, not string concatenation. `commit()` is needed after changes to save them.

---

# Chapter 21: Python for Automation

Automation means using Python to perform repetitive tasks automatically, saving time and reducing effort.

## File automation
Manage files and folders without manual work. Use cases: organizing downloads, creating backups, cleaning unused files.
```python
import shutil, os
source_file = "example.txt"
destination_folder = "/path/to/destination/"
shutil.move(source_file, os.path.join(destination_folder, "example.txt"))
```

## Web automation (Selenium basics)
Interacting with websites automatically through code. Selenium can open a browser, visit sites, click buttons and links, fill forms, and scrape basic information.

Workflow: open the browser with WebDriver, load a URL, locate elements (buttons, inputs), then perform actions like click or type.
```python
from selenium import webdriver
from selenium.webdriver.common.by import By

driver = webdriver.Chrome()
driver.get("https://example.com")
button = driver.find_element(By.ID, "submit-button")
button.click()
```

## Email automation
Send reports, newsletters and updates, or notify when tasks finish.
```python
import smtplib
from email.mime.text import MIMEText

msg = MIMEText("Hello, this is a test email.")
msg["Subject"] = "Test Email"
msg["From"] = "myemail@example.com"
msg["To"] = "recipient@example.com"

server = smtplib.SMTP("smtp.example.com", 587)
server.starttls()
server.login("myemail@example.com", "password")
server.send_message(msg)
```

## Task scheduling
Run scripts automatically at scheduled times, using the `schedule` library.
```python
import schedule, time

def my_task():
    print("Task is running...")

schedule.every().day.at("08:00").do(my_task)   # every day at 8:00 AM

while True:
    schedule.run_pending()
    time.sleep(60)                              # wait one minute
```

---

# Chapter 22: Python for Data Science (Basics)

Python is popular for data science because its libraries make analysis and manipulation easy.

## NumPy
Numerical Python: a library for numerical computation, supporting large multi-dimensional arrays and matrices. Uses: efficient array operations, mathematical functions, random number generation.
```python
import numpy as np
arr = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
print(arr)
```

## Pandas
A library for data manipulation and analysis, built on NumPy. It works with structured data such as tables (**DataFrames**).
```python
import pandas as pd
data = {
    "Name": ["Alice", "Bob", "Carol"],
    "Age": [25, 30, 35],
    "Salary": [50000, 60000, 65000]
}
df = pd.DataFrame(data)
print(df)
```
Common manipulations: sorting and filtering (e.g. Age > 25).

## Matplotlib
Creates static graphs and visualizations: line plots, scatter plots, histograms.
```python
import matplotlib.pyplot as plt
import numpy as np

x = np.linspace(0, 10, 100)
y = np.sin(x)
plt.plot(x, y, label="sin(x)")
plt.title("Sine Wave")
plt.xlabel("X-axis")
plt.ylabel("Y-axis")
plt.legend()
plt.show()
```

## Seaborn
Built on Matplotlib, for more attractive and informative statistical visualizations. It makes beautiful charts easily.
```python
import seaborn as sns
import matplotlib.pyplot as plt

df = sns.load_dataset("iris")
sns.barplot(x="species", y="sepal_length", hue="species", data=df)
plt.show()
```

## Data analysis basics
1. **Collect data:** gather relevant data.
2. **Clean data:** handle missing values, remove duplicates.
3. **Analyze data:** calculate statistics, identify trends.

---

# Chapter 23: Python for Web Development

## Flask (basics)
A lightweight web framework, easy to learn, for creating simple web applications.
- Uses: simple websites, building APIs, prototyping ideas quickly.
- Features: simple and easy setup, built-in development server, extensive documentation.
- Flow: the user requests a page, the Flask server handles it and returns a web page to the browser.

## Django (introduction)
A high-level web framework for building robust, scalable web applications.

| | Flask | Django |
|---|---|---|
| Type | Lightweight | Full framework |
| Use case | Small, simple web apps | Large, robust apps |
| Features | Quick setup, flexible | Built-in admin panel, ORM, URL handling, authentication |

- Django uses an **ORM** for database operations.
- It includes a built-in admin panel and handles URLs and authentication.
```bash
pip install django
django-admin startproject mywebsite
```

## REST APIs
Representational State Transfer APIs let client applications and servers communicate using HTTP methods.
- Use requests and responses over HTTP.
- Support CRUD operations (GET, POST, PUT, DELETE).
- The common data format is **JSON**.
```python
import requests
response = requests.get("https://api.example.com/users/1")
data = response.json()
print(data)
```

## JSON handling
JSON (JavaScript Object Notation) is a lightweight data format for exchanging data between client and server, commonly used with REST APIs.
```python
import json

json_str = '{"name": "Alice", "age": 25, "email": "alice@example.com"}'
data = json.loads(json_str)          # JSON string -> dictionary
print(data["email"])                 # access a value
json.dumps(data)                     # dictionary -> JSON string
```
- `json.loads()` parses a JSON string to a dictionary.
- `json.dumps()` converts a dictionary to a JSON string.

---

# Chapter 24: Python Testing

## Unit testing
Testing individual units of code (like functions) to check they work as expected. It catches errors early and maintains code quality.

## unittest module
A built-in module for creating and running unit tests. Key features: basic testing framework, built-in assertion methods, generates test reports.
```python
import unittest

def add(a, b):
    return a + b

class TestMath(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(add(2, 3), 5)      # checks 2+3 equals 5

if __name__ == "__main__":
    unittest.main()
```
Run the tests:
```bash
python -m unittest
```
Output: `Ran 1 test in 0.001s ... OK`

## Assertion methods
| Method | Asserts |
|---|---|
| `assertEqual(a, b)` | `a == b` |
| `assertNotEqual(a, b)` | `a != b` |
| `assertTrue(x)` | `x` is True |
| `assertFalse(x)` | `x` is False |

## Assertions (`assert`)
A built-in check that a condition is True during execution. If False, `AssertionError` is raised and the program stops. Used for debugging and verifying assumptions, and helps catch bugs early.
```python
x = 5
assert x % 2 == 0, "x should be even"
# AssertionError: x should be even
print("x is even")          # not reached
```

## Test cases
Sets of conditions used to check whether a program works correctly. Automated tests in Python often use `unittest`: write a test class, call the function, assert the result, run the tests.

---

# Chapter 25: Interview Preparation

## Time complexity
Measures how long an algorithm takes to run as a function of input size.

| Class | Name | Example |
|---|---|---|
| O(1) | Constant | `arr[0]` |
| O(log n) | Logarithmic | Binary search |
| O(n) | Linear | Finding the max element in an array |
| O(n²) | Quadratic | Bubble sort |
| O(2ⁿ) | Exponential | Naive Fibonacci |

## Space complexity
Measures how much memory an algorithm uses as a function of input size. It shows how much extra space a program needs.

## OOP interview questions
- What is Object-Oriented Programming?
- Explain the four pillars of OOP: encapsulation, inheritance, polymorphism, abstraction.
- What is a class? What is an object? What is a constructor?
- What is inheritance? How does polymorphism work?
- What is method overloading and method overriding?
- What is the difference between an abstract class and an interface?

## Common Python interview questions
- What are Python's built-in data types?
- What is a list? Explain list comprehension.
- What is a tuple? How is it different from a list?
- What are dictionaries? How do they work?
- What are `*args` and `**kwargs`?
- What is a lambda function?
- How does exception handling work in Python?
- What are decorators? How are they used?
- How do you manage memory in Python?
- What is the Global Interpreter Lock (GIL)?

---

# Exercises

The original notes have **no practice exercises**. The only question material is the interview list above, which has no answers.

# Gaps in the original notes

Not covered: list methods beyond `append`/`remove`/`index` (e.g. `extend`, `insert`, `pop`, `sort`, `reverse`), dict methods like `get`/`update`/`pop`, `elif` explicitly, `range()` arguments, `enumerate`, `zip`, `filter`, Flask code, and the `validate_password` function.

---

# Part 3 — Python learning notes

Read this top to bottom. Each part builds on the one before it. Nothing here assumes you have programmed before. Code you can type and run is in `code blocks`; the `#` comments show what each line produces.


---

# TABLE OF CONTENTS

**PART 1 — GETTING STARTED**
1. What Python Is
2. History of Python
3. Features of Python
4. Where Python Is Used
5. Installing Python & VS Code
6. Your First Program
7. Comments
8. Indentation

**PART 2 — THE BASICS**
9. Variables
10. Identifiers & Naming Rules
11. Keywords
12. Data Types
13. Type Casting
14. Operators
15. Input & Output
16. String Formatting

**PART 3 — CONTROL FLOW**
17. if / elif / else
18. while Loop
19. range()
20. for Loop
21. break, continue, pass
22. Nested Loops

**PART 4 — DATA STRUCTURES**
23. Strings
24. String Methods
25. Lists
26. List Methods & Comprehension
27. Tuples
28. Sets
29. Dictionaries
30. Collections Compared
31. Nested Collections

**PART 5 — FUNCTIONS**
32. Defining Functions
33. Arguments
34. return
35. Docstrings
36. Scope
37. Lambda, map, filter, reduce
38. Pass by Reference

**PART 6 — ORGANIZING CODE**
39. Modules
40. Packages
41. pip & PyPI
42. Standard Library Tour

**PART 7 — FILES & ERRORS**
43. File Handling
44. Exception Handling

**PART 8 — OBJECT-ORIENTED PROGRAMMING**
45. Why OOP
46. Class vs Object
47. self and `__init__`
48. Encapsulation
49. Inheritance
50. Polymorphism
51. Abstraction
52. Operator Overloading
53. Class vs Instance Variables
54. Common OOP Traps
55. All Four Pillars in One System

**PART 9 — REFERENCE**
56. Command Reference Tables
57. 40 Essential One-Liners
58. Practice Exercises
59. Suggested Learning Path

---

# PART 1 — GETTING STARTED

## 1. What Python Is

Python is a **general-purpose, dynamic, high-level, interpreted** programming language.

Break that down, because each word matters:

- **General-purpose** — not limited to one job. Websites, data analysis, AI, automation,
  games, desktop apps all get built in Python.
- **High-level** — you write instructions close to English. You never manage memory
  addresses or CPU registers yourself.
- **Interpreted** — the Python interpreter reads your code **line by line and runs it
  immediately**. There is no separate "compile" step producing a machine-code file first.
  That is why development feels fast: edit, save, run.
- **Dynamically typed** — you never declare that a variable is an integer. Python works
  out the type from the value you assign.

It is designed to be simple and readable, which makes it an ideal first language, and it
supports **object-oriented programming**, which lets you build organized, reusable code.

### Interpreted vs Compiled

| Interpreted | Compiled |
|---|---|
| Executes line by line | Compiles the whole program first |
| No separate compilation step | Faster execution once built |
| Examples: Python, JavaScript | Examples: C, C++, Java |

## 2. History of Python

- **Created by:** Guido van Rossum
- **First released:** 1991
- **Named after:** *Monty Python's Flying Circus*, a British comedy show — Guido was a fan.
  It has nothing to do with snakes.
- **Designed to be:** simple, readable, easy to learn
- **Open source** and free to use
- Supports multiple programming paradigms

### Version timeline
| Version | Released |
|---|---|
| Python 1.0 | 1991 |
| Python 2.0 | 2000 |
| Python 3.0 | 2008 (major update, not backward compatible) |
| Python 3.x | Latest line, many features and improvements |
| Python 3.12 | One of the latest stable versions |

**Python 2 reached end-of-life in January 2020.** Always learn and write Python 3.

Used today by Google, YouTube, Instagram, Spotify, Netflix, and many more.

## 3. Features of Python

1. **Easy to learn and use** — simple syntax similar to English; perfect for beginners.
2. **Readable and clean syntax** — uses indentation (spaces) to define blocks of code
   instead of curly braces.
3. **Interpreted language** — executes code line by line at runtime.
4. **High-level language** — no worrying about complex details like memory management.
5. **Portable / cross-platform** — the same code runs on Windows, macOS and Linux.
6. **Extensive standard library** — a huge collection of built-in modules and functions;
   you can do a lot without installing anything extra.
7. **Open source** — anyone can use, modify and distribute it freely.
8. **Dynamic typing** — no explicit type declarations needed.
9. **Object-oriented support** — classes, objects and inheritance.
10. **Extensive third-party libraries** — a vast ecosystem (NumPy, Pandas, Django, …).
11. **Integration capabilities** — integrates with C, C++ and Java, so you can reuse
    existing codebases.
12. **Automatic memory management** — garbage collection is built in.
13. **Extensible and embeddable** — can be extended with other languages.
14. **Huge community support** — answers to almost any question already exist.

## 4. Where Python Is Used

| Domain | Detail |
|---|---|
| **Web development** | Frameworks like **Django** and **Flask** provide efficient tools and libraries to build dynamic websites and web applications. |
| **Data analysis & visualization** | **NumPy**, **Pandas**, **Matplotlib** let professionals process, manipulate and visualize data precisely. |
| **Machine learning & AI** | Python is the go-to language. **TensorFlow**, **Keras**, **scikit-learn** provide tools for implementing complex algorithms and training models. |
| **Automation & scripting** | Easy-to-read syntax and rapid development cycle make it ideal for automating repetitive tasks and scraping. |
| **Cybersecurity** | Tooling and scripting. |
| **Desktop GUI applications** | Tkinter, PyQt and others. |
| **Game development** | Pygame and similar. |

## 5. Installing Python & Setting Up VS Code

### A. Installing Python

**Windows**
1. Go to the official website: **www.python.org/downloads**
2. Click the **Download** button; choose the latest version for Windows.
   (On the "Python Releases for Windows" page, pick the *Windows x86-64 executable
   installer* for 64-bit, or *Windows x86 executable installer* for 32-bit.)
3. Run the installer file.
4. **IMPORTANT:** tick the box **"Add Python to PATH"** *before* clicking **Install Now**.
   Skipping this is the single most common beginner setup problem — without it your
   terminal will not find the `python` command.
5. After installation, click **Close**.

**Linux (Ubuntu)**
1. Open the **Ubuntu Software Center**.
2. From the *All Software* dropdown, locate the entry for **Python 3.x** and double-click it.
3. Click **Install** to begin the installation.
4. Once complete, close the Software Center.

### B. Installing VS Code
1. Go to **code.visualstudio.com**
2. Click **Download for Windows**
3. Run the installer and follow the steps
4. Open VS Code when done

### C. Verify the installation
Open Command Prompt / Terminal and type:

```bash
python --version
```

You should see something like `Python 3.12.2`. On macOS/Linux you may need `python3 --version`.

### D. Run Python inside VS Code
1. Open VS Code
2. Click **Extensions** (Ctrl + Shift + X)
3. Search for **"Python"** and install the extension by Microsoft
4. You are ready to write and run Python programs

> **Note:** keep Python and VS Code updated for new features and better performance.

### Other ways to run Python code
- **Python IDLE** — the editor that ships with Python
- **Terminal / Command Prompt (REPL)** — type `python` and get an interactive prompt
- **Code editors** — VS Code, PyCharm
- **Jupyter Notebook / Google Colab** — great for data work

## 6. Your First Python Program

Every journey has a starting point. In programming that point is "Hello, World!".

### 1. Writing the program
Open VS Code and create a new file called `hello.py`:

```python
# This is our first Python program
print("Hello, World!")
```

### 2. Running the program
1. Save the file (Ctrl + S)
2. Click the **Run** ▶ button, or press **F5**
3. The output appears in the terminal:

```
PS C:\> python hello.py
Hello, World!
```

### 3. Explanation
- `print()` is a **built-in function** in Python.
- It is used to display output on the screen.
- `"Hello, World!"` is the **string** (text) we want to print. Strings are enclosed in
  quotes — single `' '` or double `" "` both work.
- The `#` symbol marks a **comment**. Comments are ignored by the interpreter and are
  used to explain the code to humans.

### 4. Key points
- Python is **case-sensitive** (`Print` is not `print`).
- Each statement is written on a new line.
- **No semicolon (`;`) is required** at the end of a line.
- **Indentation (spaces) is very important** in Python.
- Always save your file with a **`.py`** extension.

## 7. Comments

Comments provide explanatory notes inside code that are **not executed**. They improve
readability and leave reminders or explanations for other developers (including
future you). They have zero impact on the program's functionality or performance.

### Single-line comments
Start with a hash symbol `#` and continue until the end of the line. Anything written
after `#` is ignored by the interpreter.

```python
# This is a single-line comment
x = 5   # Assigning a value to the variable x
```

### Multi-line comments (block comments)
Python has **no built-in syntax specifically for multi-line comments**. You achieve the
effect with **triple quotes** (single or double) creating a string that is not assigned
to any variable — since it is not used elsewhere, it acts as a comment.

```python
"""
This is a multi-line comment.
It can span across multiple lines.
"""
print("Comments make code readable")
```

Good comments explain the **hows and whys**, not the *what* — the code itself should
already say what it does.

## 8. Indentation Rules

This is the feature that surprises people coming from other languages.

- Python uses **indentation (spaces)** instead of `{ }` to define blocks of code.
- **Standard indentation = 4 spaces.**
- Incorrect indentation raises an **`IndentationError`**.

```python
if True:
    print("Correctly indented")   # works fine
print("This runs after the if block")
```

All statements indented by the same number of spaces after a construct are considered
part of a **single block of code**. Indentation is not a style choice here — **it is
syntax**.

---

# PART 2 — THE BASICS

## 9. Variables

A variable is a **container that stores a data value**. Think of it as a labelled box:
the label is the name, the contents are the value.

What makes Python distinctive is that you **do not need to explicitly declare the type**.
You simply assign a value using the `=` operator, and Python works out the type.

```python
name = "Yaanyesh"
```

Here `name` is the variable name and `"Yaanyesh"` is the value. Python automatically
determines that the type is a string.

Variables can hold different kinds of data — numbers, strings, lists, or more complex
objects — and you can change the value at any time:

```python
age = 25
age = 26        # updating the value of 'age'
```

You can perform operations on variables:

```python
x = 5
y = 3
z = x + y                     # z is 8

greeting = "Hello"
name = "John"
message = greeting + " " + name   # "Hello John"
```

Example set covering several types:

```python
name = "Abhi"          # String
age = 22               # Integer
height = 5.9           # Float
is_student = True      # Boolean
marks = None           # NoneType
```

Giving variables **meaningful names** makes code readable and understandable.

## 10. Identifiers & Naming Rules

An **identifier** is a name used to identify a variable, function, class, module, or any
other user-defined object.

**Rules:**
- **Valid characters:** letters (`a–z`, `A–Z`), digits (`0–9`) and underscores (`_`).
  Cannot contain spaces or special characters like `!`, `#`, `$`.
- **Must start with** a letter or an underscore — **not a digit**.
- **Case-sensitive:** `myvar`, `MyVar` and `MYVAR` are three different identifiers.
- **Reserved words (keywords)** cannot be used as identifiers — e.g. `if`, `while`, `def`.
- **Length:** any length, but use meaningful, descriptive names that are not excessively long.
- **Readability:** choose names that convey purpose or meaning.

**Valid identifiers**
```
my_variable
count
total_sum
PI
MyClass
```

**Invalid identifiers**
```
123abc         # starts with a digit
my-variable    # contains a hyphen
if             # reserved word
my var         # contains a space
```

## 11. Keywords

Keywords are **special reserved words** with predefined meanings in the language. They
cannot be used as variable names or identifiers.

Keywords are the building blocks that let you create conditional statements, loops,
functions and classes, handle errors, and control the flow of a program. For example
`if` checks a condition, `for` and `while` create loops, and `def` defines a function.

**The full list of Python keywords:**

```
False     await     else      import    pass
None      break     except    in        raise
True      class     finally   is        return
and       continue  for       lambda    try
as        def       from      nonlocal  while
assert    del       global    not       with
async     elif      if        or        yield
```

## 12. Data Types

Data types determine the nature of the data and the operations that can be performed on it.

### Built-in types at a glance

| Data Type | Description | Example | `type()` Output |
|---|---|---|---|
| `int` | Integer numbers | `10`, `-25`, `1000` | `<class 'int'>` |
| `float` | Decimal numbers | `10.5`, `-3.14`, `0.001` | `<class 'float'>` |
| `str` | Text / String | `"Hello"`, `'Python'` | `<class 'str'>` |
| `bool` | Boolean (True/False) | `True`, `False` | `<class 'bool'>` |
| `NoneType` | Special type (no value) | `None` | `<class 'NoneType'>` |
| `list` | Ordered, mutable sequence | `[1, 2, 3]` | `<class 'list'>` |
| `tuple` | Ordered, immutable sequence | `(1, 2, 3)` | `<class 'tuple'>` |
| `set` | Unordered unique collection | `{1, 2, 3}` | `<class 'set'>` |
| `dict` | Key-value pairs | `{"a": 1}` | `<class 'dict'>` |
| `complex` | Complex numbers | `3 + 4j` | `<class 'complex'>` |

### 1. Numeric types
- **Integers (`int`)** — whole numbers without a fractional part. `age = 25`
- **Floating-point numbers (`float`)** — numbers with decimal parts or fractions. `pi = 3.14`
- **Complex numbers (`complex`)** — have a real and an imaginary part, denoted with a
  `j` suffix on the imaginary part. `c = 3 + 4j`
- *(Python 2 also had `long` for very large integers; in Python 3, `int` handles
  arbitrarily large numbers.)*

### 2. Boolean
`bool` represents the truth values **`True`** or **`False`**. Used for logical
operations and conditions. `is_valid = True`

### 3. Sequence types
Sequences represent an ordered collection of elements.
- **Strings (`str`)** — sequences of characters enclosed in single or double quotes.
  `name = "John"`
- **Lists (`list`)** — ordered sequences of elements enclosed in square brackets. Each
  element can be any data type. `numbers = [1, 2, 3, 4]`
- **Tuples (`tuple`)** — similar to lists but **immutable**: elements cannot be changed
  once defined. Enclosed in parentheses. `coordinates = (3, 4)`
- **bytes** — an immutable sequence of integers in the range 0–255.
- **bytearray** — like bytes, but mutable.

### 4. Sets
`set` is an **unordered collection of unique elements** enclosed in curly braces. Useful
for mathematical operations such as union, intersection and difference.

```python
fruits = {"apple", "banana", "orange"}
```

`frozenset` is the immutable version of a set.

### 5. Mappings
`dict` (dictionary) stores **key-value pairs** enclosed in curly braces. Each value is
associated with a unique key, allowing efficient lookup and retrieval.

```python
person = {"name": "John", "age": 25, "city": "New York"}
```

### Checking a type
```python
type(name)          # <class 'str'>
type(age)           # <class 'int'>
type(height)        # <class 'float'>
type(is_student)    # <class 'bool'>
type(marks)         # <class 'NoneType'>
```

## 13. Type Casting

Type casting means **converting one data type into another**, either automatically
(implicit) or manually (explicit).

### Implicit type conversion
Done automatically by Python, when there is no risk of losing data:

```python
a = 5          # int
b = 2.5        # float
c = a + b      # Python converts 'a' to float automatically
print(c)         # 7.5
print(type(c))   # <class 'float'>
```

### Explicit type conversion
Done manually using built-in functions:

| Function | Converts To | Example |
|---|---|---|
| `int()` | Integer | `int("10")` → `10` |
| `float()` | Float | `float("3.5")` → `3.5` |
| `str()` | String | `str(25)` → `'25'` |
| `bool()` | Boolean | `bool(0)` → `False` |
| `list()` | List | `list((1,2,3))` → `[1, 2, 3]` |
| `tuple()` | Tuple | `tuple([1,2,3])` → `(1, 2, 3)` |
| `set()` | Set | `set([1,1,2])` → `{1, 2}` |
| `dict()` | Dictionary | `dict([("a",1)])` → `{'a': 1}` |

```python
num_str = "100"
num_int = int(num_str)          # 100    (str -> int)
num_float = float(num_int)      # 100.0  (int -> float)
back_str = str(num_float)       # '100.0' (float -> str)
```

Worked example:
```python
x = "10"
y = int(x)
z = float(y)
print(x, type(x))   # 10 <class 'str'>
print(y, type(y))   # 10 <class 'int'>
print(z, type(z))   # 10.0 <class 'float'>
```

> **Watch out!** `int("abc")` raises a **`ValueError`** — only numeric strings can be
> converted to `int` or `float`.

## 14. Operators

### Arithmetic operators

| Operator | Meaning | Example (a=10, b=3) | Result |
|---|---|---|---|
| `+` | Addition | `a + b` | `13` |
| `-` | Subtraction | `a - b` | `7` |
| `*` | Multiplication | `a * b` | `30` |
| `/` | Division (always returns a **float**) | `a / b` | `3.333…` |
| `//` | Floor division (returns whole number) | `a // b` | `3` |
| `%` | Modulus (remainder) | `a % b` | `1` |
| `**` | Exponent (power) | `a ** b` | `1000` |

More on `//` — floor division rounds **down**, toward negative infinity:
```python
10 // 4     #  2
-10 // 4    # -3   (not -2!)
```

More on `%` — the modulus returns the remainder after division:
```python
print(10 % 3)    # 1
print(25 % 4)    # 1
print(-10 % 3)   # 2  (in Python the remainder is always non-negative here)
```

### Comparison operators
| Operator | Meaning |
|---|---|
| `==` | Equal to |
| `!=` | Not equal to |
| `>` | Greater than |
| `<` | Less than |
| `>=` | Greater than or equal to |
| `<=` | Less than or equal to |

### `=` vs `==` — a classic confusion
- `=` is the **assignment** operator (stores a value)
- `==` is the **comparison** operator (asks "are these equal?")

```python
x = 10              # assignment (stores value)
y = 10              # assignment
print(x == y)       # True   (comparison)
print(x = y)        # ✗ SyntaxError
```

### Logical operators
| Operator | Meaning | Example | Result |
|---|---|---|---|
| `and` | True if **both** are True | `True and False` | `False` |
| `or` | True if **any one** is True | `True or False` | `True` |
| `not` | Reverses the result | `not True` | `False` |

```python
if has_high_income and has_good_credit:
    ...
if has_high_income or has_good_credit:
    ...
is_day = True
is_night = not is_day
```

### Assignment operators
Augmented assignment is shorthand: `x = x + 10` becomes `x += 10`.

```python
x = 5
x += 3    # x = x + 3  ->  8
x -= 2    # x = x - 2  ->  6
x *= 4    # x = x * 4  -> 24
x //= 5   # x = x // 5 ->  4
```

### Membership & identity operators
| Operator | Checks | Example |
|---|---|---|
| `in` | Value exists in sequence | `'a' in 'apple'` → `True` |
| `not in` | Value doesn't exist | `5 not in [1,2,3]` → `True` |
| `is` | Same object in memory | `a is b` |
| `is not` | Different objects | `a is not b` |

```python
contains = 'Python' in course
```

### Bitwise operators
These work on integers at the binary level:

| Operator | Meaning |
|---|---|
| `&` | AND |
| `\|` | OR |
| `^` | XOR |
| `~` | NOT (invert) |
| `<<` | Left shift |
| `>>` | Right shift |

```python
5 & 3      # 1     (0101 & 0011 = 0001)
```

### Operator precedence

Precedence determines the order operations are evaluated in without explicit parentheses.
Higher precedence is evaluated first.

**Order (high → low):**
1. `()` — Parentheses
2. `**` — Exponent
3. `+x`, `-x`, `~x` — Unary plus, minus, bitwise NOT
4. `*`, `/`, `//`, `%` — Multiplication, Division, Floor Division, Modulus
5. `+`, `-` — Addition, Subtraction
6. `<`, `<=`, `>`, `>=`, `!=`, `==` — Comparison
7. `not` — Logical NOT
8. `and` — Logical AND
9. `or` — Logical OR
10. `=`, `+=`, `-=`, `*=`, `/=` — Assignment operators

**Worked example:**
```
x = 2 + 3 * 4 ** 2
    Step 1: 4 ** 2  = 16
    Step 2: 3 * 16  = 48
    Step 3: 2 + 48  = 50
x = 50
```

Note `2 + 3 * 4` is `14`, not `20`. **When in doubt, add parentheses** — explicit
evaluation order is more readable anyway.

## 15. Input & Output

### The `print()` function
`print()` displays output to the console. It can take multiple values, separated by `sep`
and ended with `end`.

```python
print("Hello", "World")               # Hello World
print("A", "B", "C", sep="-")         # A-B-C
print("Loading", end="...")           # no newline after this
```

### The `input()` function
- Used to take input from the user.
- **`input()` always returns a string**, even when the user types numbers. This trips up
  everyone once. Convert explicitly.

```python
name = input("Enter your name: ")
age = int(input("Enter your age: "))     # cast to int
print("Hello", name, "- you are", age, "years old")
```

```python
birth_year = int(input('Birth year: '))
```

## 16. String Formatting

| Method | Example |
|---|---|
| **f-string (best)** | `f"My name is {name}"` |
| `.format()` | `"My name is {}".format(name)` |
| `%` operator (old) | `"My name is %s" % name` |

```python
name = "Abhi"
age = 22
print(f"Hi, I am {name} and I am {age} years old")
# Output: Hi, I am Abhi and I am 22 years old
```

**Pro tip:** f-strings can do maths inline: `f"Total = {5 + 3}"` → `'Total = 8'`

---

# PART 3 — CONTROL FLOW

## 17. Conditional Statements: if / elif / else

Conditional statements let a program **make decisions** and run different blocks of code
based on whether a condition is `True` or `False`.

```python
marks = 75

if marks >= 90:
    print("Grade: A")
elif marks >= 75:
    print("Grade: B")
elif marks >= 50:
    print("Grade: C")
else:
    print("Grade: F")

# Output: Grade: B
```

**Remember:** Python checks conditions **top to bottom and stops at the first `True`
block** — the remaining `elif`/`else` branches are skipped.

Simple example:
```python
age = 18
if age >= 18:
    print("You are eligible to vote.")
else:
    print("You are not eligible.")
```

Another form:
```python
if is_hot:
    print("hot day")
elif is_cold:
    print("cold day")
else:
    print("beautiful day")
```

### Nested if statements
```python
age = 20
has_id = True

if age >= 18:
    if has_id:
        print("Entry allowed")
    else:
        print("ID required")
else:
    print("Entry denied")
```

### Shorthand / ternary if
```python
num = 7
result = "Even" if num % 2 == 0 else "Odd"
print(result)   # Odd
```

Form: `value_if_true if condition else value_if_false`

## 18. The while Loop

A **loop** repeats a block of code multiple times, instead of writing it again and again.

`while` executes a block of statements repeatedly **until a given condition is no longer
satisfied**. When the condition becomes false, the line immediately after the loop is
executed.

**Syntax**
```
while expression:
    statement(s)
```

**Flowchart**
```
        Enter while loop
               ↓
      ┌─────────────────┐  False
      │ Test expression │────────→ Exits while loop
      └─────────────────┘
               ↓ True
        ┌────────────┐
        │ Statements │
        └────────────┘
               ↑___________|
```

`while` falls under the category of **indefinite iteration** — the number of times the
loop executes isn't specified explicitly in advance. Use it when you don't know the exact
number of iterations ahead of time.

**Example 1**
```python
count = 0
while count < 3:
    count = count + 1
    print("Hello Geek")

# Output:
# Hello Geek
# Hello Geek
# Hello Geek
```

**Example 2 — looping over a list until it is empty**
```python
a = [1, 2, 3, 4]
while a:
    print(a.pop())

# Output: 4 3 2 1
```

**Example 3 — single-statement while block**
Just like the `if` block, if the `while` block consists of a single statement you can
declare the entire loop on a single line. Multiple statements in the body can be
separated by semicolons (`;`).

```python
count = 0
while (count < 5): count += 1; print("Hello Geek")
```

**Standard counting example**
```python
count = 1
while count <= 5:
    print(count)
    count += 1        # important! avoids infinite loop
```

> **⚠ Danger!** Forgetting to update the loop variable creates an **INFINITE LOOP**.
> Always make sure the condition eventually becomes `False`.

## 19. range()

The `range()` function returns a **sequence of numbers** in a given range. Its most
common use is to iterate over a sequence of numbers using Python loops.

**Syntax:** `range(start, stop, step)`

| Syntax | Meaning | Example |
|---|---|---|
| `range(stop)` | 0 to stop−1 | `range(5)` → 0,1,2,3,4 |
| `range(start, stop)` | start to stop−1 | `range(2,6)` → 2,3,4,5 |
| `range(start, stop, step)` | with step size | `range(0,10,2)` → 0,2,4,6,8 |

`range()` can be initialised in **3 ways**:

**a) `range(stop)`** — one argument. You get a series of numbers that starts at 0 and
includes every whole number up to, **but not including**, the stop number.

```python
for i in range(6):
    print(i, end=" ")
# Output: 0 1 2 3 4 5
```

```
| 0 | 1 | 2 | 3 | 4 | 5 |   | 6 |
 ←────── Output ──────→     ↑ Stop (excluded)
```

**b) `range(start, stop)`** — two arguments. You decide not only where the series stops
but also where it starts, so you don't have to start at 0 every time.

```python
# printing natural numbers from 5 to 19
for i in range(5, 20):
    print(i, end=" ")
# Output: 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19
```

**c) `range(start, stop, step)`** — three arguments. You choose where the series starts
and stops, and **how big the difference is between one number and the next**. If you
don't provide the step, `range()` behaves as if the step is 1.

```python
for i in range(0, 10, 2):
    print(i, end=" ")
# Output: 0 2 4 6 8
```

```
Start                          stop
  ↓                              ↓
| 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  └2 step┘         ↓
            | 0 | 2 | 4 | 6 | 8 |
             ←─── Output ────→
```

Standard usage:
```python
for i in range(1, 6):
    print(i, end=" ")
# Output: 1 2 3 4 5
```

## 20. The for Loop

`for` is used for **sequential traversal** — iterating over an *iterable* like a String,
Tuple, List, Set or Dictionary.

In Python there is **no C-style for loop** (`for (i=0; i<n; i++)`). There is a `for` loop
which is similar to the *for-each* loop in other languages.

> **NOTE:** In Python, `for` loops only implement **collection-based iteration**.

**Syntax**
```
for var in iterable:
    # statements
```

**Flowchart**
```
      For each item in sequence
                ↓
      ┌──────────────────┐  True
      │ Last item        │────────→ Exit For loop
      │ reached?         │
      └──────────────────┘
                ↓ False
         ┌────────────┐
         │ Statements │
         └────────────┘
                ↑__________|
```

Here the iterable is a collection of objects like lists or tuples. The indented statements
inside the for loop are executed **once for each item** in an iterable. The variable `var`
takes the value of the next item of the iterable each time through the loop.

**Iterating over a list**
```python
l = ["geeks", "for", "geeks"]
for i in l:
    print(i)

# Output:
# geeks
# for
# geeks
```

```python
fruits = ["apple", "banana", "mango"]
for fruit in fruits:
    print(fruit)
# apple
# banana
# mango
```

**Iterating over a string**
```python
for ch in "Python":
    print(ch)
```

**Iterating over a dictionary**
```python
# iterating over dictionary
print("Dictionary Iteration")
d = dict()
d['xyz'] = 123
d['abc'] = 345
for i in d:
    print("%s %d" % (i, d[i]))

# Output:
# Dictionary Iteration
# xyz 123
# abc 345
```

Cleaner, modern style using `.items()`:
```python
student = {"name": "Abhi", "age": 22}
for key, value in student.items():
    print(key, "->", value)
```

### for vs while — when to use which

| for Loop | while Loop |
|---|---|
| Used with a **sequence** | Used with a **condition** |
| Number of iterations is **known** | Number of iterations is **unknown** |
| Example: iterate over list, string, range | Example: user input, condition-based tasks |

## 21. break, continue, and pass

### break
`break` brings the control **out of the loop** when some external condition is triggered.
The break statement is put inside the loop body (generally after an `if` condition). It
terminates the current loop — the loop in which it appears — and resumes execution at the
next statement immediately after the end of that loop.

**If the break statement is inside a nested loop, break terminates the innermost loop.**

```
              ↓
      ┌──────────────────┐ False
      │ Loop test        │────────────┐
      │ expression       │            │
      └──────────────────┘            │
              ↓ True                  │
      ┌──────────────┐  Yes           │
      │    Break     │────────────────┤
      └──────────────┘                ↓
              ↓ No                Exit loop
    ┌────────────────────────┐        ↑
    │ Remaining body of loop │────────┘
    └────────────────────────┘
```

**Example 1**
```python
for i in range(10):
    print(i)
    if i == 2:
        break

# Output:
# 0
# 1
# 2
```

**Example 2 — break in both loop types**
```python
s = 'geeksforgeeks'

# Using for loop
for letter in s:
    print(letter)
    # break the loop as soon as it sees 'e' or 's'
    if letter == 'e' or letter == 's':
        break
print("Out of for loop")
print()

i = 0
# Using while loop
while True:
    print(s[i])
    # break the loop as soon as it sees 'e' or 's'
    if s[i] == 'e' or s[i] == 's':
        break
    i += 1
print("Out of while loop")

# Output:
# g
# e
# Out of for loop
#
# g
# e
# Out of while loop
```

Standard example:
```python
for num in range(1, 10):
    if num == 5:
        break
    print(num)
# Output: 1 2 3 4
```

### continue
`continue` is a **loop control statement** that forces the loop to execute the next
iteration while **skipping the rest of the code inside the loop for the current iteration
only**.

When `continue` is executed, the code inside the loop following the continue statement is
skipped for the current iteration and the next iteration of the loop begins.

**Syntax**
```
while True:
    .....
    if x == 10:
        continue
    print(x)
```

**Flowchart**
```
      ┌──────────────────┐
      │ Loop test        │←────────────┐
      │ expression       │             │
      └──────────────────┘             │
              ↓                        │
      ┌──────────────────┐  True       │
      │ Condition to     │──→ Continue─┤
      │ continue next    │             │
      │ iteration        │             │
      └──────────────────┘             │
              ↓ False                  │
   ┌──────────────────────────────┐    │
   │ Execute the remaining        │────┘
   │ part of loop                 │
   └──────────────────────────────┘
```

**Example 1**
```python
for var in "Geeksforgeeks":
    if var == "e":
        continue
    print(var)

# Output: G k s f o r g k s  (each on its own line — all 'e's skipped)
```
*Explanation: we are skipping the print of character 'e' using if-condition checking and
the continue statement.*

**Example 2** — print numbers 1 to 10, but not 6.
```python
# loop from 1 to 10
for i in range(1, 11):
    # if i is equal to 6,
    # continue to next iteration
    # without printing
    if i == 6:
        continue
    else:
        # otherwise print the value of i
        print(i, end=" ")

# Output: 1 2 3 4 5 7 8 9 10
```

> **NOTE:** The continue statement can be used with any other loop as well, like the
> "while loop", similarly as it is used with the "for loop" above.

Standard example:
```python
for num in range(1, 6):
    if num == 3:
        continue
    print(num)
# Output: 1 2 4 5
```

### pass
`pass` is a **null operation** — it does nothing. It is a placeholder used when a
statement is syntactically required but no action is needed.

**Use cases:**
1. **Syntax purpose**
   ```python
   while True:
       pass    # Wait till user input is received
   ```
2. **Minimal class**
   ```python
   class MyMinimalClass:
       pass
   ```
3. **Placeholder for TODO work**
   ```python
   def initialization():
       pass    # TODO
   ```

```python
for num in range(5):
    if num == 2:
        pass   # TODO: handle this later
    print(num)
```

### break vs continue vs pass — summary
- **`break`** exits the current loop entirely, skipping remaining iterations.
- **`continue`** skips the rest of the current iteration and moves to the next one.
- **`pass`** does nothing — a syntactic placeholder that allows an empty body without a
  syntax error.

## 22. Nested Loops

With `for` and `while` loops you can create **nested loops** — loops inside a loop. For
example a while loop inside a for loop, or a for loop inside a for loop.

**Syntax**
```
Outer-loop Expression:
    Inner-loop Expression:
        Statement inside inner-loop
    Statement inside Outer-loop
```

**Example 1**
```python
x = [1, 2]
y = [4, 5]
for i in x:
    for j in y:
        print(i, j)

# Output:
# 1 4
# 1 5
# 2 4
# 2 5
```

**Example 2 — multiplication table**
```python
# Multiplication Table
# Running outer loop from 2 to 3
for i in range(2, 4):
    # Printing inside the outer loop
    # Running inner loop from 1 to 10
    for j in range(1, 11):
        # Printing inside the inner loop
        print(i, "*", j, "=", i * j)
    # Printing inside the outer loop
    print()

# Output:
# 2 * 1 = 2 ......... 2 * 10 = 20
# 3 * 1 = 3 ......... 3 * 10 = 30
```

**Example 3 — for loop with a nested while loop**
```python
# Initialize list1 and list2 with some strings
list1 = ['I am', 'You are']
list2 = ['healthy', 'fine', 'geek']

# Store length of list2 in list2_size
list2_size = len(list2)

# Running outer for loop to iterate through list1
for item in list1:
    # Printing outside inner loop
    print("start outer for loop")
    # initialize counter i with 0
    i = 0
    # Running inner while loop to iterate through list2
    while (i < list2_size):
        # Printing inside inner loop
        print(item, list2[i])
        # Incrementing the value of i
        i = i + 1
    # printing outside inner loop
    print("end for loop")

# Output:
# start outer for loop
# I am healthy
# I am fine
# I am geek
# end for loop
# start outer for loop
# You are healthy
# You are fine
# You are geek
# end for loop
```
*Explanation: we initialise two lists with some strings, store the size of list2 in
`list2_size` using `len()` and use it in the while loop as a counter. Then we run an outer
for loop to iterate over list1, and inside that an inner while loop to iterate over list2
using list indexing, printing each value of list2 for every value of list1.*

Simple nested for:
```python
for i in range(1, 3):
    for j in range(1, 3):
        print(i, j)
# (1,1) (1,2) (2,1) (2,2)
```

Nested loops are useful for working with **multi-dimensional data**.

---

# PART 4 — DATA STRUCTURES

## 23. Strings

A string is a **sequence of characters** enclosed in single, double or triple quotes.
Strings are **arrays of bytes representing Unicode characters**.

**Strings are immutable in Python** — this is important and comes up constantly.

```python
s1 = 'Hello'
s2 = "World"
s3 = """Multi-line
string"""
```

### String indexing
Each character has a position (index), starting from **0**. **Negative indexes count from
the end**, with `-1` being the last character.

```python
s = "PYTHON"
#     P Y T H O N
#     0 1 2 3 4 5
#    -6 -5 -4 -3 -2 -1

s[0]        # "P"
s[-1]       # "N"
```

```python
String1 = "GeeksForGeeks"
print("First character of String is:")
print(String1[0])          # G

print("\nLast character of String is:")
print(String1[-1])         # s
```

### Reversing a string
```python
gfg = "geeksforgeeks"
print(gfg[::-1])
# Output: skeegrofskeeg
```

### String slicing
To access a **range of characters** in a string, use slicing with the slicing operator
(colon).

```python
s = "PYTHON"
s[1:4]     # 'YTH'    (index 1 to 3)
s[:3]      # 'PYT'    (start to index 2)
s[3:]      # 'HON'    (index 3 to end)
s[::-1]    # 'NOHTYP' (reversed!)
```

```python
String1 = "GeeksForGeeks"
print("Initial String:")
print(String1)

print("\nSlicing characters for 3-12:")
print(String1[3:12])           # ksForGeek

print("\nSlicing characters between 3rd and 2nd last character:")
print(String1[3:-2])           # ksForGee
```

Rules:
- If you leave out the start index, **0** is assumed.
- If you leave out the end index, the **length of the string** is assumed.
- `start` is inclusive, `stop` is exclusive.

```python
name = "John"
name[1:3]    # 'oh'
name[:2]     # 'Jo'
name[3:]     # 'n'
```

### The chr() function
Returns a string from a Unicode code integer.
```python
print(chr(97))
# Output: a
```

### Escape sequencing
Printing a string with both single and double quotes in it causes a `SyntaxError`,
because the string already contains single and double quotes and hence cannot be printed
with either of these. To print such a string either **triple quotes** are used, or
**escape sequences** are used.

Common escape sequences: `\n` (newline), `\t` (tab), `\\` (backslash), `\'`, `\"`.

### String concatenation
The `+` operator can be used to add multiple strings together. However, the arguments
**must be strings**. Here the `+` operator combines the strings stored in `var1` and
`var2` and stores the result in `var3`.

> **NOTE: STRINGS ARE IMMUTABLE, THEREFORE, WHENEVER A STRING IS CONCATENATED, IT IS
> ASSIGNED TO A NEW VARIABLE.**

```python
first = "Py"
second = "thon"
full = first + second          # 'Python'
echo = "Ha" * 3                # 'HaHaHa'   (repetition)
```

> **Remember:** Strings are immutable — `s[0] = 'X'` raises a **`TypeError`**. You must
> create a new string instead.

### String length
```python
len("Python")       # 6
```

## 24. String Methods

There are 40+ string methods; these are the ones you will use daily.

### Case conversion
| Method | Example | Result |
|---|---|---|
| `.upper()` | `"abhi".upper()` | `'ABHI'` |
| `.lower()` | `"ABHI".lower()` | `'abhi'` |
| `.title()` | `"hello world".title()` | `'Hello World'` |
| `.capitalize()` | `"python".capitalize()` | `'Python'` |

From the handwritten notes:
- **`lower()`** — convert all uppercase characters in a string into lowercase.
- **`upper()`** — convert all lowercase characters in a string into uppercase.
- **`title()`** — convert string to title case.

### Searching & checking
| Method | Example | Result |
|---|---|---|
| `.find(x)` | `"hello".find("l")` | `2` (index) |
| `.count(x)` | `"hello".count("l")` | `2` |
| `.startswith(x)` | `"python".startswith("py")` | `True` |
| `.endswith(x)` | `"python".endswith("on")` | `True` |
| `.isdigit()` | `"123".isdigit()` | `True` |
| `.isalpha()` | `"abc".isalpha()` | `True` |

### index() method
Allows a user to find the index of the **first occurrence** of an existing substring
inside a given string.

**Syntax:** `string_obj.index(substring, begp, endp)`

**Parameters:**
- `substring` — the string to be searched for.
- `begp` (default: 0) — specifies the position from where the search has to be started.
- `endp` (default: length of string) — specifies the position where the search has to end.

**Return:** returns the 1st position of the substring found.
**Exception:** raises `ValueError` if the argument string is not found or the index is out
of range.

### rindex() method
Returns the **highest index** of the substring inside the string if the substring is
found. Otherwise it raises `ValueError`.

### find() method
Returns the **lowest index** or first occurrence of the substring if it is found in a
given string. **If it is not found, then it returns −1.**

**Syntax:** `str_obj.find(sub, start, end)` — where `sub` is the substring that needs to
be searched.

### startswith() and endswith()
```
startswith()  →  str.startswith(search_string, start, end)
endswith()    →  str.endswith(search_string, start, end)
```

### Cleaning & splitting
```python
s = "   Hello Python   "
s.strip()                       # 'Hello Python'  (removes outer spaces)
s.replace('Python', 'World')    # '   Hello World   '

names = "Amit,Bhavya,Chirag"
names.split(",")                # ["Amit", "Bhavya", "Chirag"]
",".join(["a", "b", "c"])       # "a,b,c"
```

- `split(sep)` splits a string into a list by separator (default: whitespace).
- `join(iterable)` joins strings with the calling string as separator.
- `strip()` removes leading and trailing whitespace (or specified characters);
  `lstrip()` and `rstrip()` strip from one side only.

### split() vs slicing
Both work on a String object.
- `split()` gives you the **list of words** from a String: `'a b c '.split()` → `['a','b','c']`
- **Slicing** gives you a **substring** — it returns another String: `'a b c'[2:3]` → `'b'`

### Concatenating strings — two ways
```python
# 1. the + operator
fname = "John"
lname = "Ray"
print(fname + lname)         # JohnRay

# 2. the join function
''.join(['John', 'Ray'])     # 'JohnRay'
```

## 25. Lists

Python lists are just like **dynamically sized arrays** declared in other languages
(C++'s vector, Java's ArrayList). In simple language, it is a **collection of things,
enclosed with `[ ]` and separated by commas**.

The list is a **sequence data type** used to store a collection of data. Tuples and
Strings are other types of sequence data types.

```python
Var = ["Geeks", "For", "Geeks"]
print(Var)
# Output: ['Geeks', 'For', 'Geeks']
```

Key characteristics:
- Lists need **not be homogeneous** always, which makes it the most powerful tool in
  Python. A single list may contain data types like Int, Str, as well as objects.
- Lists are **mutable**, and hence they can be altered even after their creation.
- Lists are **ordered** and **allow duplicate values**.

```python
fruits = ["apple", "banana", "mango"]
mixed = [1, "two", 3.0, True]
empty = []
```

### Creating a list
A list can be created by just placing the sequence inside square braces `[]`. Unlike
Sets, a list doesn't need a built-in function for its creation.

```python
List = []
print("Blank list:")
print(List)

List = [10, 20, 30]
print("\nList of numbers:")
print(List)

# Output:
# Blank list:
# []
# List of numbers:
# [10, 20, 30]
```

### Accessing elements
```python
List = ["Geeks", "For", "Geeks"]
print("Accessing a element:")
print(List[0])       # Geeks
print(List[2])       # Geeks
```

```python
fruits[0]              # 'apple'
fruits[-1]             # 'mango'   (negative indexing)
fruits[0:2]            # ['apple', 'banana']  (slicing)
```

### Getting the size of the list
```python
List1 = []
print(len(List1))          # 0
List2 = [1, 2, 3]
print(len(List2))          # 3
```

### Adding elements to a list

**Using `append()`**
- **Only 1 element can be added at a time**; for the addition of multiple elements with
  the `append()` method, loops are used.
- **Tuples can be added to the list** with the use of the append method because tuples are
  immutable.

```python
List = []
print("Initial blank List:")
print(List)

List.append(1)
List.append(2)
List.append(4)
print("\nList After Addition of three elements:")
print(List)

for i in range(1, 4):
    List.append(i)
print("\nList after Addition of elements from 1-3:")
print(List)

List.append((5, 6))
print("\nList after Addition of a Tuple:")
print(List)

List2 = ['For', 'Geeks']
List.append(List2)
print("\nList after Addition of a List:")
print(List)

# Output:
# Initial blank List:
# []
# List After Addition of Three elements:
# [1, 2, 4]
# List after Addition of elements from 1-3:
# [1, 2, 4, 1, 2, 3]
# List after Addition of a Tuple:
# [1, 2, 4, 1, 2, 3, (5, 6)]
# List after Addition of a List:
# [1, 2, 4, 1, 2, 3, (5, 6), ['For', 'Geeks']]
```

**Using `insert()`** — inserts a given element at a given index in a List.

**Syntax:** `list_name.insert(index, element)`
- `index` — at which the element has to be inserted.
- `element` — to be inserted in the list.
- **Returns:** does not return any value.

```python
lis = ['Geeks', 'Geeks']
lis.insert(1, "For")
print(lis)
# Output: ['Geeks', 'For', 'Geeks']
```

### count() method
Returns the count of how many times a given object occurs in a List.

**Syntax:** `list_name.count(object)`

**Parameters:** `object` — is the item whose count is to be returned.
**Exception:** `TypeError` — raised if more than 1 parameter is passed in `count()`.

```python
list2 = ['a', 'a', 'a', 'b', 'b', 'a', 'c', 'b']
print(list2.count('b'))
# Output: 3
```

### Removing elements — del, remove(), pop()
`del` is a **keyword**; `remove()` and `pop()` are **in-built methods**.

- **`remove()`** deletes values or objects from the list **using the value**.
- **`del` and `pop()`** delete values or objects from the list **using an index**.
- The `del` keyword deletes any variable, or a list of values from a list.

**Syntax**
```python
del list_name[index]     # To delete a single value
del list_name            # To delete the whole list
```

- The `remove()` method removes the **first matching value** from the list.
  **Syntax:** `list_name.remove(value)`
- The `pop()` method, like the `del` keyword, deletes a value at a particular index. **But
  the `pop()` method returns the deleted value from the list.**
  **Syntax:** `list_name.pop(index)`

```python
number = [1, 2, 3, 2, 3, 4, 5]
number.pop(3)
print(number)        # [1, 2, 3, 3, 4, 5]
number.pop(-1)
print(number)        # [1, 2, 3, 3, 4]
number.pop(0)
print(number)        # [2, 3, 3, 4]
```

### max() and min()
- **`max()`** is used to compute the maximum of the values passed in its argument, and the
  **lexicographically largest value** if strings are passed as arguments.
- **`min()`** is used to compute the minimum of the values passed in its arguments.

```python
print("Maximum of 4, 12, 43.3, 19 and 100 is:", end=" ")
print(max(4, 12, 43.3, 19, 100))
# Output: Maximum of 4, 12, 43.3, 19, 100 is = 100
```

### sort() function
Can be used to sort a List in **ascending, descending, or user-defined order**.

**Syntax:** `list_name.sort(reverse=True/False, key=myFunc)`

### reverse() method
An inbuilt method in Python that **reverses objects of the List in place** — i.e. it
doesn't use any extra space but just modifies the original list.

**Syntax:** `list_name.reverse()`

### Modifying a list — summary
```python
fruits[1] = "kiwi"                      # update
fruits.append("grape")                  # add at end
fruits.insert(1, "papaya")              # add at index
fruits.remove("apple")                  # remove by value
fruits.pop()                            # remove last item
```

### Common list operations
| Operation | Example | Result |
|---|---|---|
| Length | `len(fruits)` | no. of items |
| Sort | `fruits.sort()` | sorts in place |
| Reverse | `fruits.reverse()` | reverses order |
| Membership | `'mango' in fruits` | `True` / `False` |
| Combine | `list1 + list2` | concatenated list |

### Full list method reference
| Method | Description |
|---|---|
| `append(x)` | Add item at the end |
| `insert(i, x)` | Insert at index `i` |
| `extend(iterable)` | Add multiple items |
| `remove(x)` | Remove first occurrence of `x` |
| `pop(i)` | Remove and return item at index `i` |
| `index(x)` | Return index of first occurrence |
| `count(x)` | Count occurrences of `x` |
| `sort()` | Sort the list |
| `reverse()` | Reverse the list |
| `clear()` | Remove all items |
| `copy()` | Return a shallow copy |

### List methods with worked examples
Starting from `my_list = [10, 20, 30, 40]`:

| Method | Example | Output |
|---|---|---|
| `append(x)` | `my_list.append(50)` | `[10, 20, 30, 40, 50]` |
| `insert(i, x)` | `my_list.insert(1, 15)` | `[10, 15, 20, 30, 40]` |
| `extend([60,70])` | `my_list.extend([60,70])` | `[10, 20, 30, 40, 60, 70]` |
| `remove(30)` | `my_list.remove(30)` | `[10, 20, 40]` |
| `pop()` | `my_list.pop()` | `40` (returned) |
| `index(20)` | `my_list.index(20)` | `1` |
| `count(20)` | `my_list.count(20)` | `1` |
| `sort()` | `my_list.sort()` | `[10, 20, 30, 40]` |
| `reverse()` | `my_list.reverse()` | `[40, 30, 20, 10]` |
| `clear()` | `my_list.clear()` | `[]` |

Mosh's quick reference:
```python
numbers = [1, 2, 3, 4, 5]
numbers[0]           # returns the first item
numbers[-1]          # returns the first item from the end

numbers.append(6)    # adds 6 to the end
numbers.insert(0, 6) # adds 6 at index position 0
numbers.remove(6)    # removes 6
numbers.pop()        # removes the last item
numbers.clear()      # removes all the items
numbers.index(8)     # returns the index of first occurrence of 8
numbers.sort()       # sorts the list
numbers.reverse()    # reverses the list
numbers.copy()       # returns a copy of the list
```

## 26. List Comprehension

A short, elegant way to create lists in a single line, instead of using a for-loop with
`append()`.

**Syntax**
```
[ expression for item in iterable if condition ]
```

```python
# Traditional way
squares = []
for x in range(1, 6):
    squares.append(x ** 2)

# List comprehension way
squares = [x ** 2 for x in range(1, 6)]
# [1, 4, 9, 16, 25]
```

**With a condition**
```python
nums = [1, 2, 3, 4, 5, 6, 7, 8]
evens = [n for n in nums if n % 2 == 0]
# [2, 4, 6, 8]
```

```python
even = [x for x in range(1, 11) if x % 2 == 0]
print(even)
# Output: [2, 4, 6, 8, 10]
```

### Nested lists (2D lists)
```python
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
matrix[1][2]     # 6  (row 1, col 2)
```

## 27. Tuples

A Python Tuple is a **collection of objects separated by commas**. In some ways a tuple is
similar to a list in terms of indexing, nested objects and repetition, **but a tuple is
immutable, unlike lists which are mutable**.

An ordered, immutable collection — once created, it cannot be changed. Defined using round
brackets `( )`.

To create a Tuple we use `()` operators:
```python
var = ("Geeks", "for", "Geeks")
print(var)
```

```python
point = (10, 20)
colors = ("red", "green", "blue")
single = (5,)      # comma needed for a single-item tuple!

point[0]                    # 10
colors.count('red')         # 1
colors.index('blue')        # 2
```

### Accessing values in tuples
- **Method 1:** using positive index
- **Method 2:** using negative index

### Unpacking
You can unpack a list or a tuple into separate variables:
```python
coordinates = (1, 2, 3)
x, y, z = coordinates
```

> **Why tuples?** They are **faster than lists** and **protect data from accidental
> changes** — great for fixed values like coordinates. Because they are immutable they are
> also hashable, so they can be used as dictionary keys.

### Tuple vs List
| | List | Tuple |
|---|---|---|
| **Syntax** | `[10, 20, 30]` | `(10, 20, "apple")` |
| **Mutable** | Mutable | Immutable |
| **Size** | Takes more space | Takes much less space |
| **Performance** | Slower | Faster |
| **Methods** | More methods | Fewer methods |
| **Use case** | Data that can alter | Fixed data; dictionary keys |

## 28. Sets

A set is an **unordered collection data type that is iterable, mutable and has no
duplicate elements**. Sets are represented by `{ }`.

**Since sets are unordered, we can't access items using indexes like we do in lists.**

```python
var = {"Geeks", "for", "Geeks"}
print(type(var))
# Output: <class 'set'>
```

Duplicates are removed automatically:
```python
nums = {1, 2, 3, 3, 2, 1}
print(nums)     # {1, 2, 3}     duplicates removed!

nums.add(4)
nums.remove(1)
```

### Frozen set
Frozen sets are **immutable objects** that only support methods and operators that produce
a result without affecting the frozen set or sets to which they are applied. It can be
done with the `frozenset()` method.

Because frozensets are immutable, they are **hashable** and can be used as dictionary keys
or as elements of another set, unlike regular sets.

### Methods for sets
| Operation | Method / Operator |
|---|---|
| Adding elements to sets | `set.add()` function |
| Union operation on sets | `union()` function or `\|` operator |
| Intersection operation | `intersection()` or `&` operator |
| Difference | `difference()` or `-` operator |
| Symmetric difference | `symmetric_difference()` or `^` operator |
| Clearing sets | `clear()` method |
| Remove element | `remove(x)` (error if not found) / `discard(x)` (no error) |
| Remove arbitrary | `pop()` |
| Add from iterable | `update(iterable)` |

### Set operations
| Operation | Symbol | Example |
|---|---|---|
| Union | `\|` | `a \| b` |
| Intersection | `&` | `a & b` |
| Difference | `-` | `a - b` |
| Symmetric Diff. | `^` | `a ^ b` |

```python
a = {1, 2, 3}
b = {2, 3, 4}
a | b   # {1, 2, 3, 4}
a & b   # {2, 3}
a - b   # {1}
a ^ b   # {1, 4}
```

## 29. Dictionaries

A dictionary is a **collection of key-value pairs**, used to store data values like a
map, which — unlike other data types that hold only a single value as an element — holds
`key: value` pairs.

```python
Dict = {1: 'Geeks', 2: 'For', 3: 'Geeks'}
print(Dict)
```

### Creating a dictionary
A dictionary can be created by placing a sequence of elements within curly `{}` braces,
separated by 'comma'. Dictionary holds pairs of values, one being the **key** and the
other the corresponding pair element being its **value**.

- **Values** in a dictionary can be of any data type and **can be duplicated**.
- **Keys** can't be repeated and **must be immutable**.

> **NOTE:** Dictionary keys are **case sensitive** — the same name but different cases of
> key will be treated distinctly.

```python
Dict = {1: 'Geeks', 2: 'For', 3: 'Geeks'}
print("\nDictionary with the use of Integer keys:")
print(Dict)

Dict = {'Name': 'Geeks', 1: [1, 2, 3, 4]}
print("\nDictionary with the use of Mixed keys:")
print(Dict)
```

```python
student = {
    "name": "Abhi",
    "age": 22,
    "course": "Python"
}
```

```python
customer = {
    "name": "John Smith",
    "age": 30,
    "is_verified": True
}
```

You can use strings or numbers to define keys. They should be unique. You can use any
types for the values.

### Accessing & updating values
```python
student["name"]                  # "Abhi"
student.get("age")               # 22
student["age"] = 23              # update value
student["grade"] = "A"           # add new key
```

```python
customer["name"]                 # returns "John Smith"
customer["type"]                 # throws a KeyError
customer.get("type", "silver")   # returns "silver" (a safe default)
```

**Use `.get()` when a key might be missing** — it returns `None` (or your default)
instead of raising `KeyError`.

### Removing items
```python
student.pop("grade")             # removes key "grade"
del student["course"]            # removes key 'course'
student.clear()                  # removes everything
```

### Dictionary methods
| Method | Description |
|---|---|
| `get(key, default)` | Returns value for key, else default |
| `keys()` | Returns all keys |
| `values()` | Returns all values |
| `items()` | Returns key-value pairs |
| `update(dict2)` | Update dictionary with items / merges another dict |
| `pop(key)` | Remove and return value for key |
| `popitem()` | Remove and return last inserted pair |
| `clear()` | Remove all items from dictionary |

### Worked example
```python
d = {'name': 'Aman', 'age': 22, 'city': 'Delhi'}

d.get('name')      # Output: Aman
d.keys()           # Output: dict_keys(['name', 'age', 'city'])
d.values()         # Output: dict_values(['Aman', 22, 'Delhi'])
d.items()          # Output: dict_items([('name','Aman'), ('age',22), ('city','Delhi')])

d.update({'age': 23, 'gender': 'M'})
d.pop('city')      # Removes city
d.clear()          # Removes all items
```

### Looping through a dictionary
```python
for key, value in student.items():
    print(key, ":", value)
```

> **Key point:** Dictionaries are **ordered (Python 3.7+)** and very **fast for lookups
> by key**.

### Ordered dictionaries
In older Python versions no order was maintained between keys. To solve this you can use
the **`OrderedDict`** class (available since 2.7), which maintains the insertion order of
keys. Since Python 3.7 regular dicts preserve insertion order too.

### List vs Dictionary
| | List | Dictionary |
|---|---|---|
| **Syntax** | Objects stored in a sequence | Objects stored in key-value pairs |
| **Reference** | Access by index number (starts at 0) | Access by key |
| **Ordering** | Stored in an ordered sequence | (Historically unordered; ordered since 3.7) |
| **Hashing** | No hashing needed | Keys have to be hashable |

## 30. Collections Compared

**Collections** are used to store multiple items in a single variable. Python has **four
built-in collection datatypes**. They are all **mutable (changeable) except Tuple, which
is immutable**. Choosing the right collection type makes the program efficient.

```
                    Python Collections
                            │
    ┌───────────┬───────────┼───────────┬────────────┐
    ↓           ↓                       ↓            ↓
  List        Tuple                    Set       Dictionary
(Mutable)   (Immutable)              (Mutable)   (Mutable)
```

**Why collections?**
- Store multiple values together
- Easy to access and manage
- Built-in functions & methods
- Improve code readability

### The master comparison table

| Collection | Ordered | Mutable | Allows Duplicates | Access | Syntax | Best Used For |
|---|---|---|---|---|---|---|
| **List** | Yes | Yes | Yes | Index / Slice | `[ ]` | Dynamic data, ordered items, frequent changes |
| **Tuple** | Yes | No | Yes | Index / Slice | `( )` | Fixed data, read-only access |
| **Set** | No | Yes | No | No index | `{ }` | Unique items, membership testing, mathematical ops |
| **Dictionary** | Yes (3.7+) | Yes | No (keys) | Key | `{key: value}` | Key-value data, lookups, mapping |

### Examples of each
```python
List        :  my_list  = [10, 20, 30, 40]
Tuple       :  my_tuple = (1, 2, 3, 4)
Set         :  my_set   = {10, 20, 30}
Dictionary  :  my_dict  = {"name": "Aman", "age": 22}
```

### Quick side-by-side

| LIST | TUPLE | SET | DICTIONARY |
|---|---|---|---|
| Ordered | Ordered | Unordered | Ordered (3.7+) |
| Mutable | Immutable | Mutable | Mutable |
| Allows Duplicates | Allows Duplicates | No Duplicates | No duplicate keys |
| Access by index/slice | Access by index/slice | No index access | Access by keys |
| Syntax: `[ ]` | Syntax: `( )` | Syntax: `{ }` | Syntax: `{key: value}` |
| Methods: `append()`, `remove()`, `pop()`, `sort()`, `reverse()` | Methods: `count()`, `index()`, `len()` | Methods: `add()`, `remove()`, `discard()`, `union()`, `intersection()` | Methods: `get()`, `keys()`, `values()`, `items()`, `update()` |

### Key takeaways — choosing the right one
- **Choose List** when you need an **ordered, changeable sequence**.
- **Choose Tuple** when data **should not change**.
- **Choose Set** when you need **unique items and fast membership testing**.
- **Choose Dictionary** when you need **key-value mapping and fast lookups**.

**Decision flow — "What do you need?"**
```
                    What do you need?
        ┌───────────────┬────────────┬──────────────┬──────────────┐
        ↓               ↓            ↓              ↓
   Ordered &       Ordered &     Unique Items    Key-Value
   Changeable      Unchangeable  (No Duplicates)  Mapping
        ↓               ↓            ↓              ↓
      LIST            TUPLE         SET         DICTIONARY
```

### Comprehensions across all three
Comprehensions provide a concise way to create lists, sets and dictionaries. They improve
readability and are generally faster.

**List comprehension**
```
[expression for item in iterable if condition]
```
```python
squares = [x * x for x in range(1, 6)]
print(squares)
# Output: [1, 4, 9, 16, 25]
```

**Set comprehension**
```
{expression for item in iterable if condition}
```
```python
even_set = {x for x in range(1, 11) if x % 2 == 0}
print(even_set)
# Output: {2, 4, 6, 8, 10}
```

**Dictionary comprehension**
```
{key_expr: value_expr for item in iterable if condition}
```
```python
cube_dict = {x: x ** 3 for x in range(1, 5)}
print(cube_dict)
# Output: {1: 1, 2: 8, 3: 27, 4: 64}
```

## 31. Nested Collections

Collections can hold other collections. This is how you model real structured data.

**List of Lists (a matrix)**
```python
matrix = [[1, 2, 3],
          [4, 5, 6]]
```
```
⎡ 1  2  3 ⎤
⎣ 4  5  6 ⎦
```

**List of Dictionaries**
```python
students = [
    {'name': 'Aman', 'age': 22},
    {'name': 'Riya', 'age': 21}
]
# students[0] -> {'name': 'Aman', 'age': 22}
# students[1] -> {'name': 'Riya', 'age': 21}
```

**Dictionary of Lists**
```python
marks = {
    'Aman': [80, 90, 85],
    'Riya': [88, 92, 79]
}
# Aman -> [80, 90, 85]
# Riya -> [88, 92, 79]
```

**Set of Tuples**
```python
points = {(1, 2), (3, 4), (1, 2)}
# Duplicates removed
# {(1, 2), (3, 4)}
```

---

# PART 5 — FUNCTIONS

## 32. Defining Functions

Python Functions are a **block of statements that return a specific task**.

The idea is to put some commonly or repeatedly done tasks together and make a function, so
that instead of writing the same code again and again for different inputs, we can do the
function calls to reuse code contained in it over and over again.

Functions break up code into small chunks that are easier to read, understand and
maintain. If there are bugs, it's easier to find bugs in a small chunk than the entire
program. And you can re-use these chunks.

**Syntax**
```
 keyword   function name    parameters
    ↓            ↓              ↓
   def   function_name(parameters):

           # statement    ]────→ Body of Statement

           return expression
                  ↑
            function return
```

**Simplest example**
```python
def fun():
    print("Welcome to GFG")

# Driver code to call a function
fun()

# Output: Welcome to GFG.
```

```python
def greet():
    print("Hello, welcome!")

greet()            # calling the function
```

### Defining and calling a function with parameters

**Syntax**
```
def function_name(parameter: data_type) -> return_type:
    """Docstring"""
    # body of the function
    return expression
```

**Example**
```python
# some more functions
def is_prime(n):
    if n in [2, 3]:
        return True
    if (n == 1) or (n % 2 == 0):
        return False
    r = 3
    while r * r <= n:
        if n % r == 0:
            return False
        r += 2
    return True

print(is_prime(78), is_prime(79))
# Output: False True
```

```python
def greet(name):
    print(f"Hello, {name}!")

greet("Abhi")          # Hello, Abhi!
```

```python
def greet_user(name):
    print(f"Hi {name}")

greet_user("John")
```

## 33. Arguments of a Python Function

**Arguments** are the values passed inside the parenthesis of the function. A function can
have any number of arguments separated by a comma.

**Parameters** are placeholders for the data we can pass to functions. **Arguments** are
the actual values we pass.

```python
# A simple Python Function to check
# whether x is even or odd
def evenOdd(x):
    if (x % 2 == 0):
        print("even")
    else:
        print("odd")

# Driver code to call the function
evenOdd(2)
evenOdd(3)

# Output:
# even
# odd
```

### Types of arguments

**1. Default argument**
A parameter that assumes a default value if a value is not provided in the function call
for that argument.

```python
def myFun(x, y=50):
    print("x:", x)
    print("y:", y)

# Driver code (We call myFun() with only argument)
myFun(10)

# Output:
# x: 10
# y: 50
```

```python
def greet(name, msg="Good Morning"):
    print(f"{msg}, {name}!")

greet("Abhi")                             # Good Morning, Abhi!
greet("Abhi", msg="Good Night")           # Good Night, Abhi!
```

```python
def greet(name="Guest"):
    return f"Hello, {name}!"

print(greet())              # Hello, Guest!
print(greet("Alice"))       # Hello, Alice!
```

**2. Keyword arguments**
The idea is to allow the caller to specify the argument name with values so that the
caller does not need to remember the order of parameters.

```python
def student(firstname, lastname):
    print(firstname, lastname)

# Keyword arguments
student(firstname='Geeks', lastname='for')
student(lastname='for', firstname='Geeks')

# Output:
# Geeks for
# Geeks for
```

We have two types of arguments:
- **Positional arguments:** their position (order) matters
- **Keyword arguments:** position doesn't matter — we prefix them with the parameter name

```python
# Two positional arguments
greet_user("John", "Smith")

# Keyword arguments
calculate_total(order=50, shipping=5, tax=0.1)
```

**3. Variable-length arguments**
We can pass a variable number of arguments to a function using special symbols. There are
two special symbols:
- `*args` (**Non-keyword Arguments**)
- `**kwargs` (**Keyword Arguments**)

```python
def myFun(*argv):
    for arg in argv:
        print(arg)

myFun('Hello', 'Welcome', 'to', 'GeeksforGeeks')

# Output:
# Hello
# Welcome
# to
# GeeksforGeeks
```

**`*args` — Variable Positional Args**
```python
def total(*args):
    return sum(args)

total(1, 2, 3)           # 6
total(5, 10, 15, 20)     # 50
```

**`**kwargs` — Variable Keyword Args**
```python
def show_info(**kwargs):
    for key, value in kwargs.items():
        print(key, "->", value)

show_info(name="Abhi", age=22)
```

Both together:
```python
def demo(*args, **kwargs):
    print("Positional args:", args)
    print("Keyword args:", kwargs)

demo(1, 2, 3, name="John", age=25, city="Pune")

# Output:
# Positional args: (1, 2, 3)
# Keyword args: {'name': 'John', 'age': 25, 'city': 'Pune'}
```

> `args` = tuple of extra values, `kwargs` = dict of extra key=value pairs.

## 34. The return Statement

The function `return` statement is used to **exit from a function and go back to the
function caller**, and return the specified value or data item to the caller.

**Syntax:** `return [expression_list]`

The return statement can consist of a variable, an expression, or a constant which is
returned to the end of the function execution. **If none of the above is present with the
return statement, a `None` object is returned.**

```python
def square_value(num):
    """This function returns the square value of the entered number"""
    return num ** 2

print(square_value(2))
print(square_value(4))

# Output:
# 4
# 16
```

```python
def add(a, b):
    return a + b

result = add(5, 3)
print(result)   # 8
```

```python
def square(number):
    return number * number

result = square(2)
print(result)     # prints 4
```

> **Remember:** A function without a `return` statement returns **`None`** by default.
> `None` is an object that represents the absence of a value.

## 35. Docstrings

The **first string after the function** is called the Document string or **Docstring** in
short. This is used to describe the functionality of the function. The use of a docstring
in a function is **optional but it is considered a good practice**.

**Syntax:** `print(function_name.__doc__)`

```python
def evenOdd(x):
    """Function to check whether x is even or odd"""
    if (x % 2 == 0):
        print("even")
    else:
        print("odd")

# Driver code to call the function
print(evenOdd.__doc__)

# Output: Function to check whether x is even or odd.
```

**Docstring vs a regular comment:** a docstring is a string literal placed as the first
statement in a module, function, class or method, stored in the object's `__doc__`
attribute and retrievable at runtime via `help()` or introspection tools. A regular `#`
comment is discarded by the parser and has no runtime representation.

*(Compared with Java: the main difference between Javadoc and Docstring is that a docstring
is available during runtime as well, whereas Javadoc is removed from the bytecode and is
not present in the `.class` file. You can even use Docstring comments at runtime as an
interactive help manual.)*

## 36. Variable Scope

| Scope | Meaning |
|---|---|
| **Local** | Defined inside a function; accessible only there |
| **Global** | Defined outside; accessible everywhere |

Python resolves names using the **LEGB rule**: **L**ocal (current function) → **E**nclosing
(any enclosing function) → **G**lobal (module level) → **B**uilt-in (Python's built-in
namespace). The interpreter stops at the first scope where the name is found, raising
`NameError` if none match.

- `global x` inside a function declares that `x` refers to the module-level global variable.
- `nonlocal x` inside a nested function refers to the variable in the nearest enclosing
  (non-global) scope.
- Neither keyword is needed just to **read** a variable — only to **reassign** it.

### Namespaces
A **Namespace** is a mapping between a name and an object; it is currently implemented as
a Python dictionary. Examples: the set of built-in exception names, the set of built-in
names, local names in a function.

Different namespaces are created at different moments and have different lifetimes:
- For the list of built-in names, the namespace is created when the interpreter starts.
- When the interpreter reads the definition of a module, it creates a **global namespace**
  for that module.
- When the interpreter calls a function, it creates a **local namespace** for that function.

## 37. Lambda, map, filter, reduce

### Lambda functions
A **lambda** is a small, **anonymous**, one-line function — useful for short throwaway
operations. Wherever you need a function, you can also use a lambda expression.

**Syntax:** `lambda arguments : expression`

```python
square = lambda x: x ** 2
print(square(5))     # 25

add = lambda a, b: a + b
print(add(3, 4))     # 7
```

A lambda cannot contain statements or multiple expressions, only one implicit return. It
is commonly used as a short callback for `sorted()`, `map()` or `filter()` where defining
a full function would be overkill. A lambda expression can also be used to return a
function, or to pass a function as an argument to another function.

### map()
Applies a function to all items in an iterable.
```python
nums = [1, 2, 3]
squares = list(map(lambda x: x * x, nums))
print(squares)     # [1, 4, 9]
```

### filter()
Filters items based on a condition.
```python
nums = [1, 2, 3, 4, 5]
evens = list(filter(lambda x: x % 2 == 0, nums))
print(evens)       # [2, 4]
```

### reduce()
Applies a function cumulatively. **Note: don't forget to import `reduce` from `functools`.**
```python
from functools import reduce
nums = [1, 2, 3, 4]
product = reduce(lambda x, y: x * y, nums)
print(product)     # 24
```

These three are the foundation of **functional programming** in Python, where you
decompose a program into functions that take input and produce output without maintaining
state. Iterators and generators can be used for functional programming too.

## 38. Pass by Reference or Pass by Value

One important thing to note is that **in Python every variable name is a reference**. When
we pass a variable to a function, a **new reference to the object** is created.

Every argument in a Python method is an Object. All the variables in Python have a
reference to an Object. Therefore arguments in a Python method are **passed by reference**.

Since some of the objects passed as reference are **mutable**, we can change those objects
in a method. But for an **immutable** object like a String, any change done within a method
is not reflected outside.

```python
def myFun(x):
    x[0] = 20

# Driver Code (Note the lst is modified after function call)
lst = [10, 11, 12, 13, 14, 15]
myFun(lst)
print(lst)

# Output: [20, 11, 12, 13, 14, 15]
```

---

# PART 6 — ORGANIZING CODE

## 39. Modules

Modules provide a way to **organize your code logically**. Instead of having all your code
in a single file, you can split it into multiple modules based on their purpose.

For example, you might have one module for handling input/output operations, another for
mathematical calculations, and another for data manipulation.

When you want to use the functionality from a module, you import it into your current
program or another module. This allows you to access and use the functions, classes and
variables defined within that module. By importing a module you can **avoid writing the
same code repeatedly** and instead reuse the code defined in the module.

A module is simply a **Python file (`.py`)** containing functions, classes or variables
that can be reused in other programs.

```python
# math_utils.py
def add(a, b):
    return a + b

# main.py
import math_utils
print(math_utils.add(2, 3))         # 5
```

```python
# mymodule.py
def add(a, b):
    return a + b

PI = 3.14159
```

```python
import mymodule
result = mymodule.add(5, 7)
print(result)      # Output: 12
```

### Three main types of modules

```
                     Modules
                        │
     ┌──────────────────┼──────────────────┐
     ↓                  ↓                  ↓
 Built-in           External           User-defined
 modules            Modules            Modules
```

**1. Built-in modules**
- Modules that come **pre-installed with Python**. They are part of the standard library
  and provide a wide range of functionalities.
- Examples: `math` for mathematical operations, `random` for generating random numbers,
  `datetime` for working with date and time, and `os` for interacting with the operating
  system.
- Built-in modules are readily available for use **without the need for additional
  installation**.

**2. External modules**
- Modules created by **third-party developers** that are not part of the standard library.
- They extend Python's capabilities by providing additional functionalities for specific
  purposes.
- External modules can be downloaded and installed using package managers like **pip**
  (Python Package Index).
- Popular external modules include **numpy** for numerical computations, **pandas** for
  data manipulation and analysis, **matplotlib** for data visualization, and **requests**
  for making HTTP requests.

**3. User-defined modules**
- Modules created by the Python programmers themselves.
- They allow users to organize their code into separate files and reuse functionality
  across multiple programs.
- User-defined modules can contain functions, classes, variables and other code that can
  be imported and used in other Python scripts or modules.

### Different import styles
```python
import math
from math import sqrt
from math import pi as PI
from math import *      # imports everything (avoid this!)
```

```python
# importing the entire converters module
import converters
converters.kg_to_lbs(5)

# importing one function in the converters module
from converters import kg_to_lbs
kg_to_lbs(5)
```

```python
# Import entire module
from mypackage import module1
module1.some_function()

# Import specific item
from mypackage.module2 import some_variable
print(some_variable)

# Import with alias
import mypackage.module1 as m1
m1.some_function()
```

### Sharing variables across modules
Create a **common module** with the variables you want to share, then import that common
module in all the modules where you need them. This way all shared variables live in one
place and are available to any new module too.

## 40. Packages

A **package** is a folder of related modules — a **directory with `__init__.py` in it**.
It can contain one or more modules. The `__init__.py` file tells Python that the directory
is a package.

**Example structure**
```
mypackage/
├── __init__.py
├── module1.py
├── module2.py
└── subpkg/
    ├── __init__.py
    └── module3.py
```

```python
# importing the entire sales module
from ecommerce import sales
sales.calc_shipping()

# importing one function in the sales module
from ecommerce.sales import calc_shipping
calc_shipping()
```

### Module vs Package
| | Module | Package |
|---|---|---|
| **What** | Single Python file (`.py`) | Collection of modules in a directory |
| **Contains** | Functions, classes, variables | Multiple modules and an `__init__.py` file |
| **Imported using** | `import module_name` | `import package_name` or `from package import module` |
| **Example** | `math.py` | `mypackage/` |

**Quick tips**
- Use **modules** to organize code.
- Use **packages** for larger projects.
- Always use **meaningful names**.
- Keep code **reusable and maintainable**.
- Follow **PEP 8** naming conventions.

## 41. pip & PyPI

In simple terms, **pip is a package manager for Python**. It stands for "Pip Installs
Packages" or "Pip Installs Python Packages".

When working with Python you may need to use external libraries or modules that provide
additional functionality beyond what the standard library offers. These libraries are
often developed by the Python community and are available for anyone to use.

Pip makes it easy to **install, manage and uninstall** these external libraries. It helps
you find and download the libraries you need from the **Python Package Index (PyPI)**,
which is a repository of Python packages maintained by the community.

With pip you can install a package by running a simple command in your terminal or command
prompt.

```bash
pip install requests
pip install numpy pandas
pip install openpyxl
pip uninstall openpyxl
pip list           # show installed packages
```

## 42. Standard Library Tour

Python comes with a huge library of modules for performing common tasks such as sending
emails, working with date/time, generating random values, etc.

### Commonly used built-in modules
| Module | Used For |
|---|---|
| `math` | Mathematical operations |
| `random` | Generating random numbers |
| `datetime` | Working with dates & times |
| `os` | Interacting with the operating system |
| `sys` | System-specific parameters & functions |

### The random module
```python
import random

random.random()            # returns a float between 0 to 1
random.randint(1, 6)       # returns an int between 1 to 6

members = ['John', 'Bob', 'Mary']
leader = random.choice(members)   # randomly picks an item

print(random.randint(1, 100))     # random number 1-100
```

### Popular libraries for data analysis
- **Pandas** — powerful Python data analysis toolkit
- **SciKit (scikit-learn)** — machine learning library
- **Seaborn** — statistical data visualization
- **SciPy** — open source system for science, mathematics and engineering
- **NumPy** — numerical computation
- **Matplotlib** — plotting and visualization

### Useful tooling
- **Debugging** — use `pdb`:
  ```python
  import pdb
  pdb.set_trace()
  ```
  After adding these lines your code runs in debug mode, where you can use commands like
  breakpoint, step through, step into.
- **Profiling** — use `cProfile`. It can be called from your code as well as from the
  interpreter. It gives you the number of function calls and the total time taken to run
  the script; results can be written to a file instead of stdout.
- **Static analysis** — `PyChecker` detects errors and gives warnings for style issues.
  Other tools to find bugs: `pylint` and `pyflakes`.
- **Unit testing** — `unittest` (see Part 7 note below).

### Running a Python script in Unix
Add this as the first line in the script file:
```python
#!/usr/local/bin/python
```
This tells Unix to use the Python interpreter to execute the script.

### Specifying source code encoding
By default every source file in Python is in **UTF-8** encoding. You can specify your own
encoding by adding this line after the `#!` line:
```python
# -*- coding: encoding -*-
```

---

# PART 7 — FILES & ERRORS

## 43. File Handling

### Opening & closing files

| Mode | Meaning |
|---|---|
| `'r'` | Read (default) |
| `'w'` | Write (overwrites file) |
| `'a'` | Append (adds to end) |
| `'r+'` | Read and Write |
| `'x'` | Exclusive creation (fails if file exists) |
| `'b'` | Binary mode (append to another mode, e.g. `'rb'`) |

```python
file = open("data.txt", "r")
content = file.read()
file.close()

# Better way - auto closes the file
with open("data.txt", "r") as file:
    content = file.read()
```

**Always prefer the `with` statement.** It is used for **context management** — ensuring
proper acquisition and release of resources. It calls `__enter__` at the start and
`__exit__` at the end, **even if an exception occurs**, so the file is always closed.

### Writing to a file
```python
with open("data.txt", "w") as file:
    file.write("Hello Python!\n")
    file.write("Learning file handling.")
```

## 44. Exception Handling

Errors that occur during execution (runtime) are called **exceptions**. If not handled,
they crash the program. An exception is an error that occurs during the execution of a
program and **disrupts the normal flow**.

### Common built-in exceptions
| Exception | Meaning |
|---|---|
| `ZeroDivisionError` | Division by zero |
| `ValueError` | Invalid value |
| `TypeError` | Wrong data type |
| `FileNotFoundError` | File not found |
| `IndexError` | Index out of range |
| `KeyError` | Key not found in dict |
| `AttributeError` | Attribute does not exist |
| `IndentationError` | Bad indentation |

### try / except
The **try-except block** is used to catch and handle exceptions so that the program
doesn't crash.

```python
try:
    x = 10 / 0
    print(x)
except ZeroDivisionError:
    print("Cannot divide by zero!")
print("Program continues...")

# Output:
# Cannot divide by zero!
# Program continues...
```

### try / except / finally
The **`finally` block** contains code that executes **no matter what** — whether an
exception occurred or not. It is great for cleanup code.

```python
try:
    num = int(input("Enter a number: "))
    print(10 / num)
except ZeroDivisionError:
    print("Can't divide by zero!")
except ValueError:
    print("Please enter a valid number!")
finally:
    print("Execution complete.")
```

```python
try:
    f = open("data.txt")
    content = f.read()
except FileNotFoundError:
    print("File not found!")
finally:
    print("This will always execute.")

# Output:
# File not found!
# This will always execute.
```

Mosh's version:
```python
try:
    age = int(input('Age: '))
    income = 20000
    risk = income / age
    print(age)
except ValueError:
    print('Not a valid number')
except ZeroDivisionError:
    print('Age cannot be 0')
```

### The full flow: try / except / else / finally
- **`try`** — holds code that might raise an exception.
- **`except`** — catches and handles matching exceptions.
- **`else`** — runs **only if no exception occurred** in try.
- **`finally`** — **always runs**, whether or not an exception occurred; used for cleanup
  like closing files or releasing locks, even if the function returns early.

**Ordering matters:** except clauses are checked top to bottom, and the first matching one
runs — so **more specific exception types must be listed before more general ones** (e.g.
`except ValueError` before `except Exception`), or the specific handler will never be
reached.

### The raise keyword
`raise` is used to **manually throw an exception**.

```python
def check_age(age):
    if age < 18:
        raise ValueError("Age must be 18 or above!")
    else:
        print("Access granted")

check_age(16)      # Raises ValueError
```

```python
if student_score < 0:
    raise ValueError("Score can not be negative")
```

If you don't want to stop the program, you can just catch the error condition, print a
message and continue:

```python
try:
    age = 18 + 'duration'
except:
    print("duration has to be a number")
age = 18
print(age)
```

### Syntax Errors vs Exceptions

| Syntax Errors | Exceptions |
|---|---|
| Occur when the code violates Python grammar rules | Occur during the execution of a valid program |
| Detected by the interpreter **before** execution | Caused by **runtime** conditions |
| Prevent the program from running at all | Can be handled using try-except |
| Example: missing colon, unmatched parentheses, indentation error | Example: division by zero, file not found, invalid input |
| `if True` ← missing colon | `x = 10 / 0` ← runtime exception |

**Quick tips**
- Use `try-except` to handle errors gracefully.
- Always add `finally` to clean up resources.
- **Never ignore exceptions — handle them!**
- Exceptions are not failures, they are opportunities to make your code stronger.

### Unit testing (related)
You can use `unittest` (or `unittest2`) to create and run unit tests, and even automate
them. Main components:
1. **Test fixture** — preparation methods required to run a test; can also perform
   post-test cleanup.
2. **Test case** — the main unit test run on a piece of code. Use the `TestCase` base
   class to create new test cases.
3. **Test suite** — aggregate your unit test cases.
4. **Test runner** — executes unit tests and produces reports of the test run.

---

# PART 8 — OBJECT-ORIENTED PROGRAMMING

## 45. Why OOP

**Object-Oriented Programming (OOP)** is a programming paradigm that **organizes code
around Objects instead of functions and logic**.

An **Object** is a real-world entity that has **state (data)** and **behavior (methods)**.

**In simple words:** OOP helps us model real-world things in a program.

### Think like an interviewer
- What real-world problem does OOP solve?
- How does it make our code better?
- Why is Python a great language for OOP?

→ It models real-world entities.
→ It makes code reusable, modular and easy to maintain.
→ It helps in managing complexity.
→ Python supports OOP in a simple and powerful way.

### Real-world analogy: a BANK
Think of a **BANK**. A bank has **customers**. Each customer has an **account**. An account
has a **balance**. We can **deposit**, **withdraw** and **check balance**. These are the
**data (state)** and **actions (behavior)** of the account object.

```
 Customer  →  BANK  →  Balance
              Account
                ↓
   ┌────────────┼────────────┐
   ↓            ↓            ↓
Deposit    Withdraw    Check Balance
```

### Key benefits of OOP
| Benefit | Meaning |
|---|---|
| **Reusability** | Reuse classes and objects in different parts of the program |
| **Modularity** | Break large problems into smaller, manageable objects |
| **Maintainability** | Easy to update and maintain code in the long run |
| **Scalability** | Easy to extend functionality without breaking existing code |
| **Reduces complexity** | Better organization makes complex systems easier to handle |

### Python example: bank account
```python
class BankAccount:
    def __init__(self, customer, balance):
        self.customer = customer      # state
        self.balance = balance        # state

    def deposit(self, amount):
        self.balance += amount        # behavior

    def withdraw(self, amount):
        if amount <= self.balance:
            self.balance -= amount    # behavior
        else:
            print("Insufficient Balance!")

    def get_balance(self):
        return self.balance           # behavior
```

### How this maps to the real world
| OOP Term | Meaning | Bank Example |
|---|---|---|
| **Class** | Blueprint / Template | `BankAccount` (a blueprint) |
| **Object** | Real-world instance | My Account, Your Account |
| **Attribute (Data)** | State of the object | `customer`, `balance` |
| **Method (Function)** | Behavior / Actions | `deposit()`, `withdraw()`, `get_balance()` |

> **Interview tip:** Always relate OOP concepts to real-life examples. Say: *"It helps
> organize code like real-world things."* Focus on Objects, their state and behavior.

**Is Python OOP or functional?** Python uses most of the Object Oriented programming
concepts, but you can also do functional programming in Python. Experts call Python a
**multi-paradigm** programming language — you can do functional, procedural,
object-oriented and imperative programming with it.

## 46. Class vs Object

**Blueprint vs Real-world Instance.**

### CLASS
- A class is a **blueprint or template** for creating objects.
- It defines the **attributes (data)** and **methods (behavior)** that the objects will have.

### OBJECT
- An object is a **real-world instance** of a class.
- It has its own **identity**, **state (data)** and **behavior**.

### Real-world analogy
Think of a class as the **design of a CAR**. It describes what a car can do and what
features it has. Objects are the **actual cars** built using that design.

```
CLASS (BLUEPRINT)        OBJECTS (REAL CARS)
   Car Class        →    My Car (Object)  |  Your Car (Object)
   [blueprint]           KA01AB1234       |  KA05CD5678
```

### Python example
```python
# 1. Class (Blueprint)
class Car:
    def __init__(self, brand, color, model):
        self.brand = brand          # attribute
        self.color = color          # attribute
        self.model = model          # attribute

    def start(self):
        return f"{self.brand} {self.model} started!"

# 2. Objects (Real-world cars)
my_car = Car("Toyota", "Red", "Glanza")
your_car = Car("Honda", "Blue", "City")

print(my_car.start())      # Toyota Glanza started!
print(your_car.start())    # Honda City started!
```

### Key differences
| Aspect | Class | Object |
|---|---|---|
| **Definition** | Blueprint or template | Real-world instance |
| **Exists in Memory** | Once | Many times |
| **Created Using** | `class` keyword | Constructor (`__init__()`) |
| **Example** | `Car` | `my_car`, `your_car` |
| **Memory Allocation** | No memory for data | Has memory for data |
| **Purpose** | Defines structure | Uses structure |

### What a Car class defines
- **ATTRIBUTES (DATA):** `brand`, `color`, `model`
- **METHODS (BEHAVIOR):** `start()`, `stop()`, `drive()`
- **OBJECTS (INSTANCES):** `my_car`, `your_car`, many more…

Mosh's version:
```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def move(self):
        print("move")

point1 = Point(10, 5)
point2 = Point(2, 4)
```

When a function is part of a class, we refer to it as a **method**.

> **Interview tip:** Class is the plan. Object is the product built using the plan.
> Multiple objects can be created from one class.
>
> **Key point:** Classes help in code reuse. Objects make the code real and useful. OOP is
> all about modeling real-world things!
>
> **Memory tip:** Class = Blueprint (e.g. house design). Object = Actual thing built from
> it (e.g. real house).

## 47. self and `__init__()`

**Every object needs an identity and a start.**

### self
- `self` refers to the **current object instance**.
- It lets us access attributes and methods inside the class.

### `__init__()`
- A special method (**constructor**).
- **Runs automatically when an object is created.**
- Used to **initialize attributes**.

### Example: game character
Every game character has a name, health and level. We'll create a class to represent our
character.

```python
class GameCharacter:
    def __init__(self, name, health, level):
        # self refers to the current object
        self.name = name        # attribute
        self.health = health    # attribute
        self.level = level      # attribute

    def introduce(self):
        print(f"{self.name} | Level {self.level} | "
              f"Health: {self.health}")

# Creating an object (instance)
hero = GameCharacter("Arjun", 100, 1)
hero.introduce()
# Output: Arjun | Level 1 | Health: 100
```

### How it works
1. **Object is created** — `hero = GameCharacter("Arjun", 100, 1)`
2. **`__init__()` runs automatically** —
   `self.name = "Arjun"`, `self.health = 100`, `self.level = 1`
3. **Object is ready to use** — `hero.introduce()`

### Visual memory
```
Class Blueprint              Object (hero)
GameCharacter      Creates
  name         ───────────→   name   : Arjun
  health                      health : 100
  level                       level  : 1
  introduce()
```

### Key takeaway
- `self` is the reference to the current object.
- `__init__()` initializes the object's state.
- **Attributes** hold the data.
- **Methods** define the behavior.

> **Remember:** `self` is like "me" inside the class. `__init__()` is like "setting things
> up" when a new object is born.

### The dunder convention
Python provides many built-in functions surrounded by double underscore `__` at the start
and end of the function name. Per Python documentation, the double `__` symbol is used for
**reserved names** of functions — also known as **system-defined names**. Important ones
include `object.__new__`, `object.__init__`, `object.__del__`.

## 48. Encapsulation

**Hide the Data, Expose the Behavior.**

### Concept
Encapsulation means **wrapping data (attributes) and methods (behavior) together in a
class and restricting direct access to some of the data**.

> Protect the data. Provide **controlled** access.

### Real-world analogy: a BANK ACCOUNT
A user **requests through methods**; the BankAccount holds the **internal balance**
(locked); the result is **safe and controlled access** to the money.

```
        BANK
User → BankAccount (Internal Balance 🔒) → Money
            ↓
  ┌─────────┼─────────┐
  ↓         ↓         ↓
deposit() withdraw() get_balance()
Add Money Remove Money Check Money
```

### Python example
```python
class BankAccount:
    def __init__(self, balance):
        self.__balance = balance      # private (encapsulated)

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
            print(f"Deposited: {amount}")
        else:
            print("Invalid amount!")

    def withdraw(self, amount):
        if 0 < amount <= self.__balance:
            self.__balance -= amount
            print(f"Withdrew: {amount}")
        else:
            print("Insufficient balance!")

    def get_balance(self):
        return self.__balance

# Usage
acc = BankAccount(1000)
acc.deposit(500)          # Deposited: 500
acc.withdraw(200)         # Withdrew: 200
print(acc.get_balance())  # 1300
```

### Access restriction
Direct access to `__balance` is **not allowed**:
```python
print(acc.__balance)
# AttributeError: 'BankAccount' object has no attribute '__balance'
```

**Why?** Because `__balance` is internal data. We can only interact with it using public
methods.

### How it works
```
User → deposit(500) → Validation (inside class) → __balance Updated Safely
```
*Data stays private. Access is controlled.*

### Key benefits
| Benefit | Meaning |
|---|---|
| **Data protection** | Prevents direct modification of important data |
| **Data validation** | We can validate data before updating it |
| **Easy to maintain** | Internal changes do not affect outside code |
| **Reduce complexity** | Users only interact with what is necessary |
| **Less error prone** | Controlled access leads to fewer bugs |

### Quick summary
- Wrap data and methods in a class.
- Make sensitive data private (`__`).
- Provide public methods to access or modify data.
- Control and validate all access through methods.

> **Interview tip:** Encapsulation is **not** about hiding data completely. It's about
> hiding the **implementation details** and showing only what is necessary.

### `_x` vs `__x` — single vs double underscore
Python has **no true access-control keywords**; conventions signal intent instead.

| `_x` (single underscore) | `__x` (double underscore) |
|---|---|
| Just a **convention** (weak private) | **Name mangling** (stronger private) |
| Can be accessed outside | Not directly accessible |
| Meant for "internal use" only | Access via `_ClassName__x` |

```python
class Demo:
    def __init__(self):
        self._x = 10

obj = Demo()
print(obj._x)     # 10  — works fine
```

```python
class Demo:
    def __init__(self):
        self.__x = 10

obj = Demo()
print(obj.__x)          # ✗ AttributeError
print(obj._Demo__x)     # 10
```

**Name mangling:** when an attribute name inside a class body starts with two leading
underscores (and at most one trailing underscore), e.g. `__value`, Python automatically
rewrites it internally to `_ClassName__value`. This makes accidental overriding by
subclasses less likely, though the attribute remains accessible if you know the mangled
name.

> **Tip:** Use `_x` for internal use, `__x` when you want stronger data hiding.

## 49. Inheritance

**Reusing Code. Extending Behavior.**

### Concept
Inheritance allows a new class (**child / subclass**) to acquire the properties and
behavior of an existing class (**parent / superclass**).

- ✅ Reusability
- ✅ Extensibility
- ✅ Establishes an **IS-A** relationship

> Dog **IS-A** Animal
> Cat **IS-A** Animal

### Real-world analogy: ANIMALS
```
              Animal
        (Parent / Superclass)
     Animal provides common features.
     Specific animals add their own.
                 │
        ┌────────┴────────┐
        ↓                 ↓
       Dog               Cat
  (Child Class)     (Child Class)
   • barks           • meows
   • wags tail       • purrs
```

### Python example
```python
# Parent Class
class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(f"{self.name} is eating.")

    def sleep(self):
        print(f"{self.name} is sleeping.")

# Child Class: Dog
class Dog(Animal):              # Inherits from Animal
    def bark(self):
        print(f"{self.name} says Woof! 🐶")

# Child Class: Cat
class Cat(Animal):              # Inherits from Animal
    def meow(self):
        print(f"{self.name} says Meow! 🐱")

# Usage
dog = Dog("Buddy")
cat = Cat("Whiskers")

dog.eat()       # Inherited method
dog.sleep()     # Inherited method
dog.bark()      # Dog specific

cat.eat()       # Inherited method
cat.sleep()     # Inherited method
cat.meow()      # Cat specific
```

**Sample output**
```
Buddy is eating.
Buddy is sleeping.
Buddy says Woof! 🐶
Whiskers is eating.
Whiskers is sleeping.
Whiskers says Meow! 🐱
```

### How inheritance works
1. `Animal` defines common attributes and methods (`name`, `eat()`, `sleep()`).
2. `Dog` and `Cat` inherit from `Animal`.
3. They reuse what `Animal` provides and add their own unique behavior
   (Dog adds `bark()`, Cat adds `meow()`).

> Avoids code duplication and promotes reusability.

### Key points
| Concept | Meaning |
|---|---|
| **IS-A Relationship** | Dog IS-A Animal; Cat IS-A Animal |
| **Code Reusability** | Reuse methods like `eat()`, `sleep()` |
| **Extensibility** | Add new methods without modifying the parent class |
| **Hierarchy** | Build a natural hierarchy of classes |

### Mosh's minimal example
Inheritance is a technique to remove code duplication. We create a base class to define
the common methods and then have other classes inherit these methods.

```python
class Mammal:
    def walk(self):
        print("walk")

class Dog(Mammal):
    def bark(self):
        print("bark")

dog = Dog()
dog.walk()      # inherited from Mammal
dog.bark()      # defined in Dog
```

### Method overriding
```python
class Animal:
    def speak(self):
        print("Some sound")

class Dog(Animal):              # inherits from Animal
    def speak(self):            # overrides parent method
        print("Woof!")

Dog().speak()             # Woof!
```

The child class provides its own implementation. The method name is the same, but the
behavior is different.

```python
class Animal:
    def speak(self):
        print("Animal makes sound")

class Dog(Animal):
    def speak(self):
        print("Dog barks")

a = Animal()
d = Dog()
a.speak()    # Animal makes sound
d.speak()    # Dog barks
```

> **Tip:** Override only when behavior **needs to change**, not just to reuse.

### super() and multiple inheritance
- `super()` calls the **next class in the Method Resolution Order (MRO)**, not simply "the
  parent". This makes cooperative multiple inheritance work correctly.
- Inspect the order with `ClassName.__mro__` or `ClassName.mro()`. Python uses the **C3
  linearization** algorithm.
- A **mixin** is a class designed to be combined with others via multiple inheritance to
  add a specific piece of reusable behavior, without being meant to stand alone.

### Checking subclass relationships
```python
issubclass(bool, int)     # True
```

### Composition vs Inheritance
- **Inheritance** models an **"is-a"** relationship, where a subclass extends and
  specializes a parent class.
- **Composition** models a **"has-a"** relationship, where an object contains and
  delegates to other objects.
- **Composition is often preferred** for flexibility, since it avoids tight coupling to a
  rigid class hierarchy.

> **Interview tip:** Use inheritance when classes share common behavior. **Prefer
> composition over inheritance when possible** (flexibility). Always ask: IS-A
> relationship or NOT?

## 50. Polymorphism

**One Interface, Many Forms.**

### Concept
Polymorphism (many forms) allows objects of **different classes** to be treated as objects
of a **common type** through a **common method**.

> Same method name, different behavior.

### Real-world analogy: NOTIFICATION SYSTEM
Different channels, same action: `send()`.

```
   Email          SMS           Push
   send()        send()        send()
```

### Python example
```python
# Base Class (Interface)
class Notification:
    def send(self):
        pass

# Different implementations
class Email(Notification):
    def send(self):
        print("Sending Email")

class SMS(Notification):
    def send(self):
        print("Sending SMS")

class Push(Notification):
    def send(self):
        print("Sending Push Notification")

# Using polymorphism
notifications = [Email(), SMS(), Push()]

for notification in notifications:
    notification.send()
```

**Sample output**
```
Sending Email
Sending SMS
Sending Push Notification
```

### How polymorphism works
```
Client Code  →  Notification Interface  →  Different Objects
Calls send()        send()                 Email | SMS | Push
                                     Different behavior, same method name!
```

> The client doesn't care what type it is. It only cares that it can `send()`.

### Another example
```python
class Cat:
    def sound(self):
        return "Meow"

class Dog:
    def sound(self):
        return "Bark"

for animal in [Cat(), Dog()]:
    print(animal.sound())     # Meow Bark
```

### Key benefits
| Benefit | Meaning |
|---|---|
| **Flexibility** | Add new notification types easily |
| **Extensibility** | Open for extension, closed for modification |
| **Clean code** | Works with interface, not implementation |
| **Loose coupling** | Client is independent of concrete classes |

> **Interview tip:** Polymorphism is achieved through **method overriding**. Python uses
> **Duck Typing**: *"If it walks like a duck and quacks like a duck, it's a duck."* Focus
> on behavior, not the actual type.

**Duck typing** is a concept where the type of an object is less important than the
methods or attributes it has. If an object behaves like a duck (has the needed methods),
Python treats it as one. This allows flexible, dynamic code without strict type checking —
enabling polymorphism **without inheritance**.

**Quick check:** *Why is polymorphism useful in real projects?*
→ It allows different components to work together seamlessly through a common interface.

## 51. Abstraction

**Focus on What, Not How.**

### Concept
Abstraction means **showing only the essential part to the user and hiding the internal
implementation details**.

> The user uses the feature, but doesn't need to know how it works inside.

### Real-world analogy: a PAYMENT SYSTEM
The user says "I just want to pay." The `Payment process()` hides the implementation.
Different payment methods (Stripe / UPI / Card) are hidden from the user.

> The user only sees `process()`, not the complex steps inside.

### Python example
```python
from abc import ABC, abstractmethod

class Payment(ABC):
    @abstractmethod
    def process(self, amount):
        pass

# Different implementations (hidden from user)
class StripePayment(Payment):
    def process(self, amount):
        print(f"Processing ₹{amount} via Stripe")

class UPIPayment(Payment):
    def process(self, amount):
        print(f"Processing ₹{amount} via UPI")

class CardPayment(Payment):
    def process(self, amount):
        print(f"Processing ₹{amount} via Card")

# Client code (user)
def make_payment(payment: Payment, amount):
    payment.process(amount)
```

### How abstraction works
```
USER CODE                          BEHIND THE SCENES
payment = UPIPayment()             UPIPayment.process(500)
make_payment(payment, 500)                  ↓
# User only calls process()        Connect to UPI gateway
                                            ↓
                                     Verify & Process
                                            ↓
                                     Complete Payment ✅
```

> The user doesn't need to know these steps. They only care that the payment is successful!

### The abc module
The `abc` (Abstract Base Classes) module provides infrastructure for defining abstract
base classes. Using `@abc.abstractmethod` you declare methods subclasses **must**
implement. A class with unimplemented abstract methods **cannot be instantiated** — it
raises `TypeError`. ABCs enforce interface contracts throughout a class hierarchy.

Combining `@property` with `@abstractmethod` declares an **abstract property**, requiring
subclasses to provide a concrete implementation.

### Benefits of abstraction
| Benefit | Meaning |
|---|---|
| **Reduces complexity** | Shows only what is necessary, hides the unnecessary details |
| **Improves security** | Hides sensitive implementation details |
| **Easy to extend** | New payment methods can be added without changing user code |
| **Maintainable code** | Internal changes don't affect the user or other parts of the system |

### Summary
- Abstraction hides the **"how"** and shows the **"what"**.
- User interacts with high-level code.
- Implementation can change without affecting the user.
- It helps in building clean, secure and maintainable code.

> **Interview tip:** Look for keywords like *interface*, *abstract*, *hide*,
> *implementation*, *essential*, *contract*. Abstraction is about **managing complexity by
> showing only the important part**.

## 52. Operator Overloading

Operator overloading allows custom classes to define behavior for **built-in operators**
using **dunder (double-underscore) methods**.

| Dunder | Operator |
|---|---|
| `__add__` | `+` |
| `__sub__` | `-` |
| `__mul__` | `*` |
| `__and__` | `&` |
| `__or__` | `\|` |
| `__xor__` | `^` |
| `__lshift__` | `<<` |
| `__rshift__` | `>>` |
| `__invert__` | `~` |
| `__lt__` | `<` |
| `__eq__` | `==` |
| `__len__` | `len()` |
| `__contains__` | `in` |

This allows objects to integrate naturally with Python syntax.

### Worked example from the handwritten notes
```python
class Geek:
    def __init__(self, value):
        self.value = value

    def __and__(self, obj):
        print("And operator overloaded")
        if isinstance(obj, Geek):
            return self.value & obj.value
        else:
            raise ValueError("Must be a object of class Geek")

    def __or__(self, obj):
        print("Or operator overloaded")
        if isinstance(obj, Geek):
            return self.value | obj.value
        else:
            raise ValueError("Must be a object of class Geek")

    def __xor__(self, obj):
        print("XOR operator overloaded")
        if isinstance(obj, Geek):
            return self.value ^ obj.value
        else:
            raise ValueError("Must be a object of class Geek")

    def __lshift__(self, obj):
        print("lshift operator overloaded")
        if isinstance(obj, Geek):
            return self.value << obj.value
        else:
            raise ValueError("Must be a object of class Geek")

    def __invert__(self):
        print("Invert operator overloaded")
        return ~self.value

# Driver's code
if __name__ == "__main__":
    a = Geek(10)
    b = Geek(12)
    print(a & b)
    print(a | b)
    print(a ^ b)
    print(a << b)
    print(a >> b)
    print(~a)

# Output:
# And operator overloaded
# 8
# Or operator overloaded
# 14
# Xor operator overloaded
# 8
# lshift operator overloaded
# 40960
# rshift operator overloaded
# 8
# Invert operator overloaded
# -11
```

### `__str__` vs `__repr__`
- **`__str__`** returns a human-readable string for end users, used by `print()` and `str()`.
- **`__repr__`** returns an unambiguous developer-facing representation, used by the
  interpreter and `repr()`.
- If only `__repr__` is defined, it serves as the fallback for `__str__`.
- Best practice: `__repr__` should return a string that could recreate the object.

## 53. Class Variables vs Instance Variables

- A **class variable** is defined directly inside the class (outside methods) and is
  **shared across all instances**.
- An **instance variable** is defined inside `__init__` using `self.variable` and is
  **unique to each instance**.
- Modifying a class variable via an instance creates a new instance variable that
  **shadows** the class variable for that instance only.

### self vs cls
- `self` → **instance (object)** — works on object data (each object has its own copy)
- `cls` → **class** — works on class data (shared by all objects)

```python
class Counter:
    count = 0

    def __init__(self):
        self.value = 1

    def inc_instance(self):
        self.value += 1

    def inc_class(cls):
        cls.count += 1

c1 = Counter()
c2 = Counter()
c1.inc_instance()
c1.inc_class()
c2.inc_class()

# Output:
# c1.value  → 2
# c2.value  → 1
# Counter.count → 2
```

> **Tip:** Use `self` for instance data, `cls` for shared data or alternate constructors.

### @staticmethod vs @classmethod
- **`@staticmethod`** defines a method with **no implicit first argument** — a plain
  function namespaced inside a class.
- **`@classmethod`** receives **`cls`** (the class itself) as the first argument and can
  access or modify class-level state. Commonly used as an **alternative constructor**.

### @property
The `@property` decorator allows a method to be **accessed like an attribute**. It enables
getter, setter and deleter functionality with `@property`, `@name.setter` and
`@name.deleter`. This enforces encapsulation by validating or computing values on access
without exposing internal implementation details.

## 54. Common OOP Traps

Small details, big impact in interviews.

### 1. self vs cls
Covered above — `self` → object level; `cls` → class level.

### 2. `__init__()` — the constructor trap
`__init__()` runs automatically when an object is created.

```python
class Book:
    def __init__(self, title):
        self.title = title
        print("Book created!")

b = Book("Python OOP")
# Output: Book created!
print(b.title)
# Python OOP
```

- If `__init__()` is **missing** → the object is **still created**.
- If **parameters are wrong** → **`TypeError`**.

> **Tip:** `__init__` is for **initialization**, not for **creating** new objects.
> (`__new__` creates and returns a new instance, called *before* `__init__`. `__init__`
> then initializes the already-created instance.)

### 3. Method overriding
Covered above — child method overrides parent method; method name same, behavior different.

> **Tip:** Override only when behavior needs to change, not just to reuse.

### 4. `_x` vs `__x`
Covered in Encapsulation above.

### Quick recap table
| Trap | Rule |
|---|---|
| **self vs cls** | `self` → object level; `cls` → class level |
| **`__init__()`** | Runs automatically. Initialize, don't create. |
| **Overriding** | Same method name, different behavior. |
| **`_x` vs `__x`** | `_x` → weak convention; `__x` → name mangling |

### Common mistakes
| ✗ Mistake | ✓ Fix |
|---|---|
| Using `self` in class methods | Always use `cls` — `@classmethod def create(cls): pass` |
| Forgetting `__init__` params → Mismatch → `TypeError` | `__init__(self, name)` then `obj = Class()` ✗ |
| Overriding by mistake — changing behavior unintentionally | Check before overriding |
| Accessing `__x` directly → leads to `AttributeError` | Use `_ClassName__x` |

> **Interview tip:** Interviewers love to test edge cases. Small mistakes in OOP concepts
> signal lack of clarity. Be confident with these details — they are high scoring.

### Mini challenge — predict the output
```python
class Animal:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def __str__(self):
        return f"{self.name} ({self.age} yrs)"

    def __add__(self, other):
        return Animal(self.name + other.name,
                      self.age + other.age)      # Default behavior

class Dog(Animal):
    def __init__(self, name, age, breed):
        super().__init__(name, age)              # call super()
        self.breed = breed

    def __str__(self):
        return f"{self.name} ({self.age} yrs) - {self.breed}"

    def __add__(self, other):
        # Override + to keep breed of the first dog
        new = super().__add__(other)             # uses Animal.__add__
        return Dog(new.name, new.age, self.breed)

# Test case
d1 = Dog("Buddy", 3, "Labrador")
d2 = Dog("Max", 2, "Beagle")
d3 = d1 + d2
print(d3)
```

**Think step-by-step:**
1. `d1 + d2` calls `Dog.__add__()`
2. Inside `Dog.__add__()` it calls `super().__add__(other)` (i.e. `Animal.__add__`)
3. `Animal.__add__()` adds names and ages: Name = "BuddyMax", Age = 3 + 2 = 5
4. Back in `Dog.__add__()`, creates a new Dog with Name "BuddyMax", Age 5, Breed from
   `d1` → "Labrador"

**Expected output:**
```
BuddyMax (5 yrs) - Labrador
```

**Key concepts tested:** Method Overriding (`__add__`), `super()` to call parent behavior,
Operator Overloading (`+`), Inheritance (Dog is-a Animal).

> **Interview tip:** Always check if a child class overrides a method. Look for `super()`
> usage and why it's used. Understand how special methods (`__add__`, `__str__`, etc.)
> behave.
>
> **Remember:** OOP is all about behavior + relationships + real-world modeling!

## 55. All Four Pillars in One System

### The 4 pillars at a glance

| Pillar | One line | Memory trick |
|---|---|---|
| **1. Encapsulation** | Hide data, control access. Keep data safe. | Think **"Capsule"** — data is inside, protected like a capsule. |
| **2. Inheritance** | Reuse code, build hierarchy. DRY Principle. | Think **"Family Tree"** — child gets nature from parent. |
| **3. Polymorphism** | Same interface, different behavior. One interface, many forms. | Think **"Many Shapes, One Name"** — same name, different behavior. |
| **4. Abstraction** | Hide complexity, show what's important. Focus on essentials. | Think **"Remote Control"** — you only see buttons, not the complex circuits inside. |

**Remember:** Encapsulation – Secure · Inheritance – Reuse · Polymorphism – Flexibility ·
Abstraction – Simplicity

### Syntax quick reference
```python
# 1. ENCAPSULATION
class Account:
    def __init__(self):
        self.__balance = 0        # private

    def deposit(self, amt):
        if amt > 0:
            self.__balance += amt

    def get_balance(self):
        return self.__balance
# Access via methods only
# acc._Account__balance  ✗

# 2. INHERITANCE
class Animal:
    def speak(self):
        return "..."

class Dog(Animal):
    def speak(self):
        return "Bark"

d = Dog()
d.speak()      # Bark

# 3. POLYMORPHISM
class Notification:
    def send(self):
        pass

class Email(Notification):
    def send(self):
        return "Email sent"

n = Email()
n.send()       # Email sent

# 4. ABSTRACTION
from abc import ABC, abstractmethod

class Payment(ABC):
    @abstractmethod
    def process(self, amount):
        pass

class UPI(Payment):
    def process(self, amount):
        return "Paid via UPI"
```

### One-liner recap
| Pillar | Recap | Syntax cue |
|---|---|---|
| **Encapsulation** | Hide data, expose behavior | `self.__x = 10` |
| **Inheritance** | Child class inherits parent | `class B(A): pass` |
| **Polymorphism** | Same method, different forms | `obj.method()` |
| **Abstraction** | Hide details, show essentials | `@abstractmethod` |

### Interview golden rules
- ✅ Always prefer **composition**, then inheritance.
- ✅ Use **abstraction** to reduce complexity.
- ✅ **Polymorphism** makes code flexible.
- ✅ **Encapsulation** protects your data.
- ⭐ Write clean code, think like a designer!

> **Quick tip:** Explain with examples. Draw diagrams if needed. Keep it simple and clear!

---

### Worked system 1 — Online shopping system

A complete system that uses all 4 OOP pillars together.

```
Customer → Browse & Add to Cart → Cart → Payment → Order Delivered
```

**1. ENCAPSULATION** — keep data safe inside classes and control access.
```python
class Order:
    def __init__(self, id):
        self.__order_id = id
        self.__amount = 0

    def add_item(self, item):
        self.__amount += item.price

    def get_total(self):
        return self.__amount
```
*Internal data (`__amount`) is hidden and protected. Access only via methods.*

**2. INHERITANCE** — create specific types of users from a common base.
```python
class User:
    def __init__(self, name):
        self.name = name

class Customer(User):
    def place_order(self):
        pass

class DeliveryPartner(User):
    def deliver_order(self):
        pass
```
*Customer and DeliveryPartner inherit from User.*

**3. POLYMORPHISM** — same action, different payment methods.
```python
class Payment:
    def pay(self, amount):
        pass

class CardPayment(Payment):
    def pay(self, amount):
        print("Paying by Card")

class UPIPayment(Payment):
    def pay(self, amount):
        print("Paying by UPI")
```
*Different payment types use the same `pay()` method.*

**4. ABSTRACTION** — hide complex steps, show only what's important.
```python
from abc import ABC, abstractmethod

class PaymentGateway(ABC):
    @abstractmethod
    def process_payment(self, amount):
        pass

# Client uses only this interface
```
*Client calls `process_payment()` without knowing the details.*

**Class overview**
```
User (Base Class)          Order                    Payment (Parent Class)
 - name          ←-------  - order_id      ◇------  + pay(amount)
 - email                   - items                         ↑
 + login()                 - __amount              ┌───────┴───────┐
      ↑                    + add_item()        CardPayment    UPIPayment
 ┌────┴────┐               + get_total()       + pay(amount)  + pay(amount)
Customer  DeliveryPartner        ◇
- address - vehicle          PaymentGateway
- cart    - location         (Interface)
+ browse()+ accept_order()   + process_payment()
+ place_order() + deliver_order()  (abstract)

---→ is-a       ──── uses/has
```

**Example flow**
1. Customer adds item → 2. Places order → 3. `Payment.pay()` (Polymorphism) →
4. `PaymentGateway.process_payment()` (Abstraction) → 5. Order stored safely
(Encapsulation) → 6. DeliveryPartner delivers (Inheritance)

**Key benefits:** Maintainable, Reusable, Flexible, Scalable, Less Error Prone.

> **Interview tip:** Real projects use all 4 pillars together. Always think: How can I make
> my system safe, reusable, flexible and easy to maintain? Don't use inheritance or
> abstraction if not needed.

---

### Worked system 2 — Food delivery app

```
Customer → Place Order → Order (Items, Address, Payment) → Delivery Partner → Order Delivered
```

**Core classes:** Customer · Order · DeliveryPartner · Payment (Abstraction)

**1. ENCAPSULATION** — keep order and payment data safe and controlled.
```python
class Order:
    def __init__(self, items, total):
        self.__items = items
        self.__total = total          # private data

    def get_total(self):
        return self.__total

    def add_item(self, item):
        self.__items.append(item)
```
*Data is hidden. Access only through methods.*

**2. INHERITANCE** — different user types share common features.
```python
class User:
    def __init__(self, name):
        self.name = name

    def login(self):
        print(f"{self.name} logged in")

class Customer(User):
    def place_order(self):
        print("Placing order...")

class DeliveryPartner(User):
    def deliver_order(self):
        print("Delivering order...")
```

**3. POLYMORPHISM** — same method name, different payment behavior.
```python
class Payment:
    def pay(self, amount):
        pass

class CardPayment(Payment):
    def pay(self, amount):
        print(f"Paid ₹{amount} via Card")

class UPIPayment(Payment):
    def pay(self, amount):
        print(f"Paid ₹{amount} via UPI")
```

**4. ABSTRACTION** — hide complex payment steps, expose a simple interface.
```python
from abc import ABC, abstractmethod

class PaymentGateway(ABC):
    @abstractmethod
    def process_payment(self, amount):
        pass

class StripeGateway(PaymentGateway):
    def process_payment(self, amount):
        print(f"Processing {amount} with Stripe")
```

**Mini code flow**
```python
customer = Customer("Riya")                    # Create customer
order = Order(items, address, total)           # Create order
order.add_item("Burger")                       # Add items
order.add_item("Fries")

pay = UPIPayment()   # or CardPayment/StripePayment — Polymorphism in action
pay.process_payment(order.get_total())         # Process payment (Abstraction)

partner = DeliveryPartner("Rahul")             # Assign delivery
partner.deliver_order(order)
```
*All four pillars working together in a real system.*

**Key benefits:** Secure & Safe (protects important data) · Reusable Code (shared code
through inheritance) · Flexible System (change payment method easily) · Easy to Maintain
(hide complexity, show simplicity).

> **Interview tip:** Think in terms of real-world systems. Identify objects, their data and
> behavior. Apply all 4 pillars wherever possible. Always prefer SOLID and clean design.

---

### OOP design practice scenarios

**1. Vehicle scenario** — design a system for different vehicles.
*Requirements:* create a base class `Vehicle`; child classes `Car` and `Bike`; each vehicle
should have `start()` and `stop()`; override `start()` in child classes.
```python
class Vehicle:
    def start(self):
        pass
    def stop(self):
        print("Vehicle stopped")

class Car(Vehicle):
    def start(self):
        print("Car started")

class Bike(Vehicle):
    def start(self):
        print("Bike started")

# Example Output:
# Car started
# Vehicle stopped
# Bike started
# Vehicle stopped
```
*Tests: Inheritance, Method Overriding, Polymorphism*

**2. Shape scenario** — design a system to calculate the area of different shapes.
*Requirements:* base class `Shape` having method `area()`; create `Circle` and `Rectangle`
classes; override `area()` in each class.
```python
class Shape:
    def area(self):
        pass

class Circle(Shape):
    def __init__(self, r):
        self.r = r
    def area(self):
        return 3.14 * self.r * self.r

class Rectangle(Shape):
    def __init__(self, l, b):
        self.l, self.b = l, b
    def area(self):
        return self.l * self.b

# Example Output:
# Circle Area: 78.5
# Rectangle Area: 50
```
*Tests: Abstraction, Method Overriding, Polymorphism*

**3. Payment scenario** — design a payment system.
*Requirements:* base class `Payment` with method `pay(amount)`; create `CreditCard`, `UPI`
and `Wallet` classes; each class implements payment in its own way.
```python
class Payment:
    def pay(self, amount):
        pass

class CreditCard(Payment):
    def pay(self, amount):
        print(f"Paid {amount} using Credit Card")

class UPI(Payment):
    def pay(self, amount):
        print(f"Paid {amount} using UPI")

class Wallet(Payment):
    def pay(self, amount):
        print(f"Paid {amount} using Wallet")

# Example Output:
# Paid 500 using Credit Card
# Paid 500 using UPI
# Paid 500 using Wallet
```
*Tests: Polymorphism, Abstraction*

**4. Database scenario** — design a simple database connection system.
*Requirements:* base class `Database` with `connect()` and `close()`; create `MySQL` and
`MongoDB` classes; implement connection in child classes.
```python
class Database:
    def connect(self):
        pass
    def close(self):
        pass

class MySQL(Database):
    def connect(self):
        print("Connecting to MySQL")
    def close(self):
        print("MySQL connection closed")

class MongoDB(Database):
    def connect(self):
        print("Connecting to MongoDB")
    def close(self):
        print("MongoDB connection closed")
```
*Tests: Inheritance, Method Overriding*

**What interviewers look for:**
- **Clear OOP concepts** — do you really understand the pillars?
- **Right design** — can you break the problem into classes?
- **Clean code** — is your code readable and maintainable?
- **Real-world thinking** — can you apply OOP to real scenarios?
- **Confidence** — can you explain your design clearly?

> **Interview tip:** Think before you code. Design comes first! Use all 4 pillars when
> possible. Keep your code simple, clean and well-structured.
>
> **Bonus advice:** Practise these patterns until they feel natural. Solve similar problems
> in your own way. Confidence comes from consistent practice!

---

# PART 9 — REFERENCE

## 56. Command Reference Tables

*(From the "Important Python Commands" sheet — Python is simple, powerful and beginner friendly.)*

### 1. Basic / general commands
| Command | Use |
|---|---|
| `print()` | Prints the output |
| `input()` | Takes input from the user |
| `type()` | Returns the data type |
| `len()` | Returns the length of an object |
| `id()` | Returns the identity of an object |
| `help()` | Shows the help documentation |
| `dir()` | Returns the list of attributes and methods |

### 2. Data type related
| Command | Use |
|---|---|
| `int()` | Converts to integer |
| `float()` | Converts to float |
| `str()` | Converts to string |
| `list()` | Converts to list |
| `tuple()` | Converts to tuple |
| `set()` | Converts to set |
| `dict()` | Converts to dictionary |
| `bool()` | Converts to boolean |

### 3. Math & numeric commands
| Command | Use |
|---|---|
| `abs(x)` | Absolute value of x |
| `round(x, n)` | Rounds x to n decimal places |
| `pow(x, y)` | Returns x**y |
| `max(iterable)` | Returns the maximum value |
| `min(iterable)` | Returns the minimum value |
| `sum(iterable)` | Returns the sum of all values |
| `sorted(iterable)` | Returns a sorted list |
| `divmod(x, y)` | Returns quotient and remainder |

### 4. String commands
| Command | Use |
|---|---|
| `s.upper()` | Converts to upper case |
| `s.lower()` | Converts to lower case |
| `s.title()` | Converts first letter of each word to capital |
| `s.strip()` | Removes leading and trailing spaces |
| `s.replace(old, new)` | Replaces old with new |
| `s.split(sep)` | Splits string by separator (default is space) |
| `"sep".join(iterable)` | Joins elements with separator |
| `s.find(sub)` | Returns first index of sub (or −1 if not found) |
| `s.count(sub)` | Counts occurrences of sub |
| `s.startswith(sub)` | Checks if string starts with sub (True/False) |
| `s.endswith(sub)` | Checks if string ends with sub (True/False) |

### 5. List commands
| Command | Use |
|---|---|
| `lst.append(x)` | Adds x at the end |
| `lst.insert(i, x)` | Inserts x at index i |
| `lst.extend(iterable)` | Extends list by adding elements from iterable |
| `lst.remove(x)` | Removes element x |
| `lst.pop(i)` | Removes and returns element at index i (default last) |
| `lst.clear()` | Removes all elements |
| `lst.index(x)` | Returns index of first occurrence of x |
| `lst.count(x)` | Counts occurrences of x |
| `lst.sort()` | Sorts the list in place |
| `lst.reverse()` | Reverses the list |

### 6. Dictionary commands
| Command | Use |
|---|---|
| `d.keys()` | Returns all keys |
| `d.values()` | Returns all values |
| `d.items()` | Returns key-value pairs |
| `d.get(key)` | Returns value for key (None if not found) |
| `d.update(d2)` | Updates dictionary with d2 key-value pairs |
| `d.pop(key)` | Removes key and returns its value |
| `d.popitem()` | Removes and returns last inserted key-value pair |
| `d.clear()` | Removes all items |

### 7. Set commands
| Command | Use |
|---|---|
| `s.add(x)` | Adds element x |
| `s.update(iterable)` | Adds elements from iterable |
| `s.remove(x)` | Removes element x (raises error if not found) |
| `s.discard(x)` | Removes element x (no error if not found) |
| `s.pop()` | Removes an arbitrary element |
| `s.clear()` | Removes all elements |
| `s.union(s2)` | Returns union of two sets |
| `s.intersection(s2)` | Returns intersection |
| `s.difference(s2)` | Returns difference (s − s2) |

### 8. Comparison operators
| Operator | Meaning |
|---|---|
| `==` | Equal to |
| `!=` | Not equal to |
| `>` | Greater than |
| `<` | Less than |
| `>=` | Greater than or equal to |
| `<=` | Less than or equal to |

> **Tips:** Practise these commands daily. The more you practise, the better you'll become!
> *"Code is like humor. When you have to explain it, it's bad."* — Cory House
> **Remember:** Understanding commands is the first step to becoming a Python Pro!

## 57. 40 Essential Python One-Liners

*(From "40 Essential Python Techniques Every Developer Needs" — AI without the PhD series
by Robbert van Vlijmen.)*

### Functional
| # | Technique | One-liner |
|---|---|---|
| 1 | **Range Sum** — calculate totals fast | `sum(range(1,101))` |
| 2 | **Swap** — swap variables instantly | `a, b = b, a` |
| 3 | **All** — verify every element | `all(x > 0 for x in lst)` |
| 4 | **Any** — check at least one | `any(x > 0 for x in lst)` |
| 5 | **Reduce** — sum iterable data | `reduce(lambda a, b: a + b, lst)` |
| 6 | **Filter** — filter unwanted items | `list(filter(None, lst))` |
| 7 | **Map** — transform each element | `list(map(str, lst))` |
| 8 | **Lambda** — define inline function | `f = lambda x: x * 2` |

### Files
| # | Technique | One-liner |
|---|---|---|
| 9 | **Read CSV** — read CSV faster | `pd.read_csv(f)` |
| 10 | **File Exists** — find file quickly | `os.path.exists(f)` |
| 11 | **List Files** — directory contents | `os.listdir(".")` |
| 12 | **Write JSON** — save data easily | `json.dump(data, open(f, "w"))` |
| 13 | **Read JSON** — load JSON easily | `json.load(open(f))` |
| 14 | **Line Count** — count file lines | `sum(1 for _ in open(f))` |
| 15 | **Write File** — write text quickly | `open(f, "w").write(text)` |
| 16 | **Read File** — read entire file | `open(f).read()` |

### Dicts
| # | Technique | One-liner |
|---|---|---|
| 17 | **Max by Value** — find highest value | `max(d, key=d.get)` |
| 18 | **Filter** — filter dictionary entries | `{k: v for k, v in d.items() if v > 0}` |
| 19 | **Values** — get all values | `list(d.values())` |
| 20 | **Keys** — get all keys | `list(d.keys())` |
| 21 | **Get Default** — retrieve safely | `d.get(k, 0)` |
| 22 | **Invert** — swap keys and values | `{v: k for k, v in d.items()}` |
| 23 | **Merge** — merge dictionaries | `{**d1, **d2}` |
| 24 | **Comprehension** — build collections | `{k: v for k, v in pairs}` |

### Lists
| # | Technique | One-liner |
|---|---|---|
| 25 | **Zip** — combine iterables together | `list(zip(a, b))` |
| 26 | **Enumerate** — iterate with index | `[(i, v) for i, v in enumerate(lst)]` |
| 27 | **Reverse** — reverse efficiently | `lst[::-1]` |
| 28 | **Sort** — return sorted list | `sorted(lst)` |
| 29 | **Unique** — remove duplicates | `list(set(lst))` |
| 30 | **Max/Min** — find extremes | `max(lst), min(lst)` |
| 31 | **Flatten** — flatten nested lists | `[x for sub in lst for x in sub]` |
| 32 | **Comprehension** — create using comprehension | `[x**x for x in range(5)]` |

### Strings
| # | Technique | One-liner |
|---|---|---|
| 33 | **f-string** — format readable text | `f"{name} is {age}"` |
| 34 | **Title Case** — capitalize each word | `s.title()` |
| 35 | **Is Palindrome** — check palindrome | `s == s[::-1]` |
| 36 | **Count Char** — count character frequency | `s.count("a")` |
| 37 | **Replace** — replace text easily | `s.replace("a", "b")` |
| 38 | **Strip Spaces** — remove extra spaces | `s.strip()` |
| 39 | **Join** — concatenate strings | `",".join(lst)` |
| 40 | **Uppercase** — convert to uppercase | `s.upper()` |

## 58. Practice Exercises

Work through these in order. Do not look at solutions until you've tried.

**Level 1 — Basics**
1. Print "Hello, World!"
2. Ask the user for their name and greet them.
3. Ask for two numbers and print their sum, difference, product and quotient.
4. Convert a temperature from Celsius to Fahrenheit.
5. Given a number, print whether it is even or odd.

**Level 2 — Control flow**
6. Print the numbers 1 to 10 using a `for` loop, then again using a `while` loop.
7. Print the multiplication table of a number the user enters.
8. Print numbers 1 to 20, skipping multiples of 3 (use `continue`).
9. Find the first number greater than 100 that is divisible by 7 (use `break`).
10. Grade calculator: `>=90` A, `>=75` B, `>=50` C, else F.
11. Print a right triangle of stars using nested loops.

**Level 3 — Data structures**
12. Reverse a string without using a loop.
13. Check whether a string is a palindrome.
14. Count how many times each character appears in a string.
15. Given a list of numbers, find the max, min and sum without built-ins, then with them.
16. Remove duplicates from a list.
17. Given two lists, produce a list of items in both (try it with sets too).
18. Build a dictionary of student names → marks; print the top scorer.
19. Flatten a nested list `[[1,2],[3,4],[5]]` into `[1,2,3,4,5]`.
20. Rewrite exercises 15–19 using comprehensions where possible.

**Level 4 — Functions**
21. Write `is_prime(n)`.
22. Write `factorial(n)` both iteratively and recursively.
23. Write a function with a default argument and call it both ways.
24. Write a function accepting `*args` that returns the average.
25. Write a function accepting `**kwargs` that prints a formatted profile.
26. Rewrite `is_even` as a lambda, then use it with `filter()`.

**Level 5 — Files & errors**
27. Write a list of names to a file, one per line; read it back.
28. Write a program that asks for a number and handles both `ValueError` and
    `ZeroDivisionError`.
29. Write a function that reads a file and returns `"File not found"` instead of crashing.

**Level 6 — OOP**
30. Create a `Student` class with name, roll number and marks, and a method to print details.
31. Add encapsulation: make `marks` private with a getter and a validating setter.
32. Create `Shape` with `area()`; subclass into `Circle` and `Rectangle`.
33. Create `Vehicle` → `Car`, `Bike` with overridden `start()`.
34. Create a `Payment` abstract base class with `CreditCard`, `UPI`, `Wallet`.
35. Build a mini library system: `Book`, `Member`, `Library` — borrow and return books,
    using all four pillars.

## 59. Suggested Learning Path

**Week 1 — Foundations**
Parts 1 & 2. Install Python and VS Code. Write and run 20 small scripts. Get comfortable
with `print()`, `input()`, variables, types and operators. Exercises 1–5.

**Week 2 — Control flow**
Part 3. `if/elif/else`, `while`, `for`, `range()`, `break`/`continue`/`pass`, nested loops.
Exercises 6–11. Do not move on until loops feel automatic.

**Week 3 — Data structures**
Part 4. Strings and their methods first, then lists, tuples, sets, dictionaries. Learn the
comparison table by heart — it is asked in nearly every interview. Exercises 12–20.

**Week 4 — Functions**
Part 5. Parameters vs arguments, default/keyword/variable-length arguments, `return`,
scope, lambda + map/filter/reduce. Exercises 21–26.

**Week 5 — Organizing code, files, errors**
Parts 6 & 7. Write your own module and import it. Build a small package. Practise
`try/except/else/finally`. Exercises 27–29.

**Week 6 — OOP**
Part 8. Class vs object first, then `self`/`__init__`, then the four pillars one at a time.
Finish with the two worked systems and the four design scenarios. Exercises 30–35.

**Week 7+ — Consolidate**
- Work through the interview questions in Part 4.
- Re-implement one of the worked systems from scratch without looking.
- Pick a small real project: a CLI to-do app, a file organizer, a CSV report generator.

**Habits that make the difference**
- Type code out by hand rather than copy-pasting it.
- Read the error message before doing anything else — Python's errors are informative.
- Follow **PEP 8**: `snake_case` for variables and functions, `PascalCase` for classes,
  4-space indentation, meaningful names.
- Use `print()` and `type()` liberally while learning; move to a debugger later.
- Explain a concept out loud as if teaching someone. Gaps surface immediately.

---


---

# Part 4 — Python interview questions

This is the companion to Part 3. Learn the concepts there first; use this to test yourself and prepare for interviews.


### How to use this
Go through it once, marking the questions you could not answer yourself. On the second pass, review only those. After 2–3 passes you will be well prepared for a technical interview on Python.

---

## TABLE OF CONTENTS

- [Set A — 50 Questions (Illustrated Slides)](#set-a)
  - Slide 1: Python Basics (Q1–5)
  - Slide 2: Data Types (Q6–10)
  - Slide 3: Operators (Q11–15)
  - Slide 4: Control Flow (Q16–20)
  - Slide 5: Functions (Q21–25)
  - Slide 6: Object Oriented Programming (Q26–30)
  - Slide 7: Advanced Python (Q31–35)
  - Slide 8: Exception Handling (Q36–40)
  - Slide 9: Modules & Packages (Q41–45)
  - Slide 10: Built-in Functions & Best Practices (Q46–50)
- [Set B — 50 Questions (Fresher to Senior)](#set-b)
- [Set C — 200 Questions (Advanced & Core Concepts)](#set-c)
- [Set D — OOP Interview Preparation](#set-d)
- [Rapid-Fire Revision Sheet](#rapid-fire)

---

<a name="set-a"></a>
# SET A — 50 PYTHON INTERVIEW QUESTIONS & ANSWERS



## Slide 1: Python Basics

**Q1. What is Python?**
Python is a high-level, interpreted, object-oriented programming language known for its
simple and readable syntax.

**Q2. What are Python's key features?**
- Easy to learn and use
- Interpreted language
- Dynamically typed
- Object-oriented
- Large standard library
- Cross-platform support

*Why Python?* Beginner friendly · Versatile · Huge community support · Used in Web, AI,
Data Science, Automation, and more.

**Q3. What is the difference between interpreted and compiled languages?**
Interpreted languages execute code **line by line**, while compiled languages convert the
entire program into **machine code** before execution.

| Interpreted | Compiled |
|---|---|
| Executes line by line | Compiles entire program first |
| No separate compilation step | Faster execution |
| Examples: Python, JavaScript | Examples: C, C++, Java |

**Q4. What is PEP 8?**
PEP 8 is Python's **style guide** that provides conventions for writing clean, readable and
consistent code.

*PEP 8 helps in:* improving code readability · maintaining consistency · collaborating
better in teams.

**Q5. What are variables in Python?**
Variables are names used to store data values in memory.

```python
x = 10                  # x is integer
name = "Python"         # name is string
is_fun = True           # is_fun is boolean
print(x, name, is_fun)
```

## Slide 2: Data Types

**Q6. What are Python's built-in data types?**
`int`, `float`, `complex`, `str`, `list`, `tuple`, `set`, `dict`, `bool`, `NoneType`

**Q7. What is the difference between a list and a tuple?**
List is **mutable** (can be changed). Tuple is **immutable** (cannot be changed after
creation).

| List | Tuple |
|---|---|
| Uses `[ ]` | Uses `( )` |
| Mutable | Immutable |
| Slower | Faster |
| More methods | Fewer methods |
| `lst = [1, 2, 3]`; `lst[0] = 10` ✓ | `tup = (1, 2, 3)`; `tup[0] = 10` ✗ |

**Q8. What is a dictionary?**
A dictionary stores data in **key-value pairs**.

```python
student = {"name": "John", "age": 22}
print(student["name"])     # John
student["age"] = 23
print(student)             # {'name': 'John', 'age': 23}
```

**Q9. What is a set?**
A set is an **unordered collection of unique elements**.

```python
numbers = {1, 2, 2, 3, 3, 4}
print(numbers)         # {1, 2, 3, 4}
numbers.add(5)
numbers.remove(2)
print(numbers)         # {1, 3, 4, 5}
```

**Q10. What is type casting?**
Type casting is the process of **converting one data type into another**.

```python
x = "10"                    # string
y = int(x)                  # type casting to int
z = float(y)                # type casting to float
print(x, type(x))           # 10 <class 'str'>
print(y, type(y))           # 10 <class 'int'>
print(z, type(z))           # 10.0 <class 'float'>
```

Common conversions: `int()` → to integer · `float()` → to float · `str()` → to string ·
`list()` → to list · `tuple()` → to tuple · `set()` → to set

## Slide 3: Operators

**Q11. What are arithmetic operators?**
Used to perform mathematical operations.

| Operator | Name | Example | Result |
|---|---|---|---|
| `+` | Addition | `5 + 3` | 8 |
| `-` | Subtraction | `5 - 3` | 2 |
| `*` | Multiplication | `5 * 3` | 15 |
| `/` | Division | `5 / 2` | 2.5 |
| `%` | Modulus | `5 % 2` | 1 |
| `**` | Exponent | `2 ** 3` | 8 |
| `//` | Floor Division | `5 // 2` | 2 |

**Q12. What is the difference between `=` and `==`?**
`=` is an **assignment** operator. `==` is a **comparison** operator.

```python
x = 10                # assignment (stores value)
y = 10                # assignment
print(x == y)         # True (comparison)
print(x = y)          # ✗ Syntax Error
```

**Q13. What are logical operators?**
They are used to combine conditional statements.

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `and` | True if both are True | `True and False` | False |
| `or` | True if any one is True | `True or False` | True |
| `not` | Reverses the result | `not True` | False |

**Q14. What is the modulus operator?**
The `%` operator returns the **remainder after division**.

```python
print(10 % 3)     # 1
print(25 % 4)     # 1
print(-10 % 3)    # 2  (remainder is always non-negative)
```

**Q15. What is operator precedence?**
Operator precedence determines the order in which operations are evaluated. Higher
precedence operators are evaluated first.

**Precedence order (High → Low):**
1. `( )` Parentheses
2. `**` Exponent
3. `+x`, `-x`, `~x` Unary plus, minus, bitwise NOT
4. `*`, `/`, `//`, `%` Multiplication, Division, Floor Division, Modulus
5. `+`, `-` Addition, Subtraction
6. `<`, `<=`, `>`, `>=`, `!=`, `==` Comparison
7. `not` Logical NOT
8. `and` Logical AND
9. `or` Logical OR
10. `=`, `+=`, `-=`, `*=`, `/=` Assignment operators

**Sample expression**
```
x = 2 + 3 * 4 ** 2
  = 2 + 3 * 16     (Step 1: 4 ** 2 = 16)
  = 2 + 48         (Step 2: 3 * 16 = 48)
  = 50             (Step 3: 2 + 48 = 50)
```

## Slide 4: Control Flow

**Q16. What is an if statement?**
An if statement executes a block of code only when the condition is True.

```python
age = 18
if age >= 18:
    print("You are eligible to vote.")
else:
    print("You are not eligible.")
```

**Q17. What is the difference between for loop and while loop?**
`for` loop is used to iterate over a **sequence** (list, tuple, string, etc.).
`while` loop is used to repeat a block of code as long as a **condition** is True.

| for Loop | while Loop |
|---|---|
| Used with a sequence | Used with a condition |
| Number of iterations is known | Number of iterations is unknown |
| Example: iterate over list, string, range | Example: user input, condition-based tasks |

**Q18. What does break do?**
The `break` statement is used to **exit the loop immediately**.

```python
for i in range(1, 6):
    if i == 3:
        break          # loop terminates here
    print(i)
# Output: 1 2
```

**Q19. What does continue do?**
The `continue` statement **skips the current iteration** and moves to the next iteration.

```python
for i in range(1, 6):
    if i == 3:
        continue       # skip the rest and go next
    print(i)
# Output: 1 2 4 5
```

**Q20. What is a nested loop?**
A loop inside another loop is called a nested loop. It is useful for working with
multi-dimensional data.

```python
for i in range(1, 4):          # Outer loop
    for j in range(1, 4):      # Inner loop
        print(f"i={i}, j={j}")

# Output:
# i=1, j=1 / i=1, j=2 / i=1, j=3
# i=2, j=1 / i=2, j=2 / i=2, j=3
# i=3, j=1 / i=3, j=2 / i=3, j=3
```

**Quick tips:** Use `if` to make decisions · Use `for` when you know how many times to loop
· Use `while` when the number of iterations is unknown · Use `break` to exit early · Use
`continue` to skip and move ahead · Nested loops are powerful — use them wisely.

## Slide 5: Functions

**Q21. What is a function?**
A function is a **reusable block of code** that performs a specific task.

```python
def greet():
    print("Hello, Python!")

greet()      # Function call
```

**Q22. What is the difference between parameters and arguments?**
**Parameters** are variables in the function **definition**. **Arguments** are the values
**passed** to the function when it is called.

```python
def add(a, b):          # a, b are parameters
    return a + b

result = add(5, 7)      # 5, 7 are arguments
print(result)           # Output: 12
```

**Q23. What is a return statement?**
A `return` statement sends a value back from the function to the caller.

```python
def square(x):
    return x * x

y = square(4)
print(y)     # Output: 16
```

**Q24. What are default arguments?**
Arguments with **predefined values** that are used if no value is passed.

```python
def greet(name="Guest"):
    return f"Hello, {name}!"

print(greet())              # Hello, Guest!
print(greet("Alice"))       # Hello, Alice!
```

**Q25. What is a lambda function?**
A lambda function is a small **anonymous** function defined using the `lambda` keyword.
Used for short, one-time functions.

```python
# Example 1
square = lambda x: x * x
print(square(5))     # Output: 25

# Example 2
add = lambda a, b: a + b
print(add(3, 7))     # Output: 10
```

*Why functions?* Makes code modular · Improves reusability · Easy to debug and maintain ·
Enhances readability.

## Slide 6: Object Oriented Programming

**Q26. What is OOP?**
Object Oriented Programming (OOP) is a programming paradigm that organizes code using
**objects and classes**.

*Key principles of OOP:* Encapsulation · Inheritance · Polymorphism · Abstraction

**Q27. What is a class?**
A class is a **blueprint or template** for creating objects.

```python
class Car:                                   # Class definition
    def __init__(self, brand, model):
        self.brand = brand                   # attribute
        self.model = model                   # attribute

    def info(self):
        return f"{self.brand} {self.model}"
```

**Q28. What is an object?**
An object is an **instance** of a class.

```python
c1 = Car("Toyota", "Innova")     # object 1
c2 = Car("Honda", "City")        # object 2

print(c1.info())                 # Toyota Innova
print(c2.info())                 # Honda City
```

**Q29. What is inheritance?**
Inheritance allows a new class (**child**) to inherit attributes and methods from an
existing class (**parent**).

```python
class Animal:                    # Parent class
    def speak(self):
        return "Some sound"

class Dog(Animal):               # Child class
    def speak(self):             # Method Overriding
        return "Bark"

d = Dog()
print(d.speak())     # Bark
```

**Q30. What is polymorphism?**
Polymorphism allows different classes to respond to the **same method call in different
ways**.

```python
class Cat:
    def sound(self):
        return "Meow"

class Dog:
    def sound(self):
        return "Bark"

for animal in [Cat(), Dog()]:
    print(animal.sound())    # Meow Bark
```

*Why OOP?* Makes code modular and easy to maintain · Reusability of code through
inheritance · Improves scalability for large projects · Enhances readability and
organization · Reduces complexity.

## Slide 7: Advanced Python

**Q31. What is a decorator?**
A decorator is a function that takes another function and **extends or modifies its
behavior without changing it**.

```python
def my_decorator(func):
    def wrapper():
        print("Before function call")
        func()
        print("After function call")
    return wrapper

@my_decorator
def say_hello():
    print("Hello!")

say_hello()

# Output:
# Before function call
# Hello!
# After function call
```

**Q32. What is a generator?**
A generator is a function that returns an iterator using the **`yield`** keyword.

```python
def count():
    yield 1
    yield 2
    yield 3

for num in count():
    print(num)

# Output: 1 2 3
```

**Q33. What is list comprehension?**
A **concise way to create lists in a single line** of code.

```python
squares = [x * x for x in range(6)]
print(squares)     # [0, 1, 4, 9, 16, 25]
```

**Q34. What is the difference between copy and deepcopy?**
`copy` creates a **shallow** copy, while `deepcopy` creates a **completely independent**
copy.

| copy (shallow) | deepcopy (deep) |
|---|---|
| Copies the outer object only | Copies the outer object and all nested objects |
| Nested objects are referenced | Fully independent copy |
| Changes in nested objects affect both | Changes in one do not affect the other |

**Q35. What is `*args` and `**kwargs`?**
`*args` allows a function to accept any number of **positional** arguments.
`**kwargs` allows a function to accept any number of **keyword** arguments.

```python
def demo(*args, **kwargs):
    print("Positional args:", args)
    print("Keyword args:", kwargs)

demo(1, 2, 3, name="John", age=25, city="Pune")

# Output:
# Positional args: (1, 2, 3)
# Keyword args: {'name': 'John', 'age': 25, 'city': 'Pune'}
```

*Why these concepts matter:* Decorators → for logging, authentication, timing.
Generators → for memory-efficient iteration. List comprehension → for cleaner and faster
code. Copy vs Deepcopy → to avoid unexpected side effects. `*args` & `**kwargs` → for
flexible and reusable functions.

## Slide 8: Exception Handling

**Q36. What is an exception?**
An exception is an **error that occurs during the execution of a program** and disrupts
the normal flow.

**Common built-in exceptions:**
| Exception | Meaning |
|---|---|
| `ZeroDivisionError` | Division by zero |
| `ValueError` | Invalid value |
| `TypeError` | Wrong data type |
| `FileNotFoundError` | File not found |
| `IndexError` | Index out of range |
| `KeyError` | Key not found in dict |

**Q37. What is a try-except block?**
The try-except block is used to **catch and handle exceptions** so that the program doesn't
crash.

```python
try:
    x = 10 / 0
    print(x)
except ZeroDivisionError:
    print("Cannot divide by zero!")
print("Program continues...")

# Output:
# Cannot divide by zero!
# Program continues...
```

**Q38. What is the purpose of the finally block?**
The `finally` block contains code that executes **no matter what** — whether an exception
occurred or not.

```python
try:
    f = open("data.txt")
    content = f.read()
except FileNotFoundError:
    print("File not found!")
finally:
    print("This will always execute.")

# Output:
# File not found!
# This will always execute.
```

**Q39. What is the use of the raise keyword?**
The `raise` keyword is used to **manually throw an exception**.

```python
def check_age(age):
    if age < 18:
        raise ValueError("Age must be 18 or above!")
    else:
        print("Access granted")

check_age(16)      # Raises ValueError
```

**Q40. What is the difference between Syntax Errors and Exceptions?**

| Syntax Errors | Exceptions |
|---|---|
| Occur when the code violates Python grammar rules | Occur during the execution of a valid program |
| Detected by the interpreter **before** execution | Caused by **runtime** conditions |
| Prevent the program from running | Can be handled using try-except |
| Example: missing colon, unmatched parentheses, indentation error | Example: division by zero, file not found, invalid input |
| `if True` ← missing colon | `x = 10 / 0` ← runtime exception |

*Quick tips:* Use try-except to handle errors gracefully · Always add `finally` to clean up
resources · **Never ignore exceptions — handle them!**

## Slide 9: Modules & Packages

**Q41. What is a module?**
A module is a file containing Python definitions and statements. It can include functions,
classes and variables.

```python
# mymodule.py
def add(a, b):
    return a + b

PI = 3.14159
```

We can import and use this module in another program.

**Q42. How do you import a module?**
We use the `import` keyword to import a module.

```python
import mymodule
result = mymodule.add(5, 7)
print(result)      # Output: 12
```

You can also import specific items from a module using the `from...import` statement.

**Q43. What is a package?**
A package is a **collection of modules in a directory**, with a special `__init__.py` file.

```
mypackage/
├── __init__.py
├── module1.py
├── module2.py
└── subpkg/
    ├── __init__.py
    └── module3.py
```

The `__init__.py` file tells Python that the directory is a package.

**Q44. How do you import from a package?**
We can import modules or specific items from a package.

```python
# Import entire module
from mypackage import module1
module1.some_function()

# Import specific item
from mypackage.module2 import some_variable
print(some_variable)

# Import with alias
import mypackage.module1 as m1
m1.some_function()
```

**Q45. What is the difference between module and package?**

| Module | Package |
|---|---|
| Single Python file (`.py`) | Collection of modules in a directory |
| Contains functions, classes, variables | Contains multiple modules and an `__init__.py` file |
| Imported using `import module_name` | Imported using `import package_name` or `from package import module` |
| Example: `math.py` | Example: `mypackage/` |

*Quick tips:* Use modules to organize code · Use packages for larger projects · Always use
meaningful names · Keep code reusable and maintainable · Follow PEP 8 naming conventions.

## Slide 10: Built-in Functions & Best Practices

**Q46. What are some commonly used built-in functions in Python?**

| Function | Description |
|---|---|
| `len()` | Returns length of an object |
| `type()` | Returns type of an object |
| `range()` | Returns a sequence of numbers |
| `max()` | Returns largest item |
| `min()` | Returns smallest item |
| `sum()` | Returns sum of items |
| `sorted()` | Returns sorted list |
| `enumerate()` | Returns index and value |

**Q47. Explain enumerate() with example.**
`enumerate()` adds a counter to an iterable and returns it as an (index, value) pair.

```python
fruits = ["apple", "banana", "cherry"]
for index, fruit in enumerate(fruits):
    print(index, fruit)

# Output:
# 0 apple
# 1 banana
# 2 cherry
```

**Q48. What is the difference between `list()` and `tuple()`?**

| `list()` | `tuple()` |
|---|---|
| Mutable (can be changed) | Immutable (cannot be changed) |
| Uses square brackets `[ ]` | Uses parentheses `( )` |
| Slower than tuples | Faster than lists |
| `a = [1, 2, 3]` | `b = (1, 2, 3)` |

**Q49. How do you use map(), filter(), reduce()?**
These are higher-order functions; `reduce` comes from the `functools` module.

```python
# map() - Applies a function to all items
nums = [1, 2, 3]
squares = list(map(lambda x: x * x, nums))
print(squares)     # Output: [1, 4, 9]

# filter() - Filters items based on condition
nums = [1, 2, 3, 4, 5]
evens = list(filter(lambda x: x % 2 == 0, nums))
print(evens)       # Output: [2, 4]

# reduce() - Applies function cumulatively
from functools import reduce
nums = [1, 2, 3, 4]
product = reduce(lambda x, y: x * y, nums)
print(product)     # Output: 24
```
*Note: Don't forget to import `reduce` from `functools`.*

**Q50. What are some Python best practices?**
Following best practices makes your code clean, efficient and professional.
- Follow **PEP 8** style guide
- Use **meaningful** variable and function names
- Write **modular** and **reusable** code
- Add comments and docstrings
- Handle exceptions properly
- Avoid global variables
- Keep functions small and focused
- Test your code regularly
- Use list comprehensions & built-in functions when possible

*Key takeaways:* Functions help in organizing and reusing code · OOP makes code scalable
and easier to maintain · Modules & Packages keep large projects well-structured · Built-in
functions & best practices improve code quality.

---

<a name="set-b"></a>
# SET B — 50 PYTHON INTERVIEW QUESTIONS (FRESHER TO SENIOR)

*Compiled after attending dozens of technical interviews at companies like Google,
Facebook, Netflix and Amazon. Difficulty ranges from fresher level to senior software
programmer.*

**B1. How will you improve the performance of a program in Python?**
1. **Data Structure:** select the right data structure for your purpose.
2. **Standard Library:** wherever possible use methods from the standard library — they
   have much better performance than user implementations.
3. **Abstraction:** too much abstraction and indirection can cause slow performance. Remove
   redundant abstraction.
4. **Algorithm:** the right algorithm makes a big difference. Find and select the suitable
   algorithm to solve your problem with high performance.

**B2. What are the benefits of using Python?**
Python is strong enough that even Google uses it.
1. **Efficient:** very efficient in memory management. For a large data set like Big Data,
   it is much easier to program in Python.
2. **Faster:** though Python code is interpreted, it still has very fast performance.
3. **Wide usage:** widely used among different organizations for different projects; due to
   this wide usage there are thousands of add-ons available.
4. **Easy to learn:** the biggest benefit. Complex tasks can be very easily implemented.

**B3. How will you specify source code encoding in a Python source file?**
By default, every source code file in Python is in **UTF-8** encoding. You can specify your
own encoding by adding this line after the `#!` line:
```python
# -*- coding: encoding -*-
```
Replace `encoding` with the encoding you want to use.

**B4. What is the use of PEP 8 in Python?**
PEP 8 is a **style guide** for Python code. It provides the coding conventions: indentation,
formatting, tabs, maximum line length, imports organization, line spacing, etc. We use
PEP 8 to bring consistency to our code — with consistency it is easier for other developers
to read the code.

**B5. What is Pickling in Python?**
Pickling is a process by which a Python object hierarchy can be converted into a **byte
stream**. The reverse operation is **Unpickling**. Python has a module named `pickle` which
implements a powerful algorithm for serialization and de-serialization of Python object
structures. Some people also call it Serialization or Marshalling. With serialization we
can transfer Python objects over the network. It is also used to persist the state of a
Python object — writing it to a file or a database.

**B6. How does memory management work in Python?**
There is a **private heap space** in Python that contains all the Python objects and data
structures. In CPython there is a **memory manager** responsible for managing the heap
space. There are different components in the Python memory manager that handle
segmentation, sharing, caching, memory pre-allocation, etc. The Python memory manager also
takes care of **garbage collection** by using a **reference counting** algorithm.

**B7. How will you perform Static Analysis on a Python Script?**
Use the static analysis tool **PyChecker**. PyChecker can detect errors in Python code and
also gives warnings for any style issues. Other tools to find bugs in Python code are
**pylint** and **pyflakes**.

**B8. What is the difference between a Tuple and List in Python?**
Both are built-in data structures.
1. **Syntax:** a Tuple is enclosed in parentheses — `myTuple = (10, 20, "apple")`. A List
   is enclosed in brackets — `myList = [10, 20, 30]`.
2. **Mutable:** Tuple is an immutable data structure; a List is mutable.
3. **Size:** a Tuple takes much less space than a List.
4. **Performance:** Tuple is faster than a List, so it gives good performance.
5. **Use case:** since Tuple is immutable, we can use it in cases like Dictionary creation.
   A List is preferred where data can alter.

**B9. What is a Python Decorator?**
A Python Decorator is a mechanism to **wrap a Python function and modify its behavior** by
adding more functionality to it. We use the `@` symbol to call a Python Decorator function.

**B10. How are arguments passed in a Python method? By value or by reference?**
Every argument in a Python method is an **Object**. All the variables in Python have a
reference to an Object. Therefore arguments in a Python method are **passed by Reference**.
Since some of the objects passed as reference are mutable, we can change those objects in a
method. But for an immutable object like a String, any change done within a method is not
reflected outside.

**B11. What is the difference between List and Dictionary data types in Python?**
1. **Syntax:** in a List we store objects in a sequence; in a Dictionary we store objects
   in key-value pairs.
2. **Reference:** in a List we access objects by index number, starting from 0; in a
   Dictionary we access objects by the key specified at the time of creation.
3. **Ordering:** in a List objects are stored in an ordered sequence; in a Dictionary
   objects are not stored in an ordered sequence *(historically — dicts preserve insertion
   order from Python 3.7)*.
4. **Hashing:** in a Dictionary, keys have to be **hashable**; in a List there is no need
   for hashing.

**B12. What are the different built-in data types available in Python?**

**Numeric types:**
- `int` — for Integers
- `long` — for very large integers of non-limited length *(Python 2 only)*
- `float` — for decimal numbers
- `complex` — for representing complex numbers

**Sequence types:**
- `str` — similar to String in Java; can represent a sequence of characters
- `bytes` — a sequence of integers in the range of 0–255
- `bytearray` — like bytes, but mutable; only available in Python 3.x
- `list` — a sequence of objects
- `tuple` — a sequence of immutable objects

**Sets** (unordered collections):
- `set` — a collection of unique objects
- `frozen set` — a collection of unique immutable objects

**Mappings** (similar to a Map in Java):
- `dict` — also called hashmap; has key-value pairs to store information using hashing

**B13. What is a Namespace in Python?**
A Namespace is a **mapping between a name and an object**. It is currently implemented as a
Python dictionary. Examples: the set of built-in exception names, the set of built-in
names, local names in a function.

At different moments in Python, different Namespaces are created, and each can have a
different lifetime:
- For the list of built-in names, the Namespace is created when the Python interpreter starts.
- When the interpreter reads the definition of a module, it creates a **global namespace**
  for that module.
- When the interpreter calls a function, it creates a **local namespace** for that function.

**B14. How will you concatenate multiple strings together in Python?**
1. **Use the `+` operator:**
   ```python
   >>> fname = "John"
   >>> lname = "Ray"
   >>> print(fname + lname)
   JohnRay
   ```
2. **Use the join function:**
   ```python
   >>> ''.join(['John', 'Ray'])
   'JohnRay'
   ```

**B15. What is the use of the Pass statement in Python?**
The use of the Pass statement is to **do nothing**. It is just a placeholder for a statement
that is required for syntax purposes. It does not execute any code or command.

Use cases:
1. **Syntax purpose:**
   ```python
   >>> while True:
   ...     pass    # Wait till user input is received
   ```
2. **Minimal Class:**
   ```python
   >>> class MyMinimalClass:
   ...     pass
   ```
3. **Placeholder for TODO work:**
   ```python
   >>> def initialization():
   ...     pass    # TODO
   ```

**B16. What is the use of Slicing in Python?**
We can use Slicing to get a substring from a String. The syntax is very convenient.
```python
>>> name = "John"
>>> name[1:3]
'oh'
```
In Slicing we give two indices in the String to create a Substring. If we do not give the
first index, it defaults to 0:
```python
>>> name[:2]
'Jo'
```
If we do not give the second index, it defaults to the size of the String:
```python
>>> name[3:]
'n'
```

**B17. What is the difference between Docstring in Python and Javadoc in Java?**
A Docstring in Python is a string used for adding comments or summarizing a piece of code.
The main difference is that a **docstring is available during runtime as well**, whereas
Javadoc is removed from the bytecode and is not present in the `.class` file. We can even
use Docstring comments at runtime as an interactive help manual.

In Python we have to specify the docstring as the **first statement** of a code object,
just after the `def` or `class` statement. The docstring for a code object can be accessed
from the **`__doc__`** attribute of that object.

**B18. How do you perform unit testing for Python code?**
We can use the unit testing modules **`unittest`** or `unittest2` to create and run unit
tests, and even automate tests. Main components:
1. **Test fixture:** creates preparation methods required to run a test; can even perform
   post-test cleanup.
2. **Test case:** the main unit test that we run on a piece of code. Use the `TestCase` base
   class to create new test cases.
3. **Test suite:** aggregates unit test cases.
4. **Test runner:** executes unit tests and produces reports of the test run.

**B19. What is the difference between an Iterator and Iterable in Python?**
An **Iterable** is an object that can be iterated by an Iterator. In Python, an Iterator
object provides `__iter__()` and `next()` methods. An Iterable object has an `__iter__`
function that returns an Iterator object. When we work on a map or a for loop, we can use
the `next()` method to get an Iterable item from the Iterator.

**B20. What is the use of Generator in Python?**
We can use a Generator to create Iterators. A Generator is written like a regular function
but can use the **`yield`** statement to return data during the function call. This way we
can write complex logic that works as an Iterator.

A Generator is more compact than an Iterator because `__iter__()` and `next()` functions
are automatically created in a Generator. Also, within Generator code, **local variables and
execution state are saved between multiple calls**, so there is no need to add extra
variables like `self.index` to track iteration. Generators also increase readability — they
are a very simple implementation of an Iterator.

**B21. What is the significance of functions that start and end with `_` symbol in Python?**
Python provides many built-in functions that are surrounded by the `_` symbol at the start
and end of the function name. As per Python documentation, the double `_` symbol is used
for **reserved names** of functions. These are also known as **System-defined names**.
Important ones: `object.__new__`, `object.__init__`, `object.__del__`.

**B22. What is the difference between xrange and range in Python?**
In Python we use `range(0,10)` to create a **list** in memory for 10 numbers. Python
provided another function `xrange()` that is similar to `range()` but returns a **sequence
object instead of a list object**. In `xrange()` all the values are not stored
simultaneously in memory — it is a lazy-loading based function. As per Python
documentation, the benefit of `xrange()` over `range()` is very minimal in regular
scenarios. **As of version 3.1, xrange is deprecated.**

**B23. What is a lambda expression in Python?**
A lambda expression is used for creating an **anonymous function**. Wherever we need a
function, we can also use a lambda expression. We use the `lambda` keyword.

**Syntax:** `lambda argumentList: expression`
**Example:** `lambda a,b: a+b` — takes two arguments and returns their sum.

We can use a lambda expression to return a function. A lambda expression can also be used
to pass a function as an argument to another function.

**B24. How will you copy an object in Python?**
We have two options, similar to cloning an object in Java:
1. **Shallow Copy:** call `copy.copy(x)`. Python creates a new compound object based on the
   original object, and tries to put **references** from the original object into the copy
   object.
2. **Deep Copy:** call `copy.deepcopy(x)`. Python creates a new object and **recursively**
   creates and inserts copies of the objects from the original into the copy. In a deep copy
   we may face the issue of a recursive loop due to infinite recursion.

**B25. What are the main benefits of using Python?**
1. **Easy to learn:** Python is a simple language, easy for a new programmer.
2. **Large library:** a large library for utilities that can be used for different kinds of
   applications.
3. **Readability:** a variety of statements and expressions that are quite readable and
   very explicit in their use, increasing the readability of the overall code.
4. **Memory management:** built into the interpreter, so a developer does not have to spend
   effort managing memory among objects.
5. **Complex built-in data types:** `list`, `set`, `dict` etc. give very good performance
   and save time coding new features.

**B26. What is a metaclass in Python?**
A metaclass is also known as the **class of a class**. A class defines the behavior of an
instance; a metaclass defines the behavior of a class. The most common metaclass in Python
is **`type`**. We can subclass `type` to create our own metaclass. We can use a metaclass as
a **class-factory** to create different types of classes.

**B27. What is the use of frozenset in Python?**
A frozenset is a **collection of unique values**. In addition to all the properties of a
set, a frozenset is **immutable and hashable**. Once we have set the values in a frozenset
we cannot change them, so we cannot use `add` and `update` methods from `set` on a
frozenset. Being hashable, we can use frozenset objects as **keys in a Dictionary**.

**B28. What is Python Flask?**
Python Flask is a **micro-framework** based on Python to develop a web application. It is a
very simple application framework that has many extensions to build an enterprise-level
application. Flask does not provide a data abstraction layer or form validation by default;
we can use external libraries on top of Flask to perform such tasks.

**B29. What is None in Python?**
`None` is a reserved keyword used for **null objects**. It is neither a null value nor a
null pointer — it is an **actual object**. But there is only **one instance** of None in a
Python environment. We can use None as a default argument in a function. During comparison
we have to use the **`is`** operator instead of `==` for None.

**B30. What is the use of the zip() function in Python?**
The built-in `zip()` function can be used to **aggregate all the Iterable objects of an
Iterator**. We can use it to aggregate Iterable objects from two iterators as well.

```python
list_1 = ['a', 'b', 'c']
list_2 = ['1', '2', '3']
for a, b in zip(list_1, list_2):
    print(a, b)

# Output:
# a 1
# b 2
# c 3
```
By using `zip()` we can divide our input data from different sources into a fixed number of
sets.

**B31. What is the use of the `//` operator in Python?**
Python provides `//` to perform **floor division** of a number by another. The result is a
whole number (without decimal part) quotient obtained by dividing the left number by the
right number. It can also be used via `floordiv(a,b)`.
```
10 // 4   =  2
-10 // 4  = -3
```

**B32. What is a Module in Python?**
A Module is a script written in Python with import statements, classes, functions etc. We
can use a module in another Python script by importing it or by giving the complete
namespace. With Modules, we can divide the functionality of our application into smaller
chunks that can be easily managed.

**B33. How can we create a dictionary with an ordered set of keys in Python?**
In a normal dictionary in Python there is no order maintained between keys. To solve this
problem we can use the **`OrderedDict`** class, available since version 2.7. It is similar
to a dictionary but it **maintains the insertion order of keys** in the dictionary
collection.

**B34. Python is an Object Oriented programming language or a functional programming
language?**
Python uses most of the Object Oriented programming concepts, but we can also do functional
programming in Python. As per experts, Python is a **multi-paradigm** programming language.
We can do functional, procedural, object-oriented and imperative programming with Python.

**B35. How can we retrieve data from a MySQL database in a Python script?**
To retrieve data from a database we make use of the module available for that database. For
MySQL we import the **`MySQLdb`** module in our Python script. We first connect to a specific
database by passing URL, username, password and the name of the database. Once we establish
the connection we can open a cursor with the `cursor()` function. On an open cursor we can
run the `fetch()` function to execute queries and retrieve data from the database tables.

**B36. What is the difference between append() and extend() functions of a list in Python?**
We call `append()` to add an item to the end of a list. We call `extend()` to add another
list to the end of a list. In `append()` we have to add items one by one, but in `extend()`
multiple items from another list can be added at the same time.

**B37. How will you handle an error condition in Python code?**
We can implement **exception handling**. If we are expecting an error condition that we
cannot handle, we can **raise** an error with an appropriate message:
```python
>>> if student_score < 0: raise ValueError("Score can not be negative")
```
If we do not want to stop the program, we can just catch the error condition, print a
message and continue:
```python
#!/usr/bin/python
try:
    age = 18 + 'duration'
except:
    print("duration has to be a number")
age = 18
print(age)
```

**B38. What is the difference between split() and slicing in Python?**
Both work on a String object. By using `split()` we can get the **list of words** from a
String:
```python
'a b c '.split()      # returns ['a', 'b', 'c']
```
Slicing is a way of getting a **substring** from a String — it returns another String:
```python
>>> 'a b c'[2:3]      # returns 'b'
```

**B39. How will you check in Python, if a class is a subclass of another class?**
Python provides a useful method **`issubclass(a,b)`** to check whether class `a` is a
subclass of `b`.
```python
>>> issubclass(int, long)     # int is not a subclass of long
False
>>> issubclass(bool, int)     # bool is a subclass of int
True
```

**B40. How will you debug a piece of code in Python?**
We can use the debugger **`pdb`**. To start debugging, enter these lines at the top of a
Python script:
```python
import pdb
pdb.set_trace()
```
After adding these lines our code runs in debug mode. Now we can use commands like
breakpoint, step through, step into, etc.

**B41. How do you profile a Python script?**
Python provides a profiler called **`cProfile`**. We can call it from our code as well as
from the interpreter. It gives us the number of function calls as well as the total time
taken to run the script. We can even write the profile results to a file instead of standard
out.

**B42. What is the difference between 'is' and '==' in Python?**
We use `is` to check an object against its **identity**. We use `==` to check the
**equality** of two objects.
```python
>>> lst = [10, 20, 20]
>>> lst == lst[:]
True
>>> lst is lst[:]
False
```

**B43. How will you share variables across modules in Python?**
We can create a **common module** with the variables that we want to share. This common
module can be imported in all the modules in which we want to share the variables. In this
way all the shared variables will be in one module and available for sharing with any new
module as well.

**B44. How can we do Functional programming in Python?**
In Functional Programming, we decompose a program into functions. These functions take input
and after processing give an output. The function does not maintain any state. Python
provides built-in functions for functional programming:
1. `map()`
2. `reduce()`
3. `filter()`

Iterators and generators can also be used for Functional programming in Python.

**B45. What is the improvement in the enumerate() function of Python?**
`enumerate()` is an improvement over regular iteration. It returns an iterator that gives
`(0, item[0])`, `(1, item[1])`, etc.
```python
>>> thelist = ['a','b']
>>> for i, j in enumerate(thelist):
...     print(i, j)
...
0 a
1 b
```

**B46. How will you execute a Python script in Unix?**
To execute a Python script in Unix we need to have a Python executor in the Unix
environment. In addition we have to add the following line as the first line in the Python
script file:
```python
#!/usr/local/bin/python
```
This will tell Unix to use the Python interpreter to execute the script.

**B47. What are the popular Python libraries used in Data analysis?**
1. **Pandas** — powerful Python Data Analysis Toolkit
2. **SciKit** — a machine learning library in Python
3. **Seaborn** — a statistical data visualization library
4. **SciPy** — an open source system for science, mathematics and engineering implemented
   in Python

**B48. What is the output of the following code in Python?**
```python
>>> thelist = ['a','b']
>>> print(thelist[3:])
```
**Answer:**
```
[]
```
Even though the list has only 2 elements, the call to `thelist` with index 3 does not give
any index error.

**B49. What is the output of the following code in Python?**
```python
>>> name = 'John Smith'
>>> print(name[:5] + name[5:])
```
**Answer:**
```
John Smith
```
This is an example of Slicing. Since we are slicing at the same index, `name[:5]` gives the
substring up to (but excluding) the 5th location, and `name[5:]` gives the rest of the
substring from the 5th location. So we get the full name as output.

**B50. If you have data with names of customers and their location, which data type will you
use to store it in Python?**
We can use the **`dict`** data type to store key-value pairs. In this example the customer
name can be the key and their location can be the value. A Dictionary is an efficient way to
store data that can be looked up based on a key.

---

<a name="set-c"></a>
# SET C — 200 PYTHON INTERVIEW QUESTIONS
## Advanced Topics & Core Concepts

### C001–C010: Modern syntax, concurrency & functional tooling

**C001. What is the walrus operator (`:=`)?**
The walrus operator, introduced in Python 3.8 (PEP 572), is the **assignment expression**
operator. It assigns a value to a variable as part of a larger expression. Example:
`while chunk := f.read(8192): process(chunk)`. It avoids redundant computation by assigning
and testing in the same expression.

**C002. What is the `dataclasses` module?**
The dataclasses module (Python 3.7+) provides a `@dataclass` decorator that auto-generates
`__init__`, `__repr__` and `__eq__` methods for classes based on annotated fields. It
reduces boilerplate for data-holding classes. Optional parameters include `frozen=True`
(immutable), `order=True` (comparison methods), and `field()` for default values.

**C003. What are Python type hints?**
Type hints (Python 3.5, PEP 484) allow you to annotate variables and function signatures
with expected types. Example: `def greet(name: str) -> str`. They are **not enforced at
runtime** but enable static analysis with tools like mypy, improve IDE support, and make
code more self-documenting.

**C004. What is async/await in Python?**
async/await is Python's syntax for writing asynchronous, non-blocking code using coroutines.
`async def` defines a coroutine function. `await` suspends the coroutine until the awaited
task completes, yielding control to the event loop. Used with asyncio for efficient I/O-bound
concurrency without threads.

**C005. What is the `asyncio` module?**
asyncio is Python's standard library for writing concurrent I/O-bound code using an event
loop and coroutines. Key functions: `asyncio.run()`, `asyncio.gather()` (run coroutines
concurrently), `asyncio.sleep()`, and `asyncio.create_task()`. It is the foundation for
async frameworks like FastAPI and aiohttp.

**C006. What is the `multiprocessing` module?**
The multiprocessing module enables **true parallelism** by spawning separate processes, each
with its own Python interpreter and memory space — bypassing the GIL. Ideal for CPU-bound
tasks. Key classes: `Process`, `Pool` (for parallel map/apply), `Queue`, and `Pipe` for
inter-process communication.

**C007. What is the `threading` module?**
The threading module enables concurrent execution using threads within the same process.
Threads share memory, requiring synchronization (`Lock`, `RLock`, `Semaphore`, `Event`) to
avoid race conditions. Due to the GIL, threads are best suited for **I/O-bound** tasks, not
CPU-bound parallel computation.

**C008. What is memoization and how is it implemented in Python?**
Memoization is an optimization technique that **caches the results of expensive function
calls** so they are not recomputed for the same inputs. In Python use
`@functools.lru_cache(maxsize=None)` or `@functools.cache` (Python 3.9+) as a decorator above
a recursive or expensive function.

**C009. What is the `functools` module?**
Provides higher-order functions. Key tools: `functools.reduce()` (applies a function
cumulatively), `@functools.lru_cache` (memoization), `functools.partial()` (partially applies
a function with preset arguments), and `functools.wraps()` (preserves metadata of wrapped
functions in decorators).

**C010. What is the `itertools` module?**
Provides fast, memory-efficient tools for iterators. Key functions: `chain()` (chains
iterables), `cycle()` (infinitely cycles), `combinations()` and `permutations()`
(combinatorics), `product()` (cartesian product), `groupby()` (groups consecutive elements),
and `islice()` (slices an iterator without materializing it).

### C011–C020: Data structures & object model internals

**C011. What is a namedtuple?**
A factory function from the `collections` module that creates tuple subclasses with named
fields. Example: `Point = namedtuple('Point', ['x', 'y']); p = Point(3, 4); p.x` gives 3.
Namedtuples are immutable, memory-efficient, and more readable than plain tuples.

**C012. What is the `collections` module?**
Provides specialized container data types: `Counter` (counts hashable objects), `defaultdict`
(dict with a default factory for missing keys), `OrderedDict` (remembers insertion order),
`deque` (double-ended queue with O(1) append/pop from both ends), and `namedtuple` (tuple
with named fields).

**C013. What is the `heapq` module?**
Implements a **min-heap** (priority queue) using a regular Python list. Key functions:
`heapq.heappush()`, `heapq.heappop()` (removes smallest), `heapq.heapify()` (converts list
in-place), `heapq.nlargest()`, and `heapq.nsmallest()`. Useful for efficiently finding top-K
elements.

**C014. What is multiple inheritance and MRO?**
Multiple inheritance allows a class to inherit from more than one parent. The **Method
Resolution Order (MRO)** defines the search order when looking up a method. Python uses the
**C3 linearization** algorithm. Inspect it using `ClassName.__mro__` or `ClassName.mro()`.
`super()` follows the MRO automatically.

**C015. What is a metaclass in Python?**
A metaclass is a class whose instances are **classes themselves**. It controls how a class is
created. The default metaclass is `type`. You define a custom metaclass by inheriting from
`type` and overriding `__new__` or `__init__`. Used in frameworks like Django ORM for
declarative class definitions.

**C016. What is `__new__` and how does it differ from `__init__`?**
`__new__` **creates and returns a new instance** of a class — called before `__init__`.
`__init__` then **initializes** the already-created instance. `__new__` is useful when
subclassing immutable types like `int` or `str`, or when implementing singleton patterns
where you control instance creation directly.

**C017. What is the difference between `__getattr__` and `__getattribute__`?**
`__getattribute__` is called on **every** attribute access. `__getattr__` is called **only
when the attribute was not found** through the normal mechanism — it is a fallback.
Overriding `__getattribute__` carelessly can cause infinite recursion; always call
`super().__getattribute__()` inside it.

**C018. What are property decorators?**
The `@property` decorator allows a method to be accessed like an attribute. It enables
getter, setter and deleter functionality with `@property`, `@name.setter` and
`@name.deleter`. This enforces encapsulation by validating or computing values on access
without exposing internal implementation details.

**C019. What is a descriptor in Python?**
A descriptor is any object that defines `__get__`, `__set__` or `__delete__` methods,
controlling attribute access on another class. They are the mechanism behind `@property`,
`@classmethod` and `@staticmethod`. **Data descriptors** define both `__get__` and `__set__`;
**non-data descriptors** define only `__get__`.

**C020. What is the purpose of `__slots__`?**
`__slots__` restricts instance attributes to a fixed set, replacing the default per-instance
`__dict__`. This **reduces memory usage significantly** for classes with many instances and
speeds up attribute access. Instances with `__slots__` cannot have arbitrary new attributes
added at runtime.

### C021–C030: Operators, scope, exceptions & binary data

**C021. What is operator overloading in Python?**
Allows custom classes to define behavior for built-in operators using dunder methods.
Examples: `__add__` for `+`, `__sub__` for `-`, `__mul__` for `*`, `__lt__` for `<`,
`__eq__` for `==`, `__len__` for `len()`, `__contains__` for `in`. This allows objects to
integrate naturally with Python syntax.

**C022. What is the difference between `global` and `nonlocal`?**
`global x` inside a function declares that `x` refers to the **module-level global** variable.
`nonlocal x` inside a nested function refers to the variable in the **nearest enclosing
(non-global)** scope. Neither keyword is needed just to read a variable — only to reassign it.

**C023. What is exception chaining in Python?**
Exception chaining links exceptions using `raise NewException from original`. The `from`
clause sets the `__cause__` attribute. When an exception occurs inside an except block
without `from`, Python sets `__context__` implicitly. Use `raise X from None` to suppress the
original exception context entirely.

**C024. What is the difference between `raise` and `raise from`?**
`raise ExceptionType(message)` raises a new exception. Bare `raise` re-raises the current
exception inside an except block. `raise NewException from original` explicitly chains
exceptions, setting `__cause__` on the new exception. Use `raise X from None` to hide the
original exception entirely.

**C025. What is string interning in Python?**
An optimization where Python **reuses the same object for identical string literals**, saving
memory. Short strings and identifiers are typically interned automatically. You can manually
intern strings using `sys.intern()`. **Never rely on `is` for string equality checks** —
always use `==`.

**C026. What are Python's bitwise operators?**
They work on integers at the binary level: `&` (AND), `|` (OR), `^` (XOR), `~` (NOT), `<<`
(left shift), `>>` (right shift). Example: `5 & 3 = 1` (0101 & 0011 = 0001). Used in low-level
programming, flags, masking, and performance-critical bit manipulation.

**C027. What is the `contextlib` module?**
Provides utilities for context managers. Key tools: `@contextlib.contextmanager` (turns a
generator into a context manager), `contextlib.suppress(exceptions)` (suppresses specified
exceptions), `contextlib.nullcontext()` (a no-op context manager), and `ExitStack` (dynamic
stacking of context managers).

**C028. What is the difference between `bytes`, `bytearray` and `memoryview`?**
`bytes` is an **immutable** sequence of integers (0–255) for binary data. `bytearray` is its
**mutable** counterpart. `memoryview` exposes the buffer protocol of an object, allowing
slicing and working with binary data **without copying it** — critical for performance when
working with large binary buffers.

**C029. What is the `abc` module?**
The abc (Abstract Base Classes) module provides infrastructure for defining abstract base
classes. Using `@abc.abstractmethod` you declare methods subclasses must implement. A class
with unimplemented abstract methods **cannot be instantiated** — it raises `TypeError`. ABCs
enforce interface contracts throughout a class hierarchy.

**C030. What is the `struct` module?**
Converts between Python values and **C structs represented as bytes**. Used for binary data
parsing and packing — reading binary file formats or network protocols. `struct.pack(format,
values)` returns bytes; `struct.unpack(format, buffer)` returns a tuple. Format strings use
`'i'` (int), `'f'` (float), `'s'` (char[]).

### C031–C040: System modules, built-ins & text processing

**C031. What is the `os` module used for?**
Provides a portable interface to operating system functionality: `os.path` for path
manipulation (`join`, `exists`, `dirname`), `os.listdir()` to list directory contents,
`os.getcwd()` for current directory, `os.makedirs()` to create directories, `os.environ` for
environment variables, and `os.remove()` to delete files.

**C032. What is the `sys` module used for?**
Provides access to interpreter-specific variables and functions: `sys.argv` (command-line
arguments), `sys.path` (module search path), `sys.exit()`, `sys.stdin/stdout/stderr`,
`sys.version`, and `sys.getrecursionlimit()`.

**C033. What is the difference between Python 2 and Python 3?**
Python 3 introduced `print` as a function, true division by default, Unicode strings by
default, and removed `xrange()`. **Python 2 reached end-of-life in January 2020.** Python 3
also introduced f-strings, type hints, async/await, and many standard library improvements
not available in Python 2.

**C034. What is the difference between `any()` and `all()`?**
`any(iterable)` returns True if **at least one** element is truthy; False if the iterable is
empty. `all(iterable)` returns True if **all** elements are truthy; also **True if the
iterable is empty**. Both use **short-circuit evaluation** — they stop processing as soon as
the result is determined.

**C035. What is the `zip()` function?**
Takes multiple iterables and returns an iterator of tuples, pairing elements at the same
index. Example: `zip([1,2,3], ['a','b','c'])` gives `(1,'a'), (2,'b'), (3,'c')`. **It stops
at the shortest iterable.** Use `itertools.zip_longest()` to fill missing values with a
fillvalue.

**C036. What is the `enumerate()` function?**
`enumerate(iterable, start=0)` returns an iterator of `(index, value)` tuples, allowing you
to loop with both index and value simultaneously. Example: `for i, val in
enumerate(['a','b','c'])` gives `(0,'a'), (1,'b'), (2,'c')`. The `start` parameter sets the
initial counter value.

**C037. What is the `re` module in Python?**
Provides **regular expression** support. Key functions: `re.match()` (matches at start),
`re.search()` (searches anywhere), `re.findall()` (returns all matches as a list), `re.sub()`
(replaces matches), `re.compile()` (compiles a pattern for reuse). Use raw strings (`r'\d+'`)
to avoid backslash conflicts.

**C038. What is the difference between `re.match()` and `re.search()`?**
`re.match()` only matches **at the beginning** of the string — if the pattern is not at the
start, it returns None. `re.search()` **scans through the entire string** for any location
where the pattern matches. To match the full string, use `re.fullmatch()` or add `^` and `$`
anchors.

**C039. What is JSON and how does Python work with it?**
JSON is a lightweight data-interchange format. Python's `json` module handles serialization
and deserialization: `json.dumps(obj)` converts a Python object to a JSON string;
`json.loads(string)` parses JSON to a Python object. `json.dump()` and `json.load()` work with
file objects directly.

**C040. What is Python's logging best practice?**
Use the `logging` module instead of `print()` for production code. Create a logger with
`logging.getLogger(__name__)`. Use levels: DEBUG, INFO, WARNING, ERROR, CRITICAL. Configure
handlers and formatters to control output. Use **lazy formatting**: `logger.debug('%s',
value)` instead of `logger.debug(f'{value}')`.

### C041–C050: Comparisons, formatting & typing basics

**C041. What is chained comparison in Python?**
Python allows chaining comparisons: `1 < x < 10` is evaluated as `(1 < x) and (x < 10)`,
where `x` is **evaluated only once**. This is more readable and efficient than writing them
separately. Chaining works with all comparison operators: `==`, `!=`, `<`, `>`, `<=`, `>=`.

**C042. What is the difference between list, tuple and array?**
`list` is a dynamic, mutable sequence holding any type. `tuple` is immutable and slightly more
memory-efficient. `array.array` (from the `array` module) stores elements of a **single
C-type**, making it much more memory-efficient for large numeric data. For numerical
computing, **NumPy arrays** are preferred over all three.

**C043. What is the difference between `os.path.join` and string concatenation?**
`os.path.join()` correctly constructs file paths by inserting the **OS-appropriate
separator** (`/` on Unix, `\` on Windows) and handling edge cases like trailing slashes.
String concatenation is error-prone and platform-dependent. Python 3.4+ `pathlib.Path`
provides an even more readable object-oriented approach.

**C044. What is the difference between `str.format()` and f-strings?**
`str.format()` uses `{}` placeholders: `'{} {}'.format('hello', 'world')`. F-strings (Python
3.6+) embed expressions directly: `f'{name.upper()}'`. **F-strings are faster at runtime and
more readable.** For Python <3.6, `format()` is the preferred modern alternative to `%`-style
formatting.

**C045. What is Python's numeric precision issue with floats?**
Floating-point numbers follow the **IEEE 754** standard, which can cause precision issues
like `0.1 + 0.2 != 0.3`, because many decimal fractions cannot be represented exactly in
binary. For precise decimal arithmetic, use the `decimal.Decimal` class. **Always use
`Decimal` instead of `float` for financial calculations.**

**C046. What is a Python virtual environment?**
An isolated Python environment with its own interpreter and packages, separate from the
system Python. It **prevents dependency conflicts** between projects. Created using
`python -m venv env_name`, activated with `source env_name/bin/activate` (Linux/Mac) or
`env_name\Scripts\activate` (Windows).

**C047. What are Python's string methods `split()`, `join()`, `strip()`?**
`split(sep)` splits a string into a list by separator (default: whitespace).
`join(iterable)` joins strings with the calling string as separator: `', '.join(['a','b','c'])`
gives `'a, b, c'`. `strip()` removes leading and trailing whitespace (or specified
characters); `lstrip()` and `rstrip()` strip from one side only.

**C048. What is the difference between `input()` and `raw_input()`?**
In Python 3, `input()` reads a line from stdin and **always returns a string**. In Python 2,
`raw_input()` did the same, while `input()` **evaluated the expression** (a security risk).
Python 3 removed `raw_input()` entirely and made `input()` safe by always returning a string
that you explicitly convert.

**C049. What is pickling and unpickling?**
Pickling serializes a Python object into a byte stream using the `pickle` module, so it can be
saved to a file or transmitted. Unpickling is the reverse. Use `pickle.dump()` to pickle and
`pickle.load()` to unpickle. **Never unpickle data from untrusted sources.**

**C050. What is duck typing?**
A concept where the **type** of an object is less important than the **methods or attributes**
it has. If an object behaves like a duck (has the needed methods), Python treats it as one.
This allows flexible, dynamic code without strict type checking — enabling polymorphism
**without inheritance**.

### C051–C060: Copies, arguments, methods & mutability

**C051. What is the difference between a shallow copy and a deep copy?**
A **shallow copy** (`copy.copy()`) creates a new container but **shares references** to
nested objects. A **deep copy** (`copy.deepcopy()`) creates a fully independent object with
all nested objects also copied recursively. **Assignment (`b = a`) makes both variables point
to the same object — no copy at all.**

**C052. What is the difference between positional and keyword arguments?**
Positional arguments are passed in order and matched by position. Keyword arguments are
passed by explicitly naming the parameter (`key=value`), allowing them to be in any order.
Keyword arguments improve readability and allow skipping optional parameters that have
default values.

**C053. What is the difference between `assert` and raising an exception?**
`assert condition, message` raises `AssertionError` if False. **It can be disabled with the
`-O` flag** and should never be used for production validation. Raising exceptions
(`raise ValueError(...)`) is the correct approach for runtime error handling that must not be
silently bypassed in optimized builds.

**C054. What is the difference between `@staticmethod` and `@classmethod`?**
`@staticmethod` defines a method with **no implicit first argument** — a plain function
namespaced inside a class. `@classmethod` receives **`cls`** (the class itself) as the first
argument and can access or modify class-level state. `@classmethod` is commonly used as an
**alternative constructor** pattern.

**C055. What is the difference between mutable and immutable objects?**
**Mutable** objects can be changed after creation — lists, dictionaries and sets.
**Immutable** objects cannot be changed — integers, floats, strings, tuples and frozensets.
Immutable objects are **hashable** and can be used as dictionary keys or set elements;
mutable objects cannot.

**C056. What are Python modules and packages?**
A **module** is a single Python file (`.py`) containing functions, classes and variables. A
**package** is a directory containing multiple modules and an `__init__.py` file. Modules are
imported using `import module_name` or `from module import item`. Packages help organize large
codebases into namespaces.

**C057. What is the `with` statement used for?**
The `with` statement is used for **context management** — ensuring proper acquisition and
release of resources. It calls `__enter__` at the start and `__exit__` at the end, **even if
an exception occurs**. Most commonly used for file handling: `with open("file.txt") as f:`
automatically closes the file.

**C058. What is list comprehension?**
Provides a concise way to create lists. Syntax: `[expression for item in iterable if
condition]`. Example: `squares = [x**2 for x in range(10) if x % 2 == 0]` creates squares of
even numbers. Dictionary and set comprehensions follow the same pattern using `{}` instead.

**C059. What is a generator expression?**
Like a list comprehension but uses **parentheses**: `(x**2 for x in range(10))`. Unlike list
comprehensions, generator expressions produce items **lazily on demand**, using much less
memory. Ideal for large datasets where you don't need all items at once.

**C060. What is the difference between `/` and `//` in Python?**
`/` is **true division** and always returns a float (e.g. `7/2 = 3.5`). `//` is **floor
division** and returns the largest integer less than or equal to the result (e.g. `7//2 = 3`).
For negative numbers, floor division rounds toward negative infinity: `-7//2 = -4`.

### C061–C070: Sets, identity, MRO & list operations

**C061. What is the difference between a set and a frozenset?**
A `set` is a **mutable**, unordered collection of unique elements defined with `{}` or
`set()`. A `frozenset` is its **immutable** version created with `frozenset()`. Because
frozensets are immutable, they are **hashable** and can be used as dictionary keys or elements
of another set, unlike regular sets.

**C062. What is the difference between `is None` and `== None`?**
**Always use `is None` or `is not None`** rather than `== None`. Since None is a singleton in
Python, `is` checks identity and is guaranteed to work correctly. `== None` can be overridden
by a class's `__eq__` method, making it unreliable. **PEP 8 explicitly recommends using `is
None`.**

**C063. What is method resolution order (MRO) and how does `super()` use it?**
MRO is the order in which Python searches classes for a method. **`super()` doesn't just call
the parent class — it calls the next class in the MRO.** This ensures cooperative multiple
inheritance works correctly, with each class called exactly once in a predictable order
defined by C3 linearization.

**C064. What is the difference between `append()`, `extend()` and `insert()` in lists?**
`append(x)` adds a **single element** to the end. `extend(iterable)` adds **all elements** of
an iterable to the end. `insert(i, x)` inserts element x at position i, shifting subsequent
elements. `append` and `extend` are **O(1) amortized**; `insert` is **O(n)** because it shifts
elements to make room.

**C065. What is the difference between `map()` and a list comprehension?**
Both apply a function to each element of an iterable. `map(func, iterable)` returns a **lazy
iterator** and is slightly faster for simple built-in functions. List comprehensions are more
readable, support filtering (`if condition`), and are generally preferred in Python. Use
`map()` when passing an existing named function directly.

**C066. What is `*args` and `**kwargs` in function definitions?**
`*args` collects extra **positional** arguments into a **tuple**. `**kwargs` collects extra
**keyword** arguments into a **dictionary**. They allow functions to accept variable numbers
of arguments. Order must be: regular args, `*args`, keyword-only args, `**kwargs`. Used widely
in wrappers and decorators.

**C067. What is the difference between `del`, `remove()` and `pop()` for lists?**
`del list[index]` removes an element at a specific index. `list.remove(value)` removes the
**first occurrence** of a specific value — raises `ValueError` if not found. `list.pop(index)`
**removes and returns** the element at the given index (default: last). `pop()` from the end
is O(1); from the middle is O(n).

**C068. What is the difference between recursion and iteration?**
Recursion solves a problem by having a function call itself with a smaller sub-problem, using
the **call stack**. Iteration uses loops. Recursion is elegant for tree/graph traversal but
risks **stack overflow** for deep recursion. Iteration is generally more memory-efficient and
faster for simple repetition.

**C069. What are Python's built-in functions for sorting?**
`sorted(iterable, key=None, reverse=False)` returns a **new sorted list** without modifying
the original. `list.sort()` sorts **in-place and returns None**. Both use **Timsort**,
O(n log n). The `key` parameter accepts a function applied to each element for comparison:
`sorted(words, key=str.lower)`.

**C070. What is the purpose of `__repr__` vs `__str__`?**
`__str__` returns a **human-readable** string for end users, used by `print()` and `str()`.
`__repr__` returns an **unambiguous developer-facing** representation, used by the interpreter
and `repr()`. If only `__repr__` is defined, it serves as fallback for `__str__`. Best
practice: `__repr__` should return a string that could recreate the object.

### C071–C080: Coroutines, GIL, class variables & control keywords

**C071. What is the difference between a coroutine and a generator?**
**Generators** produce data for iteration using `yield`. **Coroutines** are designed for
concurrency and can both **receive and yield** values using `value = yield`. In modern Python,
`async def` coroutines (used with asyncio) are distinct from generator-based coroutines and
are the preferred approach for async programming.

**C072. What is the GIL and when does it matter?**
The **Global Interpreter Lock (GIL)** allows only one thread to execute Python bytecode at a
time. It matters for **CPU-bound** tasks — use multiprocessing to bypass it. For **I/O-bound**
tasks (network, file), threading is effective since threads release the GIL while waiting.
Python 3.13 introduces an experimental free-threaded build.

**C073. What is the difference between a class variable and an instance variable?**
A **class variable** is defined directly inside the class (outside methods) and is **shared
across all instances**. An **instance variable** is defined inside `__init__` using
`self.variable` and is **unique to each instance**. Modifying a class variable via an instance
creates a new instance variable that **shadows** the class variable for that instance only.

**C074. What is PEP 8 and why does it matter?**
PEP 8 is Python's official style guide. It covers naming conventions (`snake_case` for
variables/functions, `PascalCase` for classes), indentation (4 spaces), max line length (79
chars), blank lines, import ordering and commenting. Following PEP 8 ensures consistent,
readable and professionally written Python code.

**C075. What is the difference between `type()` and `isinstance()`?**
`type(obj)` returns the **exact class** of an object. `isinstance(obj, class)` checks whether
an object is an instance of a class **or any of its subclasses**. `isinstance` is preferred
for type checking because it properly handles inheritance, while `type()` does not consider
subclasses — making it too strict for most use cases.

**C076. What is monkey patching in Python?**
The **dynamic modification of a class or module at runtime**, replacing or extending its
attributes or methods without changing the original source code. Useful in testing (mocking)
and quick fixes, but should be used sparingly as it can make code unpredictable and difficult
to maintain.

**C077. What is the difference between `__iter__` and `__next__`?**
`__iter__` returns the **iterator object itself** (usually `self`) and is called when `iter()`
is invoked on an object. `__next__` returns the next value and raises **`StopIteration`** when
exhausted. A class implementing both is a full iterator. An **iterable** only needs `__iter__`,
which returns a separate iterator object.

**C078. What is the purpose of the `pass` statement?**
`pass` is a **no-operation placeholder** used when a statement is syntactically required but
no action is needed. Common uses: empty function or class bodies during development, empty
except blocks when intentionally ignoring an exception, and as a placeholder in abstract
method stubs before implementation.

**C079. What is the difference between `is` and `==` in Python?**
`==` checks for **value equality** — whether two objects have the same value. `is` checks for
**identity** — whether two variables point to the exact same object in memory. Example:
`a = [1,2]; b = [1,2]`; `a == b` is True but `a is b` is False. **Use `is` only for None, True
and False checks.**

**C080. What is the difference between `break`, `continue` and `pass` in loops?**
`break` **exits the current loop entirely**, skipping any remaining iterations and the `else`
clause. `continue` **skips the rest of the current iteration** and moves to the next one.
`pass` **does nothing** — it is a syntactic placeholder that allows an empty loop body without
causing a syntax error.

### C081–C090: Decorators, closures, scope & modern syntax

**C081. What is a decorator in Python?**
A function that takes another function (or class) and **extends its behavior without
modifying its source code**. Applied with `@decorator_name` syntax above a function
definition. Used for logging, timing, access control, caching and validation, and can be
stacked.

**C082. What is a closure in Python?**
A **nested function that captures and remembers variables from its enclosing scope**, even
after the outer function has returned. It requires a nested function referencing a variable
from the enclosing function, and the enclosing function returning that nested function.
Closures underpin decorators and factory functions.

**C083. What are lambda functions?**
A lambda is an **anonymous, single-expression** function defined with the `lambda` keyword:
`lambda x, y: x + y`. It cannot contain statements or multiple expressions, only one implicit
return. Commonly used as a short callback for `sorted()`, `map()` or `filter()` where defining
a full function would be overkill.

**C084. What does it mean that functions are "first-class objects" in Python?**
Functions being first-class means they can be **assigned to variables, stored in data
structures, passed as arguments, and returned from other functions**, just like any other
object. This enables higher-order functions, decorators, and functional programming patterns
such as passing callbacks.

**C085. What is the LEGB rule in Python?**
LEGB describes the order Python searches for a name: **L**ocal (current function),
**E**nclosing (any enclosing function), **G**lobal (module level), and **B**uilt-in (Python's
built-in namespace). The interpreter stops at the first scope where the name is found, raising
`NameError` if none match.

**C086. Why is using a mutable default argument dangerous in Python?**
Default argument values are evaluated **once, at function definition time**, not on every
call. If a default is a mutable object like a list or dict, that same object **persists across
calls and accumulates state**. The fix is to default to `None` and create the mutable object
inside the function body.

**C087. What are positional-only parameters in Python?**
Introduced in PEP 570 (Python 3.8), a forward slash (`/`) in a function signature marks all
parameters before it as **positional-only** — they cannot be passed by keyword. Example:
`def f(a, b, /): ...`. This lets library authors rename parameters later without breaking
callers.

**C088. What are keyword-only parameters in Python?**
An asterisk (`*`) in a function signature marks all parameters after it as **keyword-only** —
they must be passed by name, not position. Example: `def f(a, *, b): ...` requires calling
`f(1, b=2)`. This improves call-site clarity for functions with many optional flags.

**C089. What does the `=` specifier do in an f-string?**
Added in Python 3.8, writing `f'{expr=}'` prints **both the expression's source text and its
value**, e.g. `f'{x=}'` outputs `'x=5'`. This is a quick debugging aid that avoids manually
typing variable names in print statements while inspecting values.

**C090. What is dictionary comprehension?**
Builds a dict concisely using `{key_expr: value_expr for item in iterable if condition}`.
Example: `{x: x**2 for x in range(5)}` creates squares keyed by their base number. It is more
readable and often faster than building a dict with an explicit loop.

### C091–C100: Comprehensions, formatting, slicing & object identity

**C091. What is set comprehension?**
Builds a set using `{expression for item in iterable if condition}`, automatically
**discarding duplicates**. Example: `{x % 3 for x in range(10)}` produces the set of possible
remainders. It follows the same syntax pattern as list and dict comprehensions but with curly
braces and no colon.

**C092. What is Python's format specification mini-language?**
Controls how values are rendered inside `str.format()` or f-strings, using syntax like
`{value:width.precision type}`. Examples: `f'{3.14159:.2f}'` gives `'3.14'`, `f'{42:05d}'`
gives `'00042'`, and `f'{n:,}'` adds thousands separators. It also supports alignment
(`<`, `>`, `^`) and sign control.

**C093. How does slicing work in Python?**
Slicing extracts a sub-sequence using `sequence[start:stop:step]`. `start` is **inclusive**,
`stop` is **exclusive**, and `step` controls direction and stride. Example: `'hello'[1:4]`
gives `'ell'`, and `'hello'[::-1]` reverses the string. Omitted indices default to the
sequence's start or end.

**C094. How does negative indexing work in Python?**
Negative indices count **from the end** of a sequence, with `-1` referring to the last
element, `-2` the second-to-last, and so on. Example: `'python'[-1]` gives `'n'`. Negative
indices can be combined with slicing, e.g. `list[-3:]` returns the last three elements.

**C095. What does the `id()` function do?**
`id(obj)` returns a **unique integer identifier** for an object for the duration of its
lifetime, representing its memory address in CPython. It is used with `is` comparisons and to
check whether two variables reference the same object rather than equal but distinct objects.

**C096. What does the `hash()` function do, and how does it relate to `__eq__`?**
`hash(obj)` returns an integer hash value used by dicts and sets for fast lookups. **Objects
that compare equal (`__eq__` returns True) must have the same hash value**, or dict/set
behavior breaks. If you override `__eq__` on a class, you must also define a consistent
`__hash__`, or the class becomes unhashable.

**C097. What is the `weakref` module used for?**
Creates references to objects that **don't increase their reference count**, allowing the
object to be garbage collected even while the weak reference exists. Useful for caches and
observer patterns where you don't want to keep an object alive just because it's being
tracked.

**C098. How does garbage collection work in CPython?**
CPython primarily uses **reference counting**: each object tracks how many references point to
it, and is deallocated immediately when the count reaches zero. A supplementary **generational
garbage collector** (the `gc` module) periodically detects and cleans up **reference cycles**
that reference counting alone cannot resolve.

**C099. What is the `gc` module used for?**
Exposes Python's cyclic garbage collector. Key functions: `gc.collect()` forces a collection
cycle, `gc.disable()`/`gc.enable()` toggle automatic collection, and `gc.get_objects()` lists
tracked objects. Mainly used for diagnosing memory leaks or tuning performance in long-running
applications.

**C100. What is the Enum module used for?**
Lets you define a set of **named, related constants** as a class using `Enum`. Example:
`class Color(Enum): RED = 1; GREEN = 2`. Members are compared by identity, are iterable, and
print with a readable name instead of a bare value, improving code clarity over magic numbers.

### C101–C110: Enums, typing & dataclasses

**C101. What is the difference between IntEnum, StrEnum and IntFlag?**
`IntEnum` members behave like plain integers and can be compared to ints directly. `StrEnum`
(Python 3.11+) members behave like strings. `IntFlag` supports **bitwise combination** of
members (e.g. `Permissions.READ | Permissions.WRITE`) for representing flag-like sets, while
regular `Enum` members support none of these interoperations.

**C102. What does the `typing` module provide?**
Supplies generic type hint constructs: `List[int]`, `Dict[str, int]`, `Optional[str]`
(equivalent to `Union[str, None]`), and `Union[int, str]` for multiple possible types. Since
Python 3.9+, built-in generics like `list[int]` are often preferred over `typing.List`, though
`typing.Optional` and `typing.Union` are still common.

**C103. What is a TypeVar used for in typing?**
`TypeVar` defines a **generic placeholder type** so a function's input and output types stay
linked. Example: `T = TypeVar('T'); def first(items: list[T]) -> T`. Static type checkers like
mypy use this to verify that the returned value matches the type of the list's elements.

**C104. What is a Protocol in the typing module?**
`Protocol` (PEP 544) enables **structural subtyping** — a form of static duck typing. A class
satisfies a Protocol if it has the required methods and attributes, **without needing to
explicitly inherit from it**. This lets type checkers validate duck-typed code that relies on
an object's shape rather than its class hierarchy.

**C105. What does the `@overload` decorator do?**
`typing.overload` lets you declare **multiple type signatures for the same function name**,
each followed by `...` as a stub body, ending with one real implementation. Static type
checkers use the overloads to pick the correct return type based on argument types, useful
when behavior varies by input type.

**C106. What are Final and Literal in the typing module?**
`Final` marks a variable, attribute or method as **not meant to be reassigned or overridden**,
enforced by static type checkers, not at runtime. `Literal` restricts a value to a specific
set of literal values, e.g. `Literal['GET', 'POST']`, enabling precise validation of allowed
strings or constants.

**C107. What is a TypedDict?**
`TypedDict` (from typing) defines a dictionary type with a **fixed set of expected string keys
and value types**, without creating a full class. Example: `class Point(TypedDict): x: int;
y: int`. It's purely a static typing construct — at runtime, a TypedDict value is still a
plain dict.

**C108. What is the difference between `typing.NamedTuple` and `collections.namedtuple`?**
`collections.namedtuple()` is a **function** that creates a tuple subclass from a string of
field names. `typing.NamedTuple` is a **class-based syntax** that additionally supports type
annotations and default values, e.g. `class Point(NamedTuple): x: int; y: int = 0`. Both
produce equivalent, immutable, tuple-based objects.

**C109. What is `__post_init__` in a dataclass?**
A method automatically called by the generated `__init__` **right after all fields are set**,
letting you add custom validation or compute derived fields. Commonly used with
`dataclasses.field(init=False)` to compute a value from other fields once the object is
otherwise fully initialized.

**C110. What is `dataclasses.field()` used for?**
`field()` customizes an individual dataclass attribute beyond a simple default value.
**`default_factory=list` supplies a fresh mutable default per instance** (avoiding the
shared-default pitfall), while other options include `repr=False`, `compare=False` and
`init=False` to exclude a field from generated methods.

### C111–C120: functools, itertools & testing

**C111. What is `functools.singledispatch` used for?**
Turns a function into a **generic function that dispatches to different implementations based
on the type of its first argument**. Register type-specific implementations with
`@func.register(SomeType)`. It's a clean alternative to long `isinstance()` chains when
behavior needs to vary by argument type.

**C112. What is `functools.cached_property`?**
`@functools.cached_property` (Python 3.8+) computes an instance property **once and caches the
result** in the instance's `__dict__`, so subsequent accesses skip recomputation. Unlike
`@property`, the value is stored, not recalculated, making it suited for expensive derived
attributes.

**C113. What is the `operator` module used for?**
Exposes built-in operators as **regular functions**: `operator.add`, `operator.mul`,
`operator.itemgetter`, `operator.attrgetter`. These are useful as key functions for `sorted()`
or as callables passed to `functools.reduce()`, and are typically **faster than an equivalent
lambda**.

**C114. What does `itertools.accumulate()` do?**
`itertools.accumulate(iterable, func=operator.add)` returns an iterator of **running totals**
(or running results of any binary function) over the input. Example:
`list(accumulate([1,2,3,4]))` gives `[1,3,6,10]`. Passing `max` as func produces a running
maximum instead of a running sum.

**C115. What does `itertools.tee()` do?**
`itertools.tee(iterable, n)` splits a single iterable into **n independent iterators** that
can each be consumed separately at their own pace. Because the original iterator is consumed
as needed and buffered internally, **once `tee()` is called, the original iterable should not
be used directly**.

**C116. What does `itertools.starmap()` do?**
`itertools.starmap(func, iterable_of_tuples)` applies func to each tuple in the iterable by
**unpacking it as arguments**, equivalent to `[func(*args) for args in iterable]`. Useful when
your data is already stored as tuples of arguments, avoiding a lambda wrapper just to unpack
them.

**C117. What does `itertools.compress()` do?**
`itertools.compress(data, selectors)` filters elements from data, keeping only those where the
corresponding element in selectors is **truthy**. Example: `list(compress(['a','b','c'],
[1,0,1]))` gives `['a','c']`. A fast way to filter one sequence using a parallel boolean mask.

**C118. What does `itertools.filterfalse()` do?**
`itertools.filterfalse(predicate, iterable)` returns elements for which the predicate is
**False** — the logical opposite of the built-in `filter()`. Example:
`list(filterfalse(lambda x: x % 2 == 0, range(10)))` returns the odd numbers. It avoids
writing a negated lambda inside `filter()`.

**C119. What does `functools.total_ordering` do?**
`@functools.total_ordering` is a **class decorator** that fills in the remaining rich
comparison methods (`__le__`, `__gt__`, `__ge__`) automatically once you define `__eq__` and
just one of `__lt__`/`__le__`/`__gt__`/`__ge__`. It reduces boilerplate for classes that need
full ordering support.

**C120. What is the `unittest` module used for?**
Python's built-in testing framework, based on the **xUnit** style. Tests are written as methods
on a class inheriting from `unittest.TestCase`, using assertions like `assertEqual` and
`assertRaises`. Tests are grouped and run via `unittest.main()` or a test runner, with
`setUp`/`tearDown` for fixtures.

### C121–C130: Testing, profiling & the filesystem

**C121. What is pytest and how does it differ from unittest?**
pytest is a popular third-party testing framework that allows **plain functions** (not
classes) as test cases, uses the built-in `assert` statement instead of special assertion
methods, and provides powerful **fixtures** via the `@pytest.fixture` decorator. It can also
discover and run unittest-style tests, making migration easy.

**C122. What is `unittest.mock` used for?**
Provides `Mock` and `MagicMock` objects that simulate the behavior of real objects, plus the
`patch()` function/decorator to temporarily replace real objects with mocks during a test.
It's used to **isolate the code under test** from external dependencies like databases, APIs
or the filesystem.

**C123. What is the doctest module?**
`doctest` scans **docstrings** for text that looks like an interactive Python session (with
`>>>` prompts) and executes it, comparing the actual output to the expected output shown in
the docstring. It keeps small usage examples in sync with the code, doubling as both
documentation and a lightweight test.

**C124. What is the timeit module used for?**
Measures the execution time of **small code snippets** accurately by running them many times
and minimizing the effect of system noise. It can be used as a library (`timeit.timeit()`) or
from the command line (`python -m timeit`), and is the standard way to micro-benchmark
alternative implementations.

**C125. What is cProfile used for?**
Python's built-in **deterministic profiler**, reporting how much time is spent in each function
call across a program's execution. Run via `python -m cProfile script.py`, it outputs call
counts and cumulative time per function, helping identify real performance bottlenecks instead
of guessing.

**C126. What is code coverage and how is it measured in Python?**
Code coverage measures **what percentage of your source lines (or branches) were actually
executed** by your test suite. The `coverage.py` package (often used via `pytest-cov`)
instruments code during test runs and reports untested lines, helping identify gaps in test
suites — though 100% coverage doesn't guarantee correctness.

**C127. What is the subprocess module used for?**
Lets Python **spawn and interact with external processes** and shell commands.
`subprocess.run()` is the modern, recommended interface, returning a `CompletedProcess` with
stdout, stderr and return code. It replaces older, less safe alternatives like `os.system()`
and `os.popen()`.

**C128. What is the shutil module used for?**
Provides **high-level file operations** beyond what `os` offers: `shutil.copy()` and
`shutil.copytree()` copy files and directory trees, `shutil.move()` relocates files,
`shutil.rmtree()` recursively deletes a directory, and `shutil.disk_usage()` reports disk
space statistics.

**C129. What is the pathlib module?**
pathlib (Python 3.4+) provides an **object-oriented way to work with filesystem paths** via
the `Path` class, replacing much of `os.path`'s string-based API. Example: `Path('data') /
'file.txt'` joins paths with `/`, and methods like `.exists()`, `.read_text()` and `.glob()`
make common file operations more readable.

**C130. What is the glob module used for?**
`glob` finds filenames matching a **Unix shell-style wildcard pattern**, such as
`glob.glob('*.txt')` for all text files in the current directory. It supports `*` (any
characters), `?` (single character), and with `recursive=True` and `**` can search
directories recursively.

### C131–C140: Files, data formats, hashing & time

**C131. What is the tempfile module used for?**
Creates **temporary files and directories that are automatically cleaned up**.
`tempfile.NamedTemporaryFile()` creates a file with a real filesystem name, while
`TemporaryDirectory()` creates a self-deleting directory as a context manager — both useful
for scratch data that shouldn't persist after a script finishes.

**C132. What is the csv module used for?**
Reads and writes CSV (comma-separated values) files while correctly handling **quoting,
embedded commas and different delimiters**. `csv.reader()`/`csv.writer()` work with rows as
lists, while `csv.DictReader()`/`csv.DictWriter()` work with rows as dictionaries keyed by
column header.

**C133. What is the sqlite3 module used for?**
A built-in module providing a **lightweight, file-based SQL database with no separate server
process** required. `sqlite3.connect('file.db')` opens a connection, and `cursor.execute()`
runs SQL statements. Ideal for local storage, prototyping and small applications.

**C134. What is the hashlib module used for?**
Provides **cryptographic hash functions** like SHA-256 and MD5 for generating fixed-size
digests of data, commonly used for checksums, password hashing (with proper salting), and data
integrity verification. Example: `hashlib.sha256(data).hexdigest()` returns a hex string digest
of the input bytes.

**C135. What is the difference between the random and secrets modules?**
The `random` module generates **pseudo-random** numbers using a fast, deterministic algorithm
suitable for simulations and games, but it is **not cryptographically secure** and can be
predicted. The `secrets` module (Python 3.6+) generates cryptographically strong random values
and **should always be used for tokens, passwords and security-sensitive randomness**.

**C136. What is the uuid module used for?**
Generates **universally unique identifiers**. `uuid.uuid4()` creates a random 128-bit UUID with
a negligible chance of collision, while `uuid.uuid1()` incorporates the host's MAC address and
current time. UUIDs are commonly used as database primary keys or unique object identifiers
across distributed systems.

**C137. What is the datetime module used for?**
Provides classes for manipulating dates and times: `date`, `time`, `datetime` and `timedelta`.
`datetime.now()` gets the current local time, `strftime()`/`strptime()` format and parse date
strings, and `timedelta` objects support arithmetic like adding or subtracting durations from
a datetime.

**C138. What is the difference between the time and datetime modules?**
The `time` module works closer to the OS level with **Unix timestamps** (`time.time()`) and
simple sleep/measurement functions (`time.sleep()`, `time.perf_counter()`). The `datetime`
module offers **richer, higher-level** date and time objects with calendar-aware arithmetic,
formatting and time zone support, making it preferred for most application-level date logic.

**C139. What is the zoneinfo module?**
`zoneinfo` (Python 3.9+) provides **IANA time zone support built into the standard library**,
replacing the need for the third-party `pytz` package in most cases. Example:
`datetime.now(ZoneInfo('Asia/Kolkata'))` attaches a specific time zone to a datetime object,
correctly accounting for daylight saving rules.

**C140. What is the argparse module used for?**
Builds **command-line interfaces** by declaring expected arguments and options.
`parser.add_argument()` defines a flag or positional argument, and `parser.parse_args()` parses
`sys.argv` into a namespace object. It automatically generates `--help` text and handles type
conversion and error messages for invalid input.

### C141–C150: Config, packaging & the import system

**C141. What is the configparser module used for?**
Reads and writes **INI-style configuration files** with `[section]` headers and `key = value`
pairs. `config.read('file.ini')` loads a file, and `config['section']['key']` retrieves a
value. Commonly used for application settings that should be editable without touching source
code.

**C142. What is the difference between venv, virtualenv and conda?**
`venv` is Python's **built-in, lightweight** tool for creating isolated environments using the
same interpreter version as the system Python. `virtualenv` is a more feature-rich third-party
predecessor that also supports older Python versions. `conda` is a **separate package and
environment manager** that can install non-Python dependencies and different Python versions
entirely.

**C143. What is a requirements.txt file used for?**
Lists a project's Python package dependencies, typically with **pinned versions** (e.g.
`requests==2.31.0`), so they can be installed reproducibly with `pip install -r
requirements.txt`. A simple, widely supported way to share and lock down a project's dependency
set.

**C144. What is pyproject.toml used for?**
`pyproject.toml` (PEP 518/621) is the **modern, standardized configuration file** for Python
projects, specifying build system requirements and project metadata (name, version,
dependencies) in one place. It's replacing the older `setup.py`/`setup.cfg` approach and is used
by tools like Poetry, Hatch and pip itself.

**C145. What is the difference between a wheel and an sdist?**
An **sdist** (source distribution) packages a project's raw source code, requiring a build step
on install. A **wheel** (`.whl`) is a **pre-built, ready-to-install binary distribution** format
that installs faster and doesn't require a compiler on the user's machine, making it the
preferred distribution format for PyPI packages.

**C146. What is PYTHONPATH and how does Python find modules?**
`PYTHONPATH` is an environment variable listing **extra directories Python searches** when
importing modules, in addition to the standard library and installed site-packages. Python's
module search order is: built-in modules, then directories in `sys.path`, which is initialized
from the script's directory, PYTHONPATH, and installation-dependent defaults.

**C147. What does `if __name__ == "__main__":` do?**
When a Python file is run directly, its `__name__` variable is set to `'__main__'`. When the
same file is **imported as a module** elsewhere, `__name__` is set to the module's name
instead. This guard lets a file define reusable functions/classes while only running certain
code (like a demo or CLI) when executed directly.

**C148. What is the difference between absolute and relative imports?**
An **absolute** import specifies the full path from the project's root package, e.g.
`from mypackage.utils import helper`. A **relative** import uses dots to reference modules
relative to the current module's location, e.g. `from .utils import helper` (same package) or
`from ..utils import helper` (parent package). **Relative imports only work inside a proper
package.**

**C149. What causes a circular import in Python, and how do you fix it?**
A circular import happens when module A imports module B, and module B (directly or indirectly)
imports module A back, causing an **incomplete module** to be referenced during initialization.
Fixes: restructure code to remove the mutual dependency, move the import inside a function
(deferred import), or merge the modules.

**C150. What does the `__all__` variable do in a module?**
`__all__` is a list of strings defined in a module that specifies **which names are exported
when a client does `from module import *`**. Names not listed in `__all__` are still accessible
via explicit import but are excluded from wildcard imports, signaling the module's intended
public API.

### C151–C160: Namespace packages, importlib & async primitives

**C151. What are namespace packages in Python?**
Namespace packages (PEP 420) allow a package's contents to be **split across multiple
directories without requiring an `__init__.py`** file in each one. Python automatically treats
a directory as a namespace package if no `__init__.py` is present, which is useful for large
projects or plugin systems distributed across multiple locations.

**C152. What is the importlib module used for?**
Provides a **programmatic interface** to Python's import system.
`importlib.import_module('name')` imports a module dynamically using a string name, useful when
the module to load isn't known until runtime. `importlib.reload(module)` re-executes a
previously imported module, useful in interactive development.

**C153. How does Python's `sys.modules` cache affect imports?**
`sys.modules` is a dictionary **caching every module that has already been imported** in the
current process, keyed by module name. Subsequent `import` statements for the same module reuse
the cached object instead of re-executing the module's code — which is why
`importlib.reload()` is needed to force re-execution.

**C154. What is the contextvars module used for?**
Provides **Context Variables** that hold values which are local to the current execution
context, correctly isolated across concurrently running asyncio tasks or threads. Unlike a plain
global variable, a `ContextVar` set inside one async task won't leak its value into a
differently-scheduled concurrent task.

**C155. What are `asyncio.Lock` and `asyncio.Semaphore` used for?**
`asyncio.Lock` ensures **only one coroutine at a time** can enter a critical section, acquired
and released with `async with lock:`. `asyncio.Semaphore` generalizes this to allow **up to N
concurrent coroutines** into a section, commonly used to cap concurrent network requests or
resource usage in async code.

**C156. What is `asyncio.Queue` used for?**
An **async-aware FIFO queue** used to pass data between producer and consumer coroutines
safely. `put()` and `get()` are coroutines that can be awaited, allowing consumers to block
(without blocking the event loop) until an item becomes available — implementing the
producer-consumer pattern asynchronously.

**C157. What is an async generator in Python?**
Defined with `async def` containing a `yield` statement, combining asynchronous operations with
lazy iteration. It's consumed with **`async for`** instead of a regular for loop, and is useful
for streaming data (e.g. paginated API results) where each item may require an awaited I/O call
to produce.

**C158. What is an async context manager?**
Implements `__aenter__` and `__aexit__` as **coroutines** instead of `__enter__`/`__exit__`, and
is used with `async with`. Used when acquiring or releasing a resource involves an async
operation, such as opening a database connection pool or an async HTTP session.

**C159. What does `async for` do, and how does it differ from a regular for loop?**
`async for` iterates over an **async iterator** — one that implements `__aiter__` and an async
`__anext__` method — **awaiting each next value** instead of retrieving it synchronously. Used
with async generators and other asynchronous data sources so the event loop isn't blocked while
waiting for the next item.

**C160. What is the `concurrent.futures` module used for?**
Provides a **high-level interface for running callables asynchronously** using a pool of
workers, via `ThreadPoolExecutor` or `ProcessPoolExecutor`. `executor.submit()` returns a
`Future` object representing the eventual result, and `executor.map()` applies a function across
an iterable concurrently, abstracting away manual thread/process management.

### C161–C170: Parallelism, pattern matching & exceptions

**C161. What is the difference between ThreadPoolExecutor and ProcessPoolExecutor?**
`ThreadPoolExecutor` runs tasks in a pool of **threads within the same process**, sharing memory
but still subject to the GIL — best for **I/O-bound** work. `ProcessPoolExecutor` runs tasks in
**separate processes** with independent memory, bypassing the GIL for true parallelism — best
for **CPU-bound** work, at the cost of inter-process communication overhead.

**C162. What is `multiprocessing.Manager` used for?**
`multiprocessing.Manager()` creates a **manager process** that hosts shared Python objects (like
dict, list, or custom proxies) accessible by multiple worker processes. Because separate
processes don't share memory by default, a Manager provides a coordinated way to share and
mutate state across process boundaries safely.

**C163. What limitation does pickling place on multiprocessing?**
Data passed between processes (arguments, return values, and objects sent via Queue/Pipe) must
be **picklable**, since processes communicate by serializing objects. **Lambdas, local
functions, and objects holding unpicklable resources** (like open file handles or database
connections) generally can't be passed directly to worker processes.

**C164. What does `os.fork()` do?**
`os.fork()` (Unix-only) creates a new **child process that is a near-exact copy** of the calling
process, both continuing execution from the point of the `fork()` call. The return value
distinguishes the two: **0 in the child, and the child's PID in the parent**. It's a low-level
primitive; `multiprocessing` is generally preferred for portability.

**C165. What is structural pattern matching (match/case) in Python?**
Introduced in Python 3.10 (PEP 634), `match subject: case pattern:` provides structural pattern
matching similar to switch statements in other languages, but **far more powerful** — it can
match sequence structure, mapping keys, class attributes, and **bind variables** from the
matched shape, with a wildcard `_` as a catch-all.

**C166. What are exception groups and `except*` in Python?**
Python 3.11 introduced **`ExceptionGroup`**, which bundles multiple unrelated exceptions
together (common when multiple concurrent tasks fail), and the **`except*`** syntax to
selectively handle specific exception types within that group without accidentally swallowing
the others. Especially relevant for `asyncio.TaskGroup`.

**C167. What is the tomllib module?**
`tomllib` (Python 3.11+) is a built-in module for **parsing TOML files (read-only)**, used
heavily for configuration such as `pyproject.toml`. `tomllib.load(file)` reads a binary-mode
file object and returns a dict of the parsed data; **writing TOML still requires a third-party
library.**

**C168. What is a custom exception class and why define one?**
A class that inherits from `Exception` (or a more specific built-in exception), letting you
represent **domain-specific error conditions**, e.g. `class InsufficientFundsError(Exception):
pass`. This allows calling code to catch precisely the errors it expects using `except
InsufficientFundsError`, rather than overly broad or generic exception types.

**C169. What is the full try/except/else/finally flow in Python?**
The **try** block holds code that might raise an exception. **except** catches and handles
matching exceptions. **else** runs **only if no exception occurred** in try. **finally** always
runs, whether or not an exception occurred, and is used for cleanup like closing files or
releasing locks, **even if the function returns early**.

**C170. How should multiple except clauses be ordered?**
Except clauses are checked **top to bottom**, and the first matching one runs — so **more
specific exception types must be listed before more general ones** (e.g. `except ValueError`
before `except Exception`), or the specific handler will never be reached because the general
one catches it first.

### C171–C180: Context managers, file I/O, encoding & expressions

**C171. How do you write a custom context manager without a class?**
Using `@contextlib.contextmanager`, you write a **generator function** where code before
`yield` runs as `__enter__` and code after `yield` (typically in a try/finally) runs as
`__exit__`. Yield the resource, then clean it up after the yield statement, letting the
function be used directly in a `with` block.

**C172. What is the difference between `contextlib.suppress()` and a try/except pass?**
`contextlib.suppress(SomeError)` is a context manager that **silently ignores a specified
exception type** if raised inside the `with` block, functioning like a one-line equivalent of
`try/except SomeError: pass`. It's more concise and explicitly communicates intent, but should
still be scoped narrowly to avoid hiding unrelated bugs.

**C173. What are the common file open modes in Python?**
`'r'` opens for reading (default), `'w'` **truncates** and opens for writing, `'a'` opens for
appending, and `'x'` opens for **exclusive creation** (fails if the file exists). Appending
`'b'` (e.g. `'rb'`) opens in binary mode, and `'+'` (e.g. `'r+'`) allows both reading and
writing on the same file object.

**C174. What is buffering in Python file I/O?**
Buffering **batches small reads/writes into larger chunks** to reduce the number of costly
system calls. `open(file, buffering=...)` lets you control this: **0** disables buffering
(binary mode only), **1** enables line buffering (text mode), and any larger integer sets a
fixed buffer size in bytes; the default picks a sensible size automatically.

**C175. What is the difference between `encode()` and `decode()` for strings?**
`encode()` converts a Python `str` (Unicode text) **into bytes** using a specified encoding like
UTF-8: `'café'.encode('utf-8')`. `decode()` does the reverse, converting bytes back into a
`str`: `b'caf\xc3\xa9'.decode('utf-8')`. Mismatched encodings cause `UnicodeDecodeError` or
garbled text.

**C176. What is Unicode normalization and why does it matter in Python?**
Some characters can be represented **multiple equivalent ways** in Unicode, e.g. an accented
letter as one composed code point or as a base letter plus a combining accent.
`unicodedata.normalize()` converts strings to a consistent form (**NFC, NFD, NFKC or NFKD**) so
that visually identical strings compare equal with `==`.

**C177. What does the `ascii()` function do?**
`ascii(obj)` returns a string representation of an object, like `repr()`, but **escapes any
non-ASCII characters** using `\x`, `\u` or `\U` escapes instead of printing them directly.
Useful for producing output that's guaranteed to be safely displayable in environments that
don't support full Unicode.

**C178. What is operator precedence in Python and why does it matter?**
Determines the order operations are evaluated in an expression without explicit parentheses,
e.g. multiplication binds tighter than addition, so `2 + 3 * 4` evaluates to **14, not 20**.
Python follows a documented precedence table; **when in doubt, adding parentheses makes
evaluation order explicit and readable**.

**C179. What is a ternary (conditional) expression in Python?**
Python's conditional expression has the form `value_if_true if condition else value_if_false`,
evaluated inline. Example: `status = 'even' if n % 2 == 0 else 'odd'`. A concise alternative to
a full if/else block when assigning a value based on a condition.

**C180. What is extended iterable unpacking in Python?**
PEP 3132 allows a **starred name to capture multiple elements** during unpacking:
`first, *middle, last = [1,2,3,4,5]` assigns `first=1`, `last=5`, and `middle=[2,3,4]` as a
list. Useful for splitting off the head and/or tail of a sequence without slicing manually.

### C181–C190: Assignment, introspection & class design

**C181. What is chained assignment in Python?**
Chained assignment, `a = b = c`, assigns the same value to multiple variables in one statement,
**evaluating the right-hand side once** and binding all names to that same object. For mutable
objects, this means all variables reference the identical object, so mutating one is visible
through the others.

**C182. How does Python support returning multiple values from a function?**
Python functions can only return a **single object**, but that object is typically a **tuple**,
which can then be unpacked at the call site: `def divmod2(a, b): return a // b, a % b`, then
`q, r = divmod2(7, 2)`. The parentheses around a tuple are optional when returning multiple
comma-separated values.

**C183. What is the difference between a docstring and a regular comment?**
A **docstring** is a string literal placed as the first statement in a module, function, class
or method, stored in the object's `__doc__` attribute and **retrievable at runtime** via
`help()` or introspection tools. A regular `#` comment is discarded by the parser and has no
runtime representation. PEP 257 defines docstring conventions.

**C184. What do the `help()` and `dir()` functions do?**
`help(obj)` displays an object's **docstring and signature information** in an interactive,
readable format. `dir(obj)` returns a **list of the names** (attributes and methods) available
on an object, useful for exploring an unfamiliar object interactively without consulting
external documentation.

**C185. What do the `vars()` function and `__dict__` attribute show?**
Most Python objects store their instance attributes in a dictionary accessible via
`obj.__dict__`. `vars(obj)` is a convenient shortcut that returns this same dictionary. Called
with no arguments inside a function, `vars()` returns the **local namespace**, equivalent to
`locals()`.

**C186. What is name mangling in Python?**
When an attribute name inside a class body starts with **two leading underscores** (and at most
one trailing underscore), e.g. `__value`, Python automatically rewrites it internally to
**`_ClassName__value`**. This makes accidental overriding by subclasses less likely, though the
attribute remains accessible if you know the mangled name.

**C187. What is the convention for private vs protected attributes in Python?**
Python has **no true access control keywords**; conventions signal intent instead. A **single
leading underscore** (`_value`) signals "internal use, not part of the public API" by convention
only. A **double leading underscore** (`__value`) triggers name mangling, making accidental
access from subclasses harder, though not truly private.

**C188. What is an abstract property in Python?**
Combining `@property` with `@abstractmethod` (from the `abc` module) declares that subclasses
**must provide a concrete implementation of a particular property**, not just a regular method.
This enforces that any concrete subclass exposes a specific attribute-like interface, while the
abstract base class itself cannot be instantiated.

**C189. What is a mixin class in Python?**
A **mixin** is a class designed to be combined with others via multiple inheritance to add a
specific piece of **reusable behavior**, without being meant to stand alone or represent a
complete concept on its own. Example: a `JSONSerializableMixin` adding a `to_json()` method to
any class that includes it.

**C190. What is the difference between composition and inheritance?**
**Inheritance** models an **"is-a"** relationship, where a subclass extends and specializes a
parent class. **Composition** models a **"has-a"** relationship, where an object contains and
delegates to other objects to achieve behavior. **Composition is often preferred for
flexibility**, since it avoids tight coupling to a rigid class hierarchy.

### C191–C200: Protocols, typing internals & async mastery

**C191. When would you use a Protocol instead of an ABC?**
An **ABC** (`abc.ABC`) requires **explicit inheritance** and is best when you control the class
hierarchy and want to enforce a contract via subclassing. A **Protocol** enables **structural
typing** — any object with matching methods satisfies it without inheriting anything — useful
for typing third-party or unrelated classes that already have the right shape.
`@runtime_checkable` enables `isinstance()` checks against a Protocol.

**C192. What are ParamSpec and Concatenate used for in typing?**
**ParamSpec** (PEP 612) captures an **entire parameter signature** (both positional and keyword
parameters) as a single type variable, primarily to correctly type generic decorators that
preserve the wrapped function's signature. **Concatenate** lets you prepend additional
parameters to a captured ParamSpec, useful for decorators that inject an extra argument.

**C193. How does the GIL interact with asyncio's concurrency model?**
asyncio achieves concurrency through a **single-threaded event loop** that cooperatively
switches between coroutines at `await` points, so **the GIL is largely irrelevant** to asyncio's
own execution model — there's only ever one thread running Python bytecode at a time regardless.
This makes asyncio well-suited for I/O-bound concurrency without needing to bypass the GIL at
all.

**C194. How do you cancel a running asyncio task?**
Calling `task.cancel()` requests cancellation by raising **`asyncio.CancelledError`** inside the
coroutine at its next suspension point (an `await`). The coroutine can catch `CancelledError` to
perform cleanup, but **should generally re-raise it**, since swallowing it silently can leave
the task's cancellation state ambiguous to the caller.

**C195. What is the difference between `asyncio.wait()` and `asyncio.gather()`?**
`asyncio.gather(*coros)` runs coroutines concurrently and **returns their results in order**
once all complete, propagating the first exception raised (with an option to return exceptions
instead). `asyncio.wait(tasks)` instead returns **two sets — done and pending** tasks — offering
more control over partial completion, timeouts and cancellation, but does not directly return
ordered results.

**C196. How do you set a timeout on an asyncio operation?**
`asyncio.wait_for(coro, timeout=seconds)` wraps a coroutine and raises `asyncio.TimeoutError` if
it doesn't complete within the given time, cancelling the underlying task. Python 3.11
introduced **`async with asyncio.timeout(seconds):`** as a more composable context-manager-based
alternative for applying timeouts to a block of async code.

**C197. What is `threading.local` used for?**
`threading.local()` creates an object whose **attributes are stored separately per thread**,
even though all threads reference the same object. Setting `local_data.value` in one thread
doesn't affect the value seen in another thread, making it useful for per-thread state like
database connections without manual dictionary-based lookups keyed by thread ID.

**C198. What does `slots=True` do on a Python dataclass?**
Passing `slots=True` to `@dataclass` (Python 3.10+) automatically generates a **`__slots__`
definition matching the dataclass's fields**, removing the per-instance `__dict__` and reducing
memory usage — the same benefit as manually defining `__slots__` on a regular class, without
having to write it by hand.

**C199. What is Python's free-threaded (no-GIL) build?**
Introduced experimentally under **PEP 703** starting with Python 3.13, the free-threaded build
**removes the Global Interpreter Lock**, allowing true multi-threaded parallel execution of
Python bytecode. It requires a special build flag (or `python3.13t`), may have single-threaded
performance overhead, and third-party C extensions need updates to be compatible with it.

**C200. What is the difference between a coroutine object and an asyncio Task?**
Calling an `async def` function **just creates a coroutine object** — it does nothing until
awaited or scheduled. `asyncio.create_task(coro)` wraps that coroutine in a **Task**, scheduling
it to start running concurrently on the event loop **right away**, rather than waiting for an
explicit `await` to begin its execution.

---

<a name="set-d"></a>
# SET D — OOP INTERVIEW PREPARATION

*From the Python OOP Interview Series (Navya Sri Kurapati) — the framing, traps and design
scenarios interviewers actually use.*

## D1. Core conceptual questions

**What is OOP?**
A programming paradigm that organizes code around **Objects** instead of functions and logic.
An Object is a real-world entity that has **state (data)** and **behavior (methods)**.

*Interviewers are really asking:* What real-world problem does OOP solve? How does it make our
code better? Why is Python a great language for OOP?

*Strong answer:* It models real-world entities. It makes code reusable, modular and easy to
maintain. It helps manage complexity. Python supports OOP in a simple and powerful way.

> **Tip:** Always relate OOP concepts to real-life examples. Say: *"It helps organize code like
> real-world things."* Focus on Objects, their state and behavior.

**What is the difference between a class and an object?**

| Aspect | Class | Object |
|---|---|---|
| Definition | Blueprint or template | Real-world instance |
| Exists in Memory | Once | Many times |
| Created Using | `class` keyword | Constructor (`__init__()`) |
| Example | `Car` | `my_car`, `your_car` |
| Memory Allocation | No memory for data | Has memory for data |
| Purpose | Defines structure | Uses structure |

> **Tip:** Class is the plan. Object is the product built using the plan. Multiple objects can
> be created from one class.

**What are `self` and `__init__()`?**
`self` refers to the current object instance; it lets you access attributes and methods inside
the class. `__init__()` is a special method (**constructor**) that runs automatically when an
object is created, used to initialize attributes.

**Explain each of the four pillars.**

| Pillar | One line | Memory trick |
|---|---|---|
| **Encapsulation** | Hide data, control access | Think **"Capsule"** — data inside, protected |
| **Inheritance** | Reuse code, build hierarchy (DRY) | Think **"Family Tree"** — child gets nature from parent |
| **Polymorphism** | Same interface, different behavior | Think **"Many Shapes, One Name"** |
| **Abstraction** | Hide complexity, show what's important | Think **"Remote Control"** — buttons, not circuits |

Remember: Encapsulation – Secure · Inheritance – Reuse · Polymorphism – Flexibility ·
Abstraction – Simplicity.

**Encapsulation follow-up:** *Is encapsulation about hiding data?*
> **Interview tip:** Encapsulation is **not** about hiding data completely. It's about hiding
> the **implementation details** and showing only what is necessary.

**Inheritance follow-up:** *When should you use inheritance?*
> Use inheritance when classes share common behavior. **Prefer composition over inheritance when
> possible** (flexibility). Always ask: IS-A relationship or NOT?

**Polymorphism follow-up:** *How is polymorphism achieved in Python?*
> Through **method overriding**. Python also uses **Duck Typing**: *"If it walks like a duck and
> quacks like a duck, it's a duck."* Focus on behavior, not the actual type.
>
> *Why is polymorphism useful in real projects?* It allows different components to work together
> seamlessly through a common interface.

**Abstraction follow-up:** *How do you spot an abstraction question?*
> Look for keywords like *interface*, *abstract*, *hide*, *implementation*, *essential*,
> *contract*. Abstraction is about **managing complexity by showing only the important part**.

## D2. The four interview traps

*Small details, big impact in interviews.*

### Trap 1 — `self` vs `cls`
`self` → instance (object) · `cls` → class

```python
class Counter:
    count = 0

    def __init__(self):
        self.value = 1

    def inc_instance(self):
        self.value += 1

    def inc_class(cls):
        cls.count += 1

c1 = Counter()
c2 = Counter()
c1.inc_instance()
c1.inc_class()
c2.inc_class()

# Output:
# c1.value       → 2
# c2.value       → 1
# Counter.count  → 2
```
`self` works on object data (each object has its own copy). `cls` works on class data (shared by
all objects).

> **Tip:** Use `self` for instance data, `cls` for shared data or alternate constructors.

### Trap 2 — `__init__()`, the constructor trap
`__init__()` runs automatically when an object is created.

```python
class Book:
    def __init__(self, title):
        self.title = title
        print("Book created!")

b = Book("Python OOP")
# Output: Book created!
print(b.title)
# Python OOP
```
- If `__init__()` is **missing** → object is **still created**.
- If **parameters are wrong** → **`TypeError`**.

> **Tip:** `__init__` is for **initialization**, not for **creating** new objects.

### Trap 3 — Method overriding
Child class provides its own implementation.

```python
class Animal:
    def speak(self):
        print("Animal makes sound")

class Dog(Animal):
    def speak(self):
        print("Dog barks")

a = Animal()
d = Dog()
a.speak()    # Animal makes sound
d.speak()    # Dog barks
```
Child method overrides parent method. Method name same, behavior different.

> **Tip:** Override only when behavior **needs to change**, not just to reuse.

### Trap 4 — `_x` vs `__x` (single vs double underscore)
**Both are not the same!**

| `_x` (single underscore) | `__x` (double underscore) |
|---|---|
| Just a convention (weak private) | Name mangling (stronger private) |
| Can be accessed outside | Not directly accessible |
| Meant for "internal use" only | Access via `_ClassName__x` |

```python
class Demo:
    def __init__(self):
        self._x = 10

obj = Demo()
print(obj._x)      # 10
```
```python
class Demo:
    def __init__(self):
        self.__x = 10

obj = Demo()
print(obj.__x)          # ✗ AttributeError
print(obj._Demo__x)     # 10
```

> **Tip:** Use `_x` for internal use, `__x` when you want stronger data hiding.

### Quick recap
| Trap | Rule |
|---|---|
| self vs cls | `self` → object level; `cls` → class level |
| `__init__()` | Runs automatically. Initialize, don't create. |
| Overriding | Same method name, different behavior. |
| `_x` vs `__x` | `_x` → weak convention; `__x` → name mangling |

### Common mistakes
| ✗ Mistake | ✓ Fix |
|---|---|
| Using `self` in class methods | Always use `cls` — `@classmethod def create(cls): pass` |
| Forgetting `__init__` params → mismatch → `TypeError` | Match the signature |
| Overriding by mistake — changing behavior unintentionally | Check before overriding |
| Accessing `__x` directly → `AttributeError` | Use `_ClassName__x` |

> **Interview tip:** Interviewers love to test edge cases. Small mistakes in OOP concepts signal
> lack of clarity. Be confident with these details — they are high scoring.

## D3. Predict-the-output challenge

**Scenario: Animal and Dog classes.** Dog overrides `+` operator and uses `super()`.

```python
class Animal:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def __str__(self):
        return f"{self.name} ({self.age} yrs)"

    def __add__(self, other):
        return Animal(self.name + other.name,
                      self.age + other.age)      # Default behavior

class Dog(Animal):
    def __init__(self, name, age, breed):
        super().__init__(name, age)              # call super()
        self.breed = breed

    def __str__(self):
        return f"{self.name} ({self.age} yrs) - {self.breed}"

    def __add__(self, other):
        # Override + to keep breed of the first dog
        new = super().__add__(other)             # uses Animal.__add__
        return Dog(new.name, new.age, self.breed)

# Test case
d1 = Dog("Buddy", 3, "Labrador")
d2 = Dog("Max", 2, "Beagle")
d3 = d1 + d2
print(d3)
```

**What to find:** What is printed? Which method is called? How does overriding and `super()`
work here?

**Think step by step:**
1. `d1 + d2` calls `Dog.__add__()`
2. Inside `Dog.__add__()` it calls `super().__add__(other)` → `Animal.__add__`
3. `Animal.__add__()` adds names and ages → Name: "BuddyMax", Age: 3 + 2 = 5
4. Back in `Dog.__add__()`: creates a new Dog with Name "BuddyMax", Age 5, Breed from d1 →
   "Labrador"

**Expected output:**
```
BuddyMax (5 yrs) - Labrador
```

**Key concepts tested:** Method Overriding (`__add__`) · `super()` to call parent behavior ·
Operator Overloading (`+`) · Inheritance (Dog is-a Animal)

> **Interview tip:** Always check if a child class overrides a method. Look for `super()` usage
> and why it's used. Understand how special methods (`__add__`, `__str__`, etc.) behave.
>
> **Remember:** OOP is all about behavior + relationships + real-world modeling!

## D4. OOP design scenarios (whiteboard questions)

*Practise these. Nail the interview.*

### Scenario 1 — Vehicle
**Design a system for different vehicles.**
*Requirements:* Create a base class `Vehicle`. Child classes `Car` and `Bike`. Each vehicle
should have `start()` and `stop()`. Override `start()` in child classes.

```python
class Vehicle:
    def start(self):
        pass
    def stop(self):
        print("Vehicle stopped")

class Car(Vehicle):
    def start(self):
        print("Car started")

class Bike(Vehicle):
    def start(self):
        print("Bike started")
```
**Example output:** Car started / Vehicle stopped / Bike started / Vehicle stopped
**Tests:** Inheritance, Method Overriding, Polymorphism

### Scenario 2 — Shape
**Design a system to calculate the area of different shapes.**
*Requirements:* Create a base class `Shape` having method `area()`. Create `Circle` and
`Rectangle` classes. Override `area()` in each class.

```python
class Shape:
    def area(self):
        pass

class Circle(Shape):
    def __init__(self, r):
        self.r = r
    def area(self):
        return 3.14 * self.r * self.r

class Rectangle(Shape):
    def __init__(self, l, b):
        self.l, self.b = l, b
    def area(self):
        return self.l * self.b
```
**Example output:** Circle Area: 78.5 / Rectangle Area: 50
**Tests:** Abstraction, Method Overriding, Polymorphism

### Scenario 3 — Payment
**Design a payment system.**
*Requirements:* Create a base class `Payment` with method `pay(amount)`. Create `CreditCard`,
`UPI` and `Wallet` classes. Each class implements payment in its own way.

```python
class Payment:
    def pay(self, amount):
        pass

class CreditCard(Payment):
    def pay(self, amount):
        print(f"Paid {amount} using Credit Card")

class UPI(Payment):
    def pay(self, amount):
        print(f"Paid {amount} using UPI")

class Wallet(Payment):
    def pay(self, amount):
        print(f"Paid {amount} using Wallet")
```
**Example output:** Paid 500 using Credit Card / Paid 500 using UPI / Paid 500 using Wallet
**Tests:** Polymorphism, Abstraction

### Scenario 4 — Database
**Design a simple database connection system.**
*Requirements:* Create a base class `Database` with `connect()` and `close()`. Create `MySQL`
and `MongoDB` classes. Implement connection in child classes.

```python
class Database:
    def connect(self):
        pass
    def close(self):
        pass

class MySQL(Database):
    def connect(self):
        print("Connecting to MySQL")
    def close(self):
        print("MySQL connection closed")

class MongoDB(Database):
    def connect(self):
        print("Connecting to MongoDB")
    def close(self):
        print("MongoDB connection closed")
```
**Example output:** Connecting to MySQL / MySQL connection closed / Connecting to MongoDB /
MongoDB connection closed
**Tests:** Inheritance, Method Overriding

### What interviewers look for
| Signal | The question behind it |
|---|---|
| **Clear OOP concepts** | Do you really understand the pillars? |
| **Right design** | Can you break the problem into classes? |
| **Clean code** | Is your code readable and maintainable? |
| **Real-world thinking** | Can you apply OOP to real scenarios? |
| **Confidence** | Can you explain your design clearly? |

> **Interview tip:** Think before you code. **Design comes first!** Use all 4 pillars when
> possible. Keep your code simple, clean and well-structured.
>
> **Bonus advice:** Practise these patterns until they feel natural. Solve similar problems in
> your own way. Confidence comes from consistent practice!

## D5. Full-system design questions

Interviewers often ask you to design a complete system using all four pillars. Two worked
examples appear in Part 3:
1. **Online shopping system** — Customer → Browse & Add to Cart → Cart → Payment → Order
   Delivered
2. **Food delivery app** — Customer → Place Order → Order → Delivery Partner → Order Delivered

Both use: **Encapsulation** (private order/payment data with controlled access),
**Inheritance** (`User` → `Customer`, `DeliveryPartner`), **Polymorphism** (`Payment.pay()`
implemented by `CardPayment`, `UPIPayment`), and **Abstraction** (`PaymentGateway` ABC hiding
gateway details).

> **Interview tip:** Real projects use all 4 pillars together. Always think: *How can I make my
> system safe, reusable, flexible and easy to maintain?* Don't use inheritance or abstraction if
> not needed.

### Interview golden rules
- ✅ Always prefer **composition**, then inheritance.
- ✅ Use **abstraction** to reduce complexity.
- ✅ **Polymorphism** makes code flexible.
- ✅ **Encapsulation** protects your data.
- ⭐ Write clean code, think like a designer!

> **Quick tip:** Explain with examples. Draw diagrams if needed. Keep it simple and clear!

---

<a name="rapid-fire"></a>
# RAPID-FIRE REVISION SHEET

The questions that appear most often. If you can answer all of these cold, you are ready.

### Language fundamentals
| Question | One-line answer |
|---|---|
| Interpreted or compiled? | Interpreted — executes line by line, no separate compile step |
| Statically or dynamically typed? | Dynamically typed — no explicit type declarations |
| Who created it and when? | Guido van Rossum, released 1991, named after Monty Python |
| What is PEP 8? | Python's official style guide |
| Python 2 vs 3? | Py3: print function, true division, Unicode default, f-strings, type hints, async/await. Py2 EOL Jan 2020 |
| `is` vs `==`? | `is` = identity (same object); `==` = value equality |
| `=` vs `==`? | `=` assigns; `==` compares |
| `/` vs `//`? | `/` true division → float; `//` floor division → rounds toward −∞ |
| What is `None`? | A singleton object representing absence of value. Compare with `is None` |
| What does `if __name__ == "__main__"` do? | Runs code only when the file is executed directly, not imported |

### Data structures
| Question | One-line answer |
|---|---|
| List vs Tuple? | List mutable `[]` slower; Tuple immutable `()` faster, hashable |
| List vs Dictionary? | List = ordered sequence by index; Dict = key-value pairs by key, keys hashable |
| Set vs Frozenset? | Set mutable; frozenset immutable + hashable → usable as dict key |
| What makes an object hashable? | Immutability — int, float, str, tuple, frozenset |
| `append()` vs `extend()`? | `append` adds one item; `extend` adds all items of an iterable |
| `del` vs `remove()` vs `pop()`? | `del`/`pop` by index (`pop` returns it); `remove` by value |
| Shallow vs deep copy? | `copy.copy()` shares nested refs; `copy.deepcopy()` copies recursively |
| Are dicts ordered? | Yes, since Python 3.7 (insertion order) |

### Functions
| Question | One-line answer |
|---|---|
| Parameters vs arguments? | Parameters in the definition; arguments are the values passed |
| `*args` vs `**kwargs`? | `*args` → tuple of positional; `**kwargs` → dict of keyword |
| What is a lambda? | Anonymous single-expression function |
| What is a closure? | Nested function that remembers enclosing-scope variables |
| What is a decorator? | Function that wraps another to extend behavior, applied with `@` |
| What is a generator? | Function using `yield` that returns a lazy iterator |
| Generator vs list comprehension? | `()` lazy, memory-efficient; `[]` builds the whole list |
| LEGB rule? | Local → Enclosing → Global → Built-in name lookup order |
| Pass by value or reference? | Everything is an object reference; mutables can be changed in place |
| Why is a mutable default argument dangerous? | Evaluated once at definition; state persists across calls |
| Iterator vs Iterable? | Iterable has `__iter__`; Iterator has `__iter__` + `__next__` |

### OOP
| Question | One-line answer |
|---|---|
| Four pillars? | Encapsulation, Inheritance, Polymorphism, Abstraction |
| Class vs object? | Class = blueprint; object = instance |
| What is `self`? | Reference to the current instance |
| What is `__init__`? | Constructor — initializes an already-created instance |
| `__new__` vs `__init__`? | `__new__` creates the instance (runs first); `__init__` initializes it |
| `@staticmethod` vs `@classmethod`? | static: no implicit first arg; class: receives `cls` |
| `_x` vs `__x`? | `_x` convention only; `__x` triggers name mangling to `_Class__x` |
| Class vs instance variable? | Class var shared by all instances; instance var unique per object |
| What is MRO? | Method Resolution Order via C3 linearization; `super()` follows it |
| What is duck typing? | Type matters less than the methods an object has |
| `__str__` vs `__repr__`? | `__str__` for users (print); `__repr__` unambiguous, for developers |
| Composition vs inheritance? | "has-a" vs "is-a"; prefer composition for flexibility |
| What is a metaclass? | A class whose instances are classes; default is `type` |
| `type()` vs `isinstance()`? | `type()` exact class; `isinstance()` respects subclasses (preferred) |

### Errors & resources
| Question | One-line answer |
|---|---|
| try/except/else/finally? | try runs; except handles; else runs if no error; finally always runs |
| Ordering of except clauses? | Specific before general, or the general one swallows everything |
| Syntax error vs exception? | Syntax error before execution; exception at runtime, catchable |
| What does `with` do? | Context management — calls `__enter__`/`__exit__`, guarantees cleanup |
| `assert` vs `raise`? | `assert` disabled by `-O`; never use for production validation |

### Performance & internals
| Question | One-line answer |
|---|---|
| What is the GIL? | Only one thread runs Python bytecode at a time |
| Threading vs multiprocessing? | Threads for I/O-bound; processes for CPU-bound (bypass GIL) |
| How does memory management work? | Private heap + memory manager; reference counting + cyclic GC |
| How does garbage collection work? | Reference counting, plus a generational collector for cycles |
| What is memoization? | Caching results — `@functools.lru_cache` / `@functools.cache` |
| What sorting algorithm does Python use? | Timsort, O(n log n) |
| `sorted()` vs `.sort()`? | `sorted()` returns a new list; `.sort()` sorts in place, returns None |
| Why does `0.1 + 0.2 != 0.3`? | IEEE 754 binary floats; use `decimal.Decimal` for money |
| How do you improve performance? | Right data structure, standard library, remove abstraction, right algorithm |

### Modules & packaging
| Question | One-line answer |
|---|---|
| Module vs package? | Module = one `.py` file; package = directory with `__init__.py` |
| What is pip / PyPI? | pip installs packages from the Python Package Index |
| What is a virtual environment? | Isolated interpreter + packages; `python -m venv env` |
| Absolute vs relative import? | Absolute: full path from root; relative: dots, only inside a package |
| What causes a circular import? | A imports B and B imports A; fix by restructuring or deferring the import |
| What does `__all__` do? | Defines what `from module import *` exports |

---

---

# Part 5 — Summary of the Python course

This is an overview of a 25-chapter Python course, in study order. Use it to find the topic you need, then read the matching section above.

**Overview.** The course starts with what Python is and how to install it. It then covers the core language, the standard library, and applied topics (databases, automation, data science, web, testing), and ends with interview preparation.

1. **Introduction:** what Python is (a high-level, interpreted language known for readability) and where it is used, such as web development, data science, and AI.
2. **Installation and setup:** installing Python on Windows, macOS, and Linux, and running the interpreter.
3. **Basics:** reserved keywords versus identifiers, comments, and converting between types.
4. **Data types:** numeric types (int, float, complex), booleans, and how the built-in types differ.
5. **Operators:** arithmetic, assignment (including compound forms), comparison, and logical operators.
6. **Control flow:** `if`/`elif`/`else`, loops, and `break`/`continue`.
7. **Strings:** creating strings, slicing, and common string methods.
8. **Lists:** creating lists (mixed types are allowed), indexing, and modifying them.
9. **Tuples:** ordered, immutable collections, and why you would use one over a list.
10. **Sets:** unique, unordered collections, created with `set()` or braces.
11. **Dictionaries:** key-value pairs, creating and updating them, and looking up keys.
12. **Functions:** defining and calling functions with `def`, parameters, and return values.
13. **Modules and packages:** importing modules such as `math`, and organising code into packages.
14. **File handling:** text and CSV files, opening and closing them, and the `with` statement.
15. **Exception handling:** syntax errors versus runtime errors and exceptions, and `try`/`except`/`finally`.
16. **Object-oriented programming:** classes, objects, instance and class methods, encapsulation, inheritance, abstraction, and method overriding.
17. **Advanced concepts:** iterators, generators, decorators, closures, shallow and deep copies, memory management, and garbage collection.
18. **Core libraries:** `math`, `os`, `sys`, `time`, and `re`.
19. **Regular expressions:** the `re` module, including search, match, and findall, plus examples such as email and password validation.
20. **Databases:** tables, queries, CRUD operations, and connecting Python to MySQL.
21. **Automation:** file automation, sending email, and scheduling a script to run daily.
22. **Data science basics:** NumPy for numerical work, plus pandas and related data-analysis libraries.
23. **Web development:** Flask basics for simple web apps, and starting a Django project.
24. **Testing:** unit testing with `unittest`, assertions, and checking that a function raises the expected error.
25. **Interview preparation:** time complexity (for example, O(n)) and common Python interview topics.

**Note on the source:** the course text was recognised from scanned pages, so some code is garbled (for example, `__init_` should be `__init__`). Check any code against a working interpreter before you rely on it.
