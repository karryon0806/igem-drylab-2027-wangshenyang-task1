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
color 0xE2603F, docked and elem C
color 0x2F5D8A, docked and elem N
hide sticks, docked and elem H

# ---- hydrogen bonds --------------------------------------------------------
distance hb1, docked and name N1, protein and resi 190 and name OG
distance hb2, docked and name N1, protein and resi 189 and name OD2
distance hb3, docked and name N2, protein and resi 219 and name O
distance hb4, docked and name N2, protein and resi 189 and name OD1

set dash_color, 0xC9A227
set dash_width, 2.6
set dash_length, 0.30
set dash_gap, 0.28
set dash_radius, 0.05
hide labels, hb*
set label_size, 18
set label_color, 0x2C3E50

# ---- residue labels --------------------------------------------------------
label pocket and name CA and (resi 189+190+215+216+219+213), "%s%s" % (resn, resi)
set label_font_id, 7
set label_outline_color, white
set label_connector, 1
set label_connector_color, 0x9AA7B0
set label_connector_width, 1.2
set label_position, (0.0, 2.6, 0.0)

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

png figures/figure3_closeup.png, width=2400, height=1800, dpi=300, ray=1
