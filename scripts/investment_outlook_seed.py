"""Illustrative scenario calculator, not a trained or validated forecasting model.
Run from repository root: python scripts/investment_outlook_seed.py
"""
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def calculate(seed):
    if seed["status"] != "illustrative_planning_assumptions_not_validated_forecast":
        raise ValueError("This calculator only accepts explicitly illustrative inputs")
    if seed["end_year"] - seed["start_year"] + 1 != 10:
        raise ValueError("Expected ten calendar years")
    if sum(s["share_pct"] for s in seed["sectors"]) != 100 or any(s["share_pct"] < 0 for s in seed["sectors"]):
        raise ValueError("Invalid sector allocation")
    result = []
    for s in seed["assumptions"]:
        if s["projects"] < 0 or s["capex_eur_bn"] < 0 or s["project_growth"] <= -1 or s["capex_real_growth"] <= -1:
            raise ValueError("Invalid scenario")
        pc, cc = Decimal(str(s["projects"])), Decimal(str(s["capex_eur_bn"]))
        pg, cg = Decimal(str(s["project_growth"])), Decimal(str(s["capex_real_growth"]))
        rows = []
        for i in range(10):
            count = int((pc * (1 + pg)**i).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
            capex = cc * (1 + cg)**i
            rows.append((seed["start_year"] + i, count, capex))
        horizons = {}
        for n in (5, 10):
            subtotal = sum(r[2] for r in rows[:n])
            allocations = [{"sector": sector["name"], "capex_eur_bn": float(subtotal * Decimal(str(sector["share_pct"])) / 100)} for sector in seed["sectors"]]
            horizons[str(n)] = {"projects": sum(r[1] for r in rows[:n]), "capex_eur_bn": float(subtotal), "sector_capex": allocations}
        result.append({"scenario": s["id"], "annual": [{"year":y,"projects":p,"capex_eur_bn":float(c)} for y,p,c in rows], "horizons":horizons})
    return {"status":seed["status"],"price_base_year":seed["price_base_year"],"scenarios":result}
if __name__ == "__main__":
    seed = json.loads((ROOT / "data/planning/investment_outlook_seed.json").read_text())
    print(json.dumps(calculate(seed), indent=2))
