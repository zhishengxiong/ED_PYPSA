import pandas as pd
import pytest

from ed_pypsa.scenarios import apply_scenario


def test_apply_scenario_scales_load_and_pv_without_changing_original_data():
    data = {
        "loads": pd.DataFrame(
            {
                "name": ["load1"],
                "p_set": [[10.0, 20.0]],
            }
        ),
        "pv_generators": pd.DataFrame(
            {
                "name": ["PV1"],
                "p_nom": [100.0],
            }
        ),
    }

    scenario = {
        "name": "test",
        "load_scale": 2.0,
        "pv_scale": 3.0,
    }

    result = apply_scenario(data, scenario)

    assert result["loads"].loc[0, "p_set"] == [20.0, 40.0]
    assert result["pv_generators"].loc[0, "p_nom"] == 300.0

    assert data["loads"].loc[0, "p_set"] == [10.0, 20.0]
    assert data["pv_generators"].loc[0, "p_nom"] == 100.0


def test_apply_scenario_raises_error_for_missing_load_scale():
    data = {
        "loads": pd.DataFrame({"p_set": [[10.0, 20.0]]}),
        "pv_generators": pd.DataFrame({"p_nom": [100.0]}),
    }

    scenario = {
        "name": "test",
        "pv_scale": 3.0,
    }

    with pytest.raises(KeyError):
        apply_scenario(data, scenario)


def test_apply_scenario_raises_error_for_missing_pv_scale():
    data = {
        "loads": pd.DataFrame({"p_set": [[10.0, 20.0]]}),
        "pv_generators": pd.DataFrame({"p_nom": [100.0]}),
    }

    scenario = {
        "name": "test",
        "load_scale": 2.0,
    }

    with pytest.raises(KeyError):
        apply_scenario(data, scenario)
