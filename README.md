# DEFID reproducibility package

Code and data for the manuscript **"Environmental-functional-driven inverse design: a paradigm for antenna design, demonstrated on spatial coverage"** (Qi Yao et al.).

The package reproduces every numerical figure of the main text and the Supplementary Materials, every entry of the numerical tables, and the headline numbers quoted in the abstract. All values come from one deterministic 6 GHz urban ray-tracing case (two transmitter positions, two thresholds, four cylindrical apertures of 64, 128, 256 and 512 elements).

## Contents

| Path | Content |
|---|---|
| `data/` | Aggregated CSV files for the sixteen cases and the two companion sweeps (dual-polarized launch, fixed-radius/fixed-height density scan), plus uniform-power maps and iteration histories. |
| `cases/P1/`, `cases/P2/` | Per-case outputs: `coverage_rx_<case>.csv` (per-location received power and coverage indicators for the three launch fields) and, for the `-63 dBm` cases, the optimized complex excitation weights `arr_weights_<size>_m63.csv`. |
| `cases/patterns/` | Far-field pattern JSON files (aperture-free optimum and optimized arrays) used for the projection/angular-anatomy figure. |
| `cases/scene/` | Receiving-grid and building geometry (`rx_building_inside.mat`, SceneInfo). |
| `figures_src/` | Python plotting scripts for Figs. 2-6 and S1-S8. |
| `figures_upload/`, `supplementary/figures/`, `manuscript/figures/` | Output directories used by the scripts; `figures_upload/` also holds the six main-text figure PDFs. |
| `verify_numbers.py` | Recomputes and checks the headline numbers, the bracket, the ledger and the monotonicity statements from `data/`. |
| `data/table4_cost.csv` | Cost metrics of Table 4 (Gram condition numbers, optimization wall time, worst swept coverage) extracted from the operator and optimization logs. |

## Environment and quick check

Requires Python 3.9 or newer.

```bash
pip install -r requirements.txt
python verify_numbers.py
```

The verification script prints the four condition-size brackets, the site and aperture terms, the dual-polarized residual and the drift bounds across the four aperture classes, and asserts the two monotonicity statements of the paper (optimized coverage increases and the aperture term decreases with element count in all four position-threshold conditions).

## Urban propagation model and path sets

The scene is a 1.10 km x 1.10 km urban district of 10,098 triangular facets, with a transmitter at 37 dBm and 6 GHz and a 220 x 220 receiving grid at 5 m spacing and 1 m height (12,351 locations inside closed buildings excluded; 36,049 counted locations).

The deterministic path set at each receiving location contains:

- the line-of-sight path;
- paths with one, two or three reflections;
- paths with one or two diffractions;
- paths with one diffraction combined with one reflection;

and **all of these combinations are included**. The path sets were produced by a deterministic full-polarization ray tracer (DTRT 2.09/2.11) run in recompute mode, exporting one record per path with departure direction, delay, complex polarimetric transfer and received power, at two transmitter positions (18,576,749 and 22,066,995 paths). No abbreviation such as "1R" or "1D1R" is used in the paper; the interaction types are always written out.

The DTRT binaries, project files and licence server are **not** redistributed here. The raw per-path exports and the sparse site operators (hundreds of megabytes per case) are also omitted because of size; they are available from the corresponding author on reasonable request. Everything needed to reproduce the reported results from the stored operators - per-location powers, coverage indicators, optimized weights, aggregate tables and figures - is included in this package.

## Figure reproduction

Run from the repository root. Optional Chromium/Playwright export steps are only needed to render the HTML/SVG figures to high-resolution PNG/PDF.

| Manuscript figure | Script | Packaged inputs | Output |
|---|---|---|---|
| Fig. 1 | schematic (no plotting script); numbers from `data/cases16.csv` and `data/figS6_iterations.csv` | `figures_upload/fig1_contrast.pdf` is the published panel |
| Fig. 2 | `figures_src/fig2_binary.py` | `cases/P1, P2/*/coverage_rx_*.csv`, `data/uniform_power_*.csv` | `manuscript/figures/fig2_binary.png`, `figures_upload/fig2_binary.pdf` |
| Fig. 3 | `figures_src/fig3_iteration_html.py` (+ `fig3_iteration_export.py`) | `data/figS6_iterations.csv` | `fig3_iteration_deliver/fig3_iteration.html` |
| Fig. 4 | `figures_src/weight_ascent_html.py` (+ `weight_ascent_export.py`) | `data/weight_ascent_iterations.csv` | `weight_ascent_deliver/weight_ascent_iterations.html` |
| Fig. 5 | `figures_src/fig7_mainlobe.py` | `data/cuts16.csv` | `manuscript/figures/fig5_mainlobe.png`, `figures_upload/fig5_mainlobe.pdf` |
| Fig. 6 | `figures_src/weight_maps_html.py` (+ `weight_maps_export.py`) | `cases/P{1,2}/*/arr_weights_*.csv`, `data/cases16.csv` | `weight_maps_deliver/weight_maps.html` |
| Fig. S1 | `figures_src/figS1_threshold.py` | `data/ceiling_curves.csv`, `data/threshold_sweep_all.csv`, `data/cases16.csv` | `supplementary/figures/figS1_threshold.pdf` |
| Fig. S2 | `figures_src/figS2_fields.py` | `cases/P1, P2/*/coverage_rx_*.csv`, `cases/scene/rx_building_inside.mat` | `supplementary/figures/figS2_fields.pdf` |
| Fig. S3 | `figures_src/fig2_binary.py` (second call, -43 dBm) | same as Fig. 2 | `supplementary/figures/figS3_binary43.pdf` |
| Fig. S4 | `figures_src/figS4_diffmaps.py` | `cases/P1, P2/*/coverage_rx_*.csv`, `cases/scene/rx_building_inside.mat` | `supplementary/figures/figS4_diffmaps.pdf` |
| Fig. S5 | `figures_src/fig_cuts.py` | `data/cuts16.csv` | `figures_upload/fig_cuts.pdf` |
| Fig. S6 | `figures_src/fig3_ledger.py` | `data/cases16.csv`, `data/conditions.csv` | `figures_upload/fig3_ledger.pdf` |
| Fig. S7 | `figures_src/fig7_dupol.py` | `data/dupol.csv`, `data/dupol_angle.csv` | `figures_upload/fig7_dupol.pdf` |
| Fig. S8 | `figures_src/fig6_projection.py` | `data/projection_mismatch.csv`, `data/cases16.csv`, `cases/patterns/*.json` | `figures_upload/fig6_projection.pdf` |

