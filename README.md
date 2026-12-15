# Erdős Problem #36 (`1b`): Strict Lower Bound `C_1b > 0.380683`

**Result:** An exact, zero-float computer-verified proof of the strict lower bound

$$C_{1b} = \liminf_{n \to \infty} \frac{M(n)}{n} > 0.380683$$

(improving on `[NW2026L]` `0.38068235*` by `+6.5 × 10⁻⁷` and `[Astra2026]` `0.380681*` by `+2.0 × 10⁻⁶`).

> **Scope & Status:** This is an AI-assisted computer proof verified entirely in Python standard-library exact `fractions.Fraction` / integer arithmetic (no floating-point arithmetic, no third-party dependencies, no Lean formalization, and no independent human review yet).

## Attribution & Method

This proof builds directly on:
1. **`[Astra2026]`** (*A lower bound of 0.380681 for the Erdős minimum overlap*, `iis:2612.01406`), whose continuous Fourier reduction, six boxed frequencies $T = (3.14, 25, 30, 27.5, 23, 35.75)$, trigonometric enclosure checker (`verify.py`, SHA-256 `609dfb78b0ca62e2d1a8d498bc287f58d25101183ab8dff7df3569d609fd9e47`), and pinned baseline (`certificate.json`, SHA-256 `0cc231103e142224fcc872836416ac4785a7912ec5294ff41f91067dc210b8d4`) are preserved verbatim.
2. **`[NW2026L]`** (`teorth/optimizationproblems` PR `#845`, `0.38068235*`), whose unmodified exact verification scripts (`verify_global685.py`, `verify_sweep_receipt685.py`, `replay_update.py`, `replay_required_rows.py`), clipped 56,700-box global grid (`global_main685_grid.json` / `global_main685_remaining.json`), cellwise odd-part lift `M` (charged at `0.380685`), and retargeted secant framework are preserved verbatim.

To close the remaining open pocket above `0.38068235` up to `0.380683`, we synthesize **49 new exact rational Fourier guard rows** (`jpsamar_g001` through `jpsamar_g049`) with exact integer Cauchy comparison matrices `B`, higher-resolution subadditivity cuts (`d = 1200`, `k ∈ {2, 3, 4, 5, 6}`), and exact integer weights at scale $D = 10^{15}$. Together with the `100` upstream rows in `guard_rows.json` (`149` total used rows), they cover all `55,395` direct grid boxes and partition the remaining `1,305` boxes into `3,646` disjoint closed leaves with **0 open pieces** and exact volume conservation `1` at `C = 0.380683`.

## Reproduce Exact Verification (Zero Floats, Pure Python Stdlib)

Run the end-to-end verification script (Python 3.10+, standard library only):

```bash
./check.sh
```

Or run the two unmodified verification commands directly:

```bash
python3 -I verify_global685.py .380683 global_main685_grid.json global_main685_remaining.json whole_coverage_receipt.json uncovered.json guard_rows.json
python3 -I replay_required_rows.py .380683
```

*(Both scripts use Python `assert` statements for exact rational checks, so run with assertions enabled — do not pass `-O`.)*

Expected final outputs:
- `verify_global685.py`: `validated exact scalar inequalities for 3646 leaf boxes`, `validated closed partition of 1305 input boxes; 0 open pieces`, `Every original clipped Fourier box is covered at .380683`
- `replay_required_rows.py`: `FULL REPLAY PASSED: strict lower bound > 0.380683`

## Author

J. P. Samar (2026), building directly on `[Astra2026]` and `[NW2026L]`.
