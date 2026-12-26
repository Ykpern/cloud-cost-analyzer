from decimal import Decimal
from collections import defaultdict

def analyze(records, budget):
    totals = defaultdict(Decimal)
    for r in records:
        qty = Decimal(str(r['quantity']))
        rate = Decimal(str(r['unit_price']))
        if qty < 0 or rate < 0:
            raise ValueError('Negative usage')
        totals[r['service']] += qty * rate
    total = sum(totals.values(), Decimal(0))
    return {'services': {k: str(v.quantize(Decimal('0.01'))) for k, v in totals.items()}, 'total': str(total.quantize(Decimal('0.01'))), 'over_budget': total > Decimal(str(budget))}
if __name__ == '__main__':
    print(analyze([{'service': 'compute', 'quantity': 100, 'unit_price': '0.12'}], 10))
