# PyPSA Network-Constrained Economic Dispatch Demo

A small practice project demonstrating network-constrained economic dispatch using PyPSA.

The goal of this project is to practise transforming research-style Python scripts into clean, modular, and testable production-style Python code.

---

## Features

- Build a distribution network from Excel input data.
- Perform network-constrained economic dispatch.
- Evaluate different load, PV, and line-capacity cases.
- Calculate hourly line loading and congestion.
- Summarize dispatch and congestion results.
- Includes unit tests, code quality checks, and GitHub Actions CI.

---

## Project Structure

```text
ED_PYPSA/
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   ├── Data.xlsx
│   └── IEEE33.xlsx
├── examples/
│   └── run_example.py
├── src/
│   └── ed_pypsa/
│       ├── __init__.py
│       ├── analysis.py
│       ├── load_data.py
│       ├── network_builder.py
│       ├── optimization.py
│       ├── run_cases.py
│       └── scenarios.py
├── tests/
│   ├── test_analysis.py
│   ├── test_load_data.py
│   ├── test_network_builder.py
│   ├── test_run_cases.py
│   └── test_scenarios.py
├── .gitignore
├── LICENSE
├── pyproject.toml
└── README.md
```

---

## Installation

```bash
pip install -e ".[dev]"
```

---

## Run Example

```bash
python examples/run_example.py
```

---

## Testing

Run all unit tests:

```bash
python -m pytest
```

---

## Code Quality

Check code style:

```bash
python -m ruff check .
```

Automatically format code:

```bash
python -m ruff format .
```

---

## Data

The `data/` folder contains small example input files used only for demonstrating the workflow.

- `IEEE33.xlsx` – IEEE 33-bus distribution network data.
- `Data.xlsx` – Generator, storage, PV, and electricity price data.

---

## Requirements

- Python 3.12
- PyPSA
- pandas
- NumPy
- openpyxl
- pytest
- ruff

---

## License

This project is released under the MIT License.

---

## Notes

This is a simplified practice project created for learning software engineering with Python.

The project demonstrates:

- package-based project structure (`src` layout)
- modular code organization
- defensive programming
- unit testing with `pytest`
- code quality checking with `ruff`
- project configuration using `pyproject.toml`
- continuous integration using GitHub Actions