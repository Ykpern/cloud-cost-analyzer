# Cloud Cost Analyzer

Cloud-cost estimates should show which services account for a total and how assumptions affect the result. This project uses explicitly supplied usage and prices rather than querying a provider.

[![Tests](https://github.com/Ykpern/cloud-cost-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/cloud-cost-analyzer/actions/workflows/tests.yml)

## Sensitivity to a compute usage reduction

The baseline is 21 in example currency units from compute and storage. Halving compute usage reduces the modeled total by 10. Sensitivity scenarios explore the adjusted costs at several usage multipliers.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core scenario savings | `"10.00"` | `savings` |
| Decimal baseline cost | `"21.0"` | `engineering_analysis.baseline` |
| Sensitivity totals and attribution | 3 items; first: `{"factor": "0.8", "total": "8.80", "over_budget": false, "services": {"compute": "8.00", "storage": "0.80"}}` | `engineering_analysis.scenarios` |

`usage` contains service, quantity and unit price; `usage_factors` specifies service adjustments and `budget` is a supplied comparison value.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `budget`: integer; `usage`: array (2 items; object); `usage_factors`: object (1 key).

## Keep arithmetic and assumptions visible

The model combines service quantities and unit prices and applies usage factors in an optimized scenario. The independent sensitivity module uses Decimal arithmetic, evaluates 0.8x, 1.0x and 1.2x adjusted usage assumptions and checks each total against the provided budget.

Decimal quantities retain explicit monetary arithmetic. A scenario factor changes assumed usage, not the supplier's price; comparing totals against a supplied budget is workload planning, not a live billing forecast.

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

## Interpretation limits

Prices and usage are synthetic inputs, not current provider rates, bills or actual savings guarantees.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/cloud-cost-analyzer.git
cd cloud-cost-analyzer
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`cost_model.py`](cost_model.py) | Compare baseline and adjusted usage | `analyze` |
| [`cost_scenarios.py`](cost_scenarios.py) | Cost attribution report (scenario orchestration) | `base_run`, `run` |
| [`budget_sensitivity.py`](budget_sensitivity.py) | Run decimal sensitivity scenarios | `money`, `analyze` |

## Follow-up experiment

Update a single service usage factor and inspect the change in baseline versus sensitivity totals.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_budget_sensitivity.py`](test_budget_sensitivity.py) checks the sample invariants, including:

```python
self.assertEqual(report['scenarios'][1]['total'], '11.00')
self.assertFalse(report['scenarios'][1]['over_budget'])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_cost_model.py
python test_cost_scenarios.py
python test_server.py
python test_budget_sensitivity.py
python test_client.py
python test_batch_runner.py
```
