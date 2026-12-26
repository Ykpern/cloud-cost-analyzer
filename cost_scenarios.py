"""Compare current usage, budget and an optimized scenario using exact decimal arithmetic, and summarize per-service cost deltas."""
from decimal import Decimal
from cost_model import analyze

def base_run(data):
    base = analyze(data['usage'], data['budget'])
    proposed = []
    for r in data['usage']:
        factor = Decimal(str(data['usage_factors'].get(r['service'], 1)))
        if factor < 0:
            raise ValueError('Negative factor')
        proposed.append({**r, 'quantity': str(Decimal(str(r['quantity'])) * factor)})
    optimized = analyze(proposed, data['budget'])
    saved = Decimal(base['total']) - Decimal(optimized['total'])
    return {'baseline': base, 'optimized': optimized, 'savings': str(saved.quantize(Decimal('0.01'))), 'service_deltas': {k: str((Decimal(v) - Decimal(optimized['services'][k])).quantize(Decimal('0.01'))) for k, v in base['services'].items()}}


from budget_sensitivity import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