Example:

```bash
python figures_src/fig3_ledger.py
python figures_src/fig7_mainlobe.py
python figures_src/weight_maps_html.py
```

The scripts write PNG at the resolution used in the study (400 dpi) and vector PDF. The manuscript versions of Figs. 2 and 3-6 were trimmed of white margins in the original project; trimming does not change any data.

## Table reproduction

| Table | Input | Notes |
|---|---|---|
| Table 1 (coverage ledger) | `data/conditions.csv`, `data/cases16.csv` | columns `Ciso`, `Cgrid64...512`, `Cpt64...512`, `siteTerm...`, `apTerm...`, `total...` |
| Table 2 (sixteen cases) | `data/cases16.csv` | columns `uniform`, `projection`, `optimized`, `gainVsUniform`, `gapToCgrid` |
| Table 3 (beam and energy diagnostics) | `data/cases16.csv` | `peakDbi`, `sol3_sr`, `sol6_sr`, `activeFraction`, `corrActive`, `rtPeakDbi`, `rtSol3_sr` |
| Table 4 (cost and trade-offs) | `data/table4_cost.csv`, `data/cases16.csv` | condition numbers, wall time, worst swept coverage and marginal cost per point |
| Table S1 (aperture geometry) | definitional geometry of the four cylinders | fixed pitches 0.5 wavelength and 0.6 wavelength, radii and heights listed in Methods |
| Table S2 (complete diagnostics) | `data/cases16.csv` | same columns as Table 3 |
| Table S3 (threshold sweep) | `data/threshold_sweep_all.csv` | fixed weight sets at thresholds -75 to -40 dBm |
| Table S4 (calibration and pointwise ceiling) | `data/cpt_results.csv` | `C_DB`, `CptPct`, percentiles |
| Table S5 (dual-polarized launch) | `data/dupol.csv`, `data/dupol_angle.csv` | scalar versus dual-polarized coverage terms |
| Table S6 (scene and path operator) | `data/cpt_results.csv`, `cases/P1/`, `cases/P2/` coverage files | scene counts, calibration, budgets |
| Table S7 (fixed-radius, fixed-height scan) | `data/fixedrh.csv` | density scan at common budget B8 |
| Table S8 (transfer matrix) | statement-level table (operators for other environmental functionals) | no numerical data |

## Data dictionary (main aggregated files)

- `cases16.csv`: one row per position-threshold-aperture case. `uniform`, `projection`, `optimized`, `Cgrid`, `Cpt` are percentages of the 36,049 counted locations; `gapToCgrid`, `siteTerm`, `totalGap` are percentage points; `peakDbi`, `sol3_sr`, `sol6_sr` are optimized-pattern diagnostics; `rtPeakDbi`, `rtSol3_sr` refer to the aperture-free optimum at the reference budget.
- `conditions.csv`: ledger values for the four position-threshold conditions at 64, 128, 256 and 512 elements.
- `ceiling_curves.csv`: threshold from -80 to -40 dBm of `Cpt`, `Cgrid`, optimized coverage and isotropic baseline for both sites.
- `threshold_sweep_all.csv`: fixed-weight yields from -75 to -40 dBm for all sixteen cases.
- `cpt_results.csv`: calibration offset `C_DB`, pointwise ceiling `CptPct`, power percentiles, budget per case.
- `dupol.csv`, `dupol_angle.csv`: dual-polarized companion cases: `Cgrid`, scalar `Csc`, vector `Cvec`, `ddim`, `dpol`, `dap`, and the angle-domain bound.
- `fixedrh.csv`: fixed-radius/height density scan (`N`, `Ndof`, `ratio`, `uniform`, `best`).
- `projection_mismatch.csv`: projection matching `eta_proj` for the sixteen cases.
- `uniform_power_P*_{43,63}.csv`: per-location power of the uniform `w=1` 512-element array, used in Fig. 2 and Fig. S3.
- `figS6_iterations.csv`, `weight_ascent_iterations.csv`: per-iteration best-so-far coverage of the aperture-free and excitation optimizations (386 iterations per case).
- `cuts16.csv`: azimuth main-lobe cuts for the optimized arrays and the aperture-free bound.
- `table4_cost.csv`: Table 4 cost ledger.

## Notes

- All yields are exact fractions of the fixed 36,049 counted locations over one deterministic path set; no sampling confidence interval applies.
- Small point differences are bounded by the start-to-start spread of the optimizer (0.32 points at the aperture-free stage, 0.63 points at the weight stage).
- The 12,351 interior locations are excluded from every count, statistic and map.
- The full-wave element patterns come from a commercial finite-integration solver; the element manifolds and array weight files needed to reproduce the reported optima are represented here by the optimized weights and per-case coverage files.

## Contact

Corresponding author: Qi Yao, School of Electronic and Information Engineering, Ankang University, Ankang 725000, China. Email: dzxxyq@aku.edu.cn.
