# VitrinePin Autopilot

Sistema local-first de marketing de afiliados para Pinterest + Mercado Livre.

## Configuracao
- Perfil Pinterest: `vitrinepin08`
- Monetizacao: Mercado Livre Afiliados
- Categorias: todas
- Meta: 5 Pins/dia
- Fuso: America/Sao_Paulo
- Execucao: Windows portatil + GitHub Actions
- Publicacao: desativada por padrao ate validar OAuth, painel, links afiliados e permissao de publicacao publica.

## Limite importante
Links de afiliado devem ser gerados pelo fluxo oficial do programa e importados. O sistema nao inventa tracking e uma resposta HTTP 200 nao comprova comissao.

## Recursos
- SQLite para produtos, Pins e logs.
- Busca de produtos pelo endpoint de pesquisa da API Mercado Livre, com tratamento explicito de 403/429.
- Importacao CSV de links oficiais de afiliado.
- Pontuacao simples para priorizar produtos.
- Criativos originais 1000x1500 com Pillow.
- Cliente Pinterest API v5 com OAuth.
- Dashboard Streamlit local.
- Scripts Windows para instalacao e execucao.

## Windows
1. Instale Python 3.11+.
2. Execute `install.bat`.
3. Preencha .env com as credenciais apropriadas.
4. Execute `run_dashboard.bat`.

## CLI
```bash
python -m vitrinepin.cli init-db
python -m vitrinepin.cli collect --query "organizacao cozinha"
python -m vitrinepin.cli import-affiliates data/affiliate_links.csv
python -m vitrinepin.cli generate
python -m vitrinepin.cli publish --limit 5
streamlit run app.py
```

## Seguranca
- Sem scraping, bypass de bloqueios ou falsificacao de dados.
- HTTP 403/429 interrompe a coleta e registra a causa.
- Publicacao exige OAuth, board ID e link de afiliado importado.
- GitHub Actions usa runners efemeros. O workflow inicializa e valida o pacote; nao faz publicacao automatica nem guarda banco entre execucoes. O banco local portatil e a fonte persistente ate configurar storage externo.
- Verifique o nivel de acesso concedido pelo Pinterest Developer antes de esperar Pins publicos.
