#!/usr/bin/env python3
import argparse
import asyncio
import json
from pathlib import Path
import aiohttp

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "gemma4:e4b"  # ou "gemma3:4b" / "richardyoung/qwen3-8b-abliterated:Q4_K_M"


def listar_alvos_primeiro_nivel(base_dir: Path) -> list[tuple[Path, Path | None]]:
    """
    Percorre apenas os subdiretórios diretos de `base_dir`.
    Retorna pares de (caminho_readme_esperado, caminho_readme_encontrado_ou_none).
    """
    alvos: list[tuple[Path, Path | None]] = []

    for subpasta in sorted(base_dir.iterdir(), key=lambda p: p.name.lower()):
        if not subpasta.is_dir():
            continue

        readme_padrao = subpasta / "README.md"
        readme_encontrado: Path | None = None

        for item in subpasta.iterdir():
            if item.is_file() and item.name.lower() == "readme.md":
                readme_encontrado = item
                break

        alvos.append((readme_padrao, readme_encontrado))

    return alvos


async def processar_subdiretorio(
    session: aiohttp.ClientSession,
    readme_padrao: Path,
    readme_encontrado: Path | None,
    sem: asyncio.Semaphore,
) -> dict[str, object]:
    caminho_str = str(readme_encontrado or readme_padrao)

    # Caso não exista README.md nesse subdiretório direto:
    # retorna direto para o JSON o caminho e o pedido para fazer o resumo
    if readme_encontrado is None:
        return {
            "caminho": caminho_str,
            "readme_encontrado": False,
            "acao": "pedir_resumo",
            "prompt_resumo": (
                f"README.md não encontrado em '{readme_padrao.parent}'. "
                f"Faça o resumo deste projeto/diretório e salve em '{caminho_str}'."
            ),
            "resumo": None,
            "tamanho_caracteres": 0,
        }

    async with sem:
        try:
            trecho = readme_encontrado.read_text(encoding="utf-8", errors="replace")[:1200]
        except OSError as e:
            return {
                "caminho": caminho_str,
                "readme_encontrado": True,
                "acao": "erro_leitura",
                "prompt_resumo": None,
                "resumo": f"[Erro ao ler arquivo: {e}]",
                "tamanho_caracteres": 0,
            }

        payload = {
            "model": MODEL,
            "stream": True,
            "messages": [
                {
                    "role": "system",
                    "content": "Resuma o texto em no máximo 100 caracteres, em português, direto ao ponto, sem aspas.",
                },
                {
                    "role": "user",
                    "content": trecho,
                },
            ],
        }

        partes: list[str] = []
        timeout = aiohttp.ClientTimeout(total=120)

        try:
            async with session.post(OLLAMA_URL, json=payload, timeout=timeout) as resp:
                resp.raise_for_status()
                async for raw_line in resp.content:
                    linha = raw_line.decode("utf-8", errors="replace").strip()
                    if not linha:
                        continue
                    dado = json.loads(linha)
                    token = dado.get("message", {}).get("content", "")
                    if token:
                        partes.append(token)
        except Exception as e:
            return {
                "caminho": caminho_str,
                "readme_encontrado": True,
                "acao": "erro_ollama",
                "prompt_resumo": None,
                "resumo": f"[Erro na requisição Ollama: {e}]",
                "tamanho_caracteres": 0,
            }

        resumo = "".join(partes).strip()
        return {
            "caminho": caminho_str,
            "readme_encontrado": True,
            "acao": "resumido",
            "prompt_resumo": None,
            "resumo": resumo,
            "tamanho_caracteres": len(resumo),
        }


async def main() -> None:
    parser = argparse.ArgumentParser(
        description="Varre subdiretórios diretos de um caminho e resume README.md via Ollama."
    )
    parser.add_argument(
        "diretorio",
        type=Path,
        help="Diretório raiz cujos subdiretórios diretos serão verificados (ex.: /home/adalberto/git)",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=Path("resumos.json"),
        help="Arquivo JSON de saída (padrão: resumos.json)",
    )
    args = parser.parse_args()

    base_dir = args.diretorio.expanduser().resolve()
    if not base_dir.exists() or not base_dir.is_dir():
        raise SystemExit(f"Diretório inválido: {base_dir}")

    alvos = listar_alvos_primeiro_nivel(base_dir)
    if not alvos:
        print(f"Nenhum subdiretório encontrado em {base_dir}")
        return

    sem = asyncio.Semaphore(2)
    resultados: list[dict[str, object]] = []

    async with aiohttp.ClientSession() as session:
        tarefas = [
            processar_subdiretorio(session, padrao, encontrado, sem)
            for padrao, encontrado in alvos
        ]
        for coro in asyncio.as_completed(tarefas):
            item = await coro
            resultados.append(item)
            print(f"[{item['caminho']}] -> {item['acao']}")

    resultados.sort(key=lambda r: str(r["caminho"]).lower())
    args.saida.write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"\nJSON salvo em: {args.saida.resolve()}")


if __name__ == "__main__":
    asyncio.run(main())
