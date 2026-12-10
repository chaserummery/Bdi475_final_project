# RADIUS — College-Town Housing Intelligence

RADIUS is a static research and exploration site for historical completed home sales around U.S. university campuses. It combines an interactive map and property filters with six fixed market questions, four buyer questions, side-by-side comparison, and data-quality notes. It does not show active listings.

## Features

- Dark and light themes, with the selected theme remembered in this browser.
- OpenStreetMap property map with light and dark treatments, price-scaled markers/clusters, collapsible filter and result panels, pagination, and shareable URL filters. Verified campus references can show as distinct landmarks with optional distance rings.
- Q1–Q6 market research calculated on the required full-dataset scopes; Q7–Q10 recalculate from independent controls.
- Distinct Any / Yes / No / Unknown property feature filters.
- Market comparison, P1 data-quality analysis, and an editable but unsaved P2 reflection prompt.
- Responsive static-site layout. No server or private API key is required.

## Data source

College-town home sales dataset, version 1.0 (2026). University of Illinois-Deloitte Foundation Center for Business Emerging Technologies. Data collected March 2026. The CSV contains 35,442 completed-sale rows; source values have not been independently verified against county records.

## Calculation methodology

- A valid price is $10,000–$5,000,000 inclusive. Q2 and Q3's all-row values use every row; Q9 includes all rows with a sale date. The raw data is never modified.
- City means city and state together. Campus area means the `university` column.
- Days on market is `contract_date` minus `list_date`; both dates are required. Missing dates are not zero.
- Q4 uses valid-price median sale prices for 2024 and 2025. Q6 sums eligible annual taxes and sale prices over the same records (tax > $0 and tax < 10% of sale price).
- Repeated street addresses remain separate records; `listing_id` is the row key.
- Missing values remain unknown. Distance and area summaries use reported values only. The map displays only records with coordinates; non-geographic result statistics retain them.
- The map uses recorded property coordinates. Campus landmarks and distance rings are rendered only when `data/campus_reference_points.json` has verified coordinates with public source URLs. The source data does not include those coordinates; the current file marks them unverified and leaves them null. No location is inferred. Rings are a visual reference; filters and statistics still use the original `miles_to_campus` column.

## Development and validation

The site is plain HTML, CSS, and JavaScript and reads `data/college_town_home_sales.csv` at runtime. Leaflet, Leaflet.markercluster, Papa Parse, and IBM Plex fonts load from jsDelivr. Light and dark themes use the same OpenStreetMap standard raster tile URL; dark mode applies a CSS color transform. Visible map attribution links to OpenStreetMap contributors. The tile service requires attribution, must be used without bulk downloading or prefetching, and is best-effort rather than guaranteed high-volume hosting; see the [OpenStreetMap Foundation Tile Usage Policy](https://operations.osmfoundation.org/policies/tiles/). To preview locally, serve the repository root over HTTP (for example, `python -m http.server 8000`) and open `http://localhost:8000`.

Run the reproducible calculation and edge-case validation with:

```sh
python scripts/validate_radius.py
```

The script reports Q1–Q6 results and sample non-default Q7–Q10 results. It checks price boundaries, missing and same-day dates, unique record keys, reversed ranges, ties, tax thresholds, missing feature values, zero-sales months, and empty results.

## Deployment

The existing `.github/workflows/pages.yml` publishes repository files directly to GitHub Pages on pushes to `main` or a manual workflow run. No build step is needed. In repository Settings → Pages, select GitHub Actions as the source. The expected URL is `https://chaserummery.github.io/Bdi475_final_project/`.

## Live website

https://chaserummery.github.io/Bdi475_final_project/

The supplied repository does not confirm that Pages has been enabled or that a deployment has succeeded. Check the existing **Publish site to GitHub Pages** workflow for deployment status.
