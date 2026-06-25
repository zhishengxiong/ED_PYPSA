import pandas as pd
import pytest

from ed_pypsa.run_cases import (
    summarize_hourly_congestion,
    validate_config,
)


def test_validate_config_raises_error_for_missing_key():
    config = {
        "T": 24,
        "state_time": "2026-06-19",
    }

    with pytest.raises(KeyError):
        validate_config(config)


def test_summarize_hourly_congestion_detects_congestion():
    line_loading = pd.DataFrame(
        {
            "line0": [0.50, 0.96],
            "line1": [0.70, 0.80],
        },
        index=[0, 1],
    )

    result = summarize_hourly_congestion(line_loading, threshold=0.95)

    assert not result.loc[0, "has_congestion"]
    assert result.loc[1, "has_congestion"]
    assert result.loc[1, "num_congested_lines"] == 1
    assert result.loc[1, "congested_lines"] == ["line0"]
