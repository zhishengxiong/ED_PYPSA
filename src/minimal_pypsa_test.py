import pypsa
import pandas as pd
import copy

def add_carriers(n):
    carriers = [
        'AC',
        'dispatchable_generators',
        'pv_generators',
        'battery',
        'substations'
    ]

    for name in carriers:
        n.add('Carrier', name)


def add_buses(n, num_buses):
    for node in range(num_buses):
        n.add('Bus', f'bus{node}', v_nom=10, carrier='AC')


def add_lines(n, lines, line_capacity):
    for _, row in lines.iterrows():
        name = row['name']
        bus0 = row['bus0']
        bus1 = row['bus1']
        x = row['x']
        r = row['r']

        n.add('Line',
              name,
              bus0=bus0,
              bus1=bus1,
              x=x,
              r=r,
              s_nom=line_capacity,
              carrier='AC',)


def add_loads(n, loads):
    for _, row in loads.iterrows():
        name = row['name']
        bus = row['bus']
        p_set = row['p_set']

        n.add('Load',
              name,
              bus=bus,
              p_set=p_set,
              carrier='AC',)


def add_generators(n, generators):
    for _, row in generators.iterrows():
        name = row['name']
        bus = row['bus']
        p_nom = row['p_nom']
        p_min_pu = row['p_min_pu']
        p_max_pu = row['p_max_pu']
        ramp_limit_down = row['ramp_limit_down']
        ramp_limit_up = row['ramp_limit_up']
        marginal_cost = row['marginal_cost']
        start_up_cost = row['start_up_cost']
        shut_down_cost = row['shut_down_cost']
        min_up_time = row['min_up_time']
        min_down_time = row['min_down_time']

        n.add(
            'Generator',
            name,
            bus=bus,
            p_nom=p_nom,
            p_min_pu=p_min_pu,
            p_max_pu=p_max_pu,
            ramp_limit_down=ramp_limit_down,
            ramp_limit_up=ramp_limit_up,
            marginal_cost=marginal_cost,
            committable = True,
            start_up_cost=start_up_cost,
            shut_down_cost=shut_down_cost,
            min_up_time=min_up_time,
            min_down_time=min_down_time,
            carrier='dispatchable_generators',
        )


def add_pv_generators(n, pv_generators):
    for _, row in pv_generators.iterrows():
        name =  row['name']
        bus = row['bus']
        p_nom = row['p_nom']
        p_max_pu = row['p_max_pu']
        marginal_cost = row['marginal_cost']

        n.add(
            'Generator',
            name,
            bus=bus,
            p_nom=p_nom,
            p_max_pu=p_max_pu,
            marginal_cost=marginal_cost,
            carrier='pv_generators',
        )


def add_storage_units(n, storage_units):
    for _, row in storage_units.iterrows():
        name = row['name']
        bus = row['bus']
        p_nom = row['p_nom']
        max_hours = row['max_hours']
        efficiency_dispatch = row['efficiency_dispatch']
        efficiency_store = row['efficiency_store']
        state_of_charge_initial = row['state_of_charge_initial']

        n.add(
            'StorageUnit',
            name,
            bus=bus,
            p_nom=p_nom,
            max_hours=max_hours,
            efficiency_dispatch=efficiency_dispatch,
            efficiency_store=efficiency_store,
            state_of_charge_initial = state_of_charge_initial,
            carrier='battery',
        )


def add_substations(n, prices, substation_capacity, sell_buy_price_ratio):
    buy_prices = pd.Series(prices.values, index=n.snapshots)

    n.add('Generator',
          name='Substation_import',
          bus='bus0',
          p_nom=substation_capacity,
          p_min_pu=0,
          p_max_pu=1,
          marginal_cost=buy_prices,
          carrier='substations',
          )

    sell_prices = buy_prices * sell_buy_price_ratio

    n.add('Generator',
          name='Substation_export',
          bus='bus0',
          p_nom=substation_capacity,
          p_min_pu=-1,
          p_max_pu=0,
          marginal_cost=sell_prices,
          carrier='substations',
          )


def build_network(data, config):
    n = pypsa.Network()
    n.set_snapshots(pd.date_range(config['start_time'], periods=config['T'], freq='h'))
    add_carriers(n)

    # 1. Add buses
    add_buses(n, config['num_buses'])

    # 2. Add lines
    add_lines(n, data['lines'], config['line_capacity'])

    # 3. Add loads
    add_loads(n, data['loads'])

    # 4. Add generators
    add_generators(n, data['generators'])

    # 5. Add pv_generators
    add_pv_generators(n, data['pv_generators'])

    # 6. Add storage_units
    add_storage_units(n, data['storage_units'])

    # 7. Add substations
    add_substations(n, data['prices'], config['substation_capacity'], config['sell_buy_price_ratio'])

    # 8. Check network
    n.consistency_check()

    return n


