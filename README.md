# Cloud Cost Analyzer

[![Tests](https://github.com/Ykpern/cloud-cost-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/cloud-cost-analyzer/actions/workflows/tests.yml)

Cloud-cost estimates should show which services account for a total and how assumptions affect the result. This project uses explicitly supplied usage and prices rather than querying a provider.

## How it works

The model combines service quantities and unit prices and applies usage factors in an optimized scenario. The independent sensitivity module uses Decimal arithmetic, evaluates 0.8x, 1.0x and 1.2x adjusted usage assumptions and checks each total against the provided budget.

### Decimal cost sensitivity

The sensitivity module evaluates three illustrative factors against the same supplied price/usage inputs using decimal arithmetic.

```mermaid
flowchart LR
    A["Usage, unit prices and budget"] --> B["Calculate unadjusted baseline"]
    A --> C["Apply per-service usage factor"]
    C --> D["Evaluate 0.8x scenario"]
    C --> E["Evaluate 1.0x scenario"]
    C --> F["Evaluate 1.2x scenario"]
    D --> G["Aggregate Decimal service costs"]
    E --> G
    F --> G
    G --> H{"Scenario total exceeds supplied budget?"}
    H -->|Yes| I["Flag over budget"]
    H -->|No| J["Flag within budget"]
    I --> K["Sensitivity totals and attribution"]
    J --> K
    B --> K
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/cloud-cost-analyzer.git
cd cloud-cost-analyzer
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`usage` contains service, quantity and unit price; `usage_factors` specifies service adjustments and `budget` is a supplied comparison value.

| Field | Shape in the fixture |
| --- | --- |
| `budget` | integer |
| `usage` | array (2 items; object) |
| `usage_factors` | object (1 key) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "budget": 15,
  "usage": [
    {
      "service": "compute",
      "quantity": 100,
      "unit_price": 0.2
    },
    {
      "service": "storage",
      "quantity": 10,
      "unit_price": 0.1
    }
  ],
  "usage_factors": {
    "compute": 0.5
  }
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `savings` | Core scenario savings | `"10.00"` |
| `engineering_analysis.baseline` | Decimal baseline cost | `"21.0"` |
| `engineering_analysis.scenarios` | Sensitivity totals and attribution | 3 items; first: `{"factor": "0.8", "total": "8.80", "over_budget": false, "services": {"compute": "8.00", "storage": "0.80"}}` |

The `engineering_analysis` section comes from `budget_sensitivity.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Update a single service usage factor and inspect the change in baseline versus sensitivity totals.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`cost_model.py`](cost_model.py) | Compare baseline and adjusted usage. |
| [`cost_scenarios.py`](cost_scenarios.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`budget_sensitivity.py`](budget_sensitivity.py) | Run decimal sensitivity scenarios. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `budget_sensitivity.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_budget_sensitivity.py`](test_budget_sensitivity.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['scenarios'][1]['total'], '11.00')
self.assertFalse(report['scenarios'][1]['over_budget'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_cost_model.py
python test_cost_scenarios.py
python test_server.py
python test_budget_sensitivity.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Prices and usage are synthetic inputs, not current provider rates, bills or actual savings guarantees.
