"""Recompute the label-based numbers of the paper from the released files only.

Reads data/labels.jsonl, data/corpus.csv (framework list), data/check_coder_600.jsonl and data/judge_150.jsonl, prints
each number next to the value reported in the study's results files, and exits with status 1 if any number does not match.

Usage (from the repository root, Python 3.8+, standard library only):
    python scripts/reproduce.py
"""
import collections
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "labels.jsonl"), encoding="utf-8") if l.strip()]
corpus = list(csv.DictReader(open(os.path.join(ROOT, "data", "corpus.csv"), encoding="utf-8")))
check_rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "check_coder_600.jsonl"), encoding="utf-8") if l.strip()]
judge_rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "judge_150.jsonl"), encoding="utf-8") if l.strip()]

FAM = ["EXE", "CTX", "OUT", "ASR", "RES", "GATE", "IDA", "HLT"]
NOT_PLACED = ["NOFIT", "AMBIG", "OUTSCOPE"]
CODES = FAM + NOT_PLACED
CODERS = {"final": "family", "A": "family_A", "B": "family_B", "GPT": "family_gpt", "Gemini": "family_gemini"}
EMISSION_POINT_KINDS = {"span", "event", "hook", "metric"}
fws = sorted(r["framework"] for r in corpus if r["type"] == "framework")

