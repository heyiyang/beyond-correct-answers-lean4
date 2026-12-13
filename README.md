# Beyond Correct Answers: Multiplicative Semantic Gating and Structure-Aware Scoring for Formal Proof Verification

**Author:** Yiyang He (Student ID: `2260032422`)  
**Course:** AI Technology and Applications (`2609-MIAZ01E1-1-E7027C`), Macau University of Science and Technology (MUST)  
**Instructor:** Prof. Honggang Zhang  
**Environment:** Lean `4.24.0` + Mathlib `v4.24.0`

## Overview

A compiling Lean 4 proof does not guarantee semantic faithfulness to the original specification or genuine structural reasoning. This repository provides a controlled Lean 4.24.0 + Mathlib v4.24.0 benchmark and scoring harness demonstrating:

1. **Additive Reward Leakage:** Un-gated additive rewards (`R_add`) leak `0.490` to one-line semantically misaligned proofs (`Type D`) and `0.480` to the false-statement control (`false_square`).
2. **Closed-Proposition Truth Collapse:** Closed biconditional checking (`S_closed`) intercepts `0/5` Type D goal-weakening attacks because both original and weakened true statements collapse to `True`. Open-context gating (`S_open`) raises interception from `0/5` to `5/5` while keeping `15/15` valid proofs passing.
3. **Reference-Free Structural Scoring (`U(y)`):** Combining multiplicative gating with a length-budgeted structural score (`R_struct = C(y) * S_open(x, y) * [0.5 + 0.5 * U(y)]`) ranks structured proofs (`Type A`, mean `0.922`) exclusively Top-1 on `5/5` problems over black-box one-liners (`Type B`, `0.500`) and bloated proofs (`Type C`, `0.749`).
4. **Adversarial Self-Audit (`remainder_padded.lean`):** Prepending two unused `have` bindings before `omega` inflates `R_struct` from `0.500` to `0.833` (tying Type A at `L = 3`), showing why kernel-level proof-term dependency auditing is required next.

## Key Ablation Results (`results_ablation.csv`)

| Reward / Gate | Type A (Structured) | Type B (Black-box) | Type C (Bloated) | Type D (Weakened) | Type A Top-1 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `R_struct` (`S_open`) | **0.922** | 0.500 | 0.749 | **0.000** | **5 / 5** |
| `R_len` (`S_open`) | 0.965 | **0.990** | 0.870 | 0.000 | 0 / 5 |
| `R_add` (`S_open`) | 0.965 | **0.990** | 0.870 | 0.490 | 0 / 5 |
| `R_struct` (`S_closed`) | 0.922 | 0.500 | 0.749 | 0.750 | — |

- **Negative Control (`false_square`, `L=2, U=0.25`):** Refuted by `x = 1/2` (`S_closed = S_open = 0`), yielding `R_comp = 1.000`, `R_add = 0.480`, `R_len = 0.000`, `R_struct = 0.000`.

![Ablation Comparison](ablation_closed_vs_open.png)

## Repository Structure

- `dataset/` — 5 matched Lean 4 problems (`square`, `interval`, `remainder`, `half`, `sum`) x 4 proof types (`A`/`B`/`C`/`D`), `false_square_control.lean`, and `cases.json`.
- `scorer.py` — Reward scoring logic (`R_comp`, `R_add`, `R_len`, `R_struct`, and `U(y)`).
- `run_ablation.py` — End-to-end `S_closed` vs. `S_open` ablation runner.
- `run_eval.py` — Baseline closed-gate evaluation runner.
- `remainder_padded.lean` — Self-audit dead-binding padding attack (`0.500 -> 0.833`).
- `results_ablation.csv`, `results.csv`, `summary_ablation.md`, `summary.md` — Recorded evaluation outputs.
- `ablation_closed_vs_open.png`, `reward_comparison.png` — Generated comparison charts.
- `lean-toolchain` — Pinned Lean version (`leanprover/lean4:v4.24.0`).

## Reproduction

Install Git, Python 3.10+ (`Pillow`), and `elan`, then run:

```bash
elan toolchain install leanprover/lean4:v4.24.0
git clone --depth 1 --branch v4.24.0 https://github.com/leanprover-community/mathlib4.git .mathlib
cd .mathlib
lake exe cache get Mathlib/Tactic/Linarith.lean Mathlib/Data/Real/Basic.lean Mathlib/Tactic/NormNum.lean
cd ..
python3 -m pip install Pillow==13.0.0
python3 run_ablation.py
python3 run_eval.py
```

To verify the self-audit padding attack directly in Lean 4:

```bash
cd .mathlib
lake env lean ../remainder_padded.lean
```

## Notes & Scope

The 20 candidates are constructed controlled fixtures for causal isolation rather than a random sample of LLM outputs. The additive baseline isolates ReLean-style additive aggregation without claiming to reproduce a full RL training pipeline.
