"""Decimal-based pricing sensitivity and per-service cost attribution."""

from decimal import Decimal

def money(value): return Decimal(str(value))
def analyze(data):
    baseline=sum((money(r["quantity"])*money(r["unit_price"]) for r in data["usage"]),Decimal(0))
    scenarios=[]
    for adjustment in (Decimal(".8"),Decimal(1),Decimal("1.2")):
        services={}
        for row in data["usage"]:
            name=row["service"]
            cost=money(row["quantity"])*money(row["unit_price"])*money(data["usage_factors"].get(name,1))*adjustment
            services[name]=services.get(name,Decimal(0))+cost
        total=sum(services.values(),Decimal(0))
        scenarios.append({"factor":str(adjustment),"total":str(total.quantize(Decimal(".01"))),
                          "over_budget":total>money(data["budget"]),"services":{k:str(v.quantize(Decimal(".01"))) for k,v in services.items()}})
    return {"baseline":str(baseline),"scenarios":scenarios}
