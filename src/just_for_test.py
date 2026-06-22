import pandas as pd

pv_generators = {
    'name': ['PV1', 'PV2'],
    'bus': ['bus12', 'bus17'],
    'p_nom': [3500, 4000],
    'p_set': [[1,2,3],[4,5,6]],
    'marginal_cost': [3.5, 4.5, 6.0],
}

df_pv_generators = pd.DataFrame(pv_generators)