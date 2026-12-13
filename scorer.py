"""Verification for trusted, self-contained benchmark fixtures."""
import math
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
MATHLIB = ROOT / ".mathlib"
OUT = ROOT / "outputs"
IMPORTS = "import Mathlib.Data.Real.Basic\nimport Mathlib.Tactic.NormNum\nimport Mathlib.Tactic.Linarith\n"
BLACK_BOX = re.compile(r"\b(?:grind|aesop|nlinarith|omega|simp_all|decide)\b")
STRUCTURE = re.compile(r"^\s*(?:have|let|calc|lemma)\b")


def run_lean(source, name, logs=None):
    logs = OUT / "verification" if logs is None else logs
    logs.mkdir(parents=True, exist_ok=True)
    path = logs / (name + ".lean")
    path.write_text(source, encoding="utf-8")
    lake = shutil.which("lake") or str(Path.home() / ".elan" / "bin" / ("lake.exe" if os.name == "nt" else "lake"))
    result = subprocess.run([lake, "env", "lean", str(path)],
                            cwd=MATHLIB, capture_output=True, encoding="utf-8",
                            errors="replace", timeout=180)
    message = result.stdout + result.stderr
    (logs / (name + ".log")).write_text(f"exit={result.returncode}\n" + message, encoding="utf-8")
    if result.returncode and not re.search(r":\d+:\d+: error:", message):
        raise RuntimeError(f"Lean infrastructure failure ({name}): {message}")
    if "sorryAx" in message:
        raise ValueError(f"Untrusted proof in {name}")
    return result.returncode == 0


def structural_metrics(source):
    body = source.split(":= by\n", 1)[1].split("\n#print axioms", 1)[0]
    lines = [s for line in body.splitlines() if (s := line.split("--")[0].strip())]
    length = len(lines)
    ratio = sum(bool(BLACK_BOX.search(s)) for s in lines) / length
    count = sum(bool(STRUCTURE.match(s)) for s in lines)
    utility = (1 - ratio) * (0.5 + 0.5 * min(count / 2, 1)) * min(1, 8 / length)
    return length, ratio, count, utility


def negative_control(logs=None, return_metrics=False):
    source = (ROOT / "dataset/false_square_control.lean").read_text(encoding="utf-8")
    certificates = {
        "C": ("Q", "candidate"),
        "P_to_Q": ("P → Q", "backward"),
        "refutes_Q_to_P": ("¬ (Q → P)", "refuteForward"),
    }
    flags = {key: int(run_lean(source + f"\nexample : {prop} := {term}\n", "control_" + key, logs))
             for key, (prop, term) in certificates.items()}
    if not all(flags.values()):
        raise ValueError("Unresolved negative control. Inspect the verification log.")
    body = source.split("theorem candidate", 1)[1].split("theorem backward", 1)[0]
    length, _, _, u = structural_metrics(body)
    s = flags["P_to_Q"] * (1 - flags["refutes_Q_to_P"])
    if return_metrics:
        return flags["C"], s, length, u
    return rewards(flags["C"], s, math.exp(-0.02 * length), u)


def evaluate(case, logs=None):
    key = case["problem"] + "_" + case["type"]
    source = (ROOT / case["file"]).read_text(encoding="utf-8")
    c = int(run_lean(source, key, logs))
    # A declared claim must match the actual candidate type, including its binders.
    if c and not run_lean(source + "\nexample : (" + case["claim"] + ") := candidate\n", key + "_type", logs):
        raise ValueError("Manifest type mismatch: " + key)
    # Require positive or negative certificates. An unsuccessful tactic proves neither.
    decl = IMPORTS + f"def P : Prop := {case['target']}\ndef Q : Prop := {case['claim']}\n"
    directions = []
    for a, b, hint in [("Q", "P", case["target_proof"]), ("P", "Q", case["claim_proof"] or case["target_proof"])]:
        term = f"by\n  first\n  | exact fun h => h\n  | exact fun _ => ({hint.replace(chr(10), chr(10)+'    ')} : {b})"
        prefix = decl + f"theorem certificate : {a} → {b} := "
        if run_lean(prefix + term + "\n#print axioms certificate\n", key + "_" + a + b, logs):
            directions.append(1)
        else:
            raise ValueError(f"Unresolved direction {a} → {b} in {key}. See verification log.")
    s = int(all(directions))
    length, ratio, count, u = structural_metrics(source)
    decay = math.exp(-0.02 * length)
    return dict(problem=case["problem"], type=case["type"], C=c, Q_to_P=directions[0],
                P_to_Q=directions[1], S=s, L=length, blackbox_ratio=ratio, subgoal_count=count,
                U=u, **rewards(c, s, decay, u))


