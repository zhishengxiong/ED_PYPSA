import pandas as pd
import pytest

from ed_pypsa.network_builder import validate_network_inputs


def make_valid_data():
    return {
        "lines": pd.DataFrame(),
        "generators": pd.DataFrame(),
        "loads": pd.DataFrame(),
        "pv_generators": pd.DataFrame(),
        "storage_units": pd.DataFrame(),
        "prices": pd.Series(),
    }


def make_valid_config():
    return {
        "T": 24,
        "state_time": "2026-06-19",
        "num_buses": 33,
        "substation_capacity": 5000,
        "sell_buy_price_ratio": 0.8,
    }


def test_validate_network_inputs_accepts_valid_inputs():
    data = make_valid_data()
    config = make_valid_config()

    validate_network_inputs(data, config, line_capacity=5000)


def test_validate_network_inputs_raises_error_for_missing_data_key():
    data = make_valid_data()
    config = make_valid_config()
    del data["lines"]

    with pytest.raises(KeyError):
        validate_network_inputs(data, config, line_capacity=5000)


def test_validate_network_inputs_raises_error_for_missing_config_key():
    data = make_valid_data()
    config = make_valid_config()
    del config["T"]

    with pytest.raises(KeyError):
        validate_network_inputs(data, config, line_capacity=5000)


def test_validate_network_inputs_raises_error_for_non_positive_line_capacity():
    data = make_valid_data()
    config = make_valid_config()

    with pytest.raises(ValueError):
        validate_network_inputs(data, config, line_capacity=0)


def test_validate_network_inputs_raises_error_for_non_positive_num_buses():
    data = make_valid_data()
    config = make_valid_config()
    config["num_buses"] = 0

    with pytest.raises(ValueError):
        validate_network_inputs(data, config, line_capacity=5000)


def test_validate_network_inputs_raises_error_for_non_positive_substation_capacity():
    data = make_valid_data()
    config = make_valid_config()
    config["substation_capacity"] = 0

    with pytest.raises(ValueError):
        validate_network_inputs(data, config, line_capacity=5000)
