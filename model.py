"""Static two-electrode carbon pouch model. Units are explicit on inputs and outputs."""

from dataclasses import dataclass
from math import isfinite

FARADAY = 96485.33212  # C/mol of monovalent charge
ALUMINUM = 2.70  # g/mL
CARBON = 2.0
ADDITIVES = 1.8


@dataclass(frozen=True)
class Profile:
    id: str
    source: str
    carbon: str
    electrolyte: str
    volts: float
    cell_F_g: float  # cell capacitance per gram of BOTH active films together
    active_fraction: float
    active_g_ml: float  # active mass per coating volume, zero if using pore data
    pore_ml_g: float
    loading_mg_cm2: float  # zero means unverified loading
    max_mg_cm2: float
    fill_ml_g: float
    energy_cap_Wh_kg: float

    @classmethod
    def parse(cls, row):
        values = {
            k: float(v or 0)
            if k not in ("id", "source", "carbon", "electrolyte")
            else v
            for k, v in row.items()
        }
        p = cls(**values)
        if not all(
            isfinite(x) and x >= 0 for x in values.values() if isinstance(x, float)
        ):
            raise ValueError(f"Invalid number in {p.id}")
        if (
            not 0 < p.active_fraction <= 1
            or not p.volts
            or not p.cell_F_g
            or p.max_mg_cm2 < 1
            or 0 < p.loading_mg_cm2 < 1
            or p.loading_mg_cm2 > p.max_mg_cm2
            or bool(p.active_g_ml) == bool(p.pore_ml_g)
            or p.void_ml_g <= 0
        ):
            raise ValueError(f"Inconsistent electrode properties in {p.id}")
        return p

    @property
    def additives_g_g(self):
        return 1 / self.active_fraction - 1

    @property
    def solids_ml_g(self):
        return 1 / CARBON + self.additives_g_g / ADDITIVES

    @property
    def void_ml_g(self):
        if self.active_g_ml:
            return 1 / self.active_g_ml - self.solids_ml_g
        # Interparticle space in addition to the carbon's internal pores.
        return 1.35 * self.pore_ml_g + 0.175

    @property
    def active_Wh_kg(self):
        ideal = self.cell_F_g * self.volts**2 / 7.2
        return min(ideal, self.energy_cap_Wh_kg or ideal)


def positive(*numbers):
    if any(not isfinite(x) or x <= 0 for x in numbers):
        raise ValueError("Expected positive finite parameters")


def validate(cfg, liquids):
    positive(
        *(
            cfg[k]
            for k in (
                "footprint_cm2",
                "max_core_mm",
                "max_film_um",
                "package_g",
                "tabs_g",
                "loading_step_mg_cm2",
            )
        ),
        *cfg["foil_um"],
    )
    gaps = cfg["gaps"]
    if (
        not all(
            isinstance(gaps[k], int) and gaps[k] > 0 for k in ("min", "max", "step")
        )
        or gaps["min"] > gaps["max"]
        or not cfg["foil_um"]
        or not cfg["separators"]
        or not cfg["faces_per_inner_foil"]
        or set(cfg["faces_per_inner_foil"]) - {1, 2}
        or not cfg["scenarios"]
    ):
        raise ValueError("Invalid grid")
    for name in ("foil_area_ratio", "separator_area_ratio"):
        if not 1 <= cfg[name] < float("inf"):
            raise ValueError(name)
    for liquid in liquids.values():
        positive(liquid["density_g_ml"], liquid["molarity"])
    for sep in cfg["separators"]:
        positive(sep["um"], sep["solid_g_ml"])
        if not 0 < sep["porosity"] < 1:
            raise ValueError("Invalid separator")
    for scenario in cfg["scenarios"].values():
        positive(*(scenario[k] for k in ("hardware", "foil_min", "sep_min")))
        if (
            not 0 < scenario["voltage"] <= 1
            or not 0 < scenario["retention"] <= 1
            or not 1 <= scenario["wet"] < float("inf")
            or not 1 <= scenario["ions"] < float("inf")
            or not isinstance(scenario["keep_fill"], bool)
        ):
            raise ValueError("Invalid scenario")


