# BidForge 💰
![CI](https://github.com/realMNohgee/BidForge/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Construction bid & budget calculator.** Zero dependencies, pure Python stdlib.

Input labor hours, crew rates, material costs, subcontractor quotes, overhead %, and profit margin. Get a line-item bid, break-even analysis, change order tracking, bid comparison, and regional labor rate tables.

> Part of the **Construction AI Toolkit** — four zero-dependency tools for the job site.

## One tool, many domains

| Domain | What BidForge does for you |
|---|---|
| 🏗️ **Estimating** | Calculate line-item bids from labor, materials, subs, overhead, and profit |
| 📊 **Bid Comparison** | Side-by-side comparison of two bids — spot differences instantly |
| 📝 **Change Orders** | Track change orders against a base bid, auto-updating totals |
| 💵 **Break-Even** | Find the lowest bid you can submit without losing money |
| 🗺️ **Regional Rates** | Built-in rate tables for Midwest, Northeast, Southeast, West, National |

## Install
```bash
git clone git@github.com:realMNohgee/bidforge.git
cd bidforge
python3 bidforge.py --help
```

## Quick start
```bash
python3 bidforge.py scaffold > bid.json            # generate template
# edit bid.json with your numbers...
python3 bidforge.py calc bid.json                  # full bid breakdown
python3 bidforge.py calc bid.json --format csv     # export to CSV
python3 bidforge.py calc bid.json --format json    # machine-readable
python3 bidforge.py breakeven bid.json             # minimum viable bid

# Change orders
python3 bidforge.py change-order bid.json \
  --desc "Extra framing" --labor 8 --materials 450

# Compare two bids
python3 bidforge.py compare bid_v1.json bid_v2.json
python3 bidforge.py compare bid_v1.json bid_v2.json --format csv
```

## Subcommands

| Command | Description |
|---|---|
| `scaffold` | Print an example bid spec to customize |
| `calc` | Calculate a full line-item bid with OH + profit |
| `breakeven` | Show the minimum viable bid |
| `change-order` | Add a change order to an existing bid (updates in-place) |
| `compare` | Side-by-side comparison of two bid JSON files |

All subcommands support `--format text|json|csv`.

## License
MIT — see [LICENSE](LICENSE).

🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**
