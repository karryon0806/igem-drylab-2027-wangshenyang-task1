# Figure 3 - close-up of the S1 pocket with contact residues and H-bonds
# Run from the repo root:  pymol -cq pymol/fig3.pml

load prep/receptor.pdb, protein
load docking/vina_out.pdbqt, poses
create docked, poses, 1, 1

hide everything
bg_color white
set ray_opaque_background, 0

# ---- protein backbone: very light context ----------------------------------
hide cartoon, protein
set cartoon_transparency, 1.0, protein

# ---- pocket side chains ----------------------------------------------------
select pocket, byres (protein within 4.5 of docked) and resi 189+190+213+215+216+219
show sticks, pocket and not elem H
set stick_radius, 0.16, pocket
color 0x4A5560, pocket and elem C
color 0x2F5D8A, pocket and elem N
color 0xC0392B, pocket and elem O
set stick_transparency, 0.0

# ---- ligand ----------------------------------------------------------------
show sticks, docked
set stick_radius, 0.28, docked
color 0xE4502A, docked and elem C
color 0x2F5D8A, docked and elem N
hide sticks, docked and elem H

# ---- hydrogen bonds --------------------------------------------------------
distance hb1, docked and name N1, protein and resi 190 and name OG
distance hb2, docked and name N1, protein and resi 189 and name OD2
distance hb3, docked and name N2, protein and resi 219 and name O
distance hb4, docked and name N2, protein and resi 189 and name OD1

set dash_color, 0xC9A227
set dash_width, 3.6
set dash_length, 0.30
set dash_gap, 0.26
hide labels, hb*
set dash_radius, 0.07



# ---- numbered H-bond callouts (1-4) ---------------------------------------
pseudoatom hb1num, pos=[-1.818, 11.184, 16.343]
pseudoatom hb2num, pos=[-2.433, 11.478, 14.552]
pseudoatom hb3num, pos=[-3.471, 15.403, 14.310]
pseudoatom hb4num, pos=[-3.456, 13.257, 13.726]
label hb1num, "1"
label hb2num, "2"
label hb3num, "3"
label hb4num, "4"
set label_size, 22
set label_color, 0x1A1A1A
set label_outline_color, white
set label_outline, 1

# ---- framing ---------------------------------------------------------------
orient (byres (protein within 6.0 of docked))
turn x, -12
turn y, 8
zoom docked, 6.8

set antialias, 2
set ray_shadows, 1
set ambient, 0.32
set direct, 0.62
set specular, 0.22
set shininess, 40
set ray_trace_mode, 0

png figures/raw_fig3.png, width=2400, height=1800, dpi=300, ray=1
