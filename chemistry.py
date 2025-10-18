"""
Enhancements beyond the base requirements:
1) Robust input loop with clear error messages:
   - Re-prompts on invalid formulas (using FormulaError).
   - Re-prompts on invalid mass (non-numeric or negative).
2) Shows a composition breakdown by element: atoms and percent-by-mass.
3) Allows repeated calculations in one run (Y/N at the end).
4) Type hints and small helper functions for clarity.
"""
from __future__ import annotations

from typing import Dict, Iterable, List, Sequence, Tuple, Union
from formula import parse_formula, FormulaError

# Indexes within each element's value list
NAME_INDEX = 0
ATOMIC_MASS_INDEX = 1

Pair = Union[List[Union[str, int]], Tuple[Union[str, int], ...]]

def make_periodic_table() -> Dict[str, List[Union[str, float]]]:
    periodic_table_dict = {
        # symbol: [name, atomic_mass]
        "Ac": ["Actinium", 227],
        "Ag": ["Silver", 107.8682],
        "Al": ["Aluminum", 26.9815386],
        "Ar": ["Argon", 39.948],
        "As": ["Arsenic", 74.9216],
        "At": ["Astatine", 210],
        "Au": ["Gold", 196.966569],
        "B": ["Boron", 10.811],
        "Ba": ["Barium", 137.327],
        "Be": ["Beryllium", 9.012182],
        "Bi": ["Bismuth", 208.9804],
        "Br": ["Bromine", 79.904],
        "C": ["Carbon", 12.0107],
        "Ca": ["Calcium", 40.078],
        "Cd": ["Cadmium", 112.411],
        "Ce": ["Cerium", 140.116],
        "Cl": ["Chlorine", 35.453],
        "Co": ["Cobalt", 58.933195],
        "Cr": ["Chromium", 51.9961],
        "Cs": ["Cesium", 132.9054519],
        "Cu": ["Copper", 63.546],
        "Dy": ["Dysprosium", 162.5],
        "Er": ["Erbium", 167.259],
        "Eu": ["Europium", 151.964],
        "F": ["Fluorine", 18.9984032],
        "Fe": ["Iron", 55.845],
        "Fr": ["Francium", 223],
        "Ga": ["Gallium", 69.723],
        "Gd": ["Gadolinium", 157.25],
        "Ge": ["Germanium", 72.64],
        "H": ["Hydrogen", 1.00794],
        "He": ["Helium", 4.002602],
        "Hf": ["Hafnium", 178.49],
        "Hg": ["Mercury", 200.59],
        "Ho": ["Holmium", 164.93032],
        "I": ["Iodine", 126.90447],
        "In": ["Indium", 114.818],
        "Ir": ["Iridium", 192.217],
        "K": ["Potassium", 39.0983],
        "Kr": ["Krypton", 83.798],
        "La": ["Lanthanum", 138.90547],
        "Li": ["Lithium", 6.941],
        "Lu": ["Lutetium", 174.9668],
        "Mg": ["Magnesium", 24.305],
        "Mn": ["Manganese", 54.938045],
        "Mo": ["Molybdenum", 95.96],
        "N": ["Nitrogen", 14.0067],
        "Na": ["Sodium", 22.98976928],
        "Nb": ["Niobium", 92.90638],
        "Nd": ["Neodymium", 144.242],
        "Ne": ["Neon", 20.1797],
        "Ni": ["Nickel", 58.6934],
        "Np": ["Neptunium", 237],
        "O": ["Oxygen", 15.9994],
        "Os": ["Osmium", 190.23],
        "P": ["Phosphorus", 30.973762],
        "Pa": ["Protactinium", 231.03588],
        "Pb": ["Lead", 207.2],
        "Pd": ["Palladium", 106.42],
        "Pm": ["Promethium", 145],
        "Po": ["Polonium", 209],
        "Pr": ["Praseodymium", 140.90765],
        "Pt": ["Platinum", 195.084],
        "Pu": ["Plutonium", 244],
        "Ra": ["Radium", 226],
        "Rb": ["Rubidium", 85.4678],
        "Re": ["Rhenium", 186.207],
        "Rh": ["Rhodium", 102.9055],
        "Rn": ["Radon", 222],
        "Ru": ["Ruthenium", 101.07],
        "S": ["Sulfur", 32.065],
        "Sb": ["Antimony", 121.76],
        "Sc": ["Scandium", 44.955912],
        "Se": ["Selenium", 78.96],
        "Si": ["Silicon", 28.0855],
        "Sm": ["Samarium", 150.36],
        "Sn": ["Tin", 118.71],
        "Sr": ["Strontium", 87.62],
        "Ta": ["Tantalum", 180.94788],
        "Tb": ["Terbium", 158.92535],
        "Tc": ["Technetium", 98],
        "Te": ["Tellurium", 127.6],
        "Th": ["Thorium", 232.03806],
        "Ti": ["Titanium", 47.867],
        "Tl": ["Thallium", 204.3833],
        "Tm": ["Thulium", 168.93421],
        "U": ["Uranium", 238.02891],
        "V": ["Vanadium", 50.9415],
        "W": ["Tungsten", 183.84],
        "Xe": ["Xenon", 131.293],
        "Y": ["Yttrium", 88.90585],
        "Yb": ["Ytterbium", 173.054],
        "Zn": ["Zinc", 65.38],
        "Zr": ["Zirconium", 91.224],
    }
    return periodic_table_dict

