"""
Step 1 - Split the 3PTB crystal structure into receptor and ligand.

PyMOL is used because it is one of the three required tools and because it is
the most visual way to remove unwanted components: you can open 3PTB.pdb,
hide/show the water and calcium, and confirm by eye that nothing else is lost.

What this script does
---------------------
1. Load 3PTB.pdb (bovine trypsin + benzamidine + Ca2+ + 62 water molecules).
2. Remove water (resn HOH) and the calcium ion (resn CA), exactly as the task
   table requires for the 3PTB system.
3. Save the protein (chain A) as receptor.pdb and the benzamidine (resn BEN)
   as ligand.pdb.
4. Print the ligand centroid and its longest dimension, which are used later
   to place the Vina search box.

Run (from this folder)
---
    pymol -cq 01_extract.py
"""

from pymol import cmd, finish_launching

finish_launching(["pymol", "-cq"])

# run from this directory (run_prep.bat does that for you)
cmd.load("3PTB.pdb", "raw")

n_all = cmd.count_atoms("all")
n_water = cmd.count_atoms("resn HOH")
n_ca = cmd.count_atoms("resn CA")
n_ben = cmd.count_atoms("resn BEN")
print(f"[input ] total atoms      : {n_all}")
print(f"[input ] water molecules  : {n_water}")
print(f"[input ] calcium ions     : {cmd.count_atoms('resn CA and elem Ca')}")
print(f"[input ] benzamidine atoms: {n_ben}")

if n_ben == 0:
    raise SystemExit("no BEN ligand found - is this really 3PTB?")

cmd.remove("resn HOH")
cmd.remove("resn CA")

# The protein is the polymer part; the ligand is everything that is BEN.
cmd.create("receptor", "polymer")
cmd.create("ligand", "resn BEN")

print(f"[output] receptor atoms   : {cmd.count_atoms('receptor')}")
print(f"[output] ligand heavy atoms: {cmd.count_atoms('ligand')}")

cmd.save("receptor.pdb", "receptor")
cmd.save("ligand.pdb", "ligand")

# --- geometry of the crystal ligand, used to size and centre the grid box ---
coords = []
cmd.iterate_state(1, "ligand", "coords.append((x, y, z))", space={"coords": coords})

cx = sum(c[0] for c in coords) / len(coords)
cy = sum(c[1] for c in coords) / len(coords)
cz = sum(c[2] for c in coords) / len(coords)

longest = 0.0
for i in range(len(coords)):
    for j in range(i + 1, len(coords)):
        d = sum((coords[i][k] - coords[j][k]) ** 2 for k in range(3)) ** 0.5
        longest = max(longest, d)

print(f"[box   ] ligand centroid : ({cx:.3f}, {cy:.3f}, {cz:.3f})")
print(f"[box   ] longest dimension: {longest:.2f} A")
print("[box   ] 22 A box chosen   : roughly 3x the longest dimension, "
      "as recommended by the task (22-26 A)")
