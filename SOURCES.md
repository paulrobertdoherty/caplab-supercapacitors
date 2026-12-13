# Evidence and parameter choices

Each ID in [materials.csv](data/materials.csv) fixes one combination of electrode, electrolyte, voltage and capacitance. The source column refers to the headings below. The search never transfers a high capacitance from one electrolyte into the voltage window of another. All reported experimental values belong to the cited studies. CapLab has no experimental measurements of its own.

## HGF

[Xu et al., Nature Communications, 2014, Figs. 4–5 and Methods](https://doi.org/10.1038/ncomms5554). Symmetric binder-free holey graphene frameworks used an equal-mass mixture of EMIMBF₄ and acetonitrile at 3.5 V. At 1 A/g, increasing loading from 1 to 10 mg/cm² reduced electrode capacitance from 298 to 262 F/g. These are separate profiles with a packing density of 0.71 g/mL. At intermediate loadings the thick profile holds its own value constant. The reported 112 Wh/kg applies to the thick active films. Including the stack and then the parafilm seal brings this down to 41.6 and 35.1 Wh/kg respectively. The paper describes a 1 cm² device. Its package and test conditions differ from the modeled 100 cm² pouch. The cycling result at 20 A/g does not establish life for the simulated design.

## M

[Operando interlayer expansion of multiscale curved graphene, Nature Communications, 2025](https://doi.org/10.1038/s41467-025-63485-0), Fig. 4c, device discussion, Methods and Eqs. 5–10. The multiscale reduced graphene oxide (M-rGO) electrodes contain 5% CMC. Use 6.1 mg/cm² per face and a nominal expanded active density of 1.22 g/mL from 280 F/cm³ divided by 229 F/g. The paper uses 3 × 5 cm electrodes. Its 320 µL injection corresponds to 1.749 mL/g for both electrodes. Treating this quantity as retained liquid is a conservative assumption. The actual retained mass is uncertain.

* **M-IL** uses neat EMIMBF₄, 4 V and 229 F/g at 0.2 A/g. The 4.5 V conditioning limit is excluded.
* **M-TEA** and **M-SBP** use 1.2 M salts in acetonitrile. Approximate low-rate readings from Fig. 4c are 150 and 148 F/g at 2.7 and 3.4 V, respectively. The SBP value is an estimate. The 50,000-cycle result used organic electrolyte and thinner films, so it cannot establish life at 4 V in neat ionic liquid.

The study quotes **dry stack Wh/L**. To avoid overstating its performance, we also cap the energy of M-IL using the published 99.5 Wh/L, and M-SBP using the organic maximum of 49.2 Wh/L as an upper bound. We reconstruct a 128 µm dry stack from two 42.5 µm films, two 17 µm foils and a 9 µm separator. Per cm², 99.5 Wh/L × 0.0128 mL / 0.0122 g gives 104.39 Wh/kg of active material. This conservative conversion differs from applying the expanded film density to the dry thickness. It avoids combining both conventions to claim extra energy. Nominal charge for ion sizing still uses the full reported capacitance. The energy cap is held per gram when changing hardware.

## YP

[Packing Activated Carbons into Dense Graphene Network by Capillarity, Advanced Science, 2019](https://doi.org/10.1002/advs.201802355), Figs. 2 and 4. YP80-G is the 76.5 wt% YP80 activated carbon composite in a graphene network. YP80-P is the mixed powder comparison. At 4 V in neat EMIMBF₄ the study reports 181 and 152 F/g per electrode at 0.2 A/g, with electrode densities of 0.76 and 0.51 g/mL. The network is additive-free. Assuming no extra binder in the powder control is optimistic. The paper reports 91% retention after 5,000 cycles at 2 A/g for the network. We could not verify performance at 8 mg/cm². Both profiles use a **projected** 1–8 mg/cm² loading range. Neither enters the published-loading ranking.

## AC

[Integrated Performance Metrics of Porous Carbon Toward Practical Supercapacitor Devices, Nano-Micro Letters, 2026](https://doi.org/10.1007/s40820-026-02069-z), Sections 2–3, especially Figs. 2–3 and Eqs. 5–13. The commercial activated carbon control uses 95% active material, 1 M TEABF₄ in acetonitrile, 2.7 V and 13 mg/cm² over two faces, interpreted as 6.5 per face. The 200 µm combined thickness gives 0.65 g/mL. The paper's 21.80 Wh/kg of active carbon implies 21.531 F/g for the whole cell per combined active gram. The 7.80 Wh/kg packaged result is a consistency check, not an independent calibration. The study motivates the 2× ion reserve and pore-volume estimate. Both are modeling choices when transferred to other chemistries.

## PET

[PET-derived activated carbons, Korean Journal of Chemical Engineering, Tables 1 and 5, Eq. 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10229394/). YP50F and four KOH-activated PET carbons use the reported total pore volumes, 80% active mass and two-electrode capacitances measured at 0.1 A/g in 1 M TEABF₄/acetonitrile. The paper normalizes to both active electrodes already. These numbers enter the model directly. We infer coating voids from pore volume using the AC study and assume 1–8 mg/cm². The catalog uses the reported total pore volumes as tabulated.

## CAC

[Pomelo-derived activated carbon, Journal of The Electrochemical Society, 2021](https://doi.org/10.1149/1945-7111/ac0762), Figs. 4–5 and discussion of Figs. S11–13. CAC3 uses 32.4 F/g at 0.25 A/g on the combined active mass, 3 V, and the thick-electrode loading of 7 mg/cm². CAC35 uses 32.5 F/g at 0.5 A/g at 3.5 V. The authors observed degradation at the higher voltage. That profile is exploratory. Both use 75% active fraction and take 0.63 g/mL as active packing density. CapLab projects common aluminum hardware in place of the original nickel substrates. Collector compatibility requires validation.

## Electrolytes

* The [AC study](https://doi.org/10.1007/s40820-026-02069-z) gives 0.8639 g/mL at 1 M. For 1.2 M TEABF₄ and SBPBF₄, 0.89 and 0.90 g/mL are estimates.
* The [EMIMBF₄ property table](https://doi.org/10.1002/jssc.200600455) gives about 198 g/mol and 1.28 g/mL at 25 °C, or 6.46 mol/L equivalent for the neat ionic liquid. This counts ion pairs, independent of mobility.
* [Electrolyte density table S3](https://www.rsc.org/suppdata/jm/c2/c2jm15537k/c2jm15537k.pdf#page=5) gives 0.981 g/mL near 2.5 M in acetonitrile. Using that density and 50% salt by mass gives about 2.48 M. Trapped neat ions in wet HGF could alter the effective composition.

## Packaged comparisons

These sources provide separate observations in [benchmarks.csv](data/benchmarks.csv). The literature uses different test rates, cutoff windows and cell constructions. The ranking within each category is a comparison of published maxima. No hybrid energy is inferred with the symmetric capacitor equation.

### BLEND

[A large activated-carbon EDLC pouch with a blended electrolyte](https://www.sciencedirect.com/science/article/pii/S2352152X26050188), Fig. 8. The 75.07 g cell is reported at 11.02 Wh/kg. Its 515 F and 3.4 V give a comparable ideal value.

### MHC

[Balancing microcrystalline domains in hard carbon, Chemical Engineering Journal, 2024](https://www.sciencedirect.com/science/article/pii/S1385894724013652). Activated carbon positive electrode and microcrystalline hard carbon negative electrode in a 1,200 mAh lithium-ion capacitor. The authors report 46.7 Wh/kg on total cell weight. Their separate life test retained 94.7% of capacity after 10,000 cycles at 20 C.

### PC

[Pitch-derived soft carbon PC800, Rare Metals](https://doi.org/10.1007/s12598-025-03619-x). The authors distinguish 30 Wh/kg on total pouch mass from 159.4 Wh/kg on active mass.

### SIO

[Activated carbon and SiOₓ/graphite lithium-ion capacitor, Journal of Power Sources](https://www.sciencedirect.com/science/article/pii/S037877531831454X). The reported 29.3 Wh/kg uses total pouch weight and a 1–4 V window.

### HAC

[High-voltage lithium-ion capacitors with surface-treated activated carbon](https://doi.org/10.1016/S1872-5805(25)61003-1), Fig. 6d. Both 28.3 and 22.7 Wh/kg correspond to complete pouches operated over 2–4 V.

## Cryogenic comparison

[Missouri S&T, strontium titanate at cryogenic temperatures](https://scholarsmine.mst.edu/doctoral_dissertations/3462/) gives a calculated 4.9 J/cm³ at breakdown at 77 K. Dividing by the [NBS room-temperature crystal density](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v3.pdf#page=48) of 5.116 g/cm³ and by 3.6 gives approximately **0.266 Wh/kg of dielectric alone**. Density and porosity vary. There is no allowance here for field derating, electrodes or cooling. This estimate explains why the ceramic capacitor is outside the electrochemical search.
