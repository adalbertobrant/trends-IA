# primalGit (pg)

CLI em Python que percorre os subdiretórios diretos de um diretório (ex.: `~/git`) e gera um resumo curto de cada projeto a partir do `README.md`, usando um LLM local via Ollama.

## Estrutura

- `P0/` — código do primalGit (versão P0, protótipo inicial).

## Como usar

Veja as instruções completas em [`P0/README.md`](P0/README.md) (instalação, execução e possíveis problemas).

Resumo rápido:

```bash
cd P0
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama serve
ollama pull gemma4:e4b
python3 src/pg.py ~/git --saida resumos.json
```
