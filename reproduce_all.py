#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Regenerate every figure of the paper and of the Supplementary Material.

Running this file from anywhere writes the sixteen figures (six main figures
and eight supplementary figures, each as 1200 or 400 dpi PNG and as a
single-page vector PDF) into ``output/figures/`` under the file names used in
the manuscript, cropped to a 1 mm white margin exactly as in the submitted
files.

Two kinds of figure are produced:

* matplotlib panels (Figs. 5, S1-S4 and S5-S8), drawn directly from the CSV
  tables in ``data/`` and the per-case files in ``cases/``;
* HTML/SVG panels (Figs. 1, 2, 3, 4 and 6), rendered by a Chromium-based
  browser through Playwright at 1200 dpi and printed to vector PDF.

Requirements:  pip install -r requirements.txt
The HTML panels need Playwright and an installed Edge or Chrome (or run
``playwright install chromium`` once).  See README.md.

Usage:
    python reproduce_all.py
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "output", "figures")

# (script, short description) in dependency order
STEPS = [
    ("figures_src/fig2_binary.py", "binary coverage maps at -43 dBm (Fig. S3)", False),
    ("figures_src/figS1_threshold.py", "threshold sweep of fixed weights (Fig. S1)", False),
    ("figures_src/figS2_fields.py", "three-field coverage maps (Fig. S2)", False),
    ("figures_src/figS4_diffmaps.py", "difference maps (Fig. S4)", False),
    ("figures_src/fig_cuts.py", "main-lobe cuts at both sites (Fig. S5 and main-text cuts)", False),
    ("figures_src/fig3_ledger.py", "site bracket and two-term ledger (Fig. S6)", False),
    ("figures_src/fig7_dupol.py", "dual-polarized launch (Fig. S7)", False),
    ("figures_src/fig6_projection.py", "projection mismatch and angular anatomy (Fig. S8)", False),
    ("figures_src/fig7_mainlobe.py", "main-lobe cuts of the optimized apertures (Fig. 5)", False),
    ("figures_src/fig3_iteration_html.py", "build Fig. 3 HTML", False),
    ("figures_src/fig3_iteration_export.py", "export Fig. 3 PNG + PDF", True),
    ("figures_src/weight_ascent_html.py", "build Fig. 4 HTML", False),
    ("figures_src/weight_ascent_export.py", "export Fig. 4 PNG + PDF", True),
    ("figures_src/weight_maps_html.py", "build Fig. 6 HTML", False),
    ("figures_src/weight_maps_export.py", "export Fig. 6 PNG + PDF", True),
    ("figures_src/fig1/export.py", "export Fig. 1 PNG + PDF", True),
    ("figures_src/fig2/export.py", "export Fig. 2 PNG + PDF", True),
]

# output name -> (generated PNG, generated PDF, nominal PNG dpi)
# The nominal dpi is only used for the 1 mm crop padding; it is also written
# into the PNG pHYs chunk of the HTML-exported rasters.
FIGURES = [
    ("fig1_contrast", "figures_src/fig1/fig1_v66_en_1200dpi.png",
     "figures_src/fig1/fig1_v66_en.pdf", 1200.0),
    ("fig2_power", "figures_src/fig2/fig2_v7_en_1200dpi.png",
     "figures_src/fig2/fig2_v7_en.pdf", 1152.0),
    ("fig3_iteration", "fig3_iteration_deliver/fig3_iteration_1200dpi.png",
     "fig3_iteration_deliver/fig3_iteration.pdf", 1200.0),
    ("fig4_weight_ascent", "weight_ascent_deliver/weight_ascent_iterations_1200dpi.png",
     "weight_ascent_deliver/weight_ascent_iterations.pdf", 1200.0),
    ("fig5_mainlobe", "manuscript/figures/fig5_mainlobe.png",
     "figures_upload/fig5_mainlobe.pdf", 1200.0),
    ("fig6_weights", "weight_maps_deliver/weight_maps_1200dpi.png",
     "weight_maps_deliver/weight_maps.pdf", 1200.0),
    ("figS1_threshold", "supplementary/figures/figS1_threshold.png",
     "supplementary/figures/figS1_threshold.pdf", 400.0),
    ("figS2_fields", "supplementary/figures/figS2_fields.png",
     "supplementary/figures/figS2_fields.pdf", 400.0),
    ("figS3_binary43", "supplementary/figures/figS3_binary43.png",
     "supplementary/figures/figS3_binary43.pdf", 400.0),
    ("figS4_diffmaps", "supplementary/figures/figS4_diffmaps.png",
     "supplementary/figures/figS4_diffmaps.pdf", 400.0),
    ("figS5_cuts_site2", "supplementary/figures/figS5_cuts_site2.png",
     "supplementary/figures/figS5_cuts_site2.pdf", 400.0),
    ("figS6_ledger", "manuscript/figures/fig3_ledger.png",
     "figures_upload/fig3_ledger.pdf", 400.0),
    ("figS7_dupol", "manuscript/figures/fig7_dupol.png",
     "figures_upload/fig7_dupol.pdf", 400.0),
    ("figS8_projection", "manuscript/figures/fig6_projection.png",
     "figures_upload/fig6_projection.pdf", 400.0),
]


