import pandas as pd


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
    dg_names = n.generators.index[n.generators.carrier == "dispatchable_generator"]
    pv_names = n.generators.index[n.generators.carrier == "solar"]

    case_summary = {
        "case": case_name,
        "objective": n.objective,
        "max_line_loading": line_loading.max().max(),
        "most_loaded_line": line_loading.max().idxmax(),
        "num_congested_hours": hourly_congestion["has_congestion"].sum(),
        "worst_congestion_hour": hourly_congestion.loc[
            hourly_congestion["max_loading"].idxmax(),
            "snapshot",
        ],
        "max_num_congested_lines": hourly_congestion["num_congested_lines"].max(),
        "total_import": n.generators_t.p["Substation_import"].sum(),
        "total_export": -n.generators_t.p["Substation_export"].sum(),
        "total_DG_generation": n.generators_t.p[dg_names].sum().sum(),
        "total_PV_generation": n.generators_t.p[pv_names].sum().sum(),
        "total_ESS_discharge": n.storage_units_t.p.clip(lower=0).sum().sum(),
        "total_ESS_charge": -n.storage_units_t.p.clip(upper=0).sum().sum(),
    }

    return case_summary