# Values reported in the study's results files (the main analysis and the cross-vendor sweep), transcribed here
# because those files are not part of the release.
EXPECTED = {
    "definitions": 9455, "frameworks": 24,
    "share_final": {"EXE": 59.3, "CTX": 6.4, "OUT": 2.8, "ASR": 1.3, "RES": 10.4, "GATE": 4.6, "IDA": 7.0, "HLT": 1.7,
                    "NOFIT": 1.6, "AMBIG": 2.8, "OUTSCOPE": 2.1},
    "count_final": {"EXE": 5606, "CTX": 602, "OUT": 267, "ASR": 120, "RES": 987, "GATE": 431, "IDA": 664, "HLT": 161,
                    "NOFIT": 154, "AMBIG": 261, "OUTSCOPE": 202},
    "not_placed": 617, "agreed": 8724, "adjudicated": 731,
    "fw_with_ge1": {"EXE": 24, "CTX": 24, "OUT": 13, "ASR": 7, "RES": 24, "GATE": 23, "IDA": 23, "HLT": 17},
    "fw_with_ge5": {"EXE": 24, "CTX": 20, "OUT": 11, "ASR": 5, "RES": 24, "GATE": 16, "IDA": 20, "HLT": 13},
    "out_in_eval_paths": 154, "out_outside_eval_paths_share": 1.2, "fw_with_out_outside_eval": 6,
    "exe_largest_in_every_framework": {"final": True, "A": True, "B": True, "GPT": True, "Gemini": True},
    "no_out": {"final": 11, "A": 11, "B": 11, "GPT": 11, "Gemini": 11},
    "no_out_outside_eval": {"final": 18, "A": 17, "B": 18, "GPT": 14, "Gemini": 19},
    "agreement": {  # pair: (percent agreement, Cohen's kappa), all 9,455 definitions, 11 codes
        "A vs B": (92.3, 0.874), "GPT vs final": (80.6, 0.709), "Gemini vs final": (87.5, 0.793),
        "GPT vs A": (79.1, 0.685), "GPT vs B": (78.8, 0.680), "Gemini vs A": (87.0, 0.784),
        "Gemini vs B": (87.7, 0.793), "GPT vs Gemini": (81.0, 0.708)},
    "agreement_full_run_A_B": (92.2, 0.873),
    "five_codings": {  # code: shares (percent of definitions) for final, A, B, GPT, Gemini
        "EXE": (59.3, 59.9, 60.7, 51.5, 62.8), "CTX": (6.4, 6.8, 6.5, 6.1, 5.8), "OUT": (2.8, 2.9, 3.0, 3.2, 3.4),
        "ASR": (1.3, 1.4, 1.2, 0.4, 0.5), "RES": (10.4, 10.5, 10.5, 9.9, 10.2), "GATE": (4.6, 4.8, 4.5, 5.1, 3.6),
        "IDA": (7.0, 6.8, 6.8, 8.0, 5.6), "HLT": (1.7, 1.8, 1.9, 1.6, 1.7), "NOFIT": (1.6, 1.3, 1.4, 2.2, 1.0),
        "AMBIG": (2.8, 2.0, 1.8, 9.4, 4.2), "OUTSCOPE": (2.1, 1.7, 1.6, 2.6, 1.2)},
    "five_codings_emission_points": {  # same, per emission point (span, event, hook, metric)
        "EXE": (74.2, 73.6, 75.0, 70.7, 77.8), "CTX": (5.9, 6.2, 6.2, 4.2, 4.5), "OUT": (1.3, 1.5, 1.5, 1.0, 1.4),
        "ASR": (1.1, 1.2, 1.1, 0.5, 0.3), "RES": (4.2, 4.3, 4.2, 3.9, 4.0), "GATE": (3.7, 4.1, 3.8, 4.0, 3.0),
        "IDA": (0.8, 0.9, 0.7, 0.7, 0.2), "HLT": (2.6, 2.9, 3.0, 2.1, 2.6), "NOFIT": (1.1, 1.2, 0.8, 0.4, 0.9),
        "AMBIG": (2.0, 1.6, 1.5, 9.0, 3.5), "OUTSCOPE": (3.0, 2.6, 2.2, 3.5, 1.7)},
    "emission_points": 2401,
    "not_placed_by_coder": {"final": 617, "A": 475, "B": 451, "GPT": 1345, "Gemini": 603},
    "asr_placed_in_out": {"A": 1, "B": 8, "GPT": 40, "Gemini": 47},
    # agreement by the rule coder A cited first: n, A vs B %, GPT vs final %, Gemini vs final %
    "by_rule": {"R1": (6811, 94, 80, 90), "R2": (790, 97, 90, 96), "R3": (262, 77, 77, 69), "R4": (334, 93, 72, 75),
                "R5": (367, 91, 68, 78), "R6": (337, 94, 88, 88), "R7": (135, 93, 88, 95), "R8": (167, 98, 88, 93),
                "R9": (21, 57, 71, 52), "R10": (231, 55, 71, 50)},
    # check coder on its 600-definition stratified sample
    "check_n": 600,
    "check_vs": {  # reference: (unweighted %, kappa, weighted to corpus %, kappa)
        "final": (74.3, 0.716, 85.4, 0.774), "A": (73.2, 0.702, 85.0, 0.767), "B": (75.0, 0.722, 85.6, 0.775)},
    "check_by_stratum": {  # stratum: (n, agreement with final %, rounded)
        "agreed-EXE": (40, 88), "agreed-CTX": (40, 85), "agreed-OUT": (40, 90), "agreed-ASR": (40, 68),
        "agreed-RES": (40, 95), "agreed-GATE": (40, 98), "agreed-IDA": (40, 98), "agreed-HLT": (40, 88),
        "does-not-fit-agreed": (140, 69), "adjudicated": (140, 48)},
    "check_agreed_asr_to_out": 9,
    "check_not_placed": 133, "final_not_placed_in_check_sample": 211,
    "ab_on_check_sample": (76.7, 0.74),
    # confidence judge on 150 adjudicated conflicts
    "judge_n": 150, "judge_same_family": 101, "judge_family_kappa": 0.622,
    "judge_side_raw": 67.3, "judge_side_expected": 44.9, "judge_side_kappa": 0.41,
    "judge_side_counts": {"A": 77, "B": 65, "neither": 8}, "adjudicator_side_counts": {"A": 76, "B": 64, "neither": 10},
    "judge_high_confidence": 0,
    "judge_change_destinations": {"NOFIT": 13, "CTX": 8, "EXE": 6, "IDA": 5, "HLT": 5, "AMBIG": 4, "OUT": 3, "GATE": 3,
                                  "OUTSCOPE": 2},
    "judge_extrapolated_exe_points": -1.13,
}

