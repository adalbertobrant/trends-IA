# primalGit (pg) — P0

CLI em Python que percorre os **subdiretórios diretos** de uma pasta (ex.: `~/git`) e gera um resumo curto de cada projeto lendo o início do `README.md`. O resumo é gerado por um LLM local via Ollama (nenhum dado sai da máquina).

> Versão: P0 (protótipo inicial)

## Introdução (contexto original)

Sou uma pessoa criativa e com muitas necessidades igual todo mundo.
Quando me deparo com a urgência de obter o objeto necessitado, como a maioria,
procuro soluções que estejam dentro do meu orçamento, infelizmente como o mesmo
é muito limitado, tenho que sempre colocar a mão na massa para resolver.

O primalGit (pg) vem para me ajudar a resolver essa necessidade que é saber lendo apenas um texto
todos os projetos que já desenvolvi no passado, assim sei exatamente o que está em cada diretório
do meu git e github. Como não quero que os dados sejam lidos por IA não local, irei
desenvolver o mesmo utilizando um modelo local (gemma).

## O que faz

- Lista apenas os subdiretórios de 1º nível do diretório informado.
- Para cada subdiretório, procura `README.md` (nome sem diferenciar maiúsculas/minúsculas).
- Se encontrar, lê os primeiros 1200 caracteres e pede ao Ollama um resumo em português (até 100 caracteres).
- Gera um arquivo JSON com o resultado (`resumos.json` por padrão).
- Se não encontrar `README.md`, registra no JSON a ação `pedir_resumo` com o caminho do README esperado.

## Fluxo de trabalho / metodologia

- O pg é uma aplicação CLI que gera um relatório com o resumo (máximo de 100 caracteres) sobre cada projeto.
- Percorre cada subdiretório direto e coleta os 1200 caracteres iniciais do arquivo `README.md`. Caso não exista,
  o pg retorna o caminho do diretório/README esperado e a mensagem de orientação para criar o `README.md` e rodar novamente.
- O pg envia por stream para a LLM local (Ollama/gemma) os primeiros 1200 caracteres e grava o retorno no arquivo de saída.
- Sistema desenvolvido em Python (3.11+; testado com 3.14) utilizando ambiente virtual. O acesso à LLM é feito por API local.

## Requisitos

- Python 3.11+ (testado com Python 3.14)
- [Ollama](https://ollama.com/) instalado e rodando localmente
- Modelo baixado no Ollama (nesta versão P0 o modelo está fixo no código como `gemma4:e4b`)

## Instalação

Dentro da pasta `P0/`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Como usar

1. Inicie o Ollama e garanta que o modelo está disponível:

```bash
ollama serve
ollama pull gemma4:e4b
```

2. Execute o pg informando o diretório raiz que contém seus projetos:

```bash
python3 src/pg.py /caminho/para/seus/repos --saida resumos.json
```

Exemplo:

```bash
python3 src/pg.py ~/git --saida resumos.json
```

3. Veja o resultado:

```bash
cat resumos.json
```

### Saída (JSON)

Cada item do JSON contém:
- `caminho`: caminho do README (encontrado ou esperado);
- `readme_encontrado`: `true`/`false`;
- `acao`: `resumido`, `pedir_resumo`, `erro_leitura` ou `erro_ollama`;
- `resumo`: texto do resumo (ou `null` quando não há README);
- `tamanho_caracteres`: tamanho do resumo.

## Possíveis problemas

- **`Erro na requisição Ollama` / conexão recusada**: o Ollama não está rodando. Inicie com `ollama serve` e confirme que responde em `http://localhost:11434`.
- **Modelo não encontrado**: nesta versão o modelo está fixo como `gemma4:e4b` em `src/pg.py`. Baixe esse modelo (`ollama pull gemma4:e4b`) ou altere a constante `MODEL` no código.
- **Resumo maior que 100 caracteres ou com formato inesperado**: o limite depende do modelo respeitar o prompt; pode variar.
- **Demora/timeout**: muitos diretórios ou modelo lento. O timeout por requisição é de 120s e a concorrência padrão é 2.
- **Nenhum subdiretório encontrado**: o caminho informado precisa ser um diretório que contenha subpastas (o pg não faz varredura recursiva).
- **README não encontrado**: o item sai com `acao = pedir_resumo`; crie o `README.md` no projeto e rode de novo.
- **`ModuleNotFoundError: aiohttp`**: ative o `.venv` e instale as dependências (`pip install -r requirements.txt`).
- **Arquivo `.env`/`.venv`/saídas geradas**: não devem ser commitados (`.venv/`, `.env`, `resumos.json`, `relatorio.md` já estão no `.gitignore`).

## Limitações conhecidas desta versão (P0)

- URL do Ollama e modelo fixos no código (configuração por `.env`/CLI planejada).
- Saída apenas em JSON (`relatorio.md` em Markdown planejado).
- Sem suíte de testes completa (há teste básico de varredura).
- Percorre apenas subdiretórios diretos (sem recursão).
