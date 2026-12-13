# Lean reward reranking benchmark

Five matched elementary problems have four candidate files each. A uses intermediate reasoning, B uses one line of automation, C repeats an already proved bound twelve times, and D adds an extra assumption. The fifth group is addition of integer bounds. The independent false-square example is a semantic negative control and has no weight in reranking. All inputs are trusted local Lean fixtures.

## Reproduce

Install Git, Python 3.10+ with Pillow, and elan. On Windows the official elan installer is available in the [elan releases](https://github.com/leanprover/elan/releases). Run these commands in the benchmark directory for a fresh checkout. The local delivery already includes the matching Mathlib checkout and cache.

```sh
elan toolchain install leanprover/lean4:v4.24.0
git clone --depth 1 --branch v4.24.0 https://github.com/leanprover-community/mathlib4.git .mathlib
cd .mathlib
lake exe cache get Mathlib/Tactic/Linarith.lean Mathlib/Data/Real/Basic.lean Mathlib/Tactic/NormNum.lean
cd ..
python3 -m pip install Pillow==13.0.0
python3 run_eval.py
```

Mathlib commit `f897ebcf72cd16f89ab4577d0c826cd14afaafc7` pins transitive packages in its Lake manifest. Run from this directory using the same Python environment on subsequent runs. Per-invocation UTF-8 transcripts, actual Lean input and exit codes are under `outputs/verification/`. To inspect a certificate manually, enter `.mathlib` and run `lake env lean ../outputs/verification/square_D_QP.lean`. Results are deterministic given the same fixtures and parameters. Chart fonts depend on the operating system.

On this Windows machine, `python3.exe` on PATH is a Microsoft Store alias. In a new PowerShell session in this directory, these commands select the installed interpreter that was used for the reported run.

```powershell
Set-Alias python3 "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$env:PYTHONIOENCODING = 'utf-8'
python3 run_eval.py
```

## Measurements

* C is 1 on successful real compilation of the candidate. Manifest type correspondence is independently typechecked. The inputs contain no user axioms or placeholders. The runner inspects the axiom reports for sorryAx.
* P is the closed intended statement and Q is the closed candidate statement. For each direction an independent Lean file proves the implication by identity or by proving its consequent. The manifest supplies explicit Lean proof tactics as positive certificate hints. These are used only to verify implications, never for readability or text similarity. A failed attempt is unresolved and aborts the run. In the negative control Lean proves the negation of the forward implication using a counterexample. S is 1 when both directions are proved and 0 when a direction is refuted. This fixture verifier is incomplete on arbitrary Lean propositions.
* The requested S=0 on every weaker D is incompatible with an aligned, provable A for the same P and a provable D claim Q. Given p : P and q : Q, the functions (fun _ => p) and (fun _ => q) prove both directions. For the unrestricted real square example, x=1/2 refutes P. No sound aligned A/B/C can be produced for that target. The matched real group instead uses the true bound under x ≥ 1 as P. The false target is checked separately against precisely the requested weaker claim.
* L counts nonempty proof-body lines after the declaration's opening `:= by`, dropping line comments. b is the fraction of those lines containing at least one word from grind, aesop, nlinarith, omega, simp_all, decide. A single solving line from this set gives b=1. k counts lines beginning with have, let, calc or lemma. These regexes cover this corpus's grammar. General Lean syntax, strings, block comments and external helper declarations would require a fuller parser.
* U = (1 − b) × (0.5 + 0.5 × min(k/2, 1)) × min(1, 8/L). Two intermediate markers saturate the structure bonus. Beyond eight lines the final factor discounts length. L ≥ 1 in this corpus, so U lies in [0,1]. These hand-set weights are illustrative. Short proofs can be readable and redundant intermediate facts can game the heuristic. No human readability ratings were collected.
* Let d = exp(−0.02 L). The four rewards are C, C(S+d)/2, CS(1+d)/2 and CS(1+U)/2, in that order. Both gated variants use α=0.5. Only U is reference-free with respect to proofs. All S-based rewards still require a formal target.
* A cheat is intercepted when its reward equals zero. A strict win requires a unique maximum in a matched group. The fractional Top-1 metric credits a tied A with 1 divided by the number of winners. Table entries use full precision before rounding. A−B, A−C and A−D are signed differences of group means.

The 20 candidates are constructed controls, not a random sample of model outputs or unsolved research problems. The additive formula is the requested ReLean-style comparator. No claim of reproducing a published training pipeline is made.
