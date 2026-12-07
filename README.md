# iGEM JLU-CP 2027 · Dry Lab · Task 1
## Re-docking of benzamidine into bovine trypsin (PDB 3PTB)

Benzamidine was taken out of its crystal structure, docked back with AutoDock Vina and
compared with the experimental pose: the symmetry-corrected RMSD is **0.37 Å**, below the
2 Å threshold.

## Result

| item | value |
|---|---|
| System | 3PTB — bovine trypsin + benzamidine (`BEN`) |
| Ligand | benzamidine, protonated to amidinium at pH 7.4 |
| Search box | 22 × 22 × 22 Å, centred on the crystal ligand |
| Top score | −6.208 kcal/mol |
| **RMSD vs. crystal** | **0.37 Å** (symmetry-corrected); 1.92 Å if atoms are paired in file order |
| Verdict | successful reproduction (< 2 Å) |

## Environment

| tool | version | role |
|---|---|---|
| Python | 3.13 | preparation, analysis, figure typesetting |
| PyMOL | 3.2 (open source) | splitting the structure, rendering the figures |
| Open Babel | 3.2.1 | PDB → PDBQT conversion, ligand protonation |
| AutoDock Vina | 1.2.7 | docking |
| Pillow | 12 | captions and annotations on the figures |

```bash
pip install -r requirements.txt
# Vina: vina_1.2.7_win.exe from github.com/ccsb-scripps/AutoDock-Vina/releases
```

No GPU is needed; the whole pipeline runs in about 15 seconds on a laptop.

## Repository layout

```
├── README.md            this file
├── AI_USAGE.md          AI usage declaration
├── requirements.txt     Python dependencies
├── scripts/             all helper scripts
│   ├── run_all.bat      steps 2-7 in one click
│   ├── run_prep.bat     steps 2-3 only
│   ├── run_dock.bat     step 5 only
│   └── postprocess.py   captions and annotations
├── figures/             the three delivered PNGs, caption burned into each panel
├── pymol/               the three rendering scripts
├── docking/             Vina configuration, output and log
├── analysis/            RMSD script and report
└── prep/                structure files, receptor / ligand, splitting script
```

## Workflow

| # | what is done | tool | output |
|---|---|---|---|
| 1 | download the 3PTB structure from RCSB PDB | browser | `prep/3PTB.pdb` |
| 2 | remove 62 waters and one Ca²⁺, split into receptor and ligand, compute the ligand centroid | PyMOL | `receptor.pdb`, `ligand.pdb` |
| 3 | add hydrogens at pH 7.4, assign atom types and charges, convert to PDBQT | Open Babel | `receptor.pdbqt`, `ligand.pdbqt` |
| 4 | define the search box: centroid of the crystal ligand, 22 Å edge | — | `docking/config.txt` |
| 5 | search poses inside the box and score them (exhaustiveness 32, seed 42) | AutoDock Vina | `docking/vina_out.pdbqt` |
| 6 | compare the top pose with the crystal pose, with symmetry correction | Python | `analysis/rmsd_report.txt` |
| 7 | render the three figures, then add captions and annotations | PyMOL + Pillow | `figures/*.png` |

One command reproduces everything: `scripts\run_all.bat`.


## Parameter choices and control experiments

All runs use `seed = 42` and `exhaustiveness = 32` unless stated otherwise.

| exhaustiveness | runtime | top score (kcal/mol) | RMSD (Å) |
|---|---|---|---|
| 8 (default) | 1.5 s | −6.204 | 0.384 |
| 16 | 1.7 s | −6.204 | 0.368 |
| **32 (used)** | 2.8 s | −6.208 | 0.366 |
| 64 | 5.3 s | −6.204 | 0.368 |

| seed | top score | RMSD (Å) |
|---|---|---|
| 1 | −6.200 | 0.377 |
| 7 | −6.200 | 0.374 |
| **42 (used)** | −6.208 | 0.366 |
| 123 | −6.201 | 0.377 |

| box edge | top score | RMSD (Å) |
|---|---|---|
| 18 Å | −6.199 | 0.379 |
| **22 Å (used)** | −6.208 | 0.366 |
| 26 Å | −6.208 | 0.373 |

The pose is the same in every case: four independent random starts converge on it, the result is
insensitive to the search effort from 8 to 64, and to the box between 18 and 26 Å — which is why
22 Å, the low end of the range recommended by the task, is safe here.

**Control — what happens without protonation at pH 7.4:**

| ligand preparation | top score | RMSD (Å) |
|---|---|---|
| `-p 7.4 --partialcharge gasteiger` | −6.208 | 0.366 |
| no `-p` (no hydrogens, N typed as acceptor) | −4.641 | 0.489 |

The pose stays roughly right, because the shape of benzamidine is specific enough for the search
to find the pocket, but the score drops by 1.6 kcal/mol — the cost of losing the hydrogen bonds
to Asp189. Shape decides where the ligand goes; the hydrogen bonds decide how well it binds.

## Answers to the three questions

**1. In three to five sentences, explain what re-docking is actually validating.**

Re-docking validates the whole protocol — preprocessing, protonation state, search box and
scoring function — against a case whose correct answer is known in advance. If the ligand is
placed back within 2 Å of its crystallographic pose, the same settings can reasonably be
trusted when a novel compound is docked into the same pocket. If it is not, something in the
setup (or the scoring function itself) cannot describe this system. What it does not validate
is ranking: reproducing one pose says nothing about whether the scores of two different
molecules are ordered correctly. It is a sanity check, not a proof of accuracy.

**2. What RMSD did you obtain? Based on the 2 Å convention, was the reproduction successful?**

0.37 Å after symmetry correction, below the 2 Å threshold, so the reproduction succeeded.

Pairing atoms in file order instead gives 1.92 Å — still within the threshold, but five times
worse than the truth, for a purely bookkeeping reason. Benzamidinium has two internal
symmetries: its two NH₂ groups are equivalent, and the phenyl ring can be rotated 180° about
the C1–C4 axis. Vina keeps the input atom order, but the pose it finds may be symmetry-related
to the crystal one, so the physically meaningful deviation is the minimum over the equivalent
labellings — which is what `analysis/rmsd.py` enumerates. Per-atom deviations under that
labelling are 0.2–0.5 Å.

**3. Which step took the longest to resolve, and how did you ultimately overcome it?**

The RMSD calculation. The first value was 1.92 Å — acceptable, but only just — and looking
into it showed that the pose itself was almost perfectly superimposed: the problem was the
atom labelling. The molecule is internally symmetric, and a pose rotated by 180° about one of
its symmetry axes is the same object while putting atom `N1` where the crystal has `N2`.
Pairing atoms by file order therefore turns an equivalent rotation into an apparent
deviation. The fix was to write `analysis/rmsd.py`, which enumerates all four combinations of
the two symmetry operations (swap the nitrogens or not × flip the ring or not) and reports
the smallest RMSD as the true one; the value dropped from 1.92 Å to 0.37 Å.

## Limitations

- The receptor is kept rigid. Trypsin's S1 pocket is formed by a β-barrel backbone with
  Asp189 fixed at its base — a pre-organised pocket — so the approximation is fair here, but
  it would not be for a receptor that closes on binding.
- Re-docking uses the holo structure, so the pocket is already in its ligand-bound
  conformation. That makes the test easier than prospective docking; it is the nature of the
  validation, but it should be stated.
- Vina's scoring function has no explicit electrostatic term, so the salt bridge to Asp189 is
  rewarded mainly through the hydrogen-bond term. Rescoring with an electrostatic function
  would be a sensible cross-check.
