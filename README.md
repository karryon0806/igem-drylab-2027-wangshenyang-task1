# iGEM JLU-CP 2027 · Dry Lab · Task 1
## Re-docking of benzamidine into bovine trypsin (PDB 3PTB)

A re-docking experiment: benzamidine is taken out of its crystal structure, docked back
with AutoDock Vina, and the predicted pose is compared with the experimental one.
Three figures were rendered with PyMOL and annotated in a reproducible post-processing step.

| item | value |
|---|---|
| System | 3PTB — bovine trypsin + benzamidine (`BEN`) |
| Ligand | benzamidine, protonated to amidinium at pH 7.4 |
| Search box | 22 × 22 × 22 Å, centred on the crystal ligand |
| Top score | −6.208 kcal/mol |
| **RMSD vs. crystal** | **0.37 Å** (symmetry-corrected), 1.92 Å if atoms are paired by file order |
| Verdict | successful reproduction (< 2 Å) |

**Sanity check against experiment.** The same numbers converted to a dissociation constant:
Vina's −6.208 kcal/mol corresponds to K<sub>d</sub> ≈ 30 µM. The measured inhibition constant of
benzamidine for trypsin is K<sub>i</sub> = 18.4 µM (Mares-Guia & Shaw, *J. Biol. Chem.* **1965**,
240, 1579–1585), i.e. ΔG = −6.46 kcal/mol. The predicted and experimental values differ by
0.25 kcal/mol.

---

## Environment

| tool | version | role |
|---|---|---|
| Python | 3.13 | preparation, analysis and figure post-processing |
| PyMOL | 3.2 (open source) | splitting the structure, rendering the figures |
| Open Babel | 3.2.1 | PDB → PDBQT conversion, ligand protonation |
| AutoDock Vina | 1.2.7 | the docking engine |
| Pillow | 12 | typographic layer of the figures (panel letters, labels, table) |

Installation on Windows, without conda:

```bash
pip install -r requirements.txt
# Vina: vina_1.2.7_win.exe from github.com/ccsb-scripps/AutoDock-Vina/releases
```

No GPU is needed; the whole pipeline runs in about 15 seconds on a laptop.

---

## Reproduction

```
igem-drylab-2027-wangshenyang-task1/
├── README.md            this file: reproduction steps + answers to the three questions
├── AI_USAGE.md          which parts were AI-assisted, and what I did myself
├── requirements.txt     Python packages (PyMOL, Open Babel, NumPy, Pillow)
├── scripts/             all helper scripts, nothing else
│   ├── run_all.bat      one click: steps 2-7 including the figure typesetting
│   ├── run_prep.bat     steps 2-3 only (split + convert)
│   ├── run_dock.bat     step 5 only (docking)
│   └── postprocess.py   step 7b: captions and the typographic layer
├── figures/             the three delivered PNGs, caption burned into each panel
├── pymol/               fig1.pml, fig2.pml, fig3.pml - the rendering scripts
├── docking/             config.txt, vina_out.pdbqt, vina_log.txt
├── analysis/            rmsd.py + rmsd_report.txt (step 6)
├── prep/                3PTB.pdb, receptor/ligand .pdb and .pdbqt, 01_extract.py
└── docs/                fig2_attempt1_cartoon_artifact.png (see Troubleshooting)
```

The task's suggested layout is followed; four items are extra and each has a job:

| extra item | why it exists |
|---|---|
| `requirements.txt` | the task recommends shipping an environment file if you have one |
| `scripts/` | one folder for everything executable except the scientific code: the three `.bat` entry points and `postprocess.py` (the "post-processing in Illustrator" step, done in code) |
| `analysis/` | the RMSD calculation is a separate deliverable (step 6) and is not docking itself |
| `docs/` | keeps the failed first render out of `figures/` while still documenting it |

`scripts\run_all.bat` chains all steps; the individual commands are listed below.

**Step 1 — download the structure** (not scripted)

```
https://files.rcsb.org/download/3PTB.pdb   →  prep/3PTB.pdb
```

**Step 2 — split the structure** (`prep/01_extract.py`)

```bash
cd prep
pymol -cq 01_extract.py
cd ..
```

Loads 3PTB, removes the 62 water molecules and the single Ca²⁺ ion (the preprocessing
prescribed for this system), writes `receptor.pdb` (1629 protein atoms) and `ligand.pdb`
(the 9 heavy atoms of benzamidine), and prints the ligand centroid.

**Step 3 — convert to PDBQT**

