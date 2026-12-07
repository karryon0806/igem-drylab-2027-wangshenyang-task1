"""
Step 3 - RMSD between the Vina top-ranked pose and the crystal pose.

Why this script is not a one-liner
---------------------------------
A naive "atom i of the pose vs atom i of the crystal" comparison is wrong for
any molecule with internal symmetry, and benzamidine has two of them:

  1. The two amidinium nitrogens (N1 / N2) are chemically equivalent - the
     whole -C(NH2)2+ group can be turned 180 degrees about the C1-C bond.
  2. The benzene ring can be turned 180 degrees about the C1-C4 axis
     (C2 <-> C6, C3 <-> C5); this is a real C2 rotation, not a reflection.

Vina writes the pose with whatever atom order it likes, so the labelling of
equivalent atoms is arbitrary. The physically meaningful number is therefore
the *minimum* RMSD over all labelings that describe the same molecule
("symmetry-corrected RMSD"). We report both numbers: the naive one is what you
get if you trust the file order, the corrected one is the real deviation.

Run
---
    python rmsd.py
"""

import itertools
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "analysis")
LIGAND_PDB = os.path.join(HERE, "..", "prep", "ligand.pdb")
POSE_PDBQT = os.path.join(HERE, "..", "docking", "vina_out.pdbqt")
REPORT = os.path.join(HERE, "rmsd_report.txt")


def read_pdb_ligand(path, resn="BEN"):
    """Heavy atoms of the crystal ligand, keyed by PDB atom name."""
    atoms = {}
    for line in open(path):
        if line.startswith(("ATOM", "HETATM")) and line[17:20].strip() == resn:
            name = line[12:16].strip()
            element = (line[76:78].strip() or name[0]).upper()
            if element == "H":
                continue
            atoms[name] = np.array([float(line[30:38]),
                                    float(line[38:46]),
                                    float(line[46:54])])
    return atoms


def read_pdbqt_model(path, model=1):
    """Heavy atoms of one MODEL in a Vina output file, keyed by atom name."""
    atoms = {}
    current = None
    for line in open(path):
        if line.startswith("MODEL"):
            current = int(line.split()[1])
        elif line.startswith("ENDMDL"):
            current = None
        elif current == model and line.startswith(("ATOM", "HETATM")):
            name = line[12:16].strip()
            ad_type = line[77:79].strip()
            if ad_type in ("H", "HD"):
                continue
            atoms[name] = np.array([float(line[30:38]),
                                    float(line[38:46]),
                                    float(line[46:54])])
    return atoms


def rmsd(ref, pose):
    return float(np.sqrt(((ref - pose) ** 2).sum(axis=1).mean()))


def main():
    crystal = read_pdb_ligand(LIGAND_PDB)
    docked = read_pdbqt_model(POSE_PDBQT)

    names = sorted(crystal)
    if set(names) != set(docked):
        raise SystemExit(f"atom sets differ:\n crystal={sorted(crystal)}\n pose={sorted(docked)}")

    ref = np.array([crystal[n] for n in names])
    xyz = np.array([docked[n] for n in names])
    pos = {n: i for i, n in enumerate(names)}

    # All automorphisms that are true symmetry operations of benzamidinium.
    swap_n = ["N1", "N2"]
    ring_flip = [("C2", "C6"), ("C3", "C5")]

    results = []
    for do_n, do_ring in itertools.product([False, True], repeat=2):
        perm = list(range(len(names)))
        if do_n:
            perm[pos["N1"]], perm[pos["N2"]] = perm[pos["N2"]], perm[pos["N1"]]
        if do_ring:
            for a, b in ring_flip:
                perm[pos[a]], perm[pos[b]] = perm[pos[b]], perm[pos[a]]
        value = rmsd(ref, xyz[perm])
        label = ("N1/N2 swapped" if do_n else "N kept") + ", " + \
                ("ring flipped" if do_ring else "ring kept")
        results.append((value, label, perm))

    results.sort()
    best, best_label, best_perm = results[0]
    naive = rmsd(ref, xyz)  # identity labelling = file order happens to match

    per_atom = np.sqrt(((ref - xyz[best_perm]) ** 2).sum(axis=1))

    lines = []
    lines.append("RMSD report - 3PTB / benzamidine re-docking")
    lines.append("=" * 46)
    lines.append(f"crystal ligand : {os.path.relpath(LIGAND_PDB, ROOT)}")
    lines.append(f"docked pose    : {os.path.relpath(POSE_PDBQT, ROOT)} (MODEL 1)")
    lines.append("")
    lines.append("RMSD over all labelings of the same molecule:")
    for value, label, _ in sorted(results):
        lines.append(f"  {value:6.3f} A   ({label})")
    lines.append("")
    lines.append(f"naive RMSD (identity labelling) : {naive:.3f} A")
    lines.append(f"symmetry-corrected RMSD         : {best:.3f} A   <- report this one")
    lines.append(f"best labeling                   : {best_label}")
    lines.append("")
    lines.append("Per-atom deviation under the best labeling:")
    lines.append("  atom   deviation (A)")
    for name, dev in zip(names, per_atom):
        lines.append(f"  {name:<5s}  {dev:8.3f}")
    lines.append("")
    verdict = "SUCCESS" if best < 2.0 else "FAILURE"
    lines.append(f"2 A convention: {best:.2f} A < 2.0 A  ->  {verdict}")
    text = "\n".join(lines)
    print(text)
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")


if __name__ == "__main__":
    main()
