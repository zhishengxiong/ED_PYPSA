from pathlib import Path

import pandas as pd


def validate_file_exists(file_path):
    """Check whether an input file exists."""
    if not file_path.exists():
        raise FileNotFoundError(f"Input file not found: {file_path}")


def validate_time_horizon(T, raw_demand, raw_pv_profile, raw_prices):
    """Check whether the requested time horizon is available."""
    if T <= 0:
        raise ValueError("T must be positive.")

    if T > raw_demand.shape[1]:
        raise ValueError(
            f"T={T} exceeds available demand time steps: {raw_demand.shape[1]}"
        )

    if T > len(raw_pv_profile):
        raise ValueError(
            f"T={T} exceeds available PV time steps: {len(raw_pv_profile)}"
        )

    if T > len(raw_prices):
        raise ValueError(
            f"T={T} exceeds available price time steps: {len(raw_prices)}"
        )


def load_input_data(
    T,
    ieee_file_name="IEEE33.xlsx",
    der_file_name="Data.xlsx",
    verbose=True,
):
    """
    Load and clean input data for the network-constrained ED model.

    The default input network is IEEE33. Other test systems, such as IEEE69,
    can be loaded by changing ieee_file_name.
    """
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"

    ieee_file = data_dir / ieee_file_name
    der_file = data_dir / der_file_name

    if verbose:
        print("Project root:", project_root)
        print("IEEE file exists:", ieee_file.exists(), ieee_file)
        print("DER file exists:", der_file.exists(), der_file)

    validate_file_exists(ieee_file)
    validate_file_exists(der_file)

    raw_lines = pd.read_excel(ieee_file, sheet_name="Lines")
    raw_demand = pd.read_excel(
        ieee_file,
        sheet_name="Predictive_demand",
        header=None,
    )

    raw_generators = pd.read_excel(der_file, sheet_name="Generators")
    raw_ess = pd.read_excel(der_file, sheet_name="ESS")
    raw_prices = pd.read_excel(der_file, sheet_name="Prices")
    raw_pv_location = pd.read_excel(der_file, sheet_name="PVLocation")
    raw_pv_profile = pd.read_excel(der_file, sheet_name="PVPredictive")

    validate_time_horizon(
        T,
        raw_demand,
        raw_pv_profile,
        raw_prices,
    )

    lines = pd.DataFrame()

    # Original IEEE node index is 1-based; PyPSA bus names here are 0-based.
    lines["from_node"] = raw_lines["FROM"].astype(int) - 1
    lines["to_node"] = raw_lines["TO"].astype(int) - 1
    lines["bus0"] = "bus" + lines["from_node"].astype(str)
    lines["bus1"] = "bus" + lines["to_node"].astype(str)
    lines["name"] = (
        "line"
        + lines["from_node"].astype(str)
        + "_"
        + lines["to_node"].astype(str)
    )
    lines["r"] = raw_lines["R"].astype(float)
    lines["x"] = raw_lines["X"].astype(float)

    demand = raw_demand.iloc[:, :T]

    loads = []

    # The demand sheet has no row for bus0 because bus0 is the substation.
    for idx, row in demand.iterrows():
        bus_node = int(idx) + 1

        loads.append(
            {
                "name": f"load{bus_node}",
                "bus": f"bus{bus_node}",
                "p_set": row.values,
            }
        )

    loads = pd.DataFrame(loads)

    generators = pd.DataFrame()
    generators["name"] = raw_generators["Unnamed: 0"].astype(str)
    generators["node"] = raw_generators["Node"].astype(int)
    generators["bus"] = "bus" + generators["node"].astype(str)
    generators["p_nom"] = raw_generators["Pmax"].astype(float)
    generators["p_min_pu"] = (
        raw_generators["Pmin"].astype(float) / generators["p_nom"]
    )
    generators["ramp_limit_up"] = (
        raw_generators["RU"].astype(float) / generators["p_nom"]
    )
    generators["ramp_limit_down"] = (
        raw_generators["RD"].astype(float) / generators["p_nom"]
    )
    generators["marginal_cost"] = raw_generators["Cost"].astype(float)

    pv_profile = raw_pv_profile.loc[: T - 1, "1"].astype(float)
    pv_max = pv_profile.max()

    if pv_max <= 0:
        raise ValueError(
            "PV profile maximum is zero or negative. Cannot construct p_max_pu."
        )

    pv_generators = pd.DataFrame()
    pv_generators["id"] = raw_pv_location["Unnamed: 0"].astype(int)
    pv_generators["node"] = raw_pv_location["Node"].astype(int)
    pv_generators["name"] = "PV" + pv_generators["id"].astype(str)
    pv_generators["bus"] = "bus" + pv_generators["node"].astype(str)
    pv_generators["p_nom"] = pv_max
    pv_generators["p_max_pu"] = [
        pv_profile.values / pv_max
    ] * len(pv_generators)
    pv_generators["marginal_cost"] = 0.0

    storage_units = pd.DataFrame()
    storage_units["name"] = raw_ess["Unnamed: 0"].astype(str)
    storage_units["node"] = raw_ess["Node"].astype(int)
    storage_units["bus"] = "bus" + storage_units["node"].astype(str)
    storage_units["p_nom"] = raw_ess["Power"].astype(float)
    storage_units["max_hours"] = (
        raw_ess["Energy"].astype(float) / storage_units["p_nom"]
    )
    storage_units["state_of_charge_initial"] = raw_ess["Eini"].astype(float)
    storage_units["efficiency_store"] = raw_ess["Eff"].astype(float)
    storage_units["efficiency_dispatch"] = raw_ess["Eff"].astype(float)

    prices = raw_prices.loc[: T - 1, "1"].astype(float)

    data = {
        "lines": lines,
        "loads": loads,
        "generators": generators,
        "pv_generators": pv_generators,
        "storage_units": storage_units,
        "prices": prices,
    }

    return data