if __name__ == '__main__':
    T = 24

    config = {
        "start_time": "2026-06-19",
        "T": T,
        "num_buses": 3,
        "line_capacity": 100,
        "substation_capacity": 300,
        "sell_buy_price_ratio": 0.8,
    }

    lines = pd.DataFrame({
        "name": ["line0_1", "line1_2"],
        "bus0": ["bus0", "bus1"],
        "bus1": ["bus1", "bus2"],
        "r": [0.01, 0.01],
        "x": [0.05, 0.05],
    })

    loads = pd.DataFrame({
        "name": ["load1", "load2"],
        "bus": ["bus1", "bus2"],
        "p_set": [
            [30] * T,
            [50] * T,
        ],
    })

    generators = pd.DataFrame({
        "name": ["G1"],
        "bus": ["bus1"],
        "p_nom": [80],
        "p_min_pu": [0.2],
        "p_max_pu": [1.0],
        "ramp_limit_down": [1.0],
        "ramp_limit_up": [1.0],
        "marginal_cost": [50],
        "start_up_cost": [10],
        "shut_down_cost": [10],
        "min_up_time": [2],
        "min_down_time": [2],
    })

    pv_generators = pd.DataFrame({
        "name": ["PV1"],
        "bus": ["bus2"],
        "p_nom": [40],
        "p_max_pu": [[0, 0, 0, 0, 0, 0, 0.2, 0.5, 0.8, 1.0, 1.0, 0.9,
                      0.8, 0.7, 0.5, 0.3, 0.1, 0, 0, 0, 0, 0, 0, 0]],
        "marginal_cost": [0],
    })

    storage_units = pd.DataFrame({
        "name": ["ESS1"],
        "bus": ["bus2"],
        "p_nom": [30],
        "max_hours": [2],
        "efficiency_dispatch": [0.95],
        "efficiency_store": [0.95],
        "state_of_charge_initial": [30],
    })

    prices = pd.Series([100] * T)

    data = {
        "lines": lines,
        "loads": loads,
        "generators": generators,
        "pv_generators": pv_generators,
        "storage_units": storage_units,
        "prices": prices,
    }

    scenarios = [
        {
            'name': 'base',
            'load_scale': 1.0,
            'pv_scale': 1.0,
        },
        {
            'name': 'high_load',
            'load_scale': 1.1,
            'pv_scale': 1.0,
        },
        {
            'name': 'high_pv',
            'load_scale': 1.0,
            'pv_scale': 1.1,
        },
    ]

    def generate_scenario(scenario, data):
        load_scale = scenario['load_scale']
        pv_scale = scenario['pv_scale']
        data_case =  copy.deepcopy(data)

        data_case['loads']['p_set'] = data_case['loads']['p_set'].apply(
            lambda p: [value * load_scale for value in p]
        )
        data_case['pv_generators']['p_nom'] = data_case['pv_generators']['p_nom'] * pv_scale

        return data_case


    def summarize_per_scenario(n, threshold=0.95):
        snapshot = n.snapshots
        line_loading = n.lines_t.p0.abs().div(n.lines.s_nom, axis=1)
        max_loading = line_loading.max(axis=1)
        max_loaded_line = line_loading.idxmax(axis=1)
        is_congestion = (line_loading >= threshold)
        has_congestion = is_congestion.any(axis=1)
        number_congested_lines = is_congestion.sum(axis=1)
        congested_lines = is_congestion.apply(lambda row: row.index[row].tolist() ,axis=1)

        summary_per_scenario = {
            'snapshot': snapshot,
            'max_loading': max_loading.values,
            'max_loaded_line': max_loaded_line.values,
            'has_congestion': has_congestion.values,
            'number_congested_lines': number_congested_lines.values,
            'congested_lines': congested_lines.values,
        }

        summary_per_scenario = pd.DataFrame(summary_per_scenario)

        return summary_per_scenario


    def summarize_all_scenarios(n, casename):
        objective = n.objective

        summary_per_scenario = summarize_per_scenario(n)

        max_loading = summary_per_scenario['max_loading'].max()
        number_congested_lines = summary_per_scenario['number_congested_lines'].max()
        idx_worst = summary_per_scenario['max_loading'].idxmax()
        max_loaded_line = summary_per_scenario.loc[idx_worst, 'max_loaded_line']

        total_import = n.generators_t.p['Substation_import'].sum()
        total_export = n.generators_t.p['Substation_export'].sum()
        total_pv_generation = n.generators_t.p['PV1'].sum()

        summary_all_scenarios = {
            'casename': casename,
            'objective': objective,
            'max_loading': max_loading,
            'max_loaded_line': max_loaded_line,
            'number_congested_lines': number_congested_lines,
            'total_import': total_import,
            'total_export': -total_export,
            'total_pv_generation': total_pv_generation,
        }

        return summary_all_scenarios



    df_summary_all_scenarios = []

    for scenario in scenarios:
        data_case = generate_scenario(scenario, data)
        n = build_network(data_case, config)
        status, condition = n.optimize()

        summary_per_scenario = summarize_per_scenario(n)
        print(f"\n{scenario['name']}")
        print(summary_per_scenario.to_string())

        summary_all_scenarios = summarize_all_scenarios(n, scenario['name'])
        df_summary_all_scenarios.append(summary_all_scenarios)


    df_summary_all_scenarios = pd.DataFrame(df_summary_all_scenarios)
    print('\nSummary_all_scenarios')
    print(df_summary_all_scenarios.to_string())