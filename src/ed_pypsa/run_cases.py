import pandas as pd

from ed_pypsa.analysis import (
    calculate_line_loading,
    summarize_case_results,
    summarize_hourly_congestion,
)
from ed_pypsa.load_data import load_input_data
from ed_pypsa.network_builder import build_network
from ed_pypsa.optimization import run_optimization
from ed_pypsa.scenarios import apply_scenario


def validate_config(config):
    """Validate key configuration parameters."""
    required_keys = [
        "T",
        "state_time",
        "line_capacity",
        "num_buses",
        "substation_capacity",
        "sell_buy_price_ratio",
        "threshold",
        "scenarios",
    ]

    for key in required_keys:
        if key not in config:
            raise KeyError(f"Config is missing required key: {key}")

    if not 0 < config["threshold"] <= 1:
        raise ValueError("threshold must be within (0, 1].")

    if any(capacity <= 0 for capacity in config["line_capacity"]):
        raise ValueError("All line capacities must be positive.")

    if not config["scenarios"]:
        raise ValueError("At least one scenario must be provided.")


def run_study_cases(data, config):
    """Run ED among all scenarios and line-capacity cases."""
    summaries = []

    for scenario in config["scenarios"]:
        data_scenario = apply_scenario(data, scenario)

        for line_capacity in config["line_capacity"]:
            case_name = f"{scenario['name']}_line_capacity={line_capacity}"

            print(f"\nRunning case: {case_name}")

            n = build_network(data_scenario, config, line_capacity)
            n = run_optimization(n)

            # Calculate line loading
            line_loading = calculate_line_loading(n)

            # Analyze hourly congestion
            hourly_congestion = summarize_hourly_congestion(
                line_loading,
                threshold=config["threshold"],
            )

            print(f"\nHourly congestion: {case_name}")
            print(hourly_congestion.to_string(index=False))

            # Collect case-level summary
            case_summary = summarize_case_results(
                n,
                case_name=case_name,
                line_loading=line_loading,
                hourly_congestion=hourly_congestion,
            )
            summaries.append(case_summary)

    summaries_df = pd.DataFrame(summaries)

    return summaries_df


def run_workflow(config):
    validate_config(config)

    data = load_input_data(config["T"])

    summaries_df = run_study_cases(data, config)

    return summaries_df
