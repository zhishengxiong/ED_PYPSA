import pytest

from ed_pypsa.run_cases import validate_config


def make_valid_config():
    return {
        "T": 24,
        "state_time": "2026-06-19",
        "line_capacity": [5000, 5500],
        "num_buses": 33,
        "substation_capacity": 5000,
        "sell_buy_price_ratio": 0.8,
        "threshold": 0.95,
        "scenarios": [
            {"name": "base", "load_scale": 1.0, "pv_scale": 1.0},
        ],
    }


def test_validate_config_accepts_valid_config():
    config = make_valid_config()

    validate_config(config)


def test_validate_config_raises_error_for_missing_key():
    config = make_valid_config()
    del config["T"]

    with pytest.raises(KeyError):
        validate_config(config)


def test_validate_config_raises_error_for_invalid_threshold_zero():
    config = make_valid_config()
    config["threshold"] = 0

    with pytest.raises(ValueError):
        validate_config(config)


def test_validate_config_raises_error_for_invalid_threshold_above_one():
    config = make_valid_config()
    config["threshold"] = 1.2

    with pytest.raises(ValueError):
        validate_config(config)


def test_validate_config_raises_error_for_non_positive_line_capacity():
    config = make_valid_config()
    config["line_capacity"] = [5000, 0]

    with pytest.raises(ValueError):
        validate_config(config)


def test_validate_config_raises_error_for_empty_scenarios():
    config = make_valid_config()
    config["scenarios"] = []

    with pytest.raises(ValueError):
        validate_config(config)
