# Seed rule

Every cohort, subsample and fold assignment is drawn with a seed derived deterministically from its index, so each
manifest in `data/manifests/` can be regenerated exactly from the code. The manifests themselves are provided as well.

| Purpose | Seed | Code location (`src/`) |
|---|---|---|
| Primary patient-level partition | 42 | `configs/config.yaml` (`seed: 42`), `split.py` |
| Arm C, single-split pilot-scale draws (60:20:20), draw `s` = 0..9 | 1000 + s | `yeniden.py`, `asama_tekrar` |
| Arm D, single-split draws under the pilot ratio (70:15:15), draw `i` = 0..4 | 3000 + i | `yeniden.py` |
| Arms E and F, rotating cross-validation over pilot-scale draws, repeat `r` | 42 + 1000·r | `yeniden.py`, `_cv_kos` |
| Full-cohort cross-validation (arm B) | 42 | `yeniden.py`, `asama_cv` |
| Additional fold assignments for arm B | 1042, 2042 | `revizyon.py` (`--kat-tohumlari`) |
| Nested learning curve, repeat `r` | selection 5000 + 10·r (training part) and 5000 + 10·r + 1 (validation part); training 5000 + r | `revizyon.py`, stage `egri` |
| Class-balanced and proportional pilot-scale draws, update-matched runs, draw `d` | 6000 + d | `revizyon.py`, stages `nadir` and `adim` |
| Pilot protocol elements on the draws of arm D, draw `i` | 3000 + i | `revizyon.py`, stage `pilot` |
| Run-to-run analysis of the reference backbone | 101 to 110 | `yeniden.py` (101 to 103), `revizyon.py` (104 to 110) |
| Angular cross-validation repeats | 42 + 7·i (42, 49, 56) | `yeniden.py` |

Network training in the benchmark and scale-arm runs was not seeded, so weight initialization and data order varied
between those runs; the run-to-run analysis quantifies this variation. Because some GPU operations are nondeterministic,
exact regeneration of an individual training run cannot be guaranteed even with a fixed seed.