def unit(p, liquid, cfg, case, loading, foil, sep):
    """One working interface (positive and negative films), before foil sharing."""
    if (
        not 0 < loading <= p.max_mg_cm2
        or foil < case["foil_min"]
        or sep["um"] < case["sep_min"]
    ):
        raise ValueError("Outside grid bounds")
    area = cfg["footprint_cm2"]
    active = 2 * loading * area / 1000  # g
    film_um = 10 * loading * (p.void_ml_g + p.solids_ml_g)
    separator_ml = sep["um"] * 1e-4 * area * cfg["separator_area_ratio"]
    pores_ml = active * p.void_ml_g + separator_ml * sep["porosity"]
    # Size the fill for nominal charge even in reduced-voltage sensitivity runs.
    ion_ml = active * p.cell_F_g * p.volts * 1000 / (FARADAY * liquid["molarity"])
    needs = {
        "wetting": pores_ml * case["wet"],
        "ions": ion_ml * case["ions"],
        "injection": active * p.fill_ml_g if case["keep_fill"] else 0,
    }
    fill = max(needs.values())
    # Extra bulk liquid consumes envelope space outside the already wet pores.
    thickness_um = 2 * film_um + sep["um"] + 1e4 * (fill - pores_ml) / area
    return dict(
        loading_mg_cm2=loading,
        film_um=film_um,
        foil_um=foil,
        separator=sep["name"],
        active_g=active,
        additives_g=active * p.additives_g_g,
        separator_g=separator_ml * (1 - sep["porosity"]) * sep["solid_g_ml"],
        electrolyte_g=fill * liquid["density_g_ml"],
        fill_ml=fill,
        foil_g=area * cfg["foil_area_ratio"] * foil * 1e-4 * ALUMINUM,
        wet_um=thickness_um,
        fill_limit=max(needs, key=needs.get),
        fill_ml_g=fill / active,
        ion_ratio=fill / ion_ml,
        wet_ratio=fill / pores_ml,
    )


def stack(p, cfg, case, u, gaps, faces):
    """Return the packaged candidate or the first failed geometric constraint."""
    if gaps < 1 or faces not in (1, 2):
        raise ValueError("Invalid stack")
    if u["film_um"] > cfg["max_film_um"]:
        return "coating"
    foils = gaps + 1 if faces == 2 else 2 * gaps
    core_mm = (u["wet_um"] * gaps + u["foil_um"] * foils) / 1000
    if core_mm > cfg["max_core_mm"]:
        return "envelope"
    masses = {
        key: u[key] * gaps
        for key in ("active_g", "additives_g", "separator_g", "electrolyte_g")
    }
    masses.update(
        collectors_g=foils * u["foil_g"],
        package_g=cfg["package_g"] * case["hardware"],
        tabs_g=cfg["tabs_g"] * case["hardware"],
    )
    total = sum(masses.values())
    active = masses["active_g"]
    energy = p.active_Wh_kg * case["retention"] * case["voltage"] ** 2 * active / 1000
    voltage = p.volts * case["voltage"]
    return dict(
        id=p.id,
        matched=u["loading_mg_cm2"] == p.loading_mg_cm2,
        Wh_kg=1000 * energy / total,
        Wh=energy,
        mass_g=total,
        volts=voltage,
        active_pct=100 * active / total,
        active_Wh_kg=energy * 1000 / active,
        nominal_F=p.cell_F_g * active,
        gaps=gaps,
        faces=faces,
        foils=foils,
        core_mm=core_mm,
        fill_ml=u["fill_ml"] * gaps,
        **masses,
        **{
            k: u[k]
            for k in (
                "loading_mg_cm2",
                "film_um",
                "foil_um",
                "separator",
                "fill_limit",
                "fill_ml_g",
                "ion_ratio",
                "wet_ratio",
            )
        },
    )