```bash
obabel receptor.pdb -O receptor.pdbqt -xr
obabel ligand.pdb   -O ligand.pdbqt   -p 7.4 --partialcharge gasteiger
```

`-xr` writes a rigid receptor (no ROOT/BRANCH, no rotatable bonds).
`-p 7.4` adds the hydrogens that X-ray crystallography cannot see and protonates the amidine
group to amidinium. This is not cosmetic: without `-p` Open Babel writes the ligand with
**no hydrogens at all** and types both nitrogens as acceptors, so no hydrogen-bond donor is
left (see the control experiment below).

**Step 4 — the search box** (`docking/config.txt`)

Centre = geometric centre of the crystal ligand, edge = 22 Å. The ligand's longest dimension
is 5.0 Å, so the box leaves at least 8 Å of free space on every side: the ligand can rotate
freely. Shrinking the box until the answer looks right would invalidate the test.

**Step 5 — dock**

```bash
cd docking
vina --config config.txt
```

**Step 6 — RMSD** (`analysis/rmsd.py`)

```bash
python analysis/rmsd.py
```

**Step 7 — figures**

```bash
pymol -cq pymol/fig1.pml            # → figures/raw_fig1.png  (same for fig2, fig3)
python scripts/postprocess.py       # → figures/figure1_overview.png ...
```

PyMOL renders the molecules only; `postprocess.py` adds the panel letters, the arrow, the
RMSD value, the colour legend, the residue callouts and the hydrogen-bond table. This is the
"post-processing in Illustrator / Figma" step of the task, done in code so that it is
reproducible.

---

## Figures

Each PNG carries its one-sentence caption in a white band below the molecule.

**A — `figures/figure1_overview.png`**
Bovine trypsin (ribbon; helices blue, β-strands amber, loops pale grey) with benzamidine
(coral) bound in the S1 pocket. The arrow marks the ligand, which sits at the bottom of a
narrow groove on the protein surface.

**B — `figures/figure2_superposition.png`**
The experimental crystal pose (steel-blue wireframe) and the Vina top-ranked pose (coral
ball-and-stick) overlaid. The coral object lies on top of the blue wireframe; RMSD = 0.37 Å.
The two representations differ (wireframe vs. solid) as well as the colours, so the overlap
is legible even in greyscale.

**C — `figures/figure3_closeup.png`**
Close-up of the S1 pocket. Four hydrogen bonds between the amidinium group and the enzyme are
drawn as dashed lines and numbered ①–④; the table gives the partners and distances. The
surrounding residues (Asp189, Ser190, Gly219, Gly216, Trp215, Val213) are labelled with
leaders so that no label covers the structure.

All figures: white background, ray-traced, 2400 × 1800 px (long edge > 2000 px), custom
palette (no PyMOL default green / rainbow).

---

## Parameter choices and control experiments

All runs use `seed = 42` and `exhaustiveness = 32` unless stated otherwise.

**Search effort is not critical for this system** (same box, different `exhaustiveness`):

| exhaustiveness | runtime | top score (kcal/mol) | RMSD (Å) |
|---|---|---|---|
| 8 (default) | 1.5 s | −6.204 | 0.384 |
| 16 | 1.7 s | −6.204 | 0.368 |
| **32 (used)** | 2.8 s | −6.208 | 0.366 |
| 64 | 5.3 s | −6.204 | 0.368 |

**The result does not depend on the random seed** (exhaustiveness 32):

| seed | top score | RMSD (Å) |
|---|---|---|
| 1 | −6.200 | 0.377 |
| 7 | −6.200 | 0.374 |
| **42 (used)** | −6.208 | 0.366 |
| 123 | −6.201 | 0.377 |

Four independent random starts reach the same pose, i.e. the search converges.

**Box size** (centre fixed, seed 42):

| edge | top score | RMSD (Å) |
|---|---|---|
| 18 Å | −6.199 | 0.379 |
| **22 Å (used)** | −6.208 | 0.366 |
| 26 Å | −6.208 | 0.373 |

The answer is insensitive to the box between 18 and 26 Å, which is why 22 Å (the low end of
the range recommended by the task) is safe here.

**Control — what happens without protonation at pH 7.4:**

| ligand preparation | top score | RMSD (Å) |
|---|---|---|
| `-p 7.4 --partialcharge gasteiger` | −6.208 | 0.366 |
| no `-p` (no hydrogens, N typed as acceptor) | −4.641 | 0.489 |

