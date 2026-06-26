from ed_pypsa.run_cases import run_workflow


def main():
    config = {
        "T": 24,
        "state_time": "2026-06-19",
        "line_capacity": [5000, 5500],
        "num_buses": 33,
        "substation_capacity": 5000,
        "sell_buy_price_ratio": 0.8,
        "threshold": 0.95,
        "scenarios": [
            {"name": "base", "load_scale": 1.0, "pv_scale": 1.0},
            {"name": "high_load", "load_scale": 1.2, "pv_scale": 1.0},
            {"name": "high_pv", "load_scale": 1.0, "pv_scale": 1.2},
            {"name": "high_load_pv", "load_scale": 1.2, "pv_scale": 1.2},
        ],
    }

    summaries_df = run_workflow(config)

    print("\nCase comparison summary:")
    print(summaries_df.to_string(index=False))


if __name__ == "__main__":
    main()
