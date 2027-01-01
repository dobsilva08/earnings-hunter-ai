# VitrinePin Autopilot

A portable Windows-first affiliate publishing assistant for Pinterest and Mercado Livre.

## Locked initial configuration
- Pinterest profile: `vitrinepin08`
- Monetization: Mercado Livre Afiliados
- Categories: all
- Daily publication target: 5 Pins
- Timezone: America/Sao_Paulo
- Operation: portable Windows app + GitHub Actions
- Publishing: disabled until OAuth, board, affiliate tracking URLs, API access tier and daily safety checks are verified.

## Integrations and limitations
- Mercado Livre item search uses the official API and stops on HTTP 403/429. It does not scrape or bypass restrictions.
- The official affiliate program generates tracking URLs. Import them using the CSV flow; this app does not fabricate affiliate links.
- Pinterest API v5 client is included. OAuth token and board ID are required. Trial API access may limit Pins to private visibility.
- Standard GitHub Actions runners are ephemeral. The included workflow is a scheduled health/bootstrap check, not a durable publishing backend. The portable Windows SQLite database is the persistent local source until an external durable store is configured.

## Install on Windows
1. Install Python 3.11 or newer.
2. Run `install.bat`.
3. Edit `.env` with credentials and board ID.
4. Run `run_dashboard.bat`.

## CLI
```powershell
python -m vitrinepin.cli init-db
python -m vitrinepin.cli collect --query "organizacao cozinha"
python -m vitrinepin.cli import-affiliates data/affiliate_links.csv
python -m vitrinepin.cli generate
python -m vitrinepin.cli publish --limit 5
```

Set `AUTO_PUBLISH=true` only after credentials, board ID, affiliate links, Pinterest API public publishing permissions, and duplicate checks are configured. Never commit .env or tokens.
