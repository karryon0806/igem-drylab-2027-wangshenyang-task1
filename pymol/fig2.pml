# Figure 2 - superposition of the crystal pose and the Vina top-ranked pose
# Run from the repo root:  pymol -cq pymol/fig2.pml

load prep/receptor.pdb, protein
load prep/ligand.pdb, crystal
load docking/vina_out.pdbqt, poses
create docked, poses, 1, 1

hide everything
bg_color white
set ray_opaque_background, 0

# ---- protein: muted ribbon, context only -----------------------------------
hide cartoon, protein

# ---- crystal pose: thin sticks ---------------------------------------------
show sticks, crystal and not elem H
set stick_radius, 0.12, crystal
color 0x2F5D8A, crystal and elem C
color 0x2F5D8A, crystal and elem N

# ---- Vina pose: thicker sticks + small spheres, so the two are separable ---
show sticks, docked and not elem H
set stick_radius, 0.16, docked
color 0xE2603F, docked and elem C
color 0xE2603F, docked and elem N
show spheres, docked and elem C
set sphere_scale, 0.16, docked and elem C

# ---- framing ---------------------------------------------------------------
orient crystal
turn y, -12
center crystal
zoom crystal, 2.7


set antialias, 2
set ray_shadows, 0
set ambient, 0.45
set direct, 0.62
set specular, 0.2
set shininess, 40
set ray_trace_mode, 0

png figures/figure2_superposition.png, width=2400, height=1800, dpi=300, ray=1
