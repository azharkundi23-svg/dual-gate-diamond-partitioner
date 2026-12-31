#!/usr/bin/env python3
"""
Dual-Gate Diamond-Motif Red-Blue Graph Partitioner for Lean 4 .ndjson Exports
Author: Azhar Iqbal Kundi (WAPDA, Pakistan)
Date: December 30, 2026
"""

import json
import math
import sys
from collections import defaultdict
from itertools import combinations


def stream_ndjson_dag(filepath, max_lines=None):
    """Pass 1: Stream .ndjson records to build DAG without loading 100GB into RAM."""
    parents = defaultdict(set)    # T_j -> {T_i : T_j depends on T_i}
    children = defaultdict(set)   # T_i -> {T_j : T_j depends on T_i}
    doc_freq = defaultdict(int)
    nodes = set()

    with open(filepath, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            if max_lines and idx >= max_lines:
                break
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            # Supports standard Lean export schemas ('name'/'deps' or 'decl'/'constants')
            decl = rec.get("name") or rec.get("decl")
            deps = rec.get("deps") or rec.get("constants") or []
            if not decl:
                continue
            nodes.add(decl)
            for dep in set(deps):
                if dep != decl:
                    parents[decl].add(dep)
                    children[dep].add(decl)
                    doc_freq[dep] += 1
    return nodes, parents, children, doc_freq


def compute_principal_backbones(nodes, parents, doc_freq, tau_main=0.15):
    """Assign TF-IDF centrality weights and extract immediate principal parent P(T_j)."""
    N = max(len(nodes), 1)
    max_idf = math.log(N + 1.0)
    principal_parent = {}
    strong_parents = defaultdict(set)
    strong_children = defaultdict(set)

    for tj in nodes:
        best_p, best_w = None, 0.0
        for ti in parents.get(tj, ()):
            # Inverse document frequency filters universal axioms (eq.refl, propext)
            w = math.log(N / (1.0 + doc_freq[ti])) / max_idf
            if w >= tau_main:
                strong_parents[tj].add(ti)
                strong_children[ti].add(tj)
                if w > best_w:
                    best_w, best_p = w, ti
        if best_p is not None:
            principal_parent[tj] = best_p
    return principal_parent, strong_parents, strong_children


def build_blue_diamond_graph(principal_parent, strong_parents, strong_children):
    """Construct horizontal Blue Edges: shared principal parent + common child."""
    by_backbone = defaultdict(list)
    for node, tp in principal_parent.items():
        by_backbone[tp].append(node)

    blue_adj = defaultdict(set)
    witness_pairs = defaultdict(set)  # (Ta, Tb) -> {(Tp, Td)}

    for tp, siblings in by_backbone.items():
        if len(siblings) < 2:
            continue
        for ta, tb in combinations(sorted(siblings), 2):
            common_td = strong_children[ta] & strong_children[tb]
            if common_td:
                blue_adj[ta].add(tb)
                blue_adj[tb].add(ta)
                shared_parents = strong_parents[ta] & strong_parents[tb]
                for p_wit in shared_parents:
                    for td in common_td:
                        witness_pairs[(ta, tb)].add((p_wit, td))
    return blue_adj, witness_pairs


def extract_and_gate_cliques(blue_adj, witness_pairs, min_size=3):
    """AND-Gate: Find strict blue cliques satisfying Non-Degenerate Constraints."""
    cliques = []
    visited = set()
    for seed in sorted(blue_adj, key=lambda x: len(blue_adj[x]), reverse=True):
        if seed in visited:
            continue
        clique = [seed]
        for cand in sorted(blue_adj[seed]):
            if all(cand in blue_adj[member] for member in clique):
                clique.append(cand)
        if len(clique) >= min_size:
            distinct_tp, distinct_td = set(), set()
            for u, v in combinations(sorted(clique), 2):
                for tp, td in witness_pairs.get((u, v), ()):
                    distinct_tp.add(tp)
                    distinct_td.add(td)
            # Constraint 1: Must bridge >= 2 distinct parents and >= 2 distinct descendants
            if len(distinct_tp) >= 2 and len(distinct_td) >= 2:
                cliques.append((clique, len(distinct_tp), len(distinct_td)))
                visited.update(clique)
    return cliques


def extract_or_gate_spine(blue_adj):
    """OR-Gate: Greedy Minimum Dominating Set for human semantic auditing."""
    uncovered = set(blue_adj.keys())
    spine = []
    while uncovered:
        best = max(uncovered, key=lambda u: len((blue_adj[u] | {u}) & uncovered))
        spine.append(best)
        uncovered -= (blue_adj[best] | {best})
    return spine


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 diamond_partitioner.py <export.ndjson> [max_lines]")
        sys.exit(1)

    path = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else None

    nodes, parents, children, df = stream_ndjson_dag(path, limit)
    p_parent, s_parents, s_children = compute_principal_backbones(nodes, parents, df)
    blue_adj, witnesses = build_blue_diamond_graph(p_parent, s_parents, s_children)
    cliques = extract_and_gate_cliques(blue_adj, witnesses)
    spine = extract_or_gate_spine(blue_adj)

    print(f"Declarations scanned: {len(nodes):,}")
    print(f"Blue diamond siblings: {len(blue_adj):,}")
    print(f"AND-Gate strict cliques (redundant clusters): {len(cliques):,}")
    print(f"OR-Gate conceptual spine size (audit targets): {len(spine):,}")
