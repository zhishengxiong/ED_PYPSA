import pandas as pd
import pytest

from ed_pypsa.load_data import validate_file_exists, validate_time_horizon


def test_validate_file_exists_raises_error_for_missing_file(tmp_path):
    missing_file = tmp_path / "missing.xlsx"

    with pytest.raises(FileNotFoundError):
        validate_file_exists(missing_file)


def test_validate_file_exists_accepts_existing_file(tmp_path):
    existing_file = tmp_path / "data.xlsx"
    existing_file.touch()

    validate_file_exists(existing_file)


def test_validate_time_horizon_raises_error_for_non_positive_T():
    raw_demand = pd.DataFrame([[1, 2, 3]])
    raw_pv_profile = pd.DataFrame({"1": [1, 2, 3]})
    raw_prices = pd.DataFrame({"1": [1, 2, 3]})

    with pytest.raises(ValueError):
        validate_time_horizon(0, raw_demand, raw_pv_profile, raw_prices)


def test_validate_time_horizon_raises_error_when_T_exceeds_demand_steps():
    raw_demand = pd.DataFrame([[1, 2]])
    raw_pv_profile = pd.DataFrame({"1": [1, 2, 3]})
    raw_prices = pd.DataFrame({"1": [1, 2, 3]})

    with pytest.raises(ValueError):
        validate_time_horizon(3, raw_demand, raw_pv_profile, raw_prices)


def test_validate_time_horizon_raises_error_when_T_exceeds_pv_steps():
    raw_demand = pd.DataFrame([[1, 2, 3]])
    raw_pv_profile = pd.DataFrame({"1": [1, 2]})
    raw_prices = pd.DataFrame({"1": [1, 2, 3]})

    with pytest.raises(ValueError):
        validate_time_horizon(3, raw_demand, raw_pv_profile, raw_prices)


def test_validate_time_horizon_raises_error_when_T_exceeds_price_steps():
    raw_demand = pd.DataFrame([[1, 2, 3]])
    raw_pv_profile = pd.DataFrame({"1": [1, 2, 3]})
    raw_prices = pd.DataFrame({"1": [1, 2]})

    with pytest.raises(ValueError):
        validate_time_horizon(3, raw_demand, raw_pv_profile, raw_prices)


def test_validate_time_horizon_accepts_valid_T():
    raw_demand = pd.DataFrame([[1, 2, 3]])
    raw_pv_profile = pd.DataFrame({"1": [1, 2, 3]})
    raw_prices = pd.DataFrame({"1": [1, 2, 3]})

    validate_time_horizon(3, raw_demand, raw_pv_profile, raw_prices)
