import pandas as pd
from pathlib import Path


def load_input_data(T, verbose=True):
    """
    Load and clean input data for the PyPSA OPF model.

    Output data is already standardized for network building:
    - all buses use PyPSA names: bus0, bus1, ...
    - line FROM/TO are converted from 1-based Excel index to 0-based bus names
    - loads are converted into rows with name, bus, and p_set
    - generators, PV, and ESS are converted into PyPSA-ready fields
    """

    # 1. Locate project and data files
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"

    ieee_file = data_dir / "IEEE33.xlsx"
    der_file = data_dir / "Data.xlsx"

    if verbose:
        print("Project root:", project_root)
        print("IEEE file exists:", ieee_file.exists(), ieee_file)
        print("DER file exists:", der_file.exists(), der_file)

    if not ieee_file.exists():
        raise FileNotFoundError(f"IEEE file not found: {ieee_file}")

    if not der_file.exists():
        raise FileNotFoundError(f"DER file not found: {der_file}")

    # 2. Read raw Excel sheets
    raw_lines = pd.read_excel(ieee_file, sheet_name="Lines")
    raw_demand = pd.read_excel(ieee_file, sheet_name="Predictive_demand", header=None)

    raw_generators = pd.read_excel(der_file, sheet_name="Generators")
    raw_ess = pd.read_excel(der_file, sheet_name="ESS")
    raw_prices = pd.read_excel(der_file, sheet_name="Prices")
    raw_pv_location = pd.read_excel(der_file, sheet_name="PVLocation")
    raw_pv_profile = pd.read_excel(der_file, sheet_name="PVPredictive")

    # 3. Clean lines
    # Original line data are 1-based: FROM=1 means bus0 in PyPSA
    lines = pd.DataFrame()
    lines["from_node"] = raw_lines["FROM"].astype(int) - 1
    lines["to_node"] = raw_lines["TO"].astype(int) - 1
    lines["bus0"] = "bus" + lines["from_node"].astype(str)
    lines["bus1"] = "bus" + lines["to_node"].astype(str)
    lines["name"] = "line" + lines["from_node"].astype(str) + "_" + lines["to_node"].astype(str)
    lines["r"] = raw_lines["R"].astype(float)
    lines["x"] = raw_lines["X"].astype(float)

    # 4. Clean loads
    # Demand has 32 rows. Row 0 corresponds to bus1, because bus0 is the substation.
    demand = raw_demand.iloc[:, :T]

    loads = []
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

    # 5. Clean dispatchable generators
    generators = pd.DataFrame()
    generators["name"] = raw_generators["Unnamed: 0"].astype(str)
    generators["node"] = raw_generators["Node"].astype(int)
    generators["bus"] = "bus" + generators["node"].astype(str)
    generators["p_nom"] = raw_generators["Pmax"].astype(float)
    generators["p_min_pu"] = raw_generators["Pmin"].astype(float) / generators["p_nom"]
    generators["ramp_limit_up"] = raw_generators["RU"].astype(float) / generators["p_nom"]
    generators["ramp_limit_down"] = raw_generators["RD"].astype(float) / generators["p_nom"]
    generators["marginal_cost"] = raw_generators["Cost"].astype(float)

    # 6. Clean PV generators
    pv_profile = raw_pv_profile.loc[:T - 1, "1"].astype(float)
    pv_max = pv_profile.max()

    if pv_max <= 0:
        raise ValueError("PV profile maximum is zero or negative. Cannot construct p_max_pu.")

    pv_generators = pd.DataFrame()
    pv_generators["id"] = raw_pv_location["Unnamed: 0"].astype(int)
    pv_generators["node"] = raw_pv_location["Node"].astype(int)
    pv_generators["name"] = "PV" + pv_generators["id"].astype(str)
    pv_generators["bus"] = "bus" + pv_generators["node"].astype(str)
    pv_generators["p_nom"] = pv_max
    pv_generators["p_max_pu"] = [pv_profile.values / pv_max] * len(pv_generators)
    pv_generators["marginal_cost"] = 0.0

    # 7. Clean ESS
    storage_units = pd.DataFrame()
    storage_units["name"] = raw_ess["Unnamed: 0"].astype(str)
    storage_units["node"] = raw_ess["Node"].astype(int)
    storage_units["bus"] = "bus" + storage_units["node"].astype(str)
    storage_units["p_nom"] = raw_ess["Power"].astype(float)
    storage_units["max_hours"] = raw_ess["Energy"].astype(float) / storage_units["p_nom"]
    storage_units["state_of_charge_initial"] = raw_ess["Eini"].astype(float)
    storage_units["efficiency_store"] = raw_ess["Eff"].astype(float)
    storage_units["efficiency_dispatch"] = raw_ess["Eff"].astype(float)

    # 8. Clean prices
    prices = raw_prices.loc[:T - 1, "1"].astype(float)

    # 9. Pack cleaned data
    data = {
        "lines": lines,
        "loads": loads,
        "generators": generators,
        "pv_generators": pv_generators,
        "storage_units": storage_units,
        "prices": prices,
    }

    return data


if __name__ == "__main__":
    data = load_input_data(T=24)

    print("\nLines:")
    print(data["lines"].head())

    print("\nLoads:")
    print(data["loads"].head())

    print("\nGenerators:")
    print(data["generators"].head())

    print("\nPV generators:")
    print(data["pv_generators"].head())

    print("\nStorage units:")
    print(data["storage_units"].head())

    print("\nPrices:")
    print(data["prices"].head())