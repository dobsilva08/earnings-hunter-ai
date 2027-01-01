# VitrinePin Autopilot

Pinterest + Mercado Livre affiliate automation for portable Windows use.

Configuration: Pinterest profile `vitrinepin08`, Mercado Livre Afiliados, all categories, five Pins/day, America/Sao_Paulo. Publishing defaults OFF until official affiliate links, Pinterest OAuth, board ID and public API permissions are validated.

Affiliate URLs must be created in the official Mercado Livre affiliate flow and imported. This project never fabricates tracking URLs. HTTP status alone cannot prove commission attribution.

Windows: install Python 3.11+, run `install.bat`, configure `.env`, then run `run_dashboard.bat`.

CLI: `python -m vitrinepin.cli init-db`; `collect --query ...`; `import-affiliates data/affiliate_links.csv`; `generate`; `publish --limit 5`.

No scraping or bypass of restrictions. Mercado Livre 403/429 stops collection. GitHub Actions runners are ephemeral; the initial workflow is only a safe scheduled bootstrap, not a persistent publishing service. Local SQLite remains the portable source of truth. Pinterest API access tier may limit public posting.
