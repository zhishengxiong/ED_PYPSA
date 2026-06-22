import pandas as pd
from pathlib import Path

def load_input_data(T, verbose = False):
    # 1. Locate project and data files
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"

    ieee_file = data_dir / "IEEE33.xlsx"
    der_file = data_dir / "Data.xlsx"

    if verbose:
        print("Project root:", project_root)
        print("IEEE file exists:", ieee_file.exists(), ieee_file)
        print("DER file exists:", der_file.exists(), der_file)

    if not ieee_file.exists():
        raise FileNotFoundError(f"IEEE file not found: {ieee_file}")

    if not der_file.exists():
        raise FileNotFoundError(f"DER file not found: {der_file}")

    # 2. Read raw Excel sheets
    raw_buses = pd.read_excel(ieee_file, 'Nodes')
    raw_lines = pd.read_excel(ieee_file, 'Lines')
    raw_demands = pd.read_excel(ieee_file, 'Predictive_demand', header=None)

    raw_generators = pd.read_excel(der_file, 'Generators')
    raw_pv_prediction = pd.read_excel(der_file, 'PVPredictive')
    raw_pv_location = pd.read_excel(der_file, 'PVLocation')
    raw_ess = pd.read_excel(der_file, 'ESS')
    raw_price = pd.read_excel(der_file, 'Prices')

    # 3. Clean Lines
    lines = pd.DataFrame()
    from_node = raw_lines['FROM'].astype(int) - 1
    to_node = raw_lines['TO'].astype(int) - 1

    lines['name'] = 'line' + from_node.astype(str) + '_' + to_node.astype(str)
    lines['bus0'] = 'bus' + from_node.astype(str)
    lines['bus1'] = 'bus' + to_node.astype(str)
    lines['r'] =  raw_lines['R'].astype(float)
    lines['x'] =  raw_lines['X'].astype(float)

    # 4. Clean Loads
    loads = []
    for idx, row in raw_demands.iterrows():
        node = int(idx)+1
        loads.append(
            {
            'name': f'load{node}',
            'bus': f'bus{node}',
            'p_set': row.iloc[:T].astype(float).tolist()
        }
        )

    loads = pd.DataFrame(loads)

    # 5. Clean generators
    generators = pd.DataFrame()

    generators['name'] = raw_generators['Unnamed: 0']
    generators['bus'] = 'bus' + raw_generators['Node'].astype(str)
    generators['p_nom'] = raw_generators['Pmax'].astype(float)
    generators['p_min_pu'] = raw_generators['Pmin'].astype(float) / generators['p_nom']
    generators['ramp_limit_up'] = raw_generators['RU'].astype(float) / generators['p_nom']
    generators['ramp_limit_down'] = raw_generators['RD'].astype(float) / generators['p_nom']
    generators['marginal_cost'] = raw_generators['Cost'].astype(float)

    # 6. Clean PV_generation
    pv_generators = pd.DataFrame()

    pv_profile = raw_pv_prediction.loc[:T - 1, "1"].astype(float)
    pv_max = pv_profile.max()
    profile_list = (pv_profile / pv_max).tolist()

    pv_generators['name'] = 'PV' + raw_pv_location['Unnamed: 0'].astype(str)
    pv_generators['bus'] = 'bus' + raw_pv_location['Node'].astype(str)
    pv_generators['p_nom'] = pv_max
    pv_generators['p_max_pu'] = [profile_list] * len(pv_generators)

    # 7. Clean ESS
    storage_units = pd.DataFrame()

    storage_units['name'] = raw_ess['Unnamed: 0'].astype(str)
    storage_units['bus'] = 'bus' + raw_ess['Node'].astype(str)
    storage_units['p_nom'] = raw_ess['Power'].astype(float)
    storage_units['max_hours'] = raw_ess['Energy'].astype(float) / storage_units['p_nom']
    storage_units['state_of_charge_initial'] = raw_ess['Eini'].astype(float)
    storage_units['efficiency_store'] =  raw_ess['Eff'].astype(float)
    storage_units['efficiency_dispatch'] =  raw_ess['Eff'].astype(float)

    # 8. clean prices
    prices = raw_price.loc[:T-1, '1'].astype(float).reset_index(drop=True)

    # 9. Pack cleaned data
    data = {
        "lines": lines,
        "loads": loads,
        "generators": generators,
        "pv_generators": pv_generators,
        "storage_units": storage_units,
        "prices": prices,
    }

    return data

