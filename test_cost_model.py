from cost_model import analyze
r = analyze([{'service': 'x', 'quantity': 3, 'unit_price': '0.10'}], 0.2)
assert r['total'] == '0.30' and r['over_budget']
print('Cost tests passed')
