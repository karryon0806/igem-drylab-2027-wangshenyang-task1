# iGEM JLU-CP 2027 · Dry Lab · Task 1
## Re-docking of benzamidine into bovine trypsin (PDB 3PTB)

A re-docking experiment: the ligand is taken out of its crystal structure, docked back
with AutoDock Vina, and the predicted pose is compared with the experimental one.
Three figures were rendered with PyMOL.

| item | value |
|---|---|
| System | 3PTB — bovine trypsin + benzamidine (`BEN`) |
| Ligand | benzamidine, protonated to amidinium at pH 7.4 |
| Search box | 22 × 22 × 22 Å, centred on the crystal ligand |
| Top score | −6.208 kcal/mol |
| **RMSD vs. crystal** | **0.37 Å** (symmetry-corrected), 1.92 Å if atoms are paired by file order |
| Verdict | successful reproduction (< 2 Å) |

The docked pose sits in the S1 pocket and reproduces the crystallographic binding mode,
including the bidentate salt bridge to Asp189 and the hydrogen bonds to Ser190 and Gly219.

---

## Environment

| tool | version | role |
|---|---|---|
| Python | 3.13 | runs the preparation / analysis scripts |
| PyMOL | 3.2 (open source) | splitting the structure, rendering all figures |
| Open Babel | 3.2.1 | PDB → PDBQT conversion, ligand protonation |
| AutoDock Vina | 1.2.7 | the docking engine |

On Windows all three can be installed without conda:

```bash
pip install -r requirements.txt          # PyMOL + Open Babel + NumPy
# Vina: download vina_1.2.7_win.exe from github.com/ccsb-scripps/AutoDock-Vina/releases
```

Nothing here needs a GPU; the whole pipeline runs in well under a minute on a laptop.

---

## Reproduction

```
repo/
├── prep/      3PTB.pdb → receptor.pdb / ligand.pdb → receptor.pdbqt / ligand.pdbqt
├── docking/   Vina configuration and output
├── analysis/  RMSD calculation
├── pymol/     the three rendering scripts
└── figures/   the delivered images
```

**Step 1 — split the structure** (`prep/01_extract.py`)

```bash
cd prep
pymol -cq 01_extract.py
cd ..
```

Loads 3PTB, removes the 62 water molecules and the single Ca²⁺ ion (the preprocessing
prescribed for this system), writes `receptor.pdb` (1629 protein atoms) and
`ligand.pdb` (the 9 heavy atoms of benzamidine), and prints the ligand centroid.

**Step 2 — convert to PDBQT** (`run_prep.bat`)

```bash
obabel receptor.pdb -O receptor.pdbqt -xr                          # rigid receptor
obabel ligand.pdb   -O ligand.pdbqt   -p 7.4 --partialcharge gasteiger
```

`-p 7.4` adds the hydrogens that the crystal structure does not resolve and protonates
the amidine group to amidinium, which is the form that binds Asp189.
`--partialcharge gasteiger` assigns partial charges instead of writing zeros.

**Step 3 — dock** (`run_dock.bat`, config in `docking/config.txt`)

```bash
vina --config config.txt
```

22 Å cubic box centred on the crystal ligand, `exhaustiveness = 32`, `seed = 42`,
9 output modes. The box is deliberately larger than the ligand (its longest dimension is
5.0 Å) so that the ligand is free to find an orientation other than the crystal one —
shrinking the box until the answer looks right would make the test meaningless.

**Step 4 — RMSD** (`analysis/rmsd.py`)

```bash
python analysis/rmsd.py
```

Compares MODEL 1 of `docking/vina_out.pdbqt` with `prep/ligand.pdb` and writes
`analysis/rmsd_report.txt`.

**Step 5 — figures** (`pymol/fig1.pml`, `fig2.pml`, `fig3.pml`)

```
pymol -cq pymol/fig1.pml      # ... fig2.pml, fig3.pml
```

Each script is self-contained: it loads the structures, applies the custom palette,
lighting and framing, and ray-traces a 2400 × 1800 px PNG with a white background.

---

## Figures

**Figure 1 — `figures/figure1_overview.png`**
Bovine trypsin (ribbon, helices blue / β-strands ochre / loops grey) with benzamidine
(coral) bound in the S1 pocket. Shows where the ligand sits in the whole enzyme.

**Figure 2 — `figures/figure2_superposition.png`**
The experimental crystal pose (steel-blue wireframe) and the Vina top-ranked pose
(coral ball-and-stick) overlaid. The two coincide; RMSD = 0.37 Å.

**Figure 3 — `figures/figure3_closeup.png`**
Close-up of the S1 pocket. Trp215, Gly216, Val213, Asp189, Ser190 and Gly219 are
labelled; hydrogen bonds between the amidinium group and Asp189 OD1/OD2, Gly219 O and
Ser190 OG are drawn as dashed lines.

All figures: white background, ray-traced, 2400 × 1800 px (long edge > 2000 px),
non-default palette.

---

## Answers to the three questions

**1. In three to five sentences, explain what re-docking is actually validating.**

Re-docking validates the *whole protocol* — the preprocessing, the protonation state,
the search box and the scoring function — against a case where the correct answer is
known in advance. If the ligand is placed back within 2 Å of its crystallographic pose,
the same settings can reasonably be trusted when a novel compound is docked into the same
pocket. If it does not, the pipeline is telling you that something in your setup (or the
scoring function itself) cannot describe this system, and any prediction for new
compounds is unreliable. What it does *not* validate is ranking: reproducing one pose
says nothing about whether the score of a second molecule is ordered correctly.
It is a sanity check, not a proof of accuracy.

**2. What RMSD did you obtain? Based on the 2 Å convention, was the reproduction successful?**

0.37 Å after accounting for the symmetry of the ligand, which is below the 2 Å threshold,
so the reproduction succeeded. The naïve number obtained by pairing atoms in file order
is 1.92 Å — still under 2 Å, but three times worse than the truth, for a purely
bookkeeping reason. Benzamidinium has two internal symmetries: its two NH₂ groups are
equivalent, and the phenyl ring can be rotated 180° about the C1–C4 axis. Vina is free to
write the pose with either labelling, so the physically meaningful deviation is the
minimum over those equivalent labellings, which is what `analysis/rmsd.py` enumerates.
Per-atom deviations under that labelling are 0.2–0.5 Å (see `analysis/rmsd_report.txt`).

**3. Which step took the longest to resolve, and how did you ultimately overcome it?**

Getting a working toolchain and a correctly prepared ligand took the most time.
PyMOL / Open Babel / Vina are three separate programs, each with its own installation
path on Windows, and the first attempts failed on missing DLLs and the interpreter not
finding PyMOL. The scientific part that took longest was the ligand preparation: a PDBQT
written without protonation leaves the amidine neutral, so there is no group to form the
salt bridge with Asp189 and the ligand is scored as if it were a different molecule.
The fix was to convert with `-p 7.4 --partialcharge gasteiger` and to check the output
file by hand (the two nitrogens must carry hydrogens and be typed as donors) before
docking. A second, quieter problem was the RMSD itself: the first number looked bad until
it became clear that the atom labelling, not the pose, was responsible — which is why the
final script enumerates the symmetric labellings explicitly.

---

## Notes and limitations

- The receptor is kept rigid; trypsin's S1 pocket is pre-organised, so this is a fair
  approximation here, but it would not be for a receptor that closes on binding.
- Vina's scoring function has no explicit electrostatic term, so the salt bridge is
  rewarded mostly through the hydrogen-bond and hydrophobic terms. A scoring function
  with electrostatics would be a sensible cross-check.
- Only the top-ranked pose is analysed. The second mode is 0.046 Å away (RMSD l.b.) with
  an essentially identical score, i.e. the search converged on the same answer twice.
- Waters and the structural Ca²⁺ were removed as instructed. The Ca²⁺ site is far from
  the S1 pocket and does not contact the ligand.