results = []


def check(label, got, exp):
    ok = got == exp
    results.append(ok)
    print(f"  [{'match' if ok else 'MISMATCH'}] {label}: {got}" + ("" if ok else f" (expected {exp})"))


def share(n, d):
    return round(100 * n / d, 1)


def in_eval_path(r):
    """True if a file or directory name in the anchor contains 'eval' (case-insensitive)."""
    path = r["anchor"].split(":", 1)[0]
    return any("eval" in seg.lower() for seg in path.split("/"))


def agreement(x, y, sel):
    po = sum(r[x] == r[y] for r in sel) / len(sel)
    cx, cy = collections.Counter(r[x] for r in sel), collections.Counter(r[y] for r in sel)
    pe = sum(cx[c] * cy[c] for c in set(cx) | set(cy)) / len(sel) ** 2
    return round(100 * po, 1), round((po - pe) / (1 - pe), 3)


N = len(rows)
print("1. Corpus and labels")
check("definitions", N, EXPECTED["definitions"])
check("frameworks with labels", len({r["framework"] for r in rows}), EXPECTED["frameworks"])
check("framework names in labels = frameworks in corpus.csv", sorted({r["framework"] for r in rows}) == fws, True)
check("decided by agreement", sum(r["decided_by"] == "agreed" for r in rows), EXPECTED["agreed"])
check("decided by adjudication", sum(r["decided_by"] == "adjudicated" for r in rows), EXPECTED["adjudicated"])

print("\n2. Family counts and shares (final labels, percent of all definitions)")
cnt = collections.Counter(r["family"] for r in rows)
for c in CODES:
    check(f"{c} count", cnt[c], EXPECTED["count_final"][c])
    check(f"{c} share", share(cnt[c], N), EXPECTED["share_final"][c])
check("not placed (NOFIT+AMBIG+OUTSCOPE)", sum(cnt[c] for c in NOT_PLACED), EXPECTED["not_placed"])

print("\n3. Presence of each family per framework (final labels)")
per_fw = {f: collections.Counter(r["family"] for r in rows if r["framework"] == f) for f in fws}
for c in FAM:
    check(f"{c}: frameworks with >=1", sum(per_fw[f][c] >= 1 for f in fws), EXPECTED["fw_with_ge1"][c])
    check(f"{c}: frameworks with >=5", sum(per_fw[f][c] >= 5 for f in fws), EXPECTED["fw_with_ge5"][c])
for c, label in (("OUT", "outcome"), ("ASR", "assurance"), ("HLT", "health")):
    zero = [f for f in fws if per_fw[f][c] == 0]
    print(f"  frameworks with no {label} definition ({len(zero)}): {', '.join(zero)}")

print("\n4. Outcome definitions and evaluation paths (final labels)")
out = [r for r in rows if r["family"] == "OUT"]
ev = sum(in_eval_path(r) for r in out)
check(f"outcome definitions in an evaluation path (of {len(out)})", ev, EXPECTED["out_in_eval_paths"])
print(f"  outcome definitions outside evaluation paths: {len(out) - ev}")
check("outcomes outside evaluation paths, percent of all definitions", share(len(out) - ev, N), EXPECTED["out_outside_eval_paths_share"])
check("frameworks with an outcome definition outside evaluation paths",
      len({r["framework"] for r in out if not in_eval_path(r)}), EXPECTED["fw_with_out_outside_eval"])

print("\n5. Agreement on the primary family (11 codes, all definitions): percent, Cohen's kappa")
for pair, exp in EXPECTED["agreement"].items():
    x, y = pair.split(" vs ")
    check(pair, agreement(CODERS[x], CODERS[y], rows), exp)
check("A vs B, full-run definitions only (pilot = false)", agreement("family_A", "family_B", [r for r in rows if not r["pilot"]]),
      EXPECTED["agreement_full_run_A_B"])

