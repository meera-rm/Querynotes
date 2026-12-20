import json
from rag import ask_rag

# Same 29 questions as the eval.py baseline (refusal questions excluded).
# "reference" = one-sentence ground truth for RAGAS context_recall and faithfulness.
TESTS = [
    {"question": "What is the difference between WHERE and HAVING?",
     "reference": "WHERE filters rows before grouping; HAVING filters groups after GROUP BY."},
    {"question": "How does LEFT JOIN work?",
     "reference": "LEFT JOIN returns all rows from the left table and matching rows from the right; where there is no match, the right table's columns are NULL."},
    {"question": "What does strict turn on in tsconfig?",
     "reference": "strict is a tsconfig option that enables a family of strict type-checking options, including strictNullChecks and noImplicitAny."},
    {"question": "Explain the difference between @Component and @Bean",
     "reference": "@Component marks a class for automatic discovery by component scanning, while @Bean declares a method whose returned object Spring manages, useful when you cannot annotate the class."},
    {"question": "What does @Transactional do in Spring?",
     "reference": "@Transactional makes Spring wrap a method in a transaction, committing on success and rolling back on unchecked exceptions by default."},
    {"question": "How does a HashMap work internally in Java?",
     "reference": "HashMap stores entries in an array of buckets chosen by the key's hash, chains colliding entries, and converts a crowded bucket into a tree."},
    {"question": "What is the useEffect hook in React?",
     "reference": "useEffect runs side effects after render, such as fetching data or subscribing, can return a cleanup function, and its dependency array controls when it re-runs."},
    {"question": "How does the JavaScript event loop work?",
     "reference": "The event loop runs queued callbacks only when the call stack is empty, so asynchronous work does not block other code."},
    {"question": "When should I use the two pointers technique?",
     "reference": "Two pointers moves two indexes through a sorted array or list to find pairs or ranges in linear time instead of nested loops."},
    {"question": "What is consistent hashing?",
     "reference": "Consistent hashing places keys and servers on a hash ring so adding or removing a server remaps only a small fraction of keys."},
    {"question": "Explain the CAP theorem",
     "reference": "During a network partition a distributed system must choose between consistency and availability, since partition tolerance cannot be given up."},
    {"question": "How do I use groupby in pandas?",
     "reference": "groupby splits a DataFrame by one or more columns, applies an aggregation to each group, and combines the results."},
    {"question": "What is the difference between RANK and DENSE_RANK?",
     "reference": "RANK leaves gaps in the numbering after tied values, while DENSE_RANK does not."},
    {"question": "What does COALESCE do in SQL?",
     "reference": "COALESCE returns the first non-NULL value among its arguments."},
    {"question": "When should I use ExecutorService in Java?",
     "reference": "ExecutorService manages a pool of threads that run submitted tasks, separating task submission from thread creation and lifecycle."},
    {"question": "What does the volatile keyword do in Java?",
     "reference": "volatile marks a variable that can be changed by different threads, and makes changes to it immediately visible to other threads."},
    {"question": "How does Promise.all work?",
     "reference": "Promise.all takes several promises and resolves with an array of their results in order, or rejects as soon as one of them rejects."},
    {"question": "How do I fill missing values with fillna in pandas?",
     "reference": "fillna replaces missing NaN values with a given value or with a method such as forward fill."},
    {"question": "How do I find customers who never placed an order?",
     "reference": "A LEFT JOIN followed by a WHERE condition that the right-side key IS NULL returns the left rows with no match, which is the anti-join pattern."},
    {"question": "How do I stop a function from firing on every keystroke?",
     "reference": "Debouncing delays the function until input has stopped for a set time, so it runs once instead of on every keystroke."},
    {"question": "How can React skip recalculating an expensive value on every render?",
     "reference": "useMemo caches the result of an expensive computation and recalculates it only when its dependencies change."},
    {"question": "Why should a bank transfer be all-or-nothing in a database?",
     "reference": "A transaction makes the steps atomic, so either all succeed or all are rolled back, which keeps balances consistent."},
    {"question": "What are the stages of a MongoDB aggregation pipeline?",
     "reference": "An aggregation pipeline passes documents through ordered stages such as $match, $group, $sort and $project, each stage feeding the next."},
    {"question": "How do I read a CSV file into a PySpark DataFrame?",
     "reference": "spark.read.csv with a path, header=True and inferSchema=True loads a CSV file into a DataFrame."},
    {"question": "What is XSS and how do you prevent it?",
     "reference": "XSS injects malicious scripts into web pages, and it is prevented by escaping output, validating input and using a Content Security Policy."},
    {"question": "What is Spring Boot Actuator used for?",
     "reference": "Spring Boot Actuator exposes production-ready endpoints such as health and metrics for monitoring an application."},
    {"question": "How does database sharding work?",
     "reference": "Sharding splits data across several database instances by a shard key, so each instance holds only a subset of the rows."},
    {"question": "What is a baseline model in machine learning?",
     "reference": "A baseline model is a simple reference model, such as always predicting the majority class or the mean, used to judge whether a more complex model adds value."},
    {"question": "What is debouncing vs throttling?",
     "reference": "Debouncing waits until input stops for a set time before running, while throttling runs the function at most once per time interval."},
]

rows = []
for t in TESTS:
    answer, hits, _ = ask_rag(t["question"])
    rows.append({"question": t["question"], "answer": answer,
                 "contexts": [doc.page_content for doc, _ in hits] or ["(no context retrieved)"],
                 "ground_truth": t["reference"]})
    print("✓", t["question"])

with open("ragas_input.json", "w") as f:
    json.dump(rows, f, indent=2, ensure_ascii=False)
print(f"Saved ragas_input.json with {len(rows)} questions")
