#!/usr/bin/env python3
"""
Minerals, Rocks & Deposits CLI for Nadia.
Provides offline diagnostic mineral identification (65 common minerals), Mindat.org API v1 lookup
(via nadia.prop.mindat.apiKey), and keyless USGS MRDS mineral locality search.
"""

import argparse
import csv
import io
import json
import os
from pathlib import Path
import sys
import urllib.parse
import urllib.request

MINDAT_BASE_URL = "https://api.mindat.org/v1/geomaterials/"
MRDS_WFS_URL = "https://mrdata.usgs.gov/services/mrds"
MRDS_SEARCH_URL = "https://mrdata.usgs.gov/mrds/search-result.php"
USER_AGENT = "Nadia-Agent-MineralsRocks/1.0"

US_STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "FL": "Florida", "GA": "Georgia",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa",
    "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
    "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri",
    "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
    "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio",
    "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont",
    "VA": "Virginia", "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}

MINERAL_DATABASE = [
    {
        "name": "Quartz",
        "group": "Silicate (Tectosilicate)",
        "formula": "SiO2",
        "hardness_min": 7.0,
        "hardness_max": 7.0,
        "streak": "white",
        "luster": "vitreous",
        "colors": ["colorless", "white", "purple", "pink", "gray", "brown", "yellow", "black"],
        "cleavage": "none",
        "fracture": "conchoidal",
        "crystal_system": "Trigonal (Hexagonal)",
        "specific_gravity": 2.65,
        "diagnostic_tests": "Scratches glass easily; conchoidal fracture; 6-sided striated prisms; no cleavage.",
        "occurrence": "Ubiquitous in granites, sandstones, quartzites, hydrothermal veins, and pegmatites.",
    },
    {
        "name": "Orthoclase (Potassium Feldspar)",
        "group": "Silicate (Tectosilicate)",
        "formula": "KAlSi3O8",
        "hardness_min": 6.0,
        "hardness_max": 6.5,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["pink", "salmon", "white", "cream", "gray"],
        "cleavage": "2 directions at 90 degrees",
        "fracture": "uneven",
        "crystal_system": "Monoclinic",
        "specific_gravity": 2.56,
        "diagnostic_tests": "Two cleavage planes at 90 deg; lacks plagioclase striations; exsolution lamellae (perthite) common.",
        "occurrence": "Granite, syenite, rhyolite, arkose sandstone, and granitic pegmatites.",
    },
    {
        "name": "Plagioclase Feldspar",
        "group": "Silicate (Tectosilicate)",
        "formula": "(Na,Ca)(Si,Al)4O8",
        "hardness_min": 6.0,
        "hardness_max": 6.5,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["white", "gray", "blue-gray", "colorless", "greenish"],
        "cleavage": "2 directions at ~86 and 94 degrees",
        "fracture": "uneven",
        "crystal_system": "Triclinic",
        "specific_gravity": 2.68,
        "diagnostic_tests": "Fine parallel polysynthetic twinning striations on cleavage planes; labradorescence in labradorite.",
        "occurrence": "Basalt, gabbro, diorite, andesite, granite, and metamorphic gneisses.",
    },
    {
        "name": "Muscovite",
        "group": "Silicate (Phyllosilicate / Mica)",
        "formula": "KAl2(AlSi3O10)(OH)2",
        "hardness_min": 2.0,
        "hardness_max": 2.5,
        "streak": "white",
        "luster": "pearly to vitreous",
        "colors": ["colorless", "silver", "white", "pale brown", "pale green"],
        "cleavage": "1 perfect basal direction",
        "fracture": "micaceous",
        "crystal_system": "Monoclinic",
        "specific_gravity": 2.82,
        "diagnostic_tests": "Peels into thin, transparent, elastic flexible sheets.",
        "occurrence": "Schists, phyllites, granitic pegmatites, and felsic plutonic rocks.",
    },
    {
        "name": "Biotite",
        "group": "Silicate (Phyllosilicate / Mica)",
        "formula": "K(Mg,Fe)3AlSi3O10(OH)2",
        "hardness_min": 2.5,
        "hardness_max": 3.0,
        "streak": "white to pale gray",
        "luster": "vitreous to pearly",
        "colors": ["black", "dark brown", "dark green"],
        "cleavage": "1 perfect basal direction",
        "fracture": "micaceous",
        "crystal_system": "Monoclinic",
        "specific_gravity": 3.09,
        "diagnostic_tests": "Dark brown-black elastic sheets; easily scratched by copper penny.",
        "occurrence": "Granite, diorite, gneiss, mica schist, and contact metamorphic rocks.",
    },
    {
        "name": "Hornblende (Amphibole)",
        "group": "Silicate (Inosilicate)",
        "formula": "(Ca,Na)2-3(Mg,Fe,Al)5(Al,Si)8O22(OH,F)2",
        "hardness_min": 5.0,
        "hardness_max": 6.0,
        "streak": "grayish-white to greenish",
        "luster": "vitreous to subresinous",
        "colors": ["black", "dark green", "dark brown"],
        "cleavage": "2 directions at 56 and 124 degrees",
        "fracture": "splintery",
        "crystal_system": "Monoclinic",
        "specific_gravity": 3.2,
        "diagnostic_tests": "Diamond-shaped 56/124 deg cleavage cross-section distinguishes it from pyroxene (87/93 deg); elongated bladed crystals.",
        "occurrence": "Diorite, granodiorite, andesite, amphibolite, and hornblende schist.",
    },
    {
        "name": "Augite (Pyroxene)",
        "group": "Silicate (Inosilicate)",
        "formula": "(Ca,Na)(Mg,Fe,Al,Ti)(Si,Al)2O6",
        "hardness_min": 5.5,
        "hardness_max": 6.0,
        "streak": "greenish-gray",
        "luster": "vitreous to dull",
        "colors": ["black", "dark green", "brownish-black"],
        "cleavage": "2 directions at 87 and 93 degrees",
        "fracture": "uneven",
        "crystal_system": "Monoclinic",
        "specific_gravity": 3.35,
        "diagnostic_tests": "Stubby 8-sided prismatic crystals; nearly right-angle cleavage (87/93 deg); duller luster than hornblende.",
        "occurrence": "Basalt, gabbro, andesite, diabase, and high-grade mafic granulites.",
    },
    {
        "name": "Olivine (Peridot)",
        "group": "Silicate (Nesosilicate)",
        "formula": "(Mg,Fe)2SiO4",
        "hardness_min": 6.5,
        "hardness_max": 7.0,
        "streak": "white",
        "luster": "vitreous",
        "colors": ["olive green", "yellow-green", "green", "brownish"],
        "cleavage": "poor",
        "fracture": "conchoidal",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 3.32,
        "diagnostic_tests": "Sugary olive-green granular aggregates; glassy conchoidal fracture; hard (scratches glass).",
        "occurrence": "Peridotite, dunite, basalt xenoliths, and gabbro.",
    },
    {
        "name": "Calcite",
        "group": "Carbonate",
        "formula": "CaCO3",
        "hardness_min": 3.0,
        "hardness_max": 3.0,
        "streak": "white",
        "luster": "vitreous to earthy",
        "colors": ["colorless", "white", "yellow", "pink", "gray", "orange", "blue"],
        "cleavage": "3 perfect rhombohedral directions (75/105 deg)",
        "fracture": "conchoidal",
        "crystal_system": "Trigonal",
        "specific_gravity": 2.71,
        "diagnostic_tests": "Vigorously effervesces in cold dilute HCl; strong double refraction in clear Iceland spar; scratched by copper coin.",
        "occurrence": "Limestone, marble, travertine, karst caves, and hydrothermal veins.",
    },
    {
        "name": "Dolomite",
        "group": "Carbonate",
        "formula": "CaMg(CO3)2",
        "hardness_min": 3.5,
        "hardness_max": 4.0,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["white", "pink", "tan", "gray", "colorless"],
        "cleavage": "3 perfect rhombohedral directions",
        "fracture": "subconchoidal",
        "crystal_system": "Trigonal",
        "specific_gravity": 2.85,
        "diagnostic_tests": "Reacts weakly with cold dilute HCl only when powdered; curved saddle-shaped pink/white crystals.",
        "occurrence": "Dolostone, dolomitic marble, and Mississippi Valley-type ore deposits.",
    },
    {
        "name": "Aragonite",
        "group": "Carbonate",
        "formula": "CaCO3",
        "hardness_min": 3.5,
        "hardness_max": 4.0,
        "streak": "white",
        "luster": "vitreous to resinous",
        "colors": ["white", "colorless", "yellow", "brown", "blue"],
        "cleavage": "1 distinct, 1 imperfect",
        "fracture": "subconchoidal",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 2.95,
        "diagnostic_tests": "Effervesces vigorously in cold dilute HCl; pseudo-hexagonal twins or acicular sprays; denser and harder than calcite.",
        "occurrence": "Marine shells, hot spring travertine, blueschist metamorphic rocks, and oxidized ore zones.",
    },
    {
        "name": "Gypsum",
        "group": "Sulfate",
        "formula": "CaSO4·2H2O",
        "hardness_min": 2.0,
        "hardness_max": 2.0,
        "streak": "white",
        "luster": "vitreous, pearly, or silky",
        "colors": ["colorless", "white", "gray", "pink", "brown"],
        "cleavage": "1 perfect, 2 distinct",
        "fracture": "splintery",
        "crystal_system": "Monoclinic",
        "specific_gravity": 2.32,
        "diagnostic_tests": "Easily scratched by a fingernail (Mohs 2); swallowtail twins in selenite; fibrous satin spar; non-effervescent in HCl.",
        "occurrence": "Evaporite basins, playa lakes, desert roses, and volcanic fumaroles.",
    },
    {
        "name": "Anhydrite",
        "group": "Sulfate",
        "formula": "CaSO4",
        "hardness_min": 3.0,
        "hardness_max": 3.5,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["white", "bluish-gray", "violet", "colorless"],
        "cleavage": "3 pinacoidal directions at 90 degrees",
        "fracture": "uneven",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 2.97,
        "diagnostic_tests": "Three right-angle cleavages (unlike calcite); harder than gypsum (not scratched by fingernail); does not fizz in HCl.",
        "occurrence": "Marine evaporite sequences, salt dome cap rocks, and hydrothermal veins.",
    },
    {
        "name": "Halite (Rock Salt)",
        "group": "Halide",
        "formula": "NaCl",
        "hardness_min": 2.0,
        "hardness_max": 2.5,
        "streak": "white",
        "luster": "vitreous",
        "colors": ["colorless", "white", "pink", "orange", "blue"],
        "cleavage": "3 perfect cubic directions at 90 degrees",
        "fracture": "conchoidal",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 2.16,
        "diagnostic_tests": "Salty taste; water-soluble; perfect cubic cleavage and hopper crystals.",
        "occurrence": "Marine and lacustrine evaporite beds and salt domes.",
    },
    {
        "name": "Fluorite",
        "group": "Halide",
        "formula": "CaF2",
        "hardness_min": 4.0,
        "hardness_max": 4.0,
        "streak": "white",
        "luster": "vitreous",
        "colors": ["purple", "green", "blue", "yellow", "colorless", "pink"],
        "cleavage": "4 perfect octahedral directions",
        "fracture": "subconchoidal",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 3.18,
        "diagnostic_tests": "Cubic crystals with 4-direction octahedral cleavage; Mohs 4 standard; frequently fluorescent under UV light.",
        "occurrence": "Hydrothermal veins, Mississippi Valley-type carbonate deposits, and greisens.",
    },
    {
        "name": "Apatite",
        "group": "Phosphate",
        "formula": "Ca5(PO4)3(F,Cl,OH)",
        "hardness_min": 5.0,
        "hardness_max": 5.0,
        "streak": "white",
        "luster": "vitreous to subresinous",
        "colors": ["green", "blue", "yellow", "purple", "brown", "colorless"],
        "cleavage": "1 indistinct basal direction",
        "fracture": "conchoidal",
        "crystal_system": "Hexagonal",
        "specific_gravity": 3.19,
        "diagnostic_tests": "Mohs 5 standard (barely scratched by pocketknife); hexagonal prisms; softer than beryl and quartz.",
        "occurrence": "Accessory mineral in igneous/metamorphic rocks, pegmatites, and phosphorite sediments.",
    },
    {
        "name": "Barite",
        "group": "Sulfate",
        "formula": "BaSO4",
        "hardness_min": 3.0,
        "hardness_max": 3.5,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["white", "colorless", "blue", "yellow", "tan", "brown"],
        "cleavage": "2 perfect, 1 good (orthorhombic)",
        "fracture": "uneven",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 4.48,
        "diagnostic_tests": "Unusually high heft/specific gravity (4.5) for a non-metallic mineral; tabular bladed crystals; inert in HCl.",
        "occurrence": "Hydrothermal veins, sedimentary concretions, and stratiform seafloor exhalative deposits.",
    },
    {
        "name": "Talc",
        "group": "Silicate (Phyllosilicate)",
        "formula": "Mg3Si4O10(OH)2",
        "hardness_min": 1.0,
        "hardness_max": 1.0,
        "streak": "white",
        "luster": "pearly to greasy",
        "colors": ["white", "pale green", "gray", "apple green"],
        "cleavage": "1 perfect basal direction",
        "fracture": "uneven",
        "crystal_system": "Monoclinic / Triclinic",
        "specific_gravity": 2.75,
        "diagnostic_tests": "Mohs 1 standard; unmistakable soapy/greasy feel; effortlessly scratched by fingernail.",
        "occurrence": "Metamorphosed ultramafic rocks (soapstone/steatite) and dolomitic marbles.",
    },
    {
        "name": "Pyrophyllite",
        "group": "Silicate (Phyllosilicate)",
        "formula": "Al2Si4O10(OH)2",
        "hardness_min": 1.0,
        "hardness_max": 2.0,
        "streak": "white",
        "luster": "pearly to greasy",
        "colors": ["white", "pale green", "yellowish", "gray"],
        "cleavage": "1 perfect basal direction",
        "fracture": "uneven",
        "crystal_system": "Monoclinic / Triclinic",
        "specific_gravity": 2.84,
        "diagnostic_tests": "Soapy feel like talc, but commonly forms radiating bladed rosettes rather than massive soapstone.",
        "occurrence": "Aluminous phyllites, schists, and acid hydrothermal alteration zones.",
    },
    {
        "name": "Kaolinite",
        "group": "Silicate (Clay / Phyllosilicate)",
        "formula": "Al2Si2O5(OH)4",
        "hardness_min": 2.0,
        "hardness_max": 2.5,
        "streak": "white",
        "luster": "earthy to dull",
        "colors": ["white", "cream", "pale yellow", "gray"],
        "cleavage": "1 perfect (microscopic)",
        "fracture": "earthy",
        "crystal_system": "Triclinic",
        "specific_gravity": 2.6,
        "diagnostic_tests": "Chalky earthy masses; sticks slightly to dry tongue; emits earthy clay odor when breathed on; plastic when wet.",
        "occurrence": "Weathering of feldspars in soils, hydrothermally altered rhyolite/granite, and claystones.",
    },
    {
        "name": "Chlorite",
        "group": "Silicate (Phyllosilicate)",
        "formula": "(Mg,Fe)5Al(Si3Al)O10(OH)8",
        "hardness_min": 2.0,
        "hardness_max": 2.5,
        "streak": "pale green to white",
        "luster": "pearly to vitreous",
        "colors": ["green", "dark green", "gray-green"],
        "cleavage": "1 perfect basal direction",
        "fracture": "micaceous",
        "crystal_system": "Monoclinic",
        "specific_gravity": 2.8,
        "diagnostic_tests": "Green micaceous flakes that are flexible but inelastic (bend without snapping back, unlike micas).",
        "occurrence": "Greenschist-facies metamorphic rocks (chlorite schist, greenstone) and altered mafic igneous rocks.",
    },
    {
        "name": "Serpentine (Antigorite / Chrysotile)",
        "group": "Silicate (Phyllosilicate)",
        "formula": "Mg3Si2O5(OH)4",
        "hardness_min": 2.5,
        "hardness_max": 4.0,
        "streak": "white",
        "luster": "waxy, greasy, or silky",
        "colors": ["green", "yellow-green", "olive green", "blackish-green"],
        "cleavage": "none to poor",
        "fracture": "splintery or conchoidal",
        "crystal_system": "Monoclinic",
        "specific_gravity": 2.55,
        "diagnostic_tests": "Smooth waxy/slickensided green surfaces; fibrous cross-veins (chrysotile); softer than jade/nephrite.",
        "occurrence": "Serpentinite belts, ophiolites, and hydrothermally altered peridotite.",
    },
    {
        "name": "Garnet (Almandine)",
        "group": "Silicate (Nesosilicate)",
        "formula": "Fe3Al2(SiO4)3",
        "hardness_min": 7.0,
        "hardness_max": 7.5,
        "streak": "white",
        "luster": "vitreous to resinous",
        "colors": ["red", "deep red", "brownish-red", "violet-red"],
        "cleavage": "none",
        "fracture": "conchoidal to uneven",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 4.15,
        "diagnostic_tests": "Equant 12-sided dodecahedral or 24-sided trapezohedral crystals; very hard (scratches quartz); no cleavage.",
        "occurrence": "Medium-to-high-grade mica schists, gneisses, eclogites, and heavy-mineral beach sands.",
    },
    {
        "name": "Staurolite",
        "group": "Silicate (Nesosilicate)",
        "formula": "Fe2Al9Si4O22(OH)2",
        "hardness_min": 7.0,
        "hardness_max": 7.5,
        "streak": "white to pale gray",
        "luster": "resinous to vitreous",
        "colors": ["reddish-brown", "dark brown", "blackish-brown"],
        "cleavage": "1 poor direction",
        "fracture": "subconchoidal",
        "crystal_system": "Monoclinic",
        "specific_gravity": 3.74,
        "diagnostic_tests": "Iconic cruciform penetration twins at 60 deg or 90 deg ('fairy crosses'); very hard (7-7.5).",
        "occurrence": "Medium-grade regional metamorphic pelitic schists (staurolite zone).",
    },
    {
        "name": "Kyanite",
        "group": "Silicate (Nesosilicate)",
        "formula": "Al2SiO5",
        "hardness_min": 4.5,
        "hardness_max": 7.0,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["blue", "light blue", "white", "gray", "green"],
        "cleavage": "1 perfect, 1 good",
        "fracture": "splintery",
        "crystal_system": "Triclinic",
        "specific_gravity": 3.6,
        "diagnostic_tests": "Extreme anisotropic hardness: Mohs 4.5 parallel to blade length vs. Mohs 6.5-7 perpendicular to blade length; sky-blue blades.",
        "occurrence": "High-pressure aluminous schists, gneisses, and eclogites.",
    },
    {
        "name": "Sillimanite",
        "group": "Silicate (Nesosilicate)",
        "formula": "Al2SiO5",
        "hardness_min": 6.5,
        "hardness_max": 7.5,
        "streak": "white",
        "luster": "vitreous to silky",
        "colors": ["white", "gray", "pale brown", "colorless"],
        "cleavage": "1 perfect direction",
        "fracture": "uneven",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 3.24,
        "diagnostic_tests": "Slender silky fibrous mats (fibrolite) or needle-like prisms; high hardness; high-temperature Al2SiO5 polymorph.",
        "occurrence": "High-grade regional metamorphic gneisses and migmatites.",
    },
    {
        "name": "Andalusite",
        "group": "Silicate (Nesosilicate)",
        "formula": "Al2SiO5",
        "hardness_min": 6.5,
        "hardness_max": 7.5,
        "streak": "white",
        "luster": "vitreous",
        "colors": ["pink", "reddish-brown", "gray", "olive green"],
        "cleavage": "2 good directions at ~89 degrees",
        "fracture": "subconchoidal",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 3.15,
        "diagnostic_tests": "Square prismatic cross-sections; chiastolite variety displays dark carbonaceous cross pattern inside crystal.",
        "occurrence": "Low-pressure contact metamorphic hornfels and aureole slates/schists.",
    },
    {
        "name": "Epidote",
        "group": "Silicate (Sorosilicate)",
        "formula": "Ca2(Fe,Al)Al2(SiO4)(Si2O7)O(OH)",
        "hardness_min": 6.0,
        "hardness_max": 7.0,
        "streak": "white to grayish",
        "luster": "vitreous",
        "colors": ["pistachio green", "yellow-green", "dark green"],
        "cleavage": "1 perfect, 1 imperfect",
        "fracture": "uneven",
        "crystal_system": "Monoclinic",
        "specific_gravity": 3.4,
        "diagnostic_tests": "Distinctive pistachio-green color; striated elongated prisms; scratches glass.",
        "occurrence": "Greenschist-facies metabasalts, skarns, calc-silicate marbles, and unakite.",
    },
    {
        "name": "Tourmaline (Schorl / Elbaite)",
        "group": "Silicate (Cyclosilicate)",
        "formula": "Na(Fe,Li,Al)3Al6(BO3)3Si6O18(OH,F)4",
        "hardness_min": 7.0,
        "hardness_max": 7.5,
        "streak": "white",
        "luster": "vitreous",
        "colors": ["black", "green", "pink", "blue", "brown", "multicolor"],
        "cleavage": "indistinct",
        "fracture": "conchoidal",
        "crystal_system": "Trigonal",
        "specific_gravity": 3.1,
        "diagnostic_tests": "Rounded triangular prism cross-section with heavy vertical striations; pyroelectric/piezoelectric; harder than hornblende.",
        "occurrence": "Granitic pegmatites, granites, greisens, and boron-rich metamorphic rocks.",
    },
    {
        "name": "Beryl (Aquamarine / Emerald)",
        "group": "Silicate (Cyclosilicate)",
        "formula": "Be3Al2Si6O18",
        "hardness_min": 7.5,
        "hardness_max": 8.0,
        "streak": "white",
        "luster": "vitreous",
        "colors": ["green", "blue", "yellow", "pink", "white", "colorless"],
        "cleavage": "1 imperfect basal direction",
        "fracture": "conchoidal to uneven",
        "crystal_system": "Hexagonal",
        "specific_gravity": 2.72,
        "diagnostic_tests": "Flat-terminated 6-sided hexagonal prisms; scratches quartz (Mohs 7.5-8); lighter density than topaz/corundum.",
        "occurrence": "Granitic pegmatites, mica schists, and hydrothermal veins.",
    },
    {
        "name": "Topaz",
        "group": "Silicate (Nesosilicate)",
        "formula": "Al2SiO4(F,OH)2",
        "hardness_min": 8.0,
        "hardness_max": 8.0,
        "streak": "white",
        "luster": "vitreous",
        "colors": ["colorless", "yellow", "amber", "blue", "pink", "brown"],
        "cleavage": "1 perfect basal direction",
        "fracture": "subconchoidal",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 3.53,
        "diagnostic_tests": "Mohs 8 standard (scratches quartz); 1 perfect basal cleavage (unlike quartz); noticeably heavy.",
        "occurrence": "Rhyolite cavities, granitic pegmatites, and tin-tungsten greisen veins.",
    },
    {
        "name": "Corundum (Ruby / Sapphire)",
        "group": "Oxide",
        "formula": "Al2O3",
        "hardness_min": 9.0,
        "hardness_max": 9.0,
        "streak": "white",
        "luster": "adamantine to vitreous",
        "colors": ["blue", "red", "gray", "brown", "pink", "yellow"],
        "cleavage": "none (basal and rhombohedral parting)",
        "fracture": "conchoidal",
        "crystal_system": "Trigonal",
        "specific_gravity": 4.02,
        "diagnostic_tests": "Mohs 9 standard (scratches topaz and tungsten carbide); barrel-shaped hexagonal crystals; high SG (4.0).",
        "occurrence": "Silica-undersaturated syenites, high-grade marbles, pelitic hornfels, and alluvial placers.",
    },
    {
        "name": "Diamond",
        "group": "Native Element",
        "formula": "C",
        "hardness_min": 10.0,
        "hardness_max": 10.0,
        "streak": "none (harder than streak plate)",
        "luster": "adamantine",
        "colors": ["colorless", "yellow", "brown", "gray", "blue", "pink"],
        "cleavage": "4 perfect octahedral directions",
        "fracture": "conchoidal",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 3.52,
        "diagnostic_tests": "Mohs 10 standard (scratches corundum); brilliant adamantine luster; extremely high thermal conductivity.",
        "occurrence": "Kimberlite and lamproite pipes, ultra-high-pressure metamorphic terranes, and alluvial placers.",
    },
    {
        "name": "Zircon",
        "group": "Silicate (Nesosilicate)",
        "formula": "ZrSiO4",
        "hardness_min": 7.5,
        "hardness_max": 7.5,
        "streak": "white",
        "luster": "adamantine to vitreous",
        "colors": ["brown", "reddish-brown", "yellow", "gray", "colorless"],
        "cleavage": "indistinct",
        "fracture": "conchoidal",
        "crystal_system": "Tetragonal",
        "specific_gravity": 4.68,
        "diagnostic_tests": "Square tetragonal dipyramidal prisms; very high specific gravity (4.7) and adamantine luster; premier U-Pb geochronometer.",
        "occurrence": "Accessory mineral in granites, syenites, pegmatites, and heavy-mineral sands.",
    },
    {
        "name": "Titanite (Sphene)",
        "group": "Silicate (Nesosilicate)",
        "formula": "CaTiSiO5",
        "hardness_min": 5.0,
        "hardness_max": 5.5,
        "streak": "white",
        "luster": "adamantine to resinous",
        "colors": ["brown", "yellow-green", "green", "yellow", "black"],
        "cleavage": "2 distinct directions",
        "fracture": "subconchoidal",
        "crystal_system": "Monoclinic",
        "specific_gravity": 3.52,
        "diagnostic_tests": "Distinctive wedge-shaped (envelope) crystals with high dispersion and adamantine-resinous luster.",
        "occurrence": "Granodiorite, syenite, diorite, gneiss, and alpine clefts.",
    },
    {
        "name": "Rutile",
        "group": "Oxide",
        "formula": "TiO2",
        "hardness_min": 6.0,
        "hardness_max": 6.5,
        "streak": "pale brown to yellowish",
        "luster": "adamantine to submetallic",
        "colors": ["reddish-brown", "dark red", "black", "golden"],
        "cleavage": "2 distinct directions",
        "fracture": "subconchoidal",
        "crystal_system": "Tetragonal",
        "specific_gravity": 4.23,
        "diagnostic_tests": "Elbows/geniculate knee-shaped twins; acicular golden needles inside quartz; high SG and adamantine luster.",
        "occurrence": "High-grade metamorphic rocks (eclogite, gneiss), pegmatites, and heavy beach sands.",
    },
    {
        "name": "Magnetite",
        "group": "Oxide (Spinel)",
        "formula": "Fe3O4",
        "hardness_min": 5.5,
        "hardness_max": 6.5,
        "streak": "black",
        "luster": "metallic to submetallic",
        "colors": ["black", "dark gray"],
        "cleavage": "none (octahedral parting)",
        "fracture": "subconchoidal to uneven",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 5.18,
        "diagnostic_tests": "Strongly attracted to a hand magnet (lodestone variety is naturally magnetic); black streak; octahedral crystals.",
        "occurrence": "Banded iron formations, skarns, mafic igneous rocks, and black beach sands.",
    },
    {
        "name": "Hematite",
        "group": "Oxide",
        "formula": "Fe2O3",
        "hardness_min": 5.5,
        "hardness_max": 6.5,
        "streak": "red-brown",
        "luster": "metallic (specular) or earthy",
        "colors": ["silver-gray", "black", "red-brown", "brick red"],
        "cleavage": "none",
        "fracture": "subconchoidal to uneven",
        "crystal_system": "Trigonal",
        "specific_gravity": 5.26,
        "diagnostic_tests": "Diagnostic cherry-red to reddish-brown streak regardless of metallic gray or earthy habit; non-magnetic.",
        "occurrence": "Banded iron formations, red-bed sedimentary cements, oolitic ironstones, and hydrothermal veins.",
    },
    {
        "name": "Goethite",
        "group": "Hydroxide",
        "formula": "FeO(OH)",
        "hardness_min": 5.0,
        "hardness_max": 5.5,
        "streak": "yellow-brown",
        "luster": "submetallic, silky, or earthy",
        "colors": ["brown", "yellow-brown", "blackish-brown"],
        "cleavage": "1 perfect direction",
        "fracture": "uneven",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 4.28,
        "diagnostic_tests": "Yellowish-brown (ochre) streak separates it from hematite (red-brown) and magnetite (black); botryoidal or radiating fibers.",
        "occurrence": "Gossans, bog iron deposits, weathered iron ores, and soils.",
    },
    {
        "name": "Limonite",
        "group": "Hydroxide (Mineraloid mixture)",
        "formula": "FeO(OH)·nH2O",
        "hardness_min": 4.0,
        "hardness_max": 5.5,
        "streak": "yellow-brown",
        "luster": "earthy to dull",
        "colors": ["yellow-brown", "ochre", "brown"],
        "cleavage": "none",
        "fracture": "earthy",
        "crystal_system": "Amorphous / Cryptocrystalline",
        "specific_gravity": 3.6,
        "diagnostic_tests": "Earthy yellow-brown masses or pseudomorphs after pyrite; bright yellow-brown streak.",
        "occurrence": "Oxidized caps of sulfide ore bodies (gossans), weathered ironstones, and bog deposits.",
    },
    {
        "name": "Ilmenite",
        "group": "Oxide",
        "formula": "FeTiO3",
        "hardness_min": 5.0,
        "hardness_max": 6.0,
        "streak": "black to brownish-black",
        "luster": "metallic to submetallic",
        "colors": ["black", "iron-gray"],
        "cleavage": "none",
        "fracture": "conchoidal",
        "crystal_system": "Trigonal",
        "specific_gravity": 4.72,
        "diagnostic_tests": "Weakly magnetic only when heated (unlike magnetite); black streak (unlike hematite); tabular crystals.",
        "occurrence": "Anorthosites, gabbros, diabase, and coastal heavy-mineral placer sands.",
    },
    {
        "name": "Chromite",
        "group": "Oxide (Spinel)",
        "formula": "FeCr2O4",
        "hardness_min": 5.5,
        "hardness_max": 5.5,
        "streak": "dark brown",
        "luster": "submetallic to pitchy",
        "colors": ["black", "brownish-black"],
        "cleavage": "none",
        "fracture": "uneven",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 4.6,
        "diagnostic_tests": "Dark chocolate-brown streak and non-magnetic character distinguish it from magnetite; granular masses in ultramafics.",
        "occurrence": "Layered mafic intrusions, peridotites, and podiform ophiolite deposits.",
    },
    {
        "name": "Pyrite (Fool's Gold)",
        "group": "Sulfide",
        "formula": "FeS2",
        "hardness_min": 6.0,
        "hardness_max": 6.5,
        "streak": "greenish-black",
        "luster": "metallic",
        "colors": ["brass-yellow", "pale yellow"],
        "cleavage": "indistinct",
        "fracture": "conchoidal to uneven",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 5.01,
        "diagnostic_tests": "Striated cubes or pyritohedra; brittle and scratches glass (harder than chalcopyrite and gold); greenish-black streak.",
        "occurrence": "Hydrothermal veins, black shales, coal seams, VMS deposits, and igneous rocks.",
    },
    {
        "name": "Marcasite",
        "group": "Sulfide",
        "formula": "FeS2",
        "hardness_min": 6.0,
        "hardness_max": 6.5,
        "streak": "grayish-black",
        "luster": "metallic",
        "colors": ["pale brass-yellow", "tin-white"],
        "cleavage": "poor",
        "fracture": "uneven",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 4.89,
        "diagnostic_tests": "Paler brassy-white tint than pyrite; cockscomb/spearhead twinned blades or radiating sedimentary nodules.",
        "occurrence": "Low-temperature hydrothermal veins, limestones, chalks, and organic-rich shales.",
    },
    {
        "name": "Chalcopyrite",
        "group": "Sulfide",
        "formula": "CuFeS2",
        "hardness_min": 3.5,
        "hardness_max": 4.0,
        "streak": "greenish-black",
        "luster": "metallic",
        "colors": ["brass-yellow", "gold-yellow", "iridescent tarnish"],
        "cleavage": "poor",
        "fracture": "uneven",
        "crystal_system": "Tetragonal",
        "specific_gravity": 4.2,
        "diagnostic_tests": "Deeper golden-brass color than pyrite, often with purple-blue iridescent tarnish; easily scratched by steel knife (Mohs 3.5-4).",
        "occurrence": "Porphyry copper deposits, VMS deposits, skarns, and hydrothermal veins.",
    },
    {
        "name": "Bornite (Peacock Ore)",
        "group": "Sulfide",
        "formula": "Cu5FeS4",
        "hardness_min": 3.0,
        "hardness_max": 3.0,
        "streak": "grayish-black",
        "luster": "metallic",
        "colors": ["bronze-brown", "purple", "blue", "iridescent"],
        "cleavage": "very poor",
        "fracture": "subconchoidal",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 5.08,
        "diagnostic_tests": "Fresh copper-red/bronze fracture rapidly tarnishes to vivid purple, violet, and blue iridescence; soft (Mohs 3).",
        "occurrence": "Porphyry copper deposits, supergene enrichment zones, and hydrothermal veins.",
    },
    {
        "name": "Galena",
        "group": "Sulfide",
        "formula": "PbS",
        "hardness_min": 2.5,
        "hardness_max": 2.5,
        "streak": "lead-gray",
        "luster": "metallic",
        "colors": ["lead-gray", "silver-gray"],
        "cleavage": "3 perfect cubic directions at 90 degrees",
        "fracture": "subconchoidal",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 7.58,
        "diagnostic_tests": "Extremely heavy heft (SG 7.6); bright silver-gray perfect cubic cleavage; soft (Mohs 2.5); lead-gray streak.",
        "occurrence": "Mississippi Valley-type carbonate deposits, hydrothermal veins, and skarns.",
    },
    {
        "name": "Sphalerite",
        "group": "Sulfide",
        "formula": "(Zn,Fe)S",
        "hardness_min": 3.5,
        "hardness_max": 4.0,
        "streak": "pale yellow to light brown",
        "luster": "resinous to adamantine",
        "colors": ["yellow", "amber", "brown", "black", "red"],
        "cleavage": "6 perfect dodecahedral directions",
        "fracture": "conchoidal",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 4.05,
        "diagnostic_tests": "Resinous luster with 6 cleavage planes; pale yellowish-brown streak smells faintly of rotten eggs (H2S) when scratched or treated with HCl.",
        "occurrence": "Mississippi Valley-type deposits, VMS deposits, and hydrothermal veins with galena.",
    },
    {
        "name": "Pyrrhotite",
        "group": "Sulfide",
        "formula": "Fe1-xS",
        "hardness_min": 3.5,
        "hardness_max": 4.5,
        "streak": "dark grayish-black",
        "luster": "metallic",
        "colors": ["bronze-brown", "bronze-yellow"],
        "cleavage": "none (basal parting)",
        "fracture": "uneven",
        "crystal_system": "Monoclinic / Hexagonal",
        "specific_gravity": 4.61,
        "diagnostic_tests": "Unique magnetic bronze sulfide; noticeably attracted to a strong magnet; softer than pyrite.",
        "occurrence": "Magmatic Ni-Cu sulfide deposits (Sudbury-type), skarns, and high-temperature veins.",
    },
    {
        "name": "Molybdenite",
        "group": "Sulfide",
        "formula": "MoS2",
        "hardness_min": 1.0,
        "hardness_max": 1.5,
        "streak": "bluish-gray",
        "luster": "metallic",
        "colors": ["lead-gray", "bluish-gray", "silver"],
        "cleavage": "1 perfect basal direction",
        "fracture": "flexible flakes",
        "crystal_system": "Hexagonal",
        "specific_gravity": 4.7,
        "diagnostic_tests": "Greasy metallic flakes that mark paper like graphite, but leaves a greenish-gray smudge on glazed porcelain and is twice as dense (SG 4.7).",
        "occurrence": "Porphyry Mo-Cu deposits, quartz veins, granites, and skarns.",
    },
    {
        "name": "Cinnabar",
        "group": "Sulfide",
        "formula": "HgS",
        "hardness_min": 2.0,
        "hardness_max": 2.5,
        "streak": "scarlet red",
        "luster": "adamantine to dull",
        "colors": ["cochineal red", "scarlet", "vermilion", "brownish-red"],
        "cleavage": "3 prismatic directions",
        "fracture": "subconchoidal",
        "crystal_system": "Trigonal",
        "specific_gravity": 8.1,
        "diagnostic_tests": "Extraordinarily high specific gravity (8.1); vivid scarlet streak; very soft (Mohs 2-2.5). Handle with care (mercury).",
        "occurrence": "Low-temperature hot-spring and epithermal hydrothermal deposits.",
    },
    {
        "name": "Stibnite",
        "group": "Sulfide",
        "formula": "Sb2S3",
        "hardness_min": 2.0,
        "hardness_max": 2.0,
        "streak": "lead-gray",
        "luster": "metallic",
        "colors": ["lead-gray", "steel-gray"],
        "cleavage": "1 perfect lengthwise direction",
        "fracture": "subconchoidal",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 4.63,
        "diagnostic_tests": "Long striated silvery-gray radiating swords/blades; extremely soft (scratched by fingernail); low melting point.",
        "occurrence": "Low-temperature hydrothermal veins and hot-spring deposits.",
    },
    {
        "name": "Arsenopyrite",
        "group": "Sulfide",
        "formula": "FeAsS",
        "hardness_min": 5.5,
        "hardness_max": 6.0,
        "streak": "black",
        "luster": "metallic",
        "colors": ["silver-white", "steel-gray"],
        "cleavage": "1 distinct direction",
        "fracture": "uneven",
        "crystal_system": "Monoclinic",
        "specific_gravity": 6.07,
        "diagnostic_tests": "Silvery-white prismatic crystals; emits faint garlic odor when struck with a rock hammer; high density (6.1).",
        "occurrence": "High-temperature gold-quartz veins, tin-tungsten deposits, and pegmatites.",
    },
    {
        "name": "Malachite",
        "group": "Carbonate",
        "formula": "Cu2CO3(OH)2",
        "hardness_min": 3.5,
        "hardness_max": 4.0,
        "streak": "pale green",
        "luster": "silky, vitreous, or earthy",
        "colors": ["bright green", "emerald green", "dark green"],
        "cleavage": "1 perfect (rarely seen in massive form)",
        "fracture": "subconchoidal",
        "crystal_system": "Monoclinic",
        "specific_gravity": 4.0,
        "diagnostic_tests": "Vivid banded emerald-green botryoidal masses; effervesces in dilute HCl; pale green streak.",
        "occurrence": "Oxidized weathering zones of copper deposits, frequently intergrown with azurite.",
    },
    {
        "name": "Azurite",
        "group": "Carbonate",
        "formula": "Cu3(CO3)2(OH)2",
        "hardness_min": 3.5,
        "hardness_max": 4.0,
        "streak": "light blue",
        "luster": "vitreous to earthy",
        "colors": ["azure blue", "deep blue", "cobalt blue"],
        "cleavage": "1 good, 1 fair",
        "fracture": "conchoidal",
        "crystal_system": "Monoclinic",
        "specific_gravity": 3.77,
        "diagnostic_tests": "Deep azure-blue color with light-blue streak; effervesces briskly in dilute HCl.",
        "occurrence": "Oxidized upper zones of copper ore deposits alongside malachite.",
    },
    {
        "name": "Chrysocolla",
        "group": "Silicate (Hydrous Cu Silicate)",
        "formula": "(Cu,Al)2H2Si2O5(OH)4·nH2O",
        "hardness_min": 2.5,
        "hardness_max": 3.5,
        "streak": "pale blue-green to white",
        "luster": "vitreous, waxy, or earthy",
        "colors": ["cyan", "turquoise", "blue-green", "green"],
        "cleavage": "none",
        "fracture": "conchoidal",
        "crystal_system": "Orthorhombic (cryptocrystalline)",
        "specific_gravity": 2.15,
        "diagnostic_tests": "Bright cyan-turquoise crust that sticks to a dry tongue; softer than turquoise (Mohs 2.5-3.5); does NOT fizz in HCl.",
        "occurrence": "Oxidized zones of copper porphyry and skarn deposits.",
    },
    {
        "name": "Turquoise",
        "group": "Phosphate",
        "formula": "CuAl6(PO4)4(OH)8·4H2O",
        "hardness_min": 5.0,
        "hardness_max": 6.0,
        "streak": "white to pale blue-green",
        "luster": "waxy to subvitreous",
        "colors": ["sky blue", "robin's-egg blue", "blue-green", "green"],
        "cleavage": "none (massive)",
        "fracture": "subconchoidal",
        "crystal_system": "Triclinic",
        "specific_gravity": 2.75,
        "diagnostic_tests": "Waxy sky-blue veins/nodules; much harder (Mohs 5-6) than chrysocolla; non-effervescent in HCl.",
        "occurrence": "Arid-region supergene weathering of copper-bearing aluminum-rich volcanic/sedimentary rocks.",
    },
    {
        "name": "Native Copper",
        "group": "Native Element",
        "formula": "Cu",
        "hardness_min": 2.5,
        "hardness_max": 3.0,
        "streak": "copper-red (shiny)",
        "luster": "metallic",
        "colors": ["copper-red", "brown", "green patina"],
        "cleavage": "none",
        "fracture": "hackly",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 8.94,
        "diagnostic_tests": "Malleable and ductile with jagged hackly fracture; very high SG (8.9); bright copper-red fresh scratch.",
        "occurrence": "Basalt vesicles (Keweenaw-type), oxidized copper zones, and sedimentary red-bed copper deposits.",
    },
    {
        "name": "Native Gold",
        "group": "Native Element",
        "formula": "Au",
        "hardness_min": 2.5,
        "hardness_max": 3.0,
        "streak": "golden-yellow",
        "luster": "metallic",
        "colors": ["gold-yellow", "yellow"],
        "cleavage": "none",
        "fracture": "hackly",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 19.3,
        "diagnostic_tests": "Extreme density (SG 19.3); malleable (dents/flattens rather than shattering like pyrite); golden-yellow streak.",
        "occurrence": "Orogenic quartz veins, epithermal deposits, and alluvial stream placers.",
    },
    {
        "name": "Native Silver",
        "group": "Native Element",
        "formula": "Ag",
        "hardness_min": 2.5,
        "hardness_max": 3.0,
        "streak": "silver-white",
        "luster": "metallic",
        "colors": ["silver-white", "tarnished black", "gray"],
        "cleavage": "none",
        "fracture": "hackly",
        "crystal_system": "Isometric (Cubic)",
        "specific_gravity": 10.5,
        "diagnostic_tests": "Malleable wires/dendrites; very heavy (SG 10.5); bright silver-white streak beneath dark tarnish.",
        "occurrence": "Hydrothermal silver-cobalt-nickel veins and oxidized zones of silver sulfide deposits.",
    },
    {
        "name": "Native Sulfur",
        "group": "Native Element",
        "formula": "S",
        "hardness_min": 1.5,
        "hardness_max": 2.5,
        "streak": "white to pale yellow",
        "luster": "resinous to greasy",
        "colors": ["bright yellow", "lemon yellow", "honey yellow"],
        "cleavage": "imperfect",
        "fracture": "conchoidal",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 2.07,
        "diagnostic_tests": "Bright lemon-yellow brittle crystals; very low density (2.07); crackling sound when warmed in hand; sulfurous odor.",
        "occurrence": "Volcanic fumaroles, solfataras, and evaporite gypsum cap rocks.",
    },
    {
        "name": "Graphite",
        "group": "Native Element",
        "formula": "C",
        "hardness_min": 1.0,
        "hardness_max": 2.0,
        "streak": "black to dark gray",
        "luster": "metallic to earthy",
        "colors": ["steel-gray", "black"],
        "cleavage": "1 perfect basal direction",
        "fracture": "flaky",
        "crystal_system": "Hexagonal",
        "specific_gravity": 2.23,
        "diagnostic_tests": "Greasy feel; easily marks paper and fingers black; very light (SG 2.2, half of molybdenite); electrically conductive.",
        "occurrence": "Metamorphosed organic-rich shales, marbles, schists, and gneisses.",
    },
    {
        "name": "Siderite",
        "group": "Carbonate",
        "formula": "FeCO3",
        "hardness_min": 3.5,
        "hardness_max": 4.5,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["yellow-brown", "tan", "dark brown", "gray"],
        "cleavage": "3 perfect rhombohedral directions",
        "fracture": "uneven",
        "crystal_system": "Trigonal",
        "specific_gravity": 3.96,
        "diagnostic_tests": "Noticeably heavier (SG ~4.0) than calcite/dolomite; curved brown rhombohedra; fizzes only in warm HCl.",
        "occurrence": "Sedimentary ironstones, coal-measure concretions, and hydrothermal veins.",
    },
    {
        "name": "Rhodochrosite",
        "group": "Carbonate",
        "formula": "MnCO3",
        "hardness_min": 3.5,
        "hardness_max": 4.0,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["rose pink", "raspberry red", "pink", "brownish-pink"],
        "cleavage": "3 perfect rhombohedral directions",
        "fracture": "uneven",
        "crystal_system": "Trigonal",
        "specific_gravity": 3.7,
        "diagnostic_tests": "Raspberry-pink color with rhombohedral cleavage and Mohs 3.5-4 (softer than rhodonite); effervesces in warm HCl.",
        "occurrence": "Hydrothermal silver/lead/zinc veins and sedimentary manganese deposits.",
    },
    {
        "name": "Celestite (Celestine)",
        "group": "Sulfate",
        "formula": "SrSO4",
        "hardness_min": 3.0,
        "hardness_max": 3.5,
        "streak": "white",
        "luster": "vitreous to pearly",
        "colors": ["pale blue", "sky blue", "white", "colorless"],
        "cleavage": "1 perfect, 1 good",
        "fracture": "uneven",
        "crystal_system": "Orthorhombic",
        "specific_gravity": 3.97,
        "diagnostic_tests": "Delicate sky-blue orthorhombic blades in geodes; high specific gravity (~4.0); does not fizz in HCl.",
        "occurrence": "Evaporite limestones, dolostones, and sedimentary geodes.",
    },
    {
        "name": "Scheelite",
        "group": "Tungstate",
        "formula": "CaWO4",
        "hardness_min": 4.5,
        "hardness_max": 5.0,
        "streak": "white",
        "luster": "subadamantine to vitreous",
        "colors": ["white", "yellow", "orange", "tan", "brown"],
        "cleavage": "1 distinct direction",
        "fracture": "subconchoidal",
        "crystal_system": "Tetragonal",
        "specific_gravity": 6.1,
        "diagnostic_tests": "Startlingly high heft (SG 6.1) for a pale non-metallic mineral; intense bright blue-white fluorescence under shortwave UV.",
        "occurrence": "Contact metamorphic tactite/skarn deposits and high-temperature quartz veins.",
    },
]


