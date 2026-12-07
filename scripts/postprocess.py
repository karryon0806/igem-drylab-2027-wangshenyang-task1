# -*- coding: utf-8 -*-
"""
Post-processing of the three PyMOL renders.

PyMOL produces the molecular rendering; this script adds the typographic layer
(panel letters, titles, the RMSD value, the colour legend, the hydrogen-bond
table and the residue callouts), which is the step the task describes as
"post-processing in Illustrator / Figma / Inkscape" - done here in code so that
it is reproducible.

Run from anywhere:
    python scripts/postprocess.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")

INK = (31, 45, 61)          # dark slate, used for all text
BLUE = (47, 93, 138)        # crystal pose
CORAL = (228, 80, 42)       # Vina pose
GOLD = (201, 162, 39)       # hydrogen bonds
LEADER = (150, 162, 172)    # thin callout lines


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    path = os.path.join("C:\\Windows\\Fonts", name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


CAPTION_H = 140


def add_caption(im, text):
    """Pad the render with a white band at the bottom and write a one-sentence caption."""
    w, h = im.size
    canvas = Image.new("RGB", (w, h + CAPTION_H), (255, 255, 255))
    canvas.paste(im, (0, 0))
    d = ImageDraw.Draw(canvas)
    f = font(36)
    d.text((70, h + 44), text, font=f, fill=INK)
    return canvas


def panel_letter(draw, letter, xy=(70, 40)):
    draw.text(xy, letter, font=font(84, bold=True), fill=INK)


def arrow(draw, start, end, colour=INK, width=7, head=26):
    draw.line([start, end], fill=colour, width=width)
    # arrow head
    import math
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    for sign in (+1, -1):
        a = ang + sign * math.radians(24)
        draw.line([end, (end[0] - head * math.cos(a), end[1] - head * math.sin(a))],
                  fill=colour, width=width)


def leader(draw, start, end, colour=LEADER, width=3):
    draw.line([start, end], fill=colour, width=width)
    draw.ellipse([end[0] - 5, end[1] - 5, end[0] + 5, end[1] + 5], fill=colour)


def badge(draw, xy, text, r=27):
    """Small white disc with a number, used for the H-bond callouts."""
    x, y = xy
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=INK, width=3)
    f = font(34, bold=True)
    w = draw.textlength(text, font=f)
    draw.text((x - w / 2, y - 22), text, font=f, fill=INK)


# --------------------------------------------------------------------------
# Figure 1 - overview
# --------------------------------------------------------------------------
def figure1():
    im = Image.open(os.path.join(FIG, "raw_fig1.png")).convert("RGB")
    d = ImageDraw.Draw(im)
    panel_letter(d, "A")

    # arrow pointing at the ligand (pixel position found with a probe render)
    tip = (958, 1108)
    tail = (800, 1300)
    arrow(d, tail, tip, width=9, head=30)
    d.text((430, 1315), "benzamidine", font=font(48, bold=True), fill=INK)

    im = add_caption(im, "Figure 1. Bovine trypsin with benzamidine (coral) bound in the S1 pocket, marked by the arrow.")
    im.save(os.path.join(FIG, "figure1_overview.png"), optimize=True)


# --------------------------------------------------------------------------
# Figure 2 - superposition
# --------------------------------------------------------------------------
def figure2():
    im = Image.open(os.path.join(FIG, "raw_fig2.png")).convert("RGB")
    d = ImageDraw.Draw(im)
    panel_letter(d, "B")

    big = font(76, bold=True)
    txt = "RMSD = 0.37 Å"
    w = d.textlength(txt, font=big)
    d.text(((2400 - w) / 2, 1300), txt, font=big, fill=INK)

    # colour legend
    fx = font(40)
    y1, y2 = 1450, 1530
    d.line([(760, y1), (900, y1)], fill=BLUE, width=12)
    d.text((930, y1 - 26), "crystal pose (experimental)", font=fx, fill=INK)
    d.line([(760, y2), (900, y2)], fill=CORAL, width=12)
    d.text((930, y2 - 26), "Vina top-ranked pose", font=fx, fill=INK)

    im = add_caption(im, "Figure 2. Crystal pose (blue) and Vina top-ranked pose (coral) overlaid; symmetry-corrected RMSD = 0.37 Å.")
    im.save(os.path.join(FIG, "figure2_superposition.png"), optimize=True)


# --------------------------------------------------------------------------
# Figure 3 - close-up
# --------------------------------------------------------------------------
def figure3():
    im = Image.open(os.path.join(FIG, "raw_fig3.png")).convert("RGB")
    d = ImageDraw.Draw(im)
    panel_letter(d, "C")

    # --- hydrogen-bond badges (positions from a probe render) --------------
    anchors = {"1": (1293, 1142), "2": (1097, 1178), "3": (891, 908), "4": (921, 1104)}
    for xy, n in [((1352, 1102), "1"), ((1034, 1226), "2"),
                  ((826, 880), "3"), ((852, 1146), "4")]:
        leader(d, xy, anchors[n], width=2)
        badge(d, xy, n)

    # --- hydrogen-bond table, top right ------------------------------------
    x0, y0, x1, y1 = 1480, 70, 2320, 380
    d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(255, 255, 255),
                        outline=(205, 212, 218), width=3)
    d.text((x0 + 28, y0 + 18), "Hydrogen bonds", font=font(34, bold=True), fill=INK)
    rows = [("1", "N1 ··· Ser190 OG", "2.9 Å"),
            ("2", "N1 ··· Asp189 OD2", "3.0 Å"),
            ("3", "N2 ··· Gly219 O", "2.9 Å"),
            ("4", "N2 ··· Asp189 OD1", "3.1 Å")]
    fr = font(31)
    for i, (n, desc, dist) in enumerate(rows):
        y = y0 + 78 + i * 52
        d.text((x0 + 30, y), n, font=font(31, bold=True), fill=INK)
        d.text((x0 + 70, y), desc, font=fr, fill=INK)
        d.text((x1 - 110, y), dist, font=fr, fill=INK)

    # --- residue callouts (anchor = CA, found with a probe render) ---------
    fb = font(38, bold=True)
    callouts = [("TRP215", (700, 236), (1284, 531)),
                ("GLY216", (628, 520), (916, 645)),
                ("VAL213", (1930, 890), (1773, 950)),
                ("GLY219", (300, 690), (571, 712)),
                ("ASP189", (742, 1672), (1017, 1601)),
                ("SER190", (1590, 1476), (1356, 1411))]
    for label, text_xy, anchor in callouts:
        leader(d, text_xy, anchor)
        d.text(text_xy, label, font=fb, fill=INK)

    im = add_caption(im, "Figure 3. Close-up of the S1 pocket; the four hydrogen bonds are numbered and listed in the table.")
    im.save(os.path.join(FIG, "figure3_closeup.png"), optimize=True)


if __name__ == "__main__":
    figure1()
    figure2()
    figure3()
    # the raw renders are intermediate: remove them so figures/ holds only the
    # three delivered images
    for n in (1, 2, 3):
        raw = os.path.join(FIG, f"raw_fig{n}.png")
        if os.path.exists(raw):
            os.remove(raw)
    print("figures written")
