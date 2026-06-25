import copy

import pandas as pd
import pypsa

from load_data import load_input_data
from network_builder import build_network


def run_optimization(n: pypsa.Network) -> pypsa.Network:
    """
    Run the network-constrained economic dispatch optimization.

    Parameters
    ----------
    n : pypsa.Network
        A fully-built PyPSA network, ready for optimization.

    Returns
    -------
    pypsa.Network
        Solved PyPSA network containing optimization results.

    Raises
    ------
    RuntimeError
        If the optimization problem is not solved to optimality.
    """
    status, condition = n.optimize()

    print('Condition:', condition)
    print('Status:', status)

    if condition != 'optimal':
        raise RuntimeError(f'Optimization failed: {status}, {condition}')

    return n


def calculate_line_loading(n):
    """Calculate hourly line loading ratios."""
    line_loading = n.lines_t.p0.abs().div(n.lines.s_nom, axis=1)
    return line_loading


def summarize_hourly_congestion(line_loading, threshold=0.95):
    """Summarize hourly congestion from line loading ratios."""
    is_congested = line_loading >= threshold

    max_loading = line_loading.max(axis=1)
    most_loaded_line = line_loading.idxmax(axis=1)
    has_congestion = is_congested.any(axis=1)
    num_congested_lines = is_congested.sum(axis=1)
    congested_lines = is_congested.apply(
        lambda row: row.index[row].tolist(),
        axis=1,
    )

    hourly_congestion = {
        "snapshot": line_loading.index,
        "max_loading": max_loading.values,
        "most_loaded_line": most_loaded_line.values,
        "has_congestion": has_congestion.values,
        "num_congested_lines": num_congested_lines.values,
        "congested_lines": congested_lines.values,
    }

    hourly_congestion = pd.DataFrame(hourly_congestion)

    return hourly_congestion


def summarize_case_results(n, case_name, line_loading, hourly_congestion):
    """Summarize case-level ED and congestion results."""
    dg_names = n.generators.index[
        n.generators.carrier == 'dispatchable_generator'
    ]
    pv_names = n.generators.index[
        n.generators.carrier == 'solar'
    ]

    case_summary = {
        'case': case_name,
        'objective': n.objective,
        'max_line_loading': line_loading.max().max(),
        'most_loaded_line': line_loading.max().idxmax(),
        'num_congested_hours': hourly_congestion['has_congestion'].sum(),
        'worst_congestion_hour': hourly_congestion.loc[
            hourly_congestion['max_loading'].idxmax(),
            'snapshot',
        ],
        'max_num_congested_lines': hourly_congestion[
            'num_congested_lines'
        ].max(),
        'total_import': n.generators_t.p['Substation_import'].sum(),
        'total_export': -n.generators_t.p['Substation_export'].sum(),
        'total_DG_generation': n.generators_t.p[dg_names].sum().sum(),
        'total_PV_generation': n.generators_t.p[pv_names].sum().sum(),
        'total_ESS_discharge': n.storage_units_t.p.clip(
            lower=0
        ).sum().sum(),
        'total_ESS_charge': -n.storage_units_t.p.clip(
            upper=0
        ).sum().sum(),
    }

    return case_summary


def validate_config(config):
    """Validate key configuration parameters."""
    required_keys = [
        'T',
        'state_time',
        'line_capacity',
        'num_buses',
        'substation_capacity',
        'sell_buy_price_ratio',
        'threshold',
        'scenarios',
    ]

    for key in required_keys:
        if key not in config:
            raise KeyError(f"Config is missing required key: {key}")

    if not 0 < config['threshold'] <= 1:
        raise ValueError("threshold must be within (0, 1].")

    if any(capacity <= 0 for capacity in config['line_capacity']):
        raise ValueError("All line capacities must be positive.")

    if not config['scenarios']:
        raise ValueError("At least one scenario must be provided.")


def apply_scenario(data, scenario):
    """Create scenario-specific input data by scaling load and PV."""
    required_keys = ['load_scale', 'pv_scale']

    for key in required_keys:
        if key not in scenario:
            raise KeyError(f"Scenario is missing required key: {key}")

    data_scenario = copy.deepcopy(data)

    load_scale = scenario['load_scale']
    pv_scale = scenario['pv_scale']

    data_scenario['loads']['p_set'] = data_scenario['loads']['p_set'].apply(
        lambda p: [value * load_scale for value in p]
    )

    data_scenario['pv_generators']['p_nom'] = (
        data_scenario['pv_generators']['p_nom'] * pv_scale
    )

    return data_scenario


def run_cases(data, config):
    """Run ED among all scenarios and line-capacity cases."""
    summaries = []

    for scenario in config['scenarios']:
        data_scenario = apply_scenario(data, scenario)

        for line_capacity in config['line_capacity']:
            case_name = f"{scenario['name']}_line_capacity={line_capacity}"

            print(f"\nRunning case: {case_name}")

            n = build_network(data_scenario, config, line_capacity)
            n = run_optimization(n)

            # Calculate line loading
            line_loading = calculate_line_loading(n)

            # Analyze hourly congestion
            hourly_congestion = summarize_hourly_congestion(
                line_loading,
                threshold=config['threshold'],
            )

            print(f'\nHourly congestion: {case_name}')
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


def main():
    """Run the network-constrained ED workflow with PyPSA."""
    config = {
        'T': 24,
        'state_time': '2026-06-19',
        'line_capacity': [5000, 5500],
        'num_buses': 33,
        'substation_capacity': 5000,
        'sell_buy_price_ratio': 0.8,
        'threshold': 0.95,

        'scenarios': [
            {
                'name': 'base',
                'load_scale': 1.0,
                'pv_scale': 1.0
            },
            {
                'name': 'high_load',
                'load_scale': 1.2,
                'pv_scale': 1.0,
            },
            {
                'name': 'high_pv',
                'load_scale': 1.0,
                'pv_scale': 1.2,
            },
            {'name': 'high_load_pv',
             'load_scale': 1.2,
             'pv_scale': 1.2,
             },
        ]
    }

    validate_config(config)

    data = load_input_data(config['T'])

    summaries_df = run_cases(data, config)

    print('\nCase comparison summary:')
    print(summaries_df.to_string(index=False))


if __name__ == '__main__':
    main()