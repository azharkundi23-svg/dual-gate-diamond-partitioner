# Dual-Gate Diamond-Motif Graph Partitioner for Lean 4 Corpora

**Author:** Azhar Iqbal Kundi (WAPDA, Pakistan)  
**Date:** December 30, 2026  

A deterministic, zero-LLM topological pre-processor for compressing, deduplicating, and auditing multi-million-line Lean 4 dependency graphs (such as `constantterm/gln` and `grh-lean`) directly from `.ndjson` or compiled `.olean` exports.

---

## Overview

Modern AI-assisted formal proofs can exceed 18 million lines of Lean code and produce nearly 100 GB of declaration exports, overwhelming secondary verifiers and human auditors. This repository implements the **Dual-Gate (AND/OR) Diamond-Motif Red–Blue Graph Partitioning Framework**, which isolates horizontal proof duplication directly from dependency topology without requiring LLM tokens or modifying kernel axioms.

### How It Works
* **TF-IDF Principal Backbone Weighting:** Filters out universal logical axioms (such as `eq.refl` and `propext`) to identify each declaration's true mathematical parent (\(w \ge \tau_{\text{main}}\)).
* **Red–Blue Diamond Projection:** Connects sibling declarations (\(T_a, T_b\)) with a **Blue Edge** when they share an immediate principal backbone parent \(T_p\) and jointly derive a common downstream declaration \(T_d\).
* **AND-Gate (Conjunctive Compression):** Extracts strict monochromatic blue cliques (\(K_m, m \ge 3\)) spanning ≥ 2 distinct parents and ≥ 2 distinct descendants—pinpointing duplicated proof engines ready to be collapsed into parameterized Lean `structure` or `class` abstractions.
* **OR-Gate (Disjunctive Spine & Pruning):** Computes a greedy Minimum Dominating Set over the blue subgraph to extract the irreducible conceptual spine for human mathematical auditing and fast solver fallback.

---

## Repository Contents

* `diamond_partitioner.py` — Streaming Python 3 engine that processes `.ndjson` exports with constant memory overhead (uses only the Python standard library).
* `ExportDag.lean` — Standalone Lean 4 meta-programming script that extracts declaration dependencies directly from compiled `.olean` modules into `.ndjson`.
* `sample_export.ndjson` — A small 14-declaration test dataset so anyone can verify the pipeline in seconds.
* `LICENSE` — MIT open-source license.
* *(Optional)* Upload the full Concept Paper PDF (`Dual_Gate_Diamond_Motif_Lean_Compression_Concept_Paper.pdf`) alongside these files for complete mathematical definitions and citations.

---

## Quick Start

### 1. Test Immediately on the Included Sample Data
Requires **Python 3.7+** (no external `pip` packages needed):

```bash
python3 diamond_partitioner.py sample_export.ndjson
```

**Expected Output:**
```text
Declarations scanned: 14
Blue diamond siblings: 5
AND-Gate strict cliques (redundant clusters): 1
OR-Gate conceptual spine size (audit targets): 2
```

### 2. Run on Any Large Lean 4 `.ndjson` Export
To analyze a full export (or test the first 100,000 lines):

```bash
python3 diamond_partitioner.py export.ndjson
python3 diamond_partitioner.py export.ndjson 100000
```

### 3. Extract `.ndjson` Directly from a Lean 4 Project
Place `ExportDag.lean` inside any Lean 4 Lake workspace and run:

```bash
lake env lean --run ExportDag.lean <ModuleName> > export.ndjson
```

---

## Citation

If you use this framework or code in formal verification research or Lean refactoring pipelines, please cite:

```bibtex
@misc{kundi2026dualgate,
  author       = {Kundi, Azhar Iqbal},
  title        = {Dual-Gate Diamond-Motif Graph Partitioning for Compressing and Auditing AI-Generated Lean Corpora},
  year         = {2026},
  month        = {December},
  institution  = {WAPDA, Pakistan}
}
```