The pose is still roughly right — the shape of benzamidine is specific enough for the search
to find the pocket — but the score drops by 1.6 kcal/mol, which is what losing the two
hydrogen bonds to Asp189 costs. This is the expected behaviour for a scoring function whose
hydrogen-bond term is what rewards the salt bridge, and it is why the protonation state
matters even when the pose looks fine.

---

## Troubleshooting

**Figure 2, first attempt.** Keeping the protein cartoon in the overlay looked informative on
paper, but PyMOL's ray tracer drew dark slivers at the chain breaks, right next to the ligand,
and the semi-transparent ribbon crossed in front of the molecule
(`docs/fig2_attempt1_cartoon_artifact.png`). Removing the cartoon fixed both problems and made
the figure stronger: the subject is the agreement between two poses, and the protein was only
noise around it.

**The black slivers are a known PyMOL rendering artefact** at ribbon ends, not a problem with
the structure or the docking.

---

## Answers to the three questions

**1. In three to five sentences, explain what re-docking is actually validating.**

Re-docking validates the *whole protocol* — the preprocessing, the protonation state, the
search box and the scoring function — against a case where the correct answer is known in
advance. If the ligand is placed back within 2 Å of its crystallographic pose, the same
settings can reasonably be trusted when a novel compound is docked into the same pocket. If it
does not, the pipeline is telling you that something in the setup (or the scoring function
itself) cannot describe this system, and any prediction for new compounds is unreliable. What
it does *not* validate is ranking: reproducing one pose says nothing about whether the score
of a second molecule is ordered correctly. It is a sanity check, not a proof of accuracy.

**2. What RMSD did you obtain? Based on the 2 Å convention, was the reproduction successful?**

0.37 Å after accounting for the symmetry of the ligand, which is below the 2 Å threshold, so
the reproduction succeeded. The naïve number obtained by pairing atoms in file order is
1.92 Å — still under 2 Å, but five times worse than the truth, for a purely bookkeeping
reason. Benzamidinium has two internal symmetries: its two NH₂ groups are equivalent, and the
phenyl ring can be rotated 180° about the C1–C4 axis. Vina keeps the input atom order but the
pose it finds may be symmetry-related to the crystal one, so the physically meaningful
deviation is the minimum over the equivalent labellings, which is what `analysis/rmsd.py`
enumerates. Per-atom deviations under that labelling are 0.2–0.5 Å
(`analysis/rmsd_report.txt`).

**3. Which step took the longest to resolve, and how did you ultimately overcome it?**

Two things. First, the ligand preparation: a PDBQT written without `-p` contains no hydrogens
and types both amidine nitrogens as acceptors, so the molecule that is docked is chemically
not the molecule that binds; the fix was to protonate at pH 7.4 and to verify the output by
counting atoms and checking the atom types by hand (9 → 13 atoms, N instead of NA). Second,
the RMSD itself: the first value looked mediocre until it became clear that the atom
labelling, not the pose, was responsible — which is why the final script enumerates the
symmetric labellings explicitly instead of trusting the file order. The figures were the third
time sink: several rendering attempts were needed before the panels were readable, and the
first version of Figure 2 had to be rebuilt from scratch (see Troubleshooting).

---

## Notes and limitations

- The receptor is kept rigid. Trypsin's S1 pocket is pre-organised — the backbone forms a
  β-barrel and Asp189 is fixed at the bottom — so this is a fair approximation here. To check
  it, the S1 pocket of 3PTB was superposed on two ligand-free trypsin structures (2PTN, 1TPO):
  after aligning 220 Cα atoms (backbone RMSD 0.10 Å), the 74 pocket atoms deviate by 0.25 Å on
  average. It would not be a fair approximation for a receptor that closes on binding.
- Re-docking uses the holo structure, i.e. the pocket is already in its ligand-bound
  conformation. This makes the test easier than prospective docking — that is the nature of
  the validation, not a flaw of the protocol, but it should be stated.
- Vina's scoring function has no explicit electrostatic term, so the salt bridge to Asp189 is
  rewarded mainly through the hydrogen-bond term. A scoring function with electrostatics
  (AutoDock4, or a rescoring step) would be a sensible cross-check.
- Only the top-ranked pose is analysed. Modes 1 and 2 differ by 0.046 Å (RMSD l.b.) with
  essentially identical scores, i.e. independent searches converged on the same answer.
- Waters and the structural Ca²⁺ were removed as instructed. The Ca²⁺ site is ~24 Å from the
  ligand and does not contact it.
