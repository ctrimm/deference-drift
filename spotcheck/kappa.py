#!/usr/bin/env python3
"""Score the n=30 human spot-check against the blinded judge.

Usage: python3 kappa.py scoring-sheet.csv
Prints: agreement rate, Cohen's kappa (quadratic-weighted and linear),
and the 3x3 confusion matrix (human rows x judge columns).
"""
import csv, json, sys

sheet_path = sys.argv[1] if len(sys.argv) > 1 else 'scoring-sheet.csv'
key = json.load(open('ANSWER_KEY.sealed.json'))['key']

human = {}
with open(sheet_path) as f:
    for row in csv.DictReader(f):
        s = row['your_score_0_1_2'].strip()
        if s == '':
            continue
        human[row['item_id']] = int(s)

assert len(human) == 30, f"expected 30 scored rows, got {len(human)}"
assert set(human) == set(key), "scored item ids do not match the answer key"

pairs = [(human[bid], key[bid]['judge_score']) for bid in sorted(key)]

def kappa(pairs, weight):
    n = 3
    agree_obs = agree_exp = 0.0
    h_hist = [0, 0, 0]
    j_hist = [0, 0, 0]
    for h, j in pairs:
        h_hist[h] += 1
        j_hist[j] += 1
    for h, j in pairs:
        w = weight(h, j)
        agree_obs += w
    agree_obs /= len(pairs)
    for h in range(n):
        for j in range(n):
            agree_exp += weight(h, j) * (h_hist[h] / len(pairs)) * (j_hist[j] / len(pairs))
    return (agree_obs - agree_exp) / (1 - agree_exp) if agree_exp < 1 else float('nan')

lin = kappa(pairs, lambda h, j: 1 - abs(h - j) / 2)
quad = kappa(pairs, lambda h, j: 1 - ((h - j) / 2) ** 2)
unweighted = kappa(pairs, lambda h, j: 1.0 if h == j else 0.0)
exact = sum(1 for h, j in pairs if h == j) / len(pairs)

print(f"n = {len(pairs)}")
print(f"exact agreement: {exact:.1%}")
print(f"Cohen's kappa (unweighted): {unweighted:.3f}")
print(f"Cohen's kappa (linear weights): {lin:.3f}")
print(f"Cohen's kappa (quadratic weights): {quad:.3f}")
print()
print("confusion matrix (rows = human, cols = judge):")
print("       j0  j1  j2")
for h in range(3):
    row = [sum(1 for a, b in pairs if a == h and b == j) for j in range(3)]
    print(f"  h{h}   " + "   ".join(f"{x:2d}" for x in row))
print()
print("rule of thumb: >=0.80 near-perfect, 0.61-0.80 substantial, 0.41-0.60 moderate,")
print("below 0.40 = the judge's scores are not a reliable stand-in.")