print("\n6. The five codings (final, A, B, GPT, Gemini): family shares, percent of definitions")
ep = [r for r in rows if r["kind"] in EMISSION_POINT_KINDS]
check("emission points (kind span, event, hook or metric)", len(ep), EXPECTED["emission_points"])
for c in CODES:
    check(f"{c} share (final, A, B, GPT, Gemini)", tuple(share(sum(r[k] == c for r in rows), N) for k in CODERS.values()),
          EXPECTED["five_codings"][c])
for c in CODES:
    check(f"{c} share per emission point", tuple(share(sum(r[k] == c for r in ep), len(ep)) for k in CODERS.values()),
          EXPECTED["five_codings_emission_points"][c])
for name, k in CODERS.items():
    largest = all(collections.Counter(r[k] for r in rows if r["framework"] == f and r[k] in FAM).most_common(1)[0][0] == "EXE"
                  for f in fws)
    check(f"{name}: execution is the largest family in every framework", largest, EXPECTED["exe_largest_in_every_framework"][name])
for name, k in CODERS.items():
    check(f"{name}: frameworks with no outcome definition",
          sum(not any(r[k] == "OUT" for r in rows if r["framework"] == f) for f in fws), EXPECTED["no_out"][name])
    check(f"{name}: frameworks with no outcome definition outside evaluation paths",
          sum(not any(r[k] == "OUT" and not in_eval_path(r) for r in rows if r["framework"] == f) for f in fws),
          EXPECTED["no_out_outside_eval"][name])
for name, k in CODERS.items():
    check(f"{name}: not placed", sum(r[k] in NOT_PLACED for r in rows), EXPECTED["not_placed_by_coder"][name])
for name in ("A", "B", "GPT", "Gemini"):
    check(f"{name}: final assurance definitions placed in outcomes",
          sum(r["family"] == "ASR" and r[CODERS[name]] == "OUT" for r in rows), EXPECTED["asr_placed_in_out"][name])

print("\n7. Agreement by the rule coder A cited first (first rule in rule_cited_A): n, A vs B %, GPT vs final %, Gemini vs final %")


def first_rule(x):
    return str(x).replace(",", " ").split()[0].strip().upper()


for rl, exp in EXPECTED["by_rule"].items():
    sel = [r for r in rows if first_rule(r["rule_cited_A"]) == rl]

    def pct(x, y):
        return round(100 * sum(r[x] == r[y] for r in sel) / len(sel))

    check(rl, (len(sel), pct("family_A", "family_B"), pct("family_gpt", "family"), pct("family_gemini", "family")), exp)


def agreement_w(pairs):
    """pairs of (weight, code1, code2) -> (percent agreement, Cohen's kappa), weighted."""
    tot = sum(w for w, _, _ in pairs)
    po = sum(w for w, a, b in pairs if a == b) / tot
    ca, cb = collections.Counter(), collections.Counter()
    for w, a, b in pairs:
        ca[a] += w
        cb[b] += w
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / tot ** 2
    return round(100 * po, 1), round((po - pe) / (1 - pe), 3)


print("\n8. Check coder on its 600-definition stratified sample")
lab = {r["signal_id"]: r for r in rows}
check("definitions in the sample", len(check_rows), EXPECTED["check_n"])
for ref, fld in (("final", "family"), ("A", "family_A"), ("B", "family_B")):
    unw = agreement_w([(1, c["family_check"], lab[c["signal_id"]][fld]) for c in check_rows])
    wtd = agreement_w([(c["weight"], c["family_check"], lab[c["signal_id"]][fld]) for c in check_rows])
    check(f"check coder vs {ref}: unweighted %, kappa, weighted %, kappa", unw + wtd, EXPECTED["check_vs"][ref])
for st, exp in EXPECTED["check_by_stratum"].items():
    sel = [c for c in check_rows if c["stratum"] == st]
    agree = round(100 * sum(c["family_check"] == lab[c["signal_id"]]["family"] for c in sel) / len(sel))
    check(f"stratum {st}: n, agreement with final %", (len(sel), agree), exp)
