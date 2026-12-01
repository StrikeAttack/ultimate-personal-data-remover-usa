# Broker catalog

`brokers.json` and `brokers.csv` are the US-focused list: rows tagged US, global, or left untagged by the source lists. `brokers_eu_uk.json` holds EU/UK-only rows and is not emailed. `brokers_out_of_scope.json` holds the few rows limited to other countries.

Each row keeps `sources`, the upstream repository links. Free-webmail contact addresses and a handful of fields that matched a blocked identifier were left blank. Use the opt-out URL for those rows.

The mailer sends only to rows with `site_status` of `live` and an email address. Dead, parked, unreachable, and seized rows stay in the file so the status is visible.

`families.json` is the parent-company map used by `python3 -m remover guide`. `x_handle` is blank unless an official account was confirmed.

Regenerate from a research export with:

```bash
python3 scripts/curate_brokers.py --json path/to/brokers.json --csv path/to/brokers.csv --out data
```

The export itself is not part of this repository. Counts move if the export changes. The checked date on the curated rows is 2026-11-29, when those sources were read. They were not re-verified one by one.
