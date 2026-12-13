# Dielectric evidence and assumptions

The [film catalog](films.csv) keeps published results tied to their preparation and thickness where available. The letter codes below match the IDs in the output files. A field value is a laboratory reference, often a failure point. No measured whole-device Wh/kg is claimed for these stacks. Where a source reports room temperature without an exact value we use 298 K as a label.

## Diamond

* **D150, D2000.** A [CVD diamond film study](https://www.sciencedirect.com/science/article/pii/0925963594903077) reports room-temperature breakdown fields around 4 and 1 MV/cm at 150 nm and 2 µm respectively. These are different profiles. [Fraunhofer IAF's CVD properties](https://www.ddk.com/PDFs/CVDDiamond.pdf#page=9) supply the nominal 5.7 permittivity and 3.52 g/cm³ density.
* **D200-test.** A [technical report, capacitance section and Table 1](https://citeseerx.ist.psu.edu/document?doi=1a3adeb7bdb6d421d827bf1599131f8d32078338&repid=rep1&type=pdf#page=12) claims over 25 MV/cm on roughly 2,000 Å of CVD diamond over silicon. We evaluate 25 MV/cm at 200 nm as an exceptional case. We could not verify the voltage division across the semiconductor, repeatability, or large-area endurance. Its result is excluded from the main ranking.

## Alumina

* **A59.** [Yota, Fig. 1](https://ecs.confex.com/ecs/223/webprogram/Abstract/Paper15257/E2-0759.pdf) reports 41 V breakdown and k = 10.3 on 59 nm of ALD alumina. The modeled field is 41 V divided by 59 nm.
* **A4, A8, A22.** [Wafer-scale high-κ dielectrics, Fig. 2](https://doi.org/10.1038/s41467-023-37887-x) reports 5.4, 6.7 and 14.3 V at 4.5, 8.3 and 22 nm. The 1 MHz k values of 4.9 and 5.7 are approximate chart readings for the thinner films. The authors give about 7.4 for thicknesses above 12 nm. Applying these low-signal values to a DC field is an approximation.
* All four profiles use 3.2 g/cm³ as a film-density proxy from a [separate ALD X-ray reflectivity study, Table 2](https://wrap.warwick.ac.uk/id/eprint/199328/2/1-s2.0-S0169433226008640-main.pdf#page=4). Crystal densities would change Wh/kg.

## Boron

These are fields across the layers of hexagonal boron nitride (h-BN). We use [Pierret et al.'s through-plane permittivity of 3.4 ± 0.2](https://www.phys.ens.psl.eu/~placais/publication/2022_Pierret_Mater._Res._Express_hBN-dielectric.pdf) and [Ioffe's nominal density of 2.18 g/cm³](https://www.ioffe.ru/SVA/NSM/Semicond/BN/basic.html). The 10 K leakage measurement in Pierret et al. does not supply a full cryogenic field-energy curve for these films.

* **BN20.** [CVD h-BN, Fig. 4](https://doi.org/10.1038/srep30449) gives 2.4 MV/cm at 20 nm and k between 3 and 4. The contact area was 5 × 5 µm².
* **BN8.** [Sheng et al., 2025](https://doi.org/10.1063/5.0270459) observed leakage onset above 8 MV/cm below 10 nm in graphite/h-BN/graphite devices. We use 8 nm as a representative thickness in that range and 8 MV/cm as a proxy. That particular pair is an assumption. Leakage onset and catastrophic failure are different criteria.
* **BN3-test.** [Single-crystal h-BN examined by conductive atomic force microscopy](https://doi.org/10.1021/acsaelm.1c00469) reached 21 MV/cm at 3 nm. That field applies to a local probe. This extrapolation is excluded from the main ranking.
* Boron nitride dispersed in a polymer has a separate entry below.

## Hafnia

* **HF62.** The [same study as A59](https://ecs.confex.com/ecs/223/webprogram/Abstract/Paper15257/E2-0759.pdf) reports k = 18.7 and 34 V at 62 nm. A separate [ALD film study](https://www.mdpi.com/2304-6740/14/12/316) gives 9.7 g/cm³ for undoped HfO₂. Hafnia can store more energy per volume than alumina here and still lose by mass.
* **BHO12.** This is a **barium-containing amorphous hafnium oxide**, distinct from pure hafnia. [The study, Figs. 3–4](https://doi.org/10.1038/s41467-023-38847-1) reports recoverable energy of 155 J/cm³ near 12 MV/cm and about 56 J/cm³ at 7.2 MV/cm through two million cycles. [Supplementary Table S1](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41467-023-38847-1/MediaObjects/41467_2023_38847_MOESM1_ESM.pdf#page=20) gives 30 nm. The study used small Pt contacts. We assume 9 g/cm³ and common model electrodes. The larger structure and substituted electrodes have no demonstrated endurance.

## Polymers

* **CNO, PVDF.** [Designing polymer nanocomposites with high energy density, Fig. 5c](https://doi.org/10.1038/s41524-021-00578-6) reports peak discharged energies of 35.9 and 18.4 J/cm³ for P(VDF-HFP) with 0.1 vol% Ca₂Nb₃O₁₀ nanosheets and the unfilled copolymer respectively. The reported breakdown strengths are 853 and 649 MV/m. We associate the maxima with these fields as a scaling approximation. The paper describes 10 Hz loops. A [commercial P(VDF-HFP) grade](https://www.sigmaaldrich.com/US/en/product/aldrich/427160) gives 1.77 g/mL. We use 1.78 for the composite as an estimate.
* **BN-PVDF.** [Biaxially oriented PVDF with 0.1 wt% functionalized boron nitride nanosheets](https://doi.org/10.1021/acsami.4c14850) reached a reported breakdown strength of 755.94 MV/m and peak discharged energy of 15.66 J/cm³. We use the same peak-field approximation and a nominal 1.78 g/cm³. The 18.4 J/cm³ unfilled copolymer above comes from a different experiment and is not the control for this film.
* For all these polymers and the polypropylene pair, 5 µm is a common modeling thickness. We could not verify the exact thickness for every quoted result. [Sensitivity calculations](results/sensitivity.csv) span 1–15 µm with electrical performance held constant. They show geometry effects only. No measured thickness scaling is implied.

## Cryogenics

* **PP298, PP77.** [Metallized polypropylene at 298 K and 77 K](https://doi.org/10.1002/app.71254) reports 695.4 and 1,031.1 kV/mm DC strength. We assume constant k = 2.2 and density 0.91 g/cm³ near [typical film properties](https://www.mext.go.jp/content/20261104_mxt_kankyo-000052659_2.pdf#page=112). Densification, thermal strain and temperature dependence of k are omitted.
* **ST295, ST77.** [Ceramic strontium titanate, 2026](https://doi.org/10.1007/s10832-026-00472-x) uses an 8.3 µm dielectric. The authors calculate 2.1 J/cm³ at 44 MV/m and 4.9 J/cm³ at 77 MV/m from the field-dependent response. We use these integrals instead of extrapolating the large zero-field permittivity. The [crystal density of 5.116 g/cm³](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v3.pdf#page=48) approximates both ceramic films. Scaling the integrated results quadratically below the endpoint is only a sensitivity estimate.
* Matched low-temperature energy measurements for the candidate diamond, alumina, h-BN and hafnia films were insufficient to assign them a cryogenic improvement. Cooling mass in the scenarios is an allocation per cold cell, not a refrigerator specification.

## Helium

* **HE2, HE4.** [Phan et al., Table I, runs 46 and 14](https://arxiv.org/pdf/2011.08844#page=6) give mean breakdown fields of 551 and 525 kV/cm at 1.77 and 4.01 K, near 612 and 617 Torr respectively. The small apparatus used steel electrodes with a roughly 0.44 mm cold gap (about 20% uncertainty). [Liquid ⁴He properties, NIST-hosted reference table](https://srd.nist.gov/jpcrdreprint/1.556028.pdf#page=9) give approximate k and density at nearby temperatures and saturated vapor pressure. Using them for the experimental pressures is an approximation. The deposited-film electrode model would be inappropriate for unsupported liquid gaps. The assumed steel sheets are still optimistic. Spacers, containment strength and refrigeration have no detailed engineering design here.

## Electrodes

The model uses [0.763 mg/m² per graphene sheet](https://www.nature.com/articles/s41598-022-27069-y.pdf#page=5). A fixed quantum capacitance of 3 µF/cm² per layer is an order-of-magnitude assumption inspired by [graphene capacitance measurements in electrolyte](https://doi.org/10.1021/nn501376z). That interface differs from a dry solid capacitor. Quantum capacitance varies with charge and stacking. The model tests 1–5 µF/cm² and assumes independent layers. No electronic energy in the electrodes is credited. Aluminum, steel and graphene thicknesses and the overlap and package specifications are search choices.

These publications use different measurement areas, ramp rates, frequencies, statistics and definitions of failure. None establishes a shared lifetime or allowable field for the simulated hardware.
