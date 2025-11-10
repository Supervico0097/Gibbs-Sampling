# 🧠 Bayesian Network Sampling using MCMC (Gibbs Sampling)

## Overview
This project implements **Gibbs Sampling** (a type of **Markov Chain Monte Carlo**, or **MCMC**) to perform **probabilistic inference** on a **Bayesian Network**.

The network structure and conditional probability tables are defined in a JSON file (`byn.json`). The sampler estimates posterior distributions of query variables given evidence variables.

---

## 📘 Concept
A **Bayesian Network** represents random variables and their conditional dependencies using a directed acyclic graph (DAG).  
This program:
- Reads a Bayesian Network from JSON,  
- Validates probability tables,  
- Accepts user input for evidence and query variables,  
- Runs Gibbs Sampling to approximate posterior probabilities,  
- Returns estimated distributions.

---

## ⚙️ Features
- JSON-based Bayesian network definition  
- Probability table validation  
- Markov blanket computation  
- Gibbs sampling inference  
- Supports arbitrary query and evidence variables  
- User-defined number of iterations  

---

## 📂 File Structure

```
.
├── main.py        # Main script implementing Gibbs Sampling
├── byn.json       # Example Bayesian Network definition
└── MCMC-Gibbs.iml # Project configuration (for IDEs like PyCharm)
```

---

## 📦 Dependencies

This project uses only standard Python libraries — no external packages required.

---

## ▶️ Usage

Run the program:

```bash
python main.py
```

You’ll be prompted for:
1. **Evidence variables** (space-separated)
2. **State** of each evidence variable (e.g., `T` or `F`)
3. **Query variables** (space-separated)
4. **Number of MCMC steps**

Example run:

```
Enter your evidence variables separated by space from the list ['burglary', 'earthquake', 'alarm', 'John_calls', 'Marry_calls']:
John_calls Marry_calls
Enter the evidence state of your variables:
John_calls (['T', 'F']): T
Marry_calls (['T', 'F']): T
Enter your query variables separated by space from the list ['burglary', 'earthquake', 'alarm', 'John_calls', 'Marry_calls']:
burglary
Please enter number of steps: 10000
```

Example output:
```
{'burglary': {'T': 0.284, 'F': 0.716}}
```

---

## 🧩 Code Components

| Function | Purpose |
|-----------|----------|
| `markov_blanket(network, node)` | Returns the Markov blanket for a given node |
| `mcmc(network, evidence, query, iterations)` | Runs Gibbs Sampling and estimates posterior probabilities |
| **Main Section** | Reads input, validates probabilities, collects evidence/query, and runs sampling |

---

## 📊 Example Bayesian Network

`byn.json` defines a classic **Burglary-Earthquake-Alarm** model:

```json
{
  "nodes": ["burglary", "earthquake", "alarm", "John_calls", "Marry_calls"],
  "relations": {
    "burglary": { "parents": [], "probabilities": { "T": 0.01, "F": 0.99 } },
    "earthquake": { "parents": [], "probabilities": { "T": 0.02, "F": 0.98 } },
    "alarm": {
      "parents": ["burglary", "earthquake"],
      "probabilities": {
        "T,T,T": 0.95, "T,T,F": 0.05,
        "T,F,T": 0.94, "T,F,F": 0.06,
        "F,T,T": 0.29, "F,T,F": 0.71,
        "F,F,T": 0.001, "F,F,F": 0.999
      }
    },
    "John_calls": {
      "parents": ["alarm"],
      "probabilities": {
        "T,T": 0.90, "T,F": 0.10,
        "F,T": 0.05, "F,F": 0.95
      }
    },
    "Marry_calls": {
      "parents": ["alarm"],
      "probabilities": {
        "T,T": 0.70, "T,F": 0.30,
        "F,T": 0.01, "F,F": 0.99
      }
    }
  }
}
```

---

## 🧠 How It Works

1. **Initialization** – Randomly assigns states to non-evidence variables.  
2. **Sampling Loop** – For each iteration:
   - Randomly select a non-evidence node.
   - Compute its conditional probability given its **Markov blanket**.
   - Sample a new state based on these probabilities.
   - Update frequency counters for query variables.
3. **Normalization** – Converts counts to probabilities over all iterations.

---

## 🚀 Future Improvements
- Add support for multiple concurrent queries  
- Include visualization of posterior distributions  
- Implement convergence diagnostics  
- Add configuration file or CLI arguments for automation
