# CapLab

CapLab searches for the highest stored energy per kilogram of **complete supercapacitor cell**. It compares symmetric carbon electrodes in a common pouch geometry and keeps published lithium-ion hybrid results separate.

**Start with holey graphene and a 1:1 mixture by mass of EMIMBF₄ and acetonitrile.** At an experimentally reported loading of 10 mg/cm² per face, this combination leads the reference search at **33.71 Wh/kg**. A separate [1 cm² laboratory cell](https://doi.org/10.1038/ncomms5554) reached **35.1 Wh/kg** including a parafilm seal. The larger pouch below is a calculation. Its performance and lifetime remain untested.

If a battery-type negative electrode is acceptable, the strongest whole-cell result in the [comparison set](data/benchmarks.csv) is **46.7 Wh/kg** for a [1,200 mAh lithium-ion capacitor with activated carbon and microcrystalline hard carbon](https://www.sciencedirect.com/science/article/pii/S1385894724013652). Its source normalizes to total cell mass. The search does not assume a constant capacitance for these hybrids.

[Open the data sources](SOURCES.md) · [Read the model](MODEL.md) · [Inspect the rankings](results/rankings.csv) · [Download the project](https://github.com/paulrobertdoherty/caplab-supercapacitors/archive/refs/heads/main.zip)

## [Dielectric capacitor study](dielectrics/README.md)

The second search examines diamond, aluminum oxide, h-BN, hafnia, polymer composites and cryogenic alternatives including liquid helium. The leading reference estimate is **1.70 Wh/kg** for calcium niobate nanosheets in a fluoropolymer. A separate high-field diamond extrapolation would reach 2.15 Wh/kg if a reported small-device result transfers to larger stacks. [Review the assumptions](dielectrics/SOURCES.md) or open the [offline dielectric explorer](dielectrics/index.html) after downloading the project.

## What changes the winner?

| Pouch design | Modeled Wh/kg | What would have to hold |
|---|---:|---|
| Commercial activated carbon, 2.7 V | 8.35 | Reference hardware and a 6.5 mg/cm² loading. A published pouch gave [7.80 Wh/kg](SOURCES.md#ac). |
| Holey graphene (HGF), 3.5 V | **33.71** | The [thick electrode performance](SOURCES.md#hgf) survives a larger, multilayer stack. |
| [76.5% YP80 in graphene](SOURCES.md#yp), neat EMIMBF₄, 4 V | **38.09** | The composite retains 181 F/g per electrode at a projected 8 mg/cm². |
| [Multiscale reduced graphene oxide](SOURCES.md#m), neat EMIMBF₄, 4 V | 26.98 | The study's electrolyte dose per active gram is retained in the reference pouch. |
| Same M-rGO with thinner hardware and reduced fill | **44.33** | The liquid dose falls from 1.749 to 0.734 mL/g without losing energy. This needs experimental verification. |

The reference HGF stack has **19 parallel gaps**, 20 aluminum foils at 15 µm, 16 µm polyolefin separators and a 100 cm² active footprint. Each face holds 10 mg/cm² of active material. The model gives 2,489 F and 4.235 Wh at 3.5 V. The 125.62 g cell contains 38.00 g of active graphene, 71.51 g of electrolyte, 8.42 g of foil, 1.69 g of separator and 6 g of pouch and tabs. **Electrolyte accounts for 57% of its mass.** At the same chemistry, the more capacitive 1 mg/cm² film reaches just 21.34 Wh/kg because it needs much more foil and separator per active gram.

### The decisive tests

1. **Measure YP80-G at realistic loading.** At 8 mg/cm² the reference design needs at least 88.5% of its assumed capacitance, about 160 F/g per electrode at 4 V, to equal HGF. With capacitance unchanged it would need about 3.76 V. The [loading sweep](results/loadings.csv) first passes HGF at 4.4 mg/cm² under the constant-capacitance assumption. Check leakage, voltage hold and cycling before relying on 4 V.
2. **Measure retained liquid and discharge energy together.** Keeping the M-rGO study's fill while thinning the hardware yields only 28.08 Wh/kg. Dropping the fill further gives the 44.33 projection. At that fixed mass M-rGO must keep 91.1% of its assumed energy to beat the thin-hardware YP80-G projection of 40.40 Wh/kg. The [published 99.5 Wh/L](SOURCES.md#m) is a dry-stack volume metric.
3. **Check ion inventory in HGF.** Changing the modeled ion reserve from 2× to 1.5× nominal charge raises HGF from 33.71 to 39.80 Wh/kg and reverses the reference ranking. The 2× choice comes from a different electrolyte. A comparison at matched discharge rate, voltage hold, cycle count and weighed pouch mass would resolve more than another round of grid refinement.

These thresholds change one factor at a time, with the other design fixed. At fixed capacitance, stopping discharge at half the initial voltage leaves 25% of stored energy in the cell. The 33.71 Wh/kg HGF estimate then becomes 25.28 Wh/kg before resistance and conversion losses.

## Search and verification

The deterministic grid covered **18,312,320 scenario evaluations**. Of these, 6,023,966 met the geometric limits. Counts include repeated geometries across scenarios. The model screens 15 profiles including loading and voltage variants. It optimizes film mass, collector gauge, separator, foil sharing and layer count. Each scenario fixes a different set of constraints.

| Scenario | Best at published loading | Best including projected loading |
|---|---:|---:|
| Reference | HGF · 33.71 | YP80-G · 38.09 |
| Thin hardware | HGF · 34.75 | YP80-G · 40.40 |
| Reduced fill | M-IL · 44.33 | M-IL · 44.33 |
| Lower ion reserve | HGF · 39.80 | HGF · 39.80 |
| Stress test | HGF · 19.64 | YP80-G · 24.39 |

All values are modeled Wh/kg. “Published loading” matches electrode mass per face only. None of these simulated complete stacks has been built by CapLab. The independent [continuous-loading calculation](results/continuous.csv) reproduces all 75 discrete profile maxima and the rejection counts. Its largest improvement within the loading bounds is 0.174%. This measures grid resolution alone.

Removing the loading ceiling in a separate [extrapolation](results/relaxed.csv) raises reduced-fill M-rGO to **48.18 Wh/kg** at 18.23 mg/cm², nearly three times the reported loading. That result assumes the same capacitance in a much thicker film, even though the source reports a decline at higher loading. It is excluded from the main rankings.

## Explore or rerun

After downloading and extracting the repository, open [index.html](index.html) locally. The explorer runs offline. Select a scenario and evidence filter, then a material for its mass breakdown and loading curve.

Python 3.10+ is sufficient for the optimizer, verifier and tests. There are no runtime packages to install.

```sh
python3 search.py
python3 verify.py
python3 -m unittest discover -s tests -v
```

To try other bounds, copy the inputs and keep the published results intact.

```sh
mkdir -p local-runs
cp -R data local-runs/trial
# Edit local-runs/trial/search.json or materials.csv.
python3 search.py --data local-runs/trial --out local-runs/output
python3 verify.py --data local-runs/trial --out local-runs/output
```

The explorer reads [results/study.js](results/study.js) from the default run. The CSV outputs give [all profile winners](results/rankings.csv), [winners at published loadings](results/reported.csv), [best geometry by loading](results/loadings.csv) and [rejection counts](results/counts.csv).

## Scope

The objective is nominal stored Wh/kg down to zero volts for a packaged cell. No pack electronics, balancing, cooling or external structure are included. Literature inputs come from different laboratory protocols. Rates, losses, self-discharge, manufacturability, gas generation and cycle life can change the ranking. The voltages reflect study conditions and do not establish operating ratings. These results are bounded by the catalog and model. Asymmetric pseudocapacitors and metal-ion hybrids would need their own charge-balanced discharge curves and mass models.

The [cryogenic strontium titanate comparison](SOURCES.md#cryogenic-comparison) gives about **0.27 Wh/kg of dielectric** near breakdown at 77 K, before electrodes and refrigeration. Solid dielectric capacitors and superconducting magnet assemblies have different storage mechanisms and mass boundaries.