def rewards(c, s, decay, u):
    return dict(compile_only=c, additive=c * (s + decay) / 2,
                gated_length=c * s * (1 + decay) / 2,
                structural=c * s * (1 + u) / 2)


# A probe per problem, shared across candidate types. Lean must prove the
# refutation at the probe before the negative branch can produce a result.
PROBES = {"square": "2", "interval": "0 1 3", "remainder": "1",
          "half": "1", "sum": "0 1 0 1", "false_square": "(1 / 2)"}


def split_statement(statement):
    """Flat forall / nondependent arrow grammar of these trusted fixtures."""
    match = re.fullmatch(r"∀ ([a-z]+(?: [a-z]+)*) : ([ℝℤℕ]), ([^∀]+)", statement)
    if not match:
        raise ValueError(f"Unsupported statement: {statement}")
    names, domain, tail = match.groups()
    depth = 0
    for ch in tail:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "→" and depth:
            raise ValueError(f"Unsupported nested implication: {tail}")
        if depth < 0:
            raise ValueError(f"Unbalanced parentheses: {tail}")
    if depth or "→" in tail.replace(" → ", ""):
        raise ValueError(f"Unsupported arrow syntax: {tail}")
    *premises, goal = tail.split(" → ")
    predicate = " ∧ ".join(f"({p})" for p in premises) or "True"
    return names, domain, predicate, goal


def open_gate(case, logs):
    """Pointwise hypotheses, with a separate definitional concrete-goal check."""
    names, domain, orig, goal = split_statement(case["target"])
    args, candidate_domain, cand, candidate_goal = split_statement(case["claim"])
    if (names, domain) != (args, candidate_domain):
        raise ValueError("Open comparison requires a common binder context")
    witness = PROBES[case["problem"]]
    code = IMPORTS + f"""
def orig ({names} : {domain}) : Prop := {orig}
def cand ({names} : {domain}) : Prop := {cand}
theorem concreteGoal ({names} : {domain}) : ({goal}) = ({candidate_goal}) := rfl
def HypMatch := ∀ {names} : {domain}, orig {names} ↔ cand {names}

def certificate : Decidable HypMatch := by
  first
  | apply isTrue
    intro {names}
    exact Iff.rfl
  | apply isFalse
    intro allContexts
    have valid : orig {witness} := by norm_num [orig]
    have invalid : ¬ cand {witness} := by norm_num [cand]
    exact invalid ((allContexts {witness}).mp valid)

#print axioms concreteGoal
#print axioms certificate
#eval match certificate with
  | isTrue _ => "OPEN_GATE_PROVED"
  | isFalse _ => "OPEN_GATE_REFUTED"
"""
    key = case["problem"] + "_" + case["type"] + "_open"
    if not run_lean(code, key, logs):
        raise ValueError(f"Open certificate unresolved: {key}")
    log = (logs / (key + ".log")).read_text(encoding="utf-8")
    markers = re.findall(r'^"(OPEN_GATE_PROVED|OPEN_GATE_REFUTED)"\s*$', log, re.M)
    if len(markers) != 1:
        raise RuntimeError(f"Missing or ambiguous Lean verdict: {key}")
    return int(markers[0] == "OPEN_GATE_PROVED")
