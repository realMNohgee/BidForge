#!/usr/bin/env python3
"""
BidForge — construction bid & budget calculator.

Input: labor hours, crew rates, material costs, subcontractor quotes, overhead %,
profit margin %. Output: a line-item bid with total, OH, profit, and a "bid price"
ready to hand to a GC.

Includes regional labor rate tables (editable), tax calculation, break-even
analysis, change order tracking, and side-by-side bid comparison.

Pure Python standard library. Zero dependencies.

Domains: construction bidding · budget planning · estimating · GC proposal prep.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from datetime import datetime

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
    "change_orders": [],
}


def _compute_bid(spec: dict) -> dict:
    """Compute all bid numbers from a spec dict. Returns dict of computed values."""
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

    # Change orders
    total_changes = 0
    for co in spec.get("change_orders", []):
        co_labor = co.get("labor_hours", 0) * rates.get(co.get("role", "laborer"), 40)
        co_mats = co.get("materials", 0)
        co_total = co_labor + co_mats
        total_changes += co_total
        lines.append(("change", f"{co['desc']}", co_total))

    direct_cost = total_labor + total_mats + total_subs + total_other + total_changes
    tax_rate = spec.get("tax_rate", 0)
    tax = direct_cost * tax_rate
    oh_pct = spec.get("overhead_pct", 0.10)
    overhead = direct_cost * oh_pct
    profit_pct = spec.get("profit_pct", 0.15)
    profit = (direct_cost + overhead) * profit_pct
    bid_price = direct_cost + tax + overhead + profit
    break_even = direct_cost + tax + overhead  # no profit

    return {
        "project": spec.get("project", "bid"),
        "region": region,
        "lines": lines,
        "labor": round(total_labor, 2),
        "materials": round(total_mats, 2),
        "subcontractors": round(total_subs, 2),
        "other": round(total_other, 2),
        "change_orders": round(total_changes, 2),
        "direct_cost": round(direct_cost, 2),
        "tax": round(tax, 2),
        "overhead_pct": oh_pct,
        "profit_pct": profit_pct,
        "overhead": round(overhead, 2),
        "profit": round(profit, 2),
        "bid_price": round(bid_price, 2),
        "break_even": round(break_even, 2),
        "margin_pct": round(profit / bid_price * 100, 1) if bid_price else 0,
        "tax_rate": tax_rate,
    }


def cmd_scaffold(args):
    print(json.dumps(BID_TEMPLATE, indent=2))
    return 0


def cmd_calc(args):
    spec = json.load(open(args.bid, encoding="utf-8"))
    b = _compute_bid(spec)

    if args.format == "json":
        out = {
            "project": b["project"], "region": b["region"],
            "labor": b["labor"], "materials": b["materials"],
            "subcontractors": b["subcontractors"], "other": b["other"],
            "change_orders": b["change_orders"],
            "direct_cost": b["direct_cost"], "tax": b["tax"],
            "overhead": b["overhead"], "profit": b["profit"],
            "bid_price": b["bid_price"], "break_even": b["break_even"],
            "margin_pct": b["margin_pct"],
        }
        print(json.dumps(out, indent=2))
    elif args.format == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["category", "description", "cost"])
        for cat, desc, cost in b["lines"]:
            writer.writerow([cat, desc, f"{cost:.2f}"])
        writer.writerow([])
        writer.writerow(["SUMMARY", "", ""])
        writer.writerow(["direct_cost", "", f"{b['direct_cost']:.2f}"])
        writer.writerow(["tax", f"{b['tax_rate']*100}%", f"{b['tax']:.2f}"])
        writer.writerow(["overhead", f"{b['overhead_pct']*100}%", f"{b['overhead']:.2f}"])
        writer.writerow(["profit", f"{b['profit_pct']*100}%", f"{b['profit']:.2f}"])
        writer.writerow(["bid_price", "", f"{b['bid_price']:.2f}"])
        writer.writerow(["break_even", "", f"{b['break_even']:.2f}"])
        writer.writerow(["margin", "", f"{b['margin_pct']:.1f}%"])
        sys.stdout.write(buf.getvalue())
    else:
        print(f"\n  BID: {b['project']}  |  region: {b['region']}")
        print(f"  {'item':<44}{'cost':>12}")
        print(f"  {'-'*56}")
        for cat, desc, cost in b["lines"]:
            print(f"  [{cat[:4]:<4}] {desc:<38} ${cost:>10,.2f}")
        print(f"  {'─'*56}")
        print(f"  {'DIRECT COST':>48} ${b['direct_cost']:>10,.2f}")
        if b["tax"]:
            print(f"  {'TAX ('+str(round(b['tax_rate']*100,2))+'%)':>48} ${b['tax']:>10,.2f}")
        print(f"  {'OVERHEAD ('+str(b['overhead_pct']*100)+'%)':>48} ${b['overhead']:>10,.2f}")
        print(f"  {'PROFIT ('+str(b['profit_pct']*100)+'%)':>48} ${b['profit']:>10,.2f}")
        if b["change_orders"]:
            print(f"  {'CHANGE ORDERS':>48} ${b['change_orders']:>10,.2f}")
        print(f"  {'═'*56}")
        print(f"  {'BID PRICE':>48} ${b['bid_price']:>10,.2f}")
        print(f"  {'BREAK-EVEN':>48} ${b['break_even']:>10,.2f}")
        print(f"  {'MARGIN':>48} {b['margin_pct']:>9.1f}%\n")

    return 0


def cmd_breakeven(args):
    spec = json.load(open(args.bid, encoding="utf-8"))
    b = _compute_bid(spec)

    if args.format == "json":
        print(json.dumps({
            "project": b["project"],
            "direct_cost": b["direct_cost"],
            "tax": b["tax"],
            "overhead": b["overhead"],
            "break_even": b["break_even"],
        }, indent=2))
    elif args.format == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["metric", "value"])
        writer.writerow(["direct_cost", f"{b['direct_cost']:.2f}"])
        writer.writerow(["tax", f"{b['tax']:.2f}"])
        writer.writerow(["overhead", f"{b['overhead']:.2f}"])
        writer.writerow(["break_even", f"{b['break_even']:.2f}"])
        sys.stdout.write(buf.getvalue())
    else:
        print(f"  Break-even analysis: {b['project']}")
        print(f"  Direct cost:    ${b['direct_cost']:>12,.2f}")
        print(f"  + Tax + OH:     ${b['tax'] + b['overhead']:>12,.2f}")
        print(f"  = Break-even:   ${b['break_even']:>12,.2f}")
        print(f"\n  Minimum viable bid: ${b['break_even']:,.2f}")
        print(f"  Every dollar above that is profit.")
    return 0


def cmd_change_order(args):
    """Add a change order to an existing bid JSON file, updating totals."""
    try:
        spec = json.load(open(args.bid, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"error loading bid: {e}", file=sys.stderr)
        return 1

    co = {
        "desc": args.desc,
        "labor_hours": args.labor or 0,
        "role": args.role or "laborer",
        "materials": args.materials or 0,
        "date": datetime.now().isoformat()[:10],
    }

    # If a subs quote was provided, record it
    if args.subs_quote:
        co["subs_quote"] = args.subs_quote

    spec.setdefault("change_orders", []).append(co)

    # Write back updated bid
    json.dump(spec, open(args.bid, "w", encoding="utf-8"), indent=2)
    print(f"change order added: \"{args.desc}\"")

    # Compute and show updated totals
    b = _compute_bid(spec)
    co_idx = len(spec["change_orders"])
    print(f"  change order #{co_idx} — labor: {args.labor or 0}hrs, materials: ${args.materials or 0:,.2f}")
    print(f"  new bid price: ${b['bid_price']:,.2f}  (was before this change order)")

    return 0


def cmd_compare(args):
    """Compare two bid JSON files side-by-side."""
    try:
        b1 = json.load(open(args.bid1, encoding="utf-8"))
        b2 = json.load(open(args.bid2, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"error loading bids: {e}", file=sys.stderr)
        return 1

    c1 = _compute_bid(b1)
    c2 = _compute_bid(b2)

    fields = [
        ("Project", c1["project"], c2["project"]),
        ("Region", c1["region"], c2["region"]),
        ("Labor", f"${c1['labor']:,.2f}", f"${c2['labor']:,.2f}"),
        ("Materials", f"${c1['materials']:,.2f}", f"${c2['materials']:,.2f}"),
        ("Subcontractors", f"${c1['subcontractors']:,.2f}", f"${c2['subcontractors']:,.2f}"),
        ("Other", f"${c1['other']:,.2f}", f"${c2['other']:,.2f}"),
        ("Change Orders", f"${c1['change_orders']:,.2f}", f"${c2['change_orders']:,.2f}"),
        ("Direct Cost", f"${c1['direct_cost']:,.2f}", f"${c2['direct_cost']:,.2f}"),
        ("Overhead ({:.0%})".format(c1['overhead_pct']), f"${c1['overhead']:,.2f}", f"${c2['overhead']:,.2f}"),
        ("Profit ({:.0%})".format(c1['profit_pct']), f"${c1['profit']:,.2f}", f"${c2['profit']:,.2f}"),
        ("BID PRICE", f"${c1['bid_price']:,.2f}", f"${c2['bid_price']:,.2f}"),
        ("Break-Even", f"${c1['break_even']:,.2f}", f"${c2['break_even']:,.2f}"),
        ("Margin", f"{c1['margin_pct']:.1f}%", f"{c2['margin_pct']:.1f}%"),
    ]

    if args.format == "json":
        out = {}
        for label, v1, v2 in fields:
            key = label.split(" (")[0].lower().replace(" ", "_")
            out[key] = {"bid1": v1, "bid2": v2}
        print(json.dumps(out, indent=2))
    elif args.format == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["metric", "bid1", "bid2"])
        for label, v1, v2 in fields:
            writer.writerow([label, v1, v2])
        sys.stdout.write(buf.getvalue())
    else:
        diff = c2["bid_price"] - c1["bid_price"]
        arrow = "▲" if diff > 0 else ("▼" if diff < 0 else "=")
        print(f"\n  BID COMPARISON: {c1['project']}  vs  {c2['project']}")
        print(f"  Price diff: {arrow} ${abs(diff):,.2f}\n")
        col_w = 26
        header = f"  {'':<{col_w}}{'Bid 1':>14}{'Bid 2':>14}"
        print(header)
        print(f"  {'-'*len(header.strip())}")
        for label, v1, v2 in fields:
            print(f"  {label:<{col_w}}{v1:>14}{v2:>14}")
        print()

    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="bidforge", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["text", "json", "csv"], default="text")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("calc", parents=[common], help="calculate bid from spec")
    s.add_argument("bid", help="JSON bid spec")
    s.set_defaults(func=cmd_calc)

    s = sub.add_parser("breakeven", parents=[common], help="what's the lowest bid?")
    s.add_argument("bid")
    s.set_defaults(func=cmd_breakeven)

    s = sub.add_parser("scaffold", parents=[common], help="print example bid spec")
    s.set_defaults(func=cmd_scaffold)

    s = sub.add_parser("change-order", parents=[common], help="add a change order to an existing bid")
    s.add_argument("bid", help="JSON bid file to update in-place")
    s.add_argument("--desc", required=True, help="description of the change")
    s.add_argument("--labor", type=float, help="additional labor hours")
    s.add_argument("--role", default="laborer", help="labor role (default: laborer)")
    s.add_argument("--materials", type=float, help="additional material cost ($)")
    s.add_argument("--subs-quote", type=float, help="additional subcontractor quote ($)")
    s.set_defaults(func=cmd_change_order)

    s = sub.add_parser("compare", parents=[common], help="compare two bids side-by-side")
    s.add_argument("bid1", help="first bid JSON")
    s.add_argument("bid2", help="second bid JSON")
    s.set_defaults(func=cmd_compare)

    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
