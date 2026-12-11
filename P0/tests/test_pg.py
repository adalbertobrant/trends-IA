# Testes do fluxo do pg sem chamar Ollama real. (F-001, F-002)
import sys
import tempfile
import types
import unittest
from pathlib import Path
import importlib.util

# Stub de aiohttp para importar pg.py sem a dependência instalada.
sys.modules.setdefault("aiohttp", types.SimpleNamespace(ClientSession=object, ClientTimeout=lambda **k: None))

# Carrega P0/src/pg.py pelo caminho (o diretório src não é um pacote).
PG_PATH = Path(__file__).resolve().parents[1] / "src" / "pg.py"
spec = importlib.util.spec_from_file_location("pg", PG_PATH)
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)


class TestListarAlvos(unittest.TestCase):
    def test_lista_apenas_subdiretorios_diretos_e_detecta_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "proj_a").mkdir()
            (base / "proj_a" / "README.md").write_text("Projeto A", encoding="utf-8")
            (base / "proj_b").mkdir()  # sem README
            (base / "arquivo.txt").write_text("ignorar", encoding="utf-8")
            (base / "proj_a" / "aninhado").mkdir()
            (base / "proj_a" / "aninhado" / "README.md").write_text("x", encoding="utf-8")

            alvos = pg.listar_alvos_primeiro_nivel(base)

            nomes = [p.parent.name for p, _ in alvos]
            self.assertEqual(nomes, ["proj_a", "proj_b"])
            self.assertIsNotNone(alvos[0][1])
            self.assertEqual(alvos[0][1].name, "README.md")
            self.assertIsNone(alvos[1][1])


if __name__ == "__main__":
    unittest.main()
