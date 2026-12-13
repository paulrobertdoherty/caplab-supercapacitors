# Model and reproducibility

## Objective and constraints

CapLab estimates low-rate stored energy per packaged mass for symmetric room-temperature carbon cells. It uses equilibrium lumped capacitance. Each entry in [the catalog](data/materials.csv) represents one measured material and electrolyte combination with the normalization described in [the evidence notes](SOURCES.md). There is no search over independently interchangeable capacitance and voltage. Changing loading, geometry and fill while holding electrochemical properties fixed is a hypothesis.

The [default search](data/search.json) uses a 100 cm² overlap area, 10 mm wet core envelope and 150 µm maximum film thickness per face. It enumerates 1–160 parallel gaps, 1 or 2 coated faces per interior foil, five possible foil gauges from 10 to 20 µm and four separator options from 9 to 30 µm. Loading starts at 1 mg/cm² and advances by 0.1 to the profile limit, with the reported loading and endpoint explicitly included. Ties in Wh/kg favor the larger absolute Wh, then the first enumerated design. Results are rounded only at export.

| Scenario ID | Min foil / separator (µm) | Ion reserve | Pore fill | M-rGO injection floor | Voltage / capacitance factors | Pouch and tabs |
|---|---:|---:|---:|---|---|---:|
| reference | 15 / 16 | 2× | 110% | yes | 1 / 1 | 6 g |
| light | 10 / 9 | 2× | 110% | yes | 1 / 1 | 6 g |
| lean | 10 / 9 | 2× | 110% | no | 1 / 1 | 6 g |
| reserve | 15 / 16 | 1.5× | 110% | yes | 1 / 1 | 6 g |
| stress | 17 / 25 | 2.5× | 115% | yes | 0.90 / 0.85 | 7.5 g |

These represent separate optimizations. The stress case is a sensitivity check, without a probability interpretation. The pouch area, hardware masses, loading ceilings for unverified materials, component gauges, overhang, porosity, density assumptions, wetting margins and ion reserves are modeling choices. Thin hardware and minimum fill are favored by an energy-only objective. The separation, mechanical integrity, equivalent series resistance and leakage of these combinations require independent testing.

## Energy normalization

For equal electrodes of mass m each and single-electrode specific capacitance c, each electrode has capacitance c m. In series the pair has c m / 2. Per combined active mass 2m, the catalog therefore holds **s = c / 4** F/g. Values reported directly on both active electrodes already have this normalization.

Given cell voltage V and combined active mass M in grams, the following equations apply.

```text
nominal cell capacitance (F) = s M
active energy (Wh/kg)       = min(s V² / 7.2, optional dry-stack-derived cap)
cell energy (Wh)            = active energy × retention × voltage_factor² × M / 1000
specific energy (Wh/kg)     = 1000 × cell energy / total grams
```

For the M-rGO profiles with a dry-stack bound, nominal F is a charge-sizing input and direct substitution into ½CV² can overstate the scored energy. See [the conversion](SOURCES.md#m). Negative and positive electrodes have equal mass. Terminal voltage and charging current are outside the static model. Recoverable energy at a given current would require integrating terminal voltage over discharged charge.

## Mass and wet geometry

For N gaps, overlap A in cm² and per-face loading x in mg/cm², M = 2 N A x / 1000. Dry coating mass is M divided by the active fraction. The remaining mass accounts for binder and conductive additive. There are N separators and either 2N single-sided current collectors or N+1 collectors with double-sided interiors and singly coated ends. Parallel gaps keep the cell voltage fixed. Aluminum density is taken as 2.70 g/mL. Foils and separators carry 4% and 10% extra area respectively. Separator solid mass uses its nonporous volume. Pouch and tab masses are fixed for the footprint.

The estimated solid volume per active gram is 1/2.0 mL of carbon plus the additive mass per active gram divided by 1.8 g/mL. Where the active packing density is known, electrode void volume per gram equals its reciprocal minus solid volume. Otherwise the pore model uses 1.35 times the tabulated pore volume plus 0.175 mL/g for the combined voids, following the approximation in the [AC study](SOURCES.md#ac). The sum of solid and void volumes gives coating thickness.

For concentration C in mol/L and monovalent salt, the fill rule in mL is

```text
V_pore   = M × void_mL_per_g + separator void volume
V_charge = 1000 × s M V / (96485.33212 × C)
V_fill   = max(wet factor × V_pore, ion reserve × V_charge, injection floor × M)
```

A single liquid inventory serves the pores and provides ions. The maximum enforces all three conditions without counting liquid twice. More fill always increases mass for a fixed response, so the minimum satisfying these constraints is optimal. Ion sizing uses full nominal charge even in the stress case. This rule is a screening proxy. Co-ion expulsion, confinement, solvent exchange and ion mobility may change the required inventory. The model cannot establish that reducing the dose preserves measured capacitance.

Liquid mass is V_fill times solution density. The envelope adds only free liquid beyond V_pore, spread uniformly over A, to the thickness of films, separators and foils. The extra area of overhangs contributes mass and separator pore volume outside the active overlap. The envelope excludes outer pouch film and tab protrusions. It cannot determine a finished product's exact dimensions.

## Checks

* [search.py](search.py) evaluates each grid point, counting coating failures first and envelope failures second. Each feasible design has a mass budget. The search keeps the best per profile and per loading.
* [verify.py](verify.py) uses mg and µL per cm² and a separate algebraic formulation. With fixed hardware, each candidate fill is affine in x. Intersecting each corresponding envelope inequality with the coating and loading bounds gives the maximum feasible x. On each piece, specific energy has the form k x / (a + b x) with positive a from hardware. It increases with loading. The continuous optimum therefore occurs at that endpoint. Rounding down to an allowed loading and comparing all hardware choices reproduces the discrete optimum. The verifier also counts every feasible point analytically and reports a second calculation without the profile loading limit for the three main contenders.
* [The tests](tests/test_caplab.py) cover series normalization, published mass and energy checks, electrolyte constraints, dimensional conversions, rejection of invalid inputs, derating, determinism and replay of every finalist. These checks establish arithmetic consistency. They do not establish physical accuracy.
