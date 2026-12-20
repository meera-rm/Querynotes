"""Show where chunks containing a keyword rank in vector search and after rerank.

python rank_check.py "How do I stop a function from firing on every keystroke?" debounc
"""
import sys

from rag_common import CANDIDATE_K, cite, rerank, vector_search

question = sys.argv[1]
keyword = sys.argv[2].lower() if len(sys.argv) > 2 else "debounc"

candidates = vector_search(question, CANDIDATE_K)
ranked = rerank(question, candidates, len(candidates))  # score every candidate
rerank_rank = {id(doc): i for i, (doc, _, _) in enumerate(ranked, 1)}
rerank_score = {id(doc): score for doc, _, score in ranked}

print(f"\nQuestion: {question}   keyword: {keyword!r}\n")
found = 0
for i, (doc, sim) in enumerate(candidates, 1):
    if keyword in doc.page_content.lower():
        found += 1
        print(f"vector #{i:>2}  rerank #{rerank_rank[id(doc)]:>2}  "
              f"score {rerank_score[id(doc)]:.2f}  sim {sim:.2f}  "
              f"{len(doc.page_content.split())} words  {cite(doc)}")
if not found:
    print(f"No keyword match in the top {CANDIDATE_K} vector candidates.")
