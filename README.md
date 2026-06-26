# PyPSA Network-Constrained Economic Dispatch Demo

A small practice project demonstrating network-constrained economic dispatch using PyPSA.

The goal of this project is to practise writing clean, modular, testable Python code for energy system modelling.

---

## Features

- Build a distribution network from Excel input data.
- Perform network-constrained economic dispatch.
- Evaluate different load, PV, and line-capacity cases.
- Calculate hourly line loading and congestion.
- Summarize dispatch and congestion results.
- Includes unit tests and code quality checks.

---

## Project Structure

```text
ED_PYPSA/
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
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

## Requirements

- Python 3.12
- PyPSA
- pandas
- NumPy
- openpyxl
- pytest
- ruff

---

## Notes

This is a simplified practice project for learning software engineering with Python.

The project demonstrates how to transform research-style scripts into a more modular, testable, and maintainable package using:

- package-based project structure (`src` layout)
- defensive programming
- unit testing with `pytest`
- code quality checking with `ruff`
- project configuration using `pyproject.toml`
- automated CI with GitHub Actions