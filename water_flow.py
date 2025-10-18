# W03 Project: Water Pressure
# Implements physics helpers and a small CLI that prints final house pressure (kPa).

def water_column_height(tower_height: float, tank_height: float) -> float:
    return tower_height + 0.75 * tank_height


def pressure_gain_from_water_height(height: float) -> float:
    WATER_DENSITY = 998.2    # kg/m^3
    GRAVITY = 9.80665        # m/s^2
    return WATER_DENSITY * GRAVITY * height / 1000


def pressure_loss_from_pipe(pipe_diameter: float, pipe_length: float,
                            friction_factor: float, fluid_velocity: float) -> float:
    WATER_DENSITY = 998.2
    return -(friction_factor * pipe_length * WATER_DENSITY * fluid_velocity**2) / (2000 * pipe_diameter)


def pressure_loss_from_fittings(fluid_velocity: float, quantity_fittings: int) -> float:
    WATER_DENSITY = 998.2
    K_PER_FITTING = 0.04
    return -(K_PER_FITTING * WATER_DENSITY * fluid_velocity**2 * quantity_fittings) / 2000


def reynolds_number(hydraulic_diameter: float, fluid_velocity: float) -> float:
    WATER_DENSITY = 998.2
    WATER_DYNAMIC_VISCOSITY = 0.0010016
    return WATER_DENSITY * hydraulic_diameter * fluid_velocity / WATER_DYNAMIC_VISCOSITY


def pressure_loss_from_pipe_reduction(larger_diameter: float, fluid_velocity: float,
                                      reynolds_number_value: float, smaller_diameter: float) -> float:
    WATER_DENSITY = 998.2
    ratio4_minus_1 = (larger_diameter / smaller_diameter) ** 4 - 1
    k = (0.1 + 50.0 / reynolds_number_value) * ratio4_minus_1
    return -(k * WATER_DENSITY * fluid_velocity**2) / 2000


def compute_house_pressure_kpa(
    tower_height: float,
    tank_wall_height: float,
    supply_length: float,
    qty_90s: int,
    house_length: float,
) -> float:
    """Replicates the course's scenario to reach the sample 158.7 kPa result."""
    # Given design constants:
    D_LARGE = 0.28687
    D_SMALL = 0.048692
    F_LARGE = 0.013
    F_SMALL = 0.018
    V_LARGE = 1.65
    V_SMALL = 1.75

    p = 0.0
    h = water_column_height(tower_height, tank_wall_height)
    p += pressure_gain_from_water_height(h)
    p += pressure_loss_from_pipe(D_LARGE, supply_length, F_LARGE, V_LARGE)
    p += pressure_loss_from_fittings(V_LARGE, qty_90s)
    R_large = reynolds_number(D_LARGE, V_LARGE)
    p += pressure_loss_from_pipe_reduction(D_LARGE, V_LARGE, R_large, D_SMALL)
    p += pressure_loss_from_pipe(D_SMALL, house_length, F_SMALL, V_SMALL)
    return p


def main():
    tower = float(input("Height of water tower (meters): "))
    tank = float(input("Height of water tank walls (meters): "))
    supply_len = float(
        input("Length of supply pipe from tank to lot (meters): "))
    ninety_count = int(input("Number of 90° angles in supply pipe: "))
    house_len = float(input("Length of pipe from supply to house (meters): "))

    p = compute_house_pressure_kpa(
        tower, tank, supply_len, ninety_count, house_len)
    print(f"Pressure at house: {p:.1f} kilopascals")


if __name__ == "__main__":
    main()
