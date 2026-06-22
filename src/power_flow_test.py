import pypsa
import pandas as pd


def add_carriers(n):
    carriers = [
        "AC",
        "grid",
        "load",
        "solar",
        "battery",
    ]

    for carrier in carriers:
        n.add("Carrier", carrier)


def add_buses(n, buses):
    for _, row in buses.iterrows():
        n.add(
            "Bus",
            row["name"],
            v_nom=row["v_nom"],
            carrier=row["carrier"],
        )


def add_transformers(n, transformers):
    for _, row in transformers.iterrows():
        n.add(
            "Transformer",
            row["name"],
            bus0=row["bus0"],
            bus1=row["bus1"],
            s_nom=row["s_nom"],
            r=row["r"],
            x=row["x"],
        )


def add_lines(n, lines):
    for _, row in lines.iterrows():
        n.add(
            "Line",
            row["name"],
            bus0=row["bus0"],
            bus1=row["bus1"],
            r=row["r"],
            x=row["x"],
            s_nom=row["s_nom"],
            carrier="AC",
        )


def add_loads(n, loads):
    for _, row in loads.iterrows():
        n.add(
            "Load",
            row["name"],
            bus=row["bus"],
            p_set=row["p_set"],
            q_set=row["q_set"],
            carrier="load",
        )


def add_pv_generators(n, pv_generators):
    for _, row in pv_generators.iterrows():
        n.add(
            "Generator",
            row["name"],
            bus=row["bus"],
            p_set=row["p_set"],
            q_set=row["q_set"],
            control="PQ",
            carrier="solar",
        )


def add_grid_slack(n):
    n.add(
        "Generator",
        "Grid",
        bus="bus0",
        control="Slack",
        carrier="grid",
    )


def add_fixed_battery_operation(n, battery_profiles):
    charge_profile = battery_profiles["charge"]
    discharge_profile = battery_profiles["discharge"]

    # Charging battery = extra load at bus2
    n.add(
        "Load",
        "battery_charge_load",
        bus="bus2",
        p_set=charge_profile,
        q_set=[0.0] * len(charge_profile),
        carrier="battery",
    )

    # Discharging battery = fixed generation at bus2
    n.add(
        "Generator",
        "battery_discharge_generator",
        bus="bus2",
        p_set=discharge_profile,
        q_set=[0.0] * len(discharge_profile),
        control="PQ",
        carrier="battery",
    )


def build_network(data, config):
    n = pypsa.Network()
    n.set_snapshots(
        pd.date_range(config["start_time"], periods=config["T"], freq="h")
    )

    add_carriers(n)
    add_buses(n, data["buses"])
    add_transformers(n, data["transformers"])
    add_lines(n, data["lines"])
    add_loads(n, data["loads"])
    add_pv_generators(n, data["pv_generators"])
    add_grid_slack(n)
    add_fixed_battery_operation(n, data["battery_profiles"])

    n.consistency_check()

    return n


def summarize_power_flow(n):
    line_loading = n.lines_t.p0.abs().div(n.lines.s_nom, axis=1)
    transformer_loading = n.transformers_t.p0.abs().div(n.transformers.s_nom, axis=1)

    print("\nLine active power flow p0:")
    print(n.lines_t.p0.to_string())

    print("\nTransformer active power flow p0:")
    print(n.transformers_t.p0.to_string())

    print("\nBus voltage magnitude pu:")
    print(n.buses_t.v_mag_pu.to_string())

    print("\nLine loading:")
    print(line_loading.to_string())

    print("\nTransformer loading:")
    print(transformer_loading.to_string())

    print("\nMax line loading:")
    print(line_loading.max())

    print("\nMax transformer loading:")
    print(transformer_loading.max())


if __name__ == "__main__":

    T = 24

    config = {
        "start_time": "2026-06-19",
        "T": T,
    }

    buses = pd.DataFrame({
        "name": ["bus0", "bus1", "bus2"],
        "v_nom": [10.0, 0.4, 0.4],
        "carrier": ["AC", "AC", "AC"],
    })

    transformers = pd.DataFrame({
        "name": ["T1"],
        "bus0": ["bus0"],
        "bus1": ["bus1"],
        "s_nom": [0.2],      # MW-scale transformer capacity
        "r": [0.005],
        "x": [0.08],
    })

    lines = pd.DataFrame({
        "name": ["line1_2"],
        "bus0": ["bus1"],
        "bus1": ["bus2"],
        "r": [0.01],
        "x": [0.05],
        "s_nom": [0.1],      # 0.1 MW = 100 kW
    })

    loads = pd.DataFrame({
        "name": ["load2"],
        "bus": ["bus2"],
        "p_set": [[0.06] * T],   # 60 kW
        "q_set": [[0.02] * T],   # 20 kVAr approximately
    })

    pv_profile = [
        0, 0, 0, 0, 0, 0,
        0.01, 0.02, 0.03, 0.035, 0.04, 0.04,
        0.035, 0.03, 0.02, 0.01, 0.005,
        0, 0, 0, 0, 0, 0, 0
    ]

    pv_generators = pd.DataFrame({
        "name": ["PV1"],
        "bus": ["bus2"],
        "p_set": [pv_profile],
        "q_set": [[0.0] * T],
    })

    battery_charge_profile = [
        0, 0, 0, 0, 0, 0,
        0, 0.01, 0.015, 0.02, 0.02, 0.015,
        0.01, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0
    ]

    battery_discharge_profile = [
        0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0.01, 0.02,
        0.02, 0.015, 0.01, 0, 0, 0
    ]

    battery_profiles = {
        "charge": battery_charge_profile,
        "discharge": battery_discharge_profile,
    }

    data = {
        "buses": buses,
        "transformers": transformers,
        "lines": lines,
        "loads": loads,
        "pv_generators": pv_generators,
        "battery_profiles": battery_profiles,
    }

    n = build_network(data, config)
    n.lpf()

    summarize_power_flow(n)