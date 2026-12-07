# AI Usage Declaration

## Environment and model

| | |
|---|---|
| Tool | DeepSeek Harness (agentic coding assistant, deepseek-flash model) |
| Interface | desktop application, working directly in the repository folder |
| Date | 5–8 December 2026 |

## What the AI did

- **Wrote all code**: `prep/01_extract.py`, the Open Babel command lines, `docking/config.txt`,
  `analysis/rmsd.py`, the three PyMOL scripts (`pymol/fig*.pml`), `postprocess.py` and the
  `run_*.bat` helpers.
- **Explained the workflow**: what each parameter means (search box, exhaustiveness, seed,
  scoring function), why the ligand must be protonated, why the RMSD must be corrected for
  molecular symmetry.
- **Ran the exploratory and control experiments** reported in the README (exhaustiveness
  8/16/32/64, seeds 1/7/42/123, box 18/22/26 Å, unprotonated-ligand control).
- **Drafted the README and this file.**

## What I did

- Chose Task 1 (rather than Task 2) and the 3PTB system.
- Ran the pipeline myself end-to-end (`run_prep.bat`, `run_all.bat`) and checked the console
  output at each step.
- Read every script line by line and asked for an explanation of anything I did not
  understand — including `-xr`, `-p 7.4`, `--partialcharge gasteiger`, the Vina output table,
  the state machine in `read_pdbqt_model`, and the symmetry enumeration in `rmsd.py`.
- Reviewed the intermediate results as they were produced (atom counts 1701 → 1639 → 1638,
  ligand 9 → 13 atoms, atom types `N` vs `NA`).
- Made the figure-design decisions: panel layout, the blue/amber/coral palette, the arrow in
  Figure 1, numbered callouts plus a legend table for the hydrogen bonds in Figure 3, and the
  removal of the protein cartoon from Figure 2 after it produced rendering artefacts.

## What I did not do

I did not write the code from scratch myself. My contribution is the choice of task and
system, the execution and verification of the pipeline, the questioning that drove the
explanations, and the design decisions for the figures and the text.

## Most effective prompts

- "Explain this script line by line, and tell me what each parameter does."
- "Why does the box have to be centred on the ligand rather than on the protein?"
- "What does it mean that the two nitrogen atoms are equivalent, and why does that change the
  RMSD?"
- "Show me where `-p 7.4` comes from and what happens if I leave it out."

## Pitfalls encountered during the work

- A batch file captured Vina's exit code after a `type` command, so failures were silently
  ignored; the exit code is now stored in a variable immediately after Vina runs.
- The first version of Figure 2 kept the protein cartoon and PyMOL drew dark slivers at the
  ribbon breaks on top of the ligand; the cartoon was removed.
- `pymol -cq script.py` resolves `__file__` inside the PyMOL package, not to the script, so
  path handling based on `__file__` failed; the extraction script is now run from the `prep/`
  directory with relative paths.