def load_nadia_property(prop_key: str, env_fallback: str = "") -> str:
    props_file = Path.home() / ".nadia" / "nadia.properties"
    if props_file.exists():
        try:
            for raw_line in props_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                if k.strip() == prop_key:
                    val = v.strip().replace("\\:", ":")
                    if val:
                        return val
        except Exception:
            pass
    return os.environ.get(env_fallback, "") if env_fallback else ""


def http_get(url: str, headers: dict = None, timeout: int = 25) -> bytes:
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def cmd_identify(args):
    matches = []
    name_q = args.name.strip().lower()
    streak_q = args.streak.strip().lower()
    luster_q = args.luster.strip().lower()
    color_q = args.color.strip().lower()
    group_q = args.group.strip().lower()

    for m in MINERAL_DATABASE:
        if name_q and name_q not in m["name"].lower() and name_q not in m["formula"].lower():
            continue
        if group_q and group_q not in m["group"].lower():
            continue
        if args.hardness_min is not None and m["hardness_max"] < args.hardness_min:
            continue
        if args.hardness_max is not None and m["hardness_min"] > args.hardness_max:
            continue
        if streak_q and streak_q not in m["streak"].lower():
            continue
        if luster_q:
            luster_val = m["luster"].lower()
            if luster_q == "metallic":
                if "metallic" not in luster_val or luster_val == "non-metallic":
                    continue
            elif luster_q in ("nonmetallic", "non-metallic"):
                if "metallic" in luster_val and "submetallic" not in luster_val:
                    continue
            elif luster_q not in luster_val:
                continue
        if color_q and not any(color_q in c.lower() for c in m["colors"]):
            continue
        matches.append(m)

    print(
        json.dumps(
            {
                "mode": "offline_reference_database",
                "database_size": len(MINERAL_DATABASE),
                "filters": {
                    "name": args.name or None,
                    "group": args.group or None,
                    "hardness_min": args.hardness_min,
                    "hardness_max": args.hardness_max,
                    "streak": args.streak or None,
                    "luster": args.luster or None,
                    "color": args.color or None,
                },
                "total_matches": len(matches),
                "count": min(len(matches), args.limit),
                "minerals": matches[: args.limit],
            },
            indent=2,
        )
    )


