"""Closest point pairs between named point clouds (cKDTree). Runs in sim/.venv (numpy + scipy).

  sim/.venv/bin/python -I hat_kd.py in.npz '[["A","B"], ...]' out.json
Writes {"A|B": {"d": min distance, "pa": [x,y,z] on A, "pb": [x,y,z] on B, "na": len(A), "nb": len(B)}}.
"""
import sys
import json
import numpy as np
from scipy.spatial import cKDTree


def main():
    data = np.load(sys.argv[1])
    pairs = json.loads(sys.argv[2])
    trees = {}
    out = {}
    for a, b in pairs:
        A, B = data[a], data[b]
        if b not in trees:
            trees[b] = cKDTree(B)
        d, i = trees[b].query(A, k=1, workers=-1)
        k = int(np.argmin(d))
        out[a + "|" + b] = {"d": float(d[k]), "pa": A[k].tolist(), "pb": B[i[k]].tolist(), "na": len(A), "nb": len(B)}
    json.dump(out, open(sys.argv[3], "w"), indent=1)


main()
