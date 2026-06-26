import copy


def apply_scenario(data, scenario):
    """Create scenario-specific input data by scaling load and PV."""
    required_keys = ["load_scale", "pv_scale"]

    for key in required_keys:
        if key not in scenario:
            raise KeyError(f"Scenario is missing required key: {key}")

    data_scenario = copy.deepcopy(data)

    load_scale = scenario["load_scale"]
    pv_scale = scenario["pv_scale"]

    data_scenario["loads"]["p_set"] = data_scenario["loads"]["p_set"].apply(
        lambda p: [value * load_scale for value in p]
    )

    data_scenario["pv_generators"]["p_nom"] = (
        data_scenario["pv_generators"]["p_nom"] * pv_scale
    )

    return data_scenario