def cmd_mindat(args):
    api_key = load_nadia_property("nadia.prop.mindat.apiKey", "MINDAT_API_KEY")
    if not api_key:
        print(
            json.dumps(
                {
                    "error": (
                        "Missing required property nadia.prop.mindat.apiKey in ~/.nadia/nadia.properties "
                        "(or MINDAT_API_KEY environment variable). Use the offline 'identify' subcommand for keyless lookups."
                    )
                }
            )
        )
        sys.exit(1)

    params = {
        "name": args.name,
        "page_size": str(args.limit),
    }
    url = f"{MINDAT_BASE_URL}?{urllib.parse.urlencode(params)}"
    try:
        raw = http_get(
            url,
            headers={
                "Authorization": f"Token {api_key}",
                "Accept": "application/json",
            },
        )
        data = json.loads(raw.decode("utf-8"))
        items = data.get("results", data if isinstance(data, list) else [])
        geomaterials = []
        for g in items[: args.limit]:
            geomaterials.append(
                {
                    "id": g.get("id"),
                    "name": g.get("name"),
                    "ima_formula": g.get("ima_formula") or g.get("mindat_formula"),
                    "ima_status": g.get("ima_status"),
                    "crystal_system": g.get("csystem"),
                    "hardness_min": g.get("hmin"),
                    "hardness_max": g.get("hmax"),
                    "specific_gravity_min": g.get("dmeas"),
                    "specific_gravity_max": g.get("dmeas2"),
                    "streak": g.get("streak"),
                    "luster": g.get("lustre"),
                    "colour": g.get("colour"),
                    "cleavage": g.get("cleavage"),
                    "fracture": g.get("fracturetype"),
                    "url": f"https://www.mindat.org/min-{g.get('id')}.html" if g.get("id") else None,
                }
            )
        print(
            json.dumps(
                {
                    "query": args.name,
                    "count": len(geomaterials),
                    "geomaterials": geomaterials,
                },
                indent=2,
            )
        )
    except Exception as exc:
        print(json.dumps({"error": f"Mindat API query failed: {exc}"}))
        sys.exit(1)


