import pandas as pd
import pypsa


def validate_network_inputs(data, config, line_capacity):
    """Check inputs required to build the PyPSA network."""
    required_data_keys = [
        "lines",
        "generators",
        "loads",
        "pv_generators",
        "storage_units",
        "prices",
    ]

    required_config_keys = [
        "T",
        "state_time",
        "num_buses",
        "substation_capacity",
        "sell_buy_price_ratio",
    ]

    for key in required_data_keys:
        if key not in data:
            raise KeyError(f"Input data is missing required key: {key}")

    for key in required_config_keys:
        if key not in config:
            raise KeyError(f"Config is missing required key: {key}")

    if line_capacity <= 0:
        raise ValueError("line_capacity must be positive.")

    if config["num_buses"] <= 0:
        raise ValueError("num_buses must be positive.")

    if config["substation_capacity"] <= 0:
        raise ValueError("substation_capacity must be positive.")


def add_carriers(n):
    carriers = [
        "AC",
        "dispatchable_generator",
        "solar",
        "battery",
        "grid_import",
        "grid_export",
    ]

    for name in carriers:
        n.add(
            "Carrier",
            name,
        )


def add_buses(n, num_buses):
    for node in range(num_buses):
        n.add(
            "Bus",
            f"bus{node}",
            carrier="AC",
        )


def add_lines(n, lines, line_capacity):
    for _, row in lines.iterrows():
        name = row["name"]
        bus0 = row["bus0"]
        bus1 = row["bus1"]
        x = row["x"]
        r = row["r"]

        n.add(
            "Line",
            name,
            bus0=bus0,
            bus1=bus1,
            x=x,
            r=r,
            s_nom=line_capacity,
            carrier="AC",
        )


def add_generators(n, generators):
    for _, row in generators.iterrows():
        name = row["name"]
        bus = row["bus"]
        p_nom = row["p_nom"]
        p_min_pu = row["p_min_pu"]
        ramp_limit_up = row["ramp_limit_up"]
        ramp_limit_down = row["ramp_limit_down"]
        marginal_cost = row["marginal_cost"]

        n.add(
            "Generator",
            name,
            bus=bus,
            p_nom=p_nom,
            p_min_pu=p_min_pu,
            ramp_limit_up=ramp_limit_up,
            ramp_limit_down=ramp_limit_down,
            marginal_cost=marginal_cost,
            carrier="dispatchable_generator",
        )


def add_loads(n, loads):
    for _, row in loads.iterrows():
        name = row["name"]
        bus = row["bus"]
        p_set = row["p_set"]

        n.add(
            "Load",
            name,
            bus=bus,
            p_set=p_set,
            carrier="AC",
        )


def add_pv_generators(n, pv):
    for _, row in pv.iterrows():
        name = row["name"]
        bus = row["bus"]
        p_nom = row["p_nom"]
        p_max_pu = row["p_max_pu"]
        marginal_cost = row["marginal_cost"]

        n.add(
            "Generator",
            name,
            bus=bus,
            p_nom=p_nom,
            p_max_pu=p_max_pu,
            marginal_cost=marginal_cost,
            carrier="solar",
        )


def add_storage_units(n, ESS):
    for _, row in ESS.iterrows():
        name = row["name"]
        bus = row["bus"]
        p_nom = row["p_nom"]
        max_hours = row["max_hours"]
        state_of_charge_initial = row["state_of_charge_initial"]
        efficiency_store = row["efficiency_store"]
        efficiency_dispatch = row["efficiency_dispatch"]

        n.add(
            "StorageUnit",
            name,
            bus=bus,
            p_nom=p_nom,
            max_hours=max_hours,
            state_of_charge_initial=state_of_charge_initial,
            efficiency_store=efficiency_store,
            efficiency_dispatch=efficiency_dispatch,
            carrier="battery",
        )


def add_substations(n, prices, config):
    """
    Model the substations using two generators.

    Substation_import represents electricity purchase from the upstream grid.
    Substation_export represents electricity sale to the upstream grid using
    negative generator output.
    """
    buy_price = pd.Series(prices.values, index=n.snapshots)
    sell_price = config["sell_buy_price_ratio"] * buy_price
    p_nom = config["substation_capacity"]

    n.add(
        "Generator",
        "Substation_import",
        bus="bus0",
        p_nom=p_nom,
        p_min_pu=0,
        p_max_pu=1,
        marginal_cost=buy_price,
        carrier="grid_import",
    )

    n.add(
        "Generator",
        "Substation_export",
        bus="bus0",
        p_nom=p_nom,
        p_min_pu=-1,
        p_max_pu=0,
        marginal_cost=sell_price,
        carrier="grid_export",
    )


def build_network(data, config, line_capacity):
    """Build a PyPSA network for the network-constrained ED model."""
    validate_network_inputs(data, config, line_capacity)

    n = pypsa.Network()
    add_carriers(n)

    snapshots = pd.date_range(
        config["state_time"],
        freq="h",
        periods=config["T"],
    )
    n.set_snapshots(snapshots)

    add_buses(n, config["num_buses"])
    add_lines(n, data["lines"], line_capacity)
    add_generators(n, data["generators"])
    add_loads(n, data["loads"])
    add_pv_generators(n, data["pv_generators"])
    add_storage_units(n, data["storage_units"])
    add_substations(n, data["prices"], config)

    n.consistency_check()

    return n
