# BidForge 💰

**Construction bid & budget calculator.** Zero dependencies, pure Python stdlib.

Input labor hours, crew rates, material costs, subcontractor quotes, overhead %, and profit margin. Get a line-item bid, break-even analysis, and regional labor rate tables.

> Part of the **Construction AI Toolkit** — four zero-dependency tools for the job site.

## Install
```bash
git clone git@github.com:realMNohgee/bidforge.git
cd bidforge
python3 bidforge.py --help
```

## Quick start
```bash
python3 bidforge.py scaffold > bid.json    # generate template
# edit bid.json with your numbers...
python3 bidforge.py calc bid.json          # full bid breakdown
python3 bidforge.py breakeven bid.json     # minimum viable bid
```

## License
MIT — see [LICENSE](LICENSE).

🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**