def normalize_state_name(state_input: str) -> str:
    s = state_input.strip()
    if len(s) == 2 and s.upper() in US_STATES:
        return US_STATES[s.upper()]
    return s


def cmd_localities(args):
    if not args.state and not args.commodity:
        print(json.dumps({"error": "Provide at least --state (e.g., CO) or --commodity (e.g., gold)."}))
        sys.exit(1)

    state_name = normalize_state_name(args.state) if args.state else ""
    commodity_q = args.commodity.strip()

    # Strategy 1: USGS MRDS WFS GeoJSON (OGC Filter / CQL_FILTER)
    # Strategy 2: USGS MRDS search-result.php CSV/JSON export
    errors = []

    # Try USGS MRDS CSV export endpoint first (clean tabular search with state & commodity filters)
    try:
        search_params = {"f": "csv"}
        if state_name:
            search_params["state"] = state_name
        if commodity_q:
            search_params["commod"] = commodity_q
        url = f"{MRDS_SEARCH_URL}?{urllib.parse.urlencode(search_params)}"
        raw = http_get(url, headers={"Accept": "text/csv,text/plain,*/*"}, timeout=12)
        text = raw.decode("utf-8", errors="ignore").strip()
        if text and not text.lstrip().startswith("<") and "," in text.splitlines()[0]:
            reader = csv.DictReader(io.StringIO(text))
            localities = []
            for row in reader:
                if len(localities) >= args.limit:
                    break
                lat_val = row.get("latitude") or row.get("lat")
                lon_val = row.get("longitude") or row.get("lon")
                try:
                    lat_f = float(lat_val) if lat_val not in (None, "") else None
                    lon_f = float(lon_val) if lon_val not in (None, "") else None
                except ValueError:
                    lat_f, lon_f = None, None
                localities.append(
                    {
                        "dep_id": row.get("dep_id") or row.get("mrds_id"),
                        "site_name": row.get("site_name") or row.get("name"),
                        "dev_stat": row.get("dev_stat"),
                        "commodities": row.get("commod1") or row.get("commod") or row.get("commodities"),
                        "secondary_commodities": row.get("commod2") or row.get("commod3"),
                        "state": row.get("state"),
                        "county": row.get("county"),
                        "latitude": lat_f,
                        "longitude": lon_f,
                        "url": row.get("url")
                        or (f"https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id={row.get('dep_id')}" if row.get("dep_id") else None),
                    }
                )
            print(
                json.dumps(
                    {
                        "source": "USGS MRDS (search-result CSV)",
                        "state": state_name or None,
                        "commodity": commodity_q or None,
                        "count": len(localities),
                        "localities": localities,
                    },
                    indent=2,
                )
            )
            return
        errors.append("MRDS search-result CSV returned HTML or empty body")
    except Exception as exc:
        errors.append(f"MRDS search-result CSV failed: {exc}")

    # Fallback Strategy 2: USGS MRDS WFS GeoJSON
    try:
        # Build OGC XML filter for WFS 1.1.0 / 2.0.0
        clauses = []
        if state_name:
            clauses.append(
                f"<PropertyIsLike wildCard='*' singleChar='.' escapeChar='!'>"
                f"<PropertyName>state</PropertyName><Literal>*{state_name}*</Literal></PropertyIsLike>"
            )
        if commodity_q:
            clauses.append(
                f"<PropertyIsLike wildCard='*' singleChar='.' escapeChar='!'>"
                f"<PropertyName>commod</PropertyName><Literal>*{commodity_q}*</Literal></PropertyIsLike>"
            )
        if len(clauses) == 1:
            ogc_filter = f"<Filter>{clauses[0]}</Filter>"
        else:
            ogc_filter = f"<Filter><And>{''.join(clauses)}</And></Filter>"

        wfs_params = {
            "service": "WFS",
            "version": "1.1.0",
            "request": "GetFeature",
            "typeName": "mrds",
            "outputFormat": "geojson",
            "maxFeatures": str(args.limit),
            "Filter": ogc_filter,
        }
        wfs_url = f"{MRDS_WFS_URL}?{urllib.parse.urlencode(wfs_params)}"
        raw = http_get(wfs_url, headers={"Accept": "application/json"}, timeout=12)
        data = json.loads(raw.decode("utf-8"))
        features = data.get("features", [])
        localities = []
        for feat in features[: args.limit]:
            props = feat.get("properties") or {}
            coords = (feat.get("geometry") or {}).get("coordinates") or [None, None]
            localities.append(
                {
                    "dep_id": props.get("dep_id") or props.get("mrds_id"),
                    "site_name": props.get("site_name") or props.get("name"),
                    "dev_stat": props.get("dev_stat"),
                    "commodities": props.get("commod1") or props.get("commod"),
                    "state": props.get("state"),
                    "county": props.get("county"),
                    "longitude": coords[0] if len(coords) > 0 else None,
                    "latitude": coords[1] if len(coords) > 1 else None,
                    "url": props.get("url"),
                }
            )
        print(
            json.dumps(
                {
                    "source": "USGS MRDS (WFS GeoJSON)",
                    "state": state_name or None,
                    "commodity": commodity_q or None,
                    "count": len(localities),
                    "localities": localities,
                },
                indent=2,
            )
        )
        return
    except Exception as exc:
        errors.append(f"MRDS WFS GeoJSON failed: {exc}")

    print(
        json.dumps(
            {
                "error": "USGS MRDS localities query failed across endpoints.",
                "details": errors,
                "hint": "Verify network connectivity to mrdata.usgs.gov or try a broader state/commodity name.",
            },
            indent=2,
        )
    )
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Identify minerals offline, query Mindat, and search USGS MRDS localities.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_id = sub.add_parser("identify", help="Offline mineral identification by physical properties")
    p_id.add_argument("--name", default="", help="Partial mineral name or chemical formula")
    p_id.add_argument("--group", default="", help="Mineral group (e.g., silicate, carbonate, sulfide, oxide)")
    p_id.add_argument("--hardness-min", type=float, default=None, help="Minimum Mohs hardness (1.0-10.0)")
    p_id.add_argument("--hardness-max", type=float, default=None, help="Maximum Mohs hardness (1.0-10.0)")
    p_id.add_argument("--streak", default="", help="Streak color (e.g., white, black, red, yellow-brown)")
    p_id.add_argument("--luster", default="", help="Luster (e.g., metallic, vitreous, pearly, resinous, earthy)")
    p_id.add_argument("--color", default="", help="Specimen color (e.g., green, blue, yellow, pink, black)")
    p_id.add_argument("--limit", type=int, default=20, help="Maximum matching minerals to return")
    p_id.set_defaults(func=cmd_identify)

    p_min = sub.add_parser("mindat", help="Query Mindat.org API v1 geomaterials (requires nadia.prop.mindat.apiKey)")
    p_min.add_argument("--name", required=True, help="Mineral name to query on Mindat")
    p_min.add_argument("--limit", type=int, default=15, help="Maximum results to return")
    p_min.set_defaults(func=cmd_mindat)

    p_loc = sub.add_parser("localities", help="Search USGS MRDS historic mines and mineral deposits")
    p_loc.add_argument("--state", default="", help="US state name or 2-letter code (e.g., CO, Nevada)")
    p_loc.add_argument("--commodity", default="", help="Commodity name (e.g., gold, copper, fluorite, silver)")
    p_loc.add_argument("--limit", type=int, default=20, help="Maximum localities to return")
    p_loc.set_defaults(func=cmd_localities)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
