\# 🧩 Crossword Generator with CSP (CS50 AI)



\## 📌 Overview

This project implements an AI system that generates crossword puzzles using \*\*Constraint Satisfaction Problem (CSP)\*\* techniques.



Given a crossword structure and a list of words, the algorithm fills the grid such that all constraints are satisfied.



\---



\## 🧠 Problem Formulation



The crossword is modeled as a CSP:



\- \*\*Variables\*\* → Word slots in the grid  

\- \*\*Domains\*\* → All candidate words  

\- \*\*Constraints\*\*:

&#x20; - Word length must match slot length  

&#x20; - Overlapping cells must contain the same letter  

&#x20; - All words must be unique  



\---



\## 🧩 CSP Representation



\### Example Variable Graph



```

&#x20;    (A) ─── (B)

&#x20;     │       │

&#x20;     │       │

&#x20;    (C) ─── (D)

```



\- Nodes = variables (word slots)

\- Edges = overlap constraints



\---



\### Overlap Constraint Example



```

Word A:  H E L L O

&#x20;            ↓

Word B:      L O G I C

```



Constraint:

```

A\[3] == B\[0]

```



\---



\## ⚙️ Algorithm Breakdown



\### 1. Node Consistency

Removes values that violate unary constraints:



```

len(word) == variable.length

```



\---



\### 2. Arc Consistency (AC-3)



Ensures consistency between variables:



```

X → Y is consistent if ∃ value in Y compatible with X

```



\#### AC-3 Process:



```

Queue = all arcs

while queue not empty:

&#x20;   (X, Y) = pop

&#x20;   if revise(X, Y):

&#x20;       if domain(X) empty → failure

&#x20;       add neighbors back to queue

```



\---



\### 3. Backtracking Search



Recursively assigns values:



```

assignment → choose variable → try values → recurse

```



Backtracks when constraints fail.



\---



\### 4. Heuristics (Performance Boost 🚀)



\#### 🔹 MRV (Minimum Remaining Values)

Choose variable with fewest options:



```

argmin |domain(variable)|

```



\---



\#### 🔹 Degree Heuristic

Break ties using most constrained variable:



```

argmax number of neighbors

```



\---



\#### 🔹 LCV (Least Constraining Value)

Choose value that rules out the fewest neighbor options:



```

minimize eliminations in neighbor domains

```



\---



\## 🔄 Search Flow



```

Start

&#x20; ↓

Node Consistency

&#x20; ↓

AC-3

&#x20; ↓

Backtracking Search

&#x20; ↓

Complete Assignment ✅

```



\---



\## 📂 Project Structure



```

crossword/

│── generate.py     # CSP solver (your implementation)

│── crossword.py    # Grid structure and variable definitions

│── data/

│   ├── structure0.txt

│   ├── words0.txt

```



\---



\## ▶️ Usage



```bash

python3 generate.py data/structure0.txt data/words0.txt

```



\---



\## 🧪 Example Output



```

████████████

█HELLO█WORLD█

█E███O█O███D█

█L███R█R███L█

█L███████████

█O███████████

████████████

```



\---



\## 🧩 Key Concepts



\- Constraint Satisfaction Problems (CSP)  

\- Backtracking search  

\- Arc consistency (AC-3)  

\- Heuristic optimization  

\- Graph-based reasoning  



\---



\## 🚀 Possible Improvements



\- Visualize CSP graph dynamically  

\- Implement forward checking  

\- Add GUI for interactive solving  

\- Optimize with caching / memoization  

\- Support themed crossword generation  



\---



\## 💡 What Makes This Interesting



This project demonstrates how complex combinatorial problems can be solved efficiently by combining:



\- \*\*Constraint propagation (AC-3)\*\*

\- \*\*Search (backtracking)\*\*

\- \*\*Heuristics (MRV, LCV, Degree)\*\*



This is the same class of techniques used in:

\- scheduling systems  

\- Sudoku solvers  

\- resource allocation problems  



\---



\## 📚 Acknowledgements



This project is part of Harvard's \*\*CS50: Introduction to Artificial Intelligence with Python\*\*.



\---



\## 👨‍💻 Author



Karl Henrik May 

https://github.com/khmmay