# PNG padding in mm; all figures use 1 mm except Fig. 2, whose submitted PNG
# was trimmed to 0.33 mm.
PAD_PNG = {"fig2_power": 0.33}


def run_step(script, desc, is_html):
    env = dict(os.environ)
    env.setdefault("MPLBACKEND", "Agg")
    print("\n== %s\n   %s" % (desc, script), flush=True)
    cmd = [sys.executable, os.path.join(ROOT, script)]
    r = subprocess.run(cmd, cwd=ROOT, env=env)
    if r.returncode != 0:
        print("\nFAILED: %s" % script)
        if is_html:
            print("The HTML/SVG figures need Playwright and a Chromium-based browser:")
            print("    pip install playwright       # then use Edge/Chrome, or: playwright install chromium")
        raise SystemExit(r.returncode)


def main():
    os.makedirs(OUT, exist_ok=True)
    for script, desc, is_html in STEPS:
        run_step(script, desc, is_html)

    # crop tool lives in tools/
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import crop_whitespace as cw
    have_fitz = True
    try:
        import fitz  # noqa: F401
    except ImportError:
        have_fitz = False

    print("\n== assembling %s" % os.path.relpath(OUT, ROOT))
    print("%-20s %6s x %-6s  %8s  %8s" % ("figure", "width", "height", "png MB", "pdf MB"))
    missing = []
    for name, png_src, pdf_src, nominal_dpi in FIGURES:
        png_src = os.path.join(ROOT, png_src)
        pdf_src = os.path.join(ROOT, pdf_src)
        if not (os.path.exists(png_src) and os.path.exists(pdf_src)):
            missing.append(name)
            print("%-20s MISSING (%s)" % (name, png_src))
            continue
        png_dst = os.path.join(OUT, name + ".png")
        pdf_dst = os.path.join(OUT, name + ".pdf")
        shutil.copyfile(png_src, png_dst)
        shutil.copyfile(pdf_src, pdf_dst)
        cw.DPI_BY_NAME[name + ".png"] = nominal_dpi
        cw.crop_png(png_dst, PAD_PNG.get(name, 1.0))
        if have_fitz:
            cw.crop_pdf(pdf_dst, 1.0)
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(png_dst)
        print("%-20s %6d x %-6d  %8.2f  %8.2f"
              % (name, im.width, im.height,
                 os.path.getsize(png_dst) / 1e6, os.path.getsize(pdf_dst) / 1e6))
        im.close()
    if not have_fitz:
        print("(PyMuPDF not available: PDFs were copied without the optional crop)")
    if missing:
        raise SystemExit("missing generated figures: %s" % ", ".join(missing))
    print("\nAll %d figures written to %s" % (len(FIGURES), OUT))


if __name__ == "__main__":
    main()
