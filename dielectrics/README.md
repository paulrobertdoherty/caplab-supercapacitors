# Dielectric capacitors by mass

**The strongest candidate in the main screen is a polymer containing calcium niobate nanosheets.** A modeled 5 µm P(VDF-HFP) film with 0.1 vol% Ca₂Nb₃O₁₀ and four graphene layers per electrode face reaches **1.70 Wh/kg**. Aluminum gives 1.69 Wh/kg in the same search. The small difference is well within the uncertainty of the inputs. For a first practical comparison I would use metallized polymer as the control.

The leading dielectric estimate is about **5%** of [CapLab's 33.71 Wh/kg carbon supercapacitor estimate](../README.md). The carbon device relies on mobile ions. These capacitors store energy in a dielectric between conductors. Thinning a perfect linear film increases capacitance, but at fixed field its allowable voltage drops in proportion to thickness. Energy per **dielectric volume** stays constant. Thickness still matters because measured breakdown fields and the fraction of the mass taken up by electrodes can change.

[Reference and sensitivity results](results/rankings.csv) · [Electrode comparisons](results/electrodes.csv) · [Inputs](films.csv) · [Evidence and sources](SOURCES.md) · [Offline explorer](index.html)

## Which material wins?

In the reference case each design has a 100 cm² footprint, 90% overlap, at most 1,000 parallel gaps and a 10 mm core limit. The model counts the full film, all electrode sheets, 5 g of packaging, 1 g of tabs and a hypothetical 100 g of cooling equipment for each cold cell. Terminal voltage is set to 60% of the source reference field times the gap thickness. That choice is a sensitivity assumption. The reference voltage of the winning polymer stack is 2,559 V, compared with 3.5 V in the earlier carbon study. Power conversion is excluded in both.

| Selected profile | Film or gap | Material at source endpoint, Wh/kg | Reference stack, Wh/kg | Height limit alone, Wh/kg |
|---|---:|---:|---:|---:|
| [Calcium niobate / P(VDF-HFP)](SOURCES.md#polymers) | 5 µm* | 5.60 | **1.698** | 1.754 |
| Unfilled P(VDF-HFP) | 5 µm* | 2.89 | 0.875 | 0.904 |
| [BN nanosheets / PVDF](SOURCES.md#polymers) | 5 µm* | 2.44 | 0.741 | 0.765 |
| [Amorphous Ba–Hf–O](SOURCES.md#hafnia) | 30 nm | 4.78 | 0.455 | 1.337 |
| [Polypropylene at 77 K](SOURCES.md#cryogenics) | 5 µm* | 3.16 | 0.307 | 0.473 |
| [Aluminum oxide](SOURCES.md#alumina) | 59 nm | 1.91 | **0.142** | 0.560 |
| [Hafnium oxide](SOURCES.md#hafnia) | 62 nm | 0.713 | 0.111 | 0.216 |
| [Strontium titanate at 77 K](SOURCES.md#cryogenics) | 8.3 µm | 0.266 | 0.0689 | 0.0713 |
| [CVD diamond](SOURCES.md#diamond) | 150 nm | 0.319 | **0.0476** | 0.0992 |
| [Single-crystal h-BN](SOURCES.md#boron) | 8 nm* | 1.23 | **0.0105** | 0.261 |
| [Liquid helium at 1.77 K](SOURCES.md#helium) | 440 µm | 0.0272 | 0.000723 | 0.000723 |

\* Assumed representative thickness. Ambient temperature applies unless specified. See [all 21 profiles](films.csv) for variants. The material column converts a measured discharge energy, calculated integral or linear estimate at a source field into Wh/kg of dielectric alone. Some endpoints are failure measurements. All stack columns are projections. The [height-only sensitivity](results/height_only.csv) removes the 1,000-gap limit. The resulting 158,679 gaps for alumina and 999,000 for h-BN illustrate the magnitude of the manufacturing assumption. It does not establish that such stacks are buildable.

### Diamond, alumina and h-BN

* **Alumina leads these three under the main assumptions.** The 59 nm version outperforms a 4.5 nm sample by packaged mass even though the thinner sample has a higher breakdown field. At 1,000 gaps, the 59 nm stack carries 1.888 g of dielectric against 6 g of fixed hardware. The 4.5 nm version carries just 0.144 g. Thin layers leave most of the allowed height unused.
* **Diamond has the most consequential unresolved measurement.** The main 150 nm film uses a [reported 4 MV/cm](https://www.sciencedirect.com/science/article/pii/0925963594903077). An [older metal/diamond/silicon report](SOURCES.md#diamond) claims over 25 MV/cm. Transferring 25 MV/cm to the modeled 200 nm film gives **2.15 Wh/kg** at the same 60% voltage factor, above the main winner. This exceptional profile needs independent large-area metal/diamond/metal measurements, including leakage and cycling. At the fixed modeled geometry, a comparable breakdown measurement around **22.2 MV/cm** would tie the polymer. The threshold follows the square root of the energy ratio.
* **h-BN looks more promising as a polymer additive here.** The discrete 8 nm film loses most of its mass advantage to overhead. A separate [3 nm probe measurement](https://doi.org/10.1021/acsaelm.1c00469) yields 8.46 Wh/kg of dielectric at its breakdown field but only 0.0271 Wh/kg in the reference extrapolation. Its projected stack and the high-field diamond case appear under “Include exceptional field reports” in the explorer.

### Does helium help?

Filling the electrode gap with liquid helium gives **0.00186 Wh/kg** at 1.77 K before charging cooling equipment to the design. Adding the illustrative 100 g allocation gives **0.000723 Wh/kg**. The fluid has low permittivity. Supporting its gap also requires much heavier plates than the metallized films in the comparison. Liquid helium outside a solid capacitor acts as a coolant. It does not set the permittivity of the solid film.

Cooling can help a particular material. The [polypropylene data](SOURCES.md#cryogenics) give 0.411 Wh/kg at 298 K and 0.904 Wh/kg at 77 K with no cooling mass charged. The cold design ties the warm one at about **61.8 g of additional cooling hardware**. For strontium titanate the corresponding allowance is 575 g, but even its cold cell only gives 0.0849 Wh/kg before cooling. See [cooling break-even masses](results/cooling.csv). These figures ignore refrigerator power and boil-off. No blanket low-temperature improvement is assigned to diamond, alumina or h-BN.

## Sensitivity to constraints

| Case | Highest main estimate | Interpretation |
|---|---:|---|
| Reference | CNO · 1.698 Wh/kg | 0.161 Wh in 95.06 g, 1,000 gaps, 9 m² summed active area |
| Thicker stack allowance, 10,000 gaps | CNO · 1.754 Wh/kg | The 10 mm core binds at 1,998 gaps |
| 100 V terminal limit | Ba–Hf–O · 0.455 Wh/kg | The 30 nm film needs only 21.6 V. The polymer's assumed 5 µm thickness hurts here. |
| Hypothetical stressed-area penalty | CNO · 0.383 Wh/kg | The optimum moves to 438 gaps |
| 40% voltage, steeper polymer derating | CNO · 0.302 Wh/kg | Energy is sensitive to the field dependence below the endpoint |
| 80% voltage | CNO · 3.019 Wh/kg | Higher failure risk is unquantified |

The [polymer study](https://doi.org/10.1038/s41524-021-00578-6) reports a **35.9 J/cm³ peak discharge**. The reference stack assumes that energy scales with field squared and that the same performance survives substitution of electrodes and scale-up. The [film thickness sensitivity](results/sensitivity.csv) spans 1.35–1.76 Wh/kg at 1–15 µm under that assumption. In contrast, the [Ba–Hf–O study](https://doi.org/10.1038/s41467-023-38847-1) reports an actual film discharge point near 56 J/cm³ at 60% of the peak field. The model uses it directly for metal electrodes at this voltage.

## Reproduce the study

From the repository root, use Python 3.10 or later. Open [index.html](index.html) inside this folder after downloading the repository to use the offline explorer.

```sh
python3 dielectrics/study.py
python3 dielectrics/check.py
python3 -m unittest discover -s tests -v
```

The two scripts accept `--data` for a directory containing [grid.json](grid.json) and [films.csv](films.csv), and `--out` for separate results. The main sweep scored **2,863,390** fitting stack and scenario combinations across eight cases, including exceptional reports. Counts repeat some geometries across cases. [The counts file](results/counts.csv) lists height rejections separately. The verifier re-derives the layer optimum in SI units for each of 1,720 electrode/profile/scenario combinations. It also calculates the height-only sensitivity for the reference scenario. Arithmetic agreement does not validate material extrapolations.

## Equations and assumptions

1. For linear dielectrics, the source energy density is ½ ε₀ k E². For materials with reported discharged or integrated energy, the code uses that endpoint directly and avoids applying efficiency twice. Energy in J/cm³ divided by 3.6 times density in g/cm³ gives Wh/kg of film. The voltage is the source field times thickness times the scenario fraction, subject to the optional voltage ceiling. The area case additionally multiplies voltage by max(1, total active area in cm²) raised to −1/15. This is a hypothetical Weibull sensitivity using a common 1 cm² normalization, with no fitted reliability claim.
2. Flat metal plates are shared between gaps, giving N+1 plates. Graphene uses two independent electrode faces per gap with like-polarity backs together, giving 2N faces. Liquid helium uses steel sheets. For graphene we approximate the two quantum capacitances in series with the gap. With effective areal film capacitance c = 2 u d / V² (SI units at the source endpoint), the film sees a fraction 1/(1+2c/Cq) of terminal voltage. Effective c for a nonlinear film is only a voltage-division proxy. Stored energy in the electrodes is excluded. Sensitivity to Cq is in [the sweep](results/sensitivity.csv).
3. Energy scales as the square of the actual field fraction, except for a cubic polymer stress case and the two-point Ba–Hf–O interpolation in field squared. The active volume is N × area × overlap × gap thickness. All dielectric and electrode material over the footprint contributes mass, including inactive edges. We divide total gap energy by total modeled mass. The grid optimizes gap count, electrode material and gauge, and compares film profiles at their assigned thickness. The scenarios set voltage and cooling assumptions.
4. At fixed electrode and field the objective is proportional to N/(a+bN), with a the fixed mass and b the incremental mass. It increases until a bound is hit. With an area penalty the numerator becomes N raised to 1−q. On that branch the continuous optimum is (1−q)a/(qb), with q = 2/15 in the default area case. The verifier checks nearby integers and boundaries.

The model omits fabrication substrates, large-area defect yields, edge field concentration, voltage-dependent quantum capacitance, resistance, leakage over time, self-healing, thermal stress, insulation clearances and detailed containment. A common hardware mass favors high-voltage devices that may need heavier packaging. The predictions are bounded by this catalog and these assumptions. They cannot establish a device rating or a universal maximum.
