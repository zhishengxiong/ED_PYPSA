import pandas as pd

from ed_pypsa.analysis import (
    calculate_line_loading,
    summarize_hourly_congestion,
)


class FakeNetwork:
    def __init__(self):
        self.lines = pd.DataFrame(
            {
                "s_nom": {
                    "line0": 100.0,
                    "line1": 200.0,
                }
            }
        )

        self.lines_t = type("LinesTimeSeries", (), {})()
        self.lines_t.p0 = pd.DataFrame(
            {
                "line0": [50.0, -100.0],
                "line1": [100.0, 150.0],
            },
            index=[0, 1],
        )


def test_calculate_line_loading():
    network = FakeNetwork()

    result = calculate_line_loading(network)

    expected = pd.DataFrame(
        {
            "line0": [0.5, 1.0],
            "line1": [0.5, 0.75],
        },
        index=[0, 1],
    )

    pd.testing.assert_frame_equal(result, expected)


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
    assert result.loc[1, "most_loaded_line"] == "line0"