check("agreed-ASR definitions the check coder put in outcomes (of 40)",
      sum(c["stratum"] == "agreed-ASR" and c["family_check"] == "OUT" for c in check_rows), EXPECTED["check_agreed_asr_to_out"])
check("check coder not placed (of 600)", sum(c["family_check"] in NOT_PLACED for c in check_rows), EXPECTED["check_not_placed"])
check("final label not placed (of the 600)", sum(lab[c["signal_id"]]["family"] in NOT_PLACED for c in check_rows),
      EXPECTED["final_not_placed_in_check_sample"])
ab = agreement_w([(1, lab[c["signal_id"]]["family_A"], lab[c["signal_id"]]["family_B"]) for c in check_rows])
check("coder A vs coder B on the sample: %, kappa (2 decimals)", (ab[0], round(ab[1], 2)), EXPECTED["ab_on_check_sample"])

print("\n9. Confidence judge on 150 adjudicated conflicts")
check("re-rulings", len(judge_rows), EXPECTED["judge_n"])
check("all judged definitions are adjudicated", all(lab[j["signal_id"]]["decided_by"] == "adjudicated" for j in judge_rows), True)
check("adjudicated_family equals the final label", all(lab[j["signal_id"]]["family"] == j["adjudicated_family"] for j in judge_rows), True)
check("adjudicator_side equals adjudicated_for_coder",
      all(lab[j["signal_id"]]["adjudicated_for_coder"] == j["adjudicator_side"] for j in judge_rows), True)
OTHER = {"A": "B", "B": "A"}
check("judge_side follows from judge_agrees_with and judge_X_is_coder", all(
    j["judge_side"] == ("neither" if j["judge_agrees_with"] == "neither" else
                        j["judge_X_is_coder"] if j["judge_agrees_with"] == "X" else OTHER[j["judge_X_is_coder"]])
    for j in judge_rows), True)
check("same family as the adjudicator", sum(j["judge_family"] == j["adjudicated_family"] for j in judge_rows),
      EXPECTED["judge_same_family"])
check("family kappa (judge vs adjudicator)", agreement_w([(1, j["judge_family"], j["adjudicated_family"]) for j in judge_rows])[1],
      EXPECTED["judge_family_kappa"])
side = agreement_w([(1, j["judge_side"], j["adjudicator_side"]) for j in judge_rows])
cj = collections.Counter(j["judge_side"] for j in judge_rows)
ca = collections.Counter(j["adjudicator_side"] for j in judge_rows)
check("side agreement raw %", side[0], EXPECTED["judge_side_raw"])
check("side agreement expected by chance %",
      round(100 * sum(cj[k] * ca[k] for k in set(cj) | set(ca)) / len(judge_rows) ** 2, 1), EXPECTED["judge_side_expected"])
check("side kappa (2 decimals)", round(side[1], 2), EXPECTED["judge_side_kappa"])
check("judge side counts", dict(cj), EXPECTED["judge_side_counts"])
check("adjudicator side counts", dict(ca), EXPECTED["adjudicator_side_counts"])
check("rulings with high confidence", sum(j["judge_confidence"] == "high" for j in judge_rows), EXPECTED["judge_high_confidence"])
check("destinations of the changed rulings",
      dict(collections.Counter(j["judge_family"] for j in judge_rows if j["judge_family"] != j["adjudicated_family"])),
      EXPECTED["judge_change_destinations"])
adj_n = sum(r["decided_by"] == "adjudicated" for r in rows)
net_exe = sum(j["judge_family"] == "EXE" for j in judge_rows) - sum(j["adjudicated_family"] == "EXE" for j in judge_rows)
check("execution share change if the judge's net change is scaled to all adjudicated (points)",
      round(100 * net_exe * adj_n / len(judge_rows) / N, 2), EXPECTED["judge_extrapolated_exe_points"])

print(f"\n{sum(results)} of {len(results)} checks match.")
sys.exit(0 if all(results) else 1)
