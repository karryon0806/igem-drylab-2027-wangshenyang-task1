# Figure 1 - overview of bovine trypsin with benzamidine bound in the S1 pocket
# Run from the repo root:  pymol -cq pymol/fig1.pml

load prep/receptor.pdb, protein
load prep/ligand.pdb, ligand

hide everything
bg_color white
set ray_opaque_background, 0

# ---- protein: ribbon, custom two-tone palette ------------------------------
show cartoon, protein
set cartoon_fancy_helices, 1
set cartoon_smooth_loops, 1
set cartoon_side_chain_helper, 1
set cartoon_oval_length, 1.15
set cartoon_transparency, 0.0, protein

color 0x5B7DB1, protein and ss H
color 0xC2A24A, protein and ss S
color 0x9FAEB8, protein and ss L+

# ---- ligand ----------------------------------------------------------------
show sticks, ligand
set stick_radius, 0.28, ligand
color 0xE2603F, ligand and elem C
color 0x2F5D8A, ligand and elem N
show spheres, ligand and elem C
set sphere_scale, 0.22, ligand and elem C

# ---- framing: centre the pocket, fit the whole protein ---------------------
orient protein
turn y, 18
turn x, 4
center ligand
zoom protein, 0.78

set antialias, 2
set ray_shadows, 1
set ray_shadow_decay_factor, 0.1
set ambient, 0.30
set direct, 0.65
set specular, 0.25
set shininess, 45
set ray_trace_mode, 0

png figures/figure1_overview.png, width=2400, height=1800, ray=1
