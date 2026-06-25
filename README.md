# PyPSA Network-Constrained Economic Dispatch Demo

A small portfolio project demonstrating network-constrained economic dispatch using PyPSA.

## Features

- Build a distribution network from Excel input data.
- Perform network-constrained economic dispatch.
- Evaluate different load, PV, and line-capacity scenarios.
- Calculate hourly line loading and congestion.
- Summarize dispatch and congestion results.
- Includes automated tests and code quality checks.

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
│       ├── load_data.py
│       ├── network_builder.py
│       └── run_cases.py
├── tests/
│   └── test_run_cases.py
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Run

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

```bash
python -m ruff check .
python -m ruff format .
```

---

## Requirements

- Python 3.12
- PyPSA
- NumPy
- pandas
- openpyxl
- pytest
- ruff

---

## Notes

This project was created to practise writing clean, modular, and testable Python code for energy system modelling.