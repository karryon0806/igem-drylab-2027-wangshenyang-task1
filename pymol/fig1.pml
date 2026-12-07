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

color 0x3E6DB5, protein and ss H
color 0xD9A227, protein and ss S
color 0xAFC0CC, protein and ss L+

# ---- ligand ----------------------------------------------------------------
show sticks, ligand
set stick_radius, 0.28, ligand
color 0xE4502A, ligand and elem C
color 0x1F4E79, ligand and elem N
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
set ray_shadow_decay_factor, 0.05
set ambient, 0.55
set direct, 0.50
set specular, 0.35
set shininess, 45
set ray_trace_mode, 0

png figures/raw_fig1.png, width=2400, height=1800, ray=1