def compute_molar_mass(symbol_quantity_list: Sequence[Pair], periodic_table_dict) -> float:
    total_mass = 0.0
    for item in symbol_quantity_list:
        symbol = item[0]
        quantity = item[1]
        atomic_mass = periodic_table_dict[symbol][ATOMIC_MASS_INDEX]
        total_mass += atomic_mass * quantity
    return total_mass

def compute_percent_composition(symbol_quantity_list: Sequence[Pair], periodic_table_dict) -> List[Tuple[str, float]]:
    """Return list of (symbol, percent_by_mass) sorted descending by percent."""
    molar_mass = compute_molar_mass(symbol_quantity_list, periodic_table_dict)
    if molar_mass == 0:
        return []
    parts: List[Tuple[str, float]] = []
    for item in symbol_quantity_list:
        symbol = item[0]
        quantity = item[1]
        mass = periodic_table_dict[symbol][ATOMIC_MASS_INDEX] * quantity
        parts.append((symbol, (mass / molar_mass) * 100.0))
    # Sort largest % first
    parts.sort(key=lambda x: x[1], reverse=True)
    return parts

def prompt_formula(periodic_table_dict) -> Sequence[Pair]:
    while True:
        formula = input("Enter the molecular formula of the sample: ").strip()
        try:
            return parse_formula(formula, periodic_table_dict)
        except FormulaError as e:
            print("Invalid formula. Please try again.")

def prompt_mass() -> float:
    while True:
        text = input("Enter the mass in grams of the sample: ").strip()
        try:
            mass = float(text)
            if mass < 0:
                print("Mass cannot be negative. Try again.")
                continue
            return mass
        except ValueError:
            print("Please enter a valid number for mass.")

def main():
    periodic_table_dict = make_periodic_table()
    while True:
        sym_quant_list = prompt_formula(periodic_table_dict)
        sample_mass = prompt_mass()

        molar_mass = compute_molar_mass(sym_quant_list, periodic_table_dict)
        moles = sample_mass / molar_mass if molar_mass != 0 else 0.0

        print(f"{molar_mass:.5f} grams/mole")
        print(f"{moles:.5f} moles")

        # Extra: composition table
        parts = compute_percent_composition(sym_quant_list, periodic_table_dict)
        if parts:
            print("Percent composition by mass:")
            for sym, pct in parts:
                print(f"  {sym}: {pct:.2f}%")

        again = input("Another calculation? (Y/N): ").strip().lower()
        if again not in ("y", "yes"):
            break

if __name__ == "__main__":
    main()
