#!/usr/bin/env python3
"""
BidForge — construction bid & budget calculator.

Input: labor hours, crew rates, material costs, subcontractor quotes, overhead %,
profit margin %. Output: a line-item bid with total, OH, profit, and a "bid price"
ready to hand to a GC.

Includes regional labor rate tables (editable), tax calculation, and a
break-even analysis to tell you the lowest you can bid without losing money.

Pure Python standard library. Zero dependencies.

Domains: construction bidding · budget planning · estimating · GC proposal prep.
"""
import argparse
import json
import sys

REGIONS = {
    "midwest":    {"carpenter": 42, "laborer": 32, "electrician": 68, "plumber": 65,
                   "supervisor": 55, "operator": 48},
    "northeast":  {"carpenter": 58, "laborer": 42, "electrician": 82, "plumber": 78,
                   "supervisor": 70, "operator": 55},
    "southeast":  {"carpenter": 38, "laborer": 28, "electrician": 55, "plumber": 52,
                   "supervisor": 45, "operator": 40},
    "west":       {"carpenter": 52, "laborer": 38, "electrician": 75, "plumber": 72,
                   "supervisor": 62, "operator": 50},
    "national":   {"carpenter": 45, "laborer": 34, "electrician": 65, "plumber": 62,
                   "supervisor": 55, "operator": 45},
}

BID_TEMPLATE = {
    "project": "Example Kitchen Remodel",
    "region": "midwest",
    "tax_rate": 0.0725,
    "overhead_pct": 0.12,
    "profit_pct": 0.15,
    "labor": [
        {"role": "carpenter", "hours": 80, "crew_size": 2},
        {"role": "laborer", "hours": 40, "crew_size": 1},
    ],
    "materials": [
        {"name": "lumber package", "cost": 2400},
        {"name": "drywall + mud", "cost": 800},
        {"name": "hardware + fasteners", "cost": 350},
    ],
    "subcontractors": [
        {"name": "ABC Electric", "trade": "electrical", "quote": 4200},
        {"name": "XYZ Plumbing", "trade": "plumbing", "quote": 3800},
    ],
    "other": [
        {"name": "dumpster rental", "cost": 450},
        {"name": "permit fees", "cost": 325},
    ],
}

def cmd_scaffold(args):
    print(json.dumps(BID_TEMPLATE, indent=2))
    return 0

def cmd_calc(args):
    spec = json.load(open(args.bid, encoding="utf-8"))
    region = spec.get("region", "national")
    rates = REGIONS.get(region, REGIONS["national"])
    lines = []
    
    # Labor
    total_labor = 0
    for l in spec.get("labor", []):
        rate = rates.get(l["role"], 40)
        crew = l.get("crew_size", 1)
        cost = l["hours"] * rate * crew
        total_labor += cost
        lines.append(("labor", f"{l['role']} ({l['hours']}hrs × ${rate} × {crew})", cost))
    
    # Materials
    total_mats = 0
    for m in spec.get("materials", []):
        total_mats += m["cost"]
        lines.append(("material", m["name"], m["cost"]))
    
    # Subcontractors
    total_subs = 0
    for s in spec.get("subcontractors", []):
        total_subs += s["quote"]
        lines.append(("subcontractor", f"{s['name']} ({s.get('trade','')})", s["quote"]))
    
    # Other
    total_other = 0
    for o in spec.get("other", []):
        total_other += o["cost"]
        lines.append(("other", o["name"], o["cost"]))
    
    direct_cost = total_labor + total_mats + total_subs + total_other
    tax_rate = spec.get("tax_rate", 0)
    tax = direct_cost * tax_rate
    oh_pct = spec.get("overhead_pct", 0.10)
    overhead = direct_cost * oh_pct
    profit_pct = spec.get("profit_pct", 0.15)
    profit = (direct_cost + overhead) * profit_pct
    bid_price = direct_cost + tax + overhead + profit
    break_even = direct_cost + tax + overhead  # no profit
    
    if args.format == "json":
        out = {
            "project": spec.get("project","bid"), "region": region,
            "labor": round(total_labor,2), "materials": round(total_mats,2),
            "subcontractors": round(total_subs,2), "other": round(total_other,2),
            "direct_cost": round(direct_cost,2), "tax": round(tax,2),
            "overhead": round(overhead,2), "profit": round(profit,2),
            "bid_price": round(bid_price,2), "break_even": round(break_even,2),
            "margin_pct": round(profit/bid_price*100,1) if bid_price else 0
        }
        print(json.dumps(out, indent=2))
    else:
        print(f"\n  BID: {spec.get('project','untitled')}  |  region: {region}")
        print(f"  {'item':<44}{'cost':>12}")
        print(f"  {'-'*56}")
        for cat, desc, cost in lines:
            print(f"  [{cat[:4]:<4}] {desc:<38} ${cost:>10,.2f}")
        print(f"  {'─'*56}")
        print(f"  {'DIRECT COST':>48} ${direct_cost:>10,.2f}")
        print(f"  {'TAX ('+str(tax_rate*100)+'%)':>48} ${tax:>10,.2f}")
        print(f"  {'OVERHEAD ('+str(oh_pct*100)+'%)':>48} ${overhead:>10,.2f}")
        print(f"  {'PROFIT ('+str(profit_pct*100)+'%)':>48} ${profit:>10,.2f}")
        print(f"  {'═'*56}")
        print(f"  {'BID PRICE':>48} ${bid_price:>10,.2f}")
        print(f"  {'BREAK-EVEN':>48} ${break_even:>10,.2f}")
        print(f"  {'MARGIN':>48} {round(profit/bid_price*100,1):>9.1f}%\n")

def cmd_breakeven(args):
    spec = json.load(open(args.bid, encoding="utf-8"))
    
    # Find direct_cost without profit
    rates = REGIONS.get(spec.get("region","national"), REGIONS["national"])
    labor = sum(l["hours"]*rates.get(l["role"],40)*l.get("crew_size",1)
                for l in spec.get("labor",[]))
    mats = sum(m["cost"] for m in spec.get("materials",[]))
    subs = sum(s["quote"] for s in spec.get("subcontractors",[]))
    other = sum(o["cost"] for o in spec.get("other",[]))
    direct = labor + mats + subs + other
    tax = direct * spec.get("tax_rate", 0)
    oh = direct * spec.get("overhead_pct", 0.10)
    be = direct + tax + oh
    
    # How low can profit go before losing money?
    print(f"  Break-even analysis: {spec.get('project','bid')}")
    print(f"  Direct cost:    ${direct:>12,.2f}")
    print(f"  + Tax + OH:     ${tax+oh:>12,.2f}")
    print(f"  = Break-even:   ${be:>12,.2f}")
    print(f"\n  Minimum viable bid: ${be:,.2f}")
    print(f"  Every dollar above that is profit.")
    return 0

def build_parser():
    p = argparse.ArgumentParser(prog="bidforge", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["text","json"], default="text")
    sub = p.add_subparsers(dest="cmd", required=True)
    
    s = sub.add_parser("calc", parents=[common], help="calculate bid from spec")
    s.add_argument("bid", help="JSON bid spec"); s.set_defaults(func=cmd_calc)
    
    s = sub.add_parser("breakeven", parents=[common], help="what's the lowest bid?")
    s.add_argument("bid"); s.set_defaults(func=cmd_breakeven)
    
    s = sub.add_parser("scaffold", parents=[common], help="print example bid spec")
    s.set_defaults(func=cmd_scaffold)
    return p

def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)

if __name__ == "__main__":
    sys.exit(main())
