# Production Readiness Assessment (PRAF-Core v1.1)

**App:** `<Name>` | **Stack:** `<Stack>` | **Verdict:** `NOT READY | CONDITIONALLY READY | READY WITH OBSERVATIONS` | **Coverage:** `<Executed>/<Applicable>`

## 1. Domain Summary
*(Omit domains with 0 findings and `PASS` status; list them in one line below the table.)*

| Domain | Status | Crit | High | Med | Low |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `<DOMAIN>` | `<STATUS>` | 0 | 0 | 0 | 0 |

**Clean (`PASS`):** `<comma-separated domains, or None>`

## 2. Findings (Ordered P0 → P2)

### `[<CHECK-ID>]` `<Finding Title>` — `<CRITICAL/HIGH/MEDIUM/LOW>` (`<CONFIDENCE>`)
- **At:** `<path/to/file>:<line>` | **Why:** `<1-line factual evidence + production impact — NEVER print raw secrets>`
- **Fix:** `<Concrete code/config change>`
- **Verify:** `<1-line check>`

## 3. Not Assessed
- `<CHECK-IDs>`: `<Brief reason, e.g. requires live runtime / staging env>`
