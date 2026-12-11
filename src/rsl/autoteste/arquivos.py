"""Autoteste da garantia por construção do pacote de arquivos.

Fora de `rsl/arquivos/` e de `rsl/autoteste/`, nenhum módulo grava arquivo nem lê TOML: a
conferência reprova `import tomllib`, `import tempfile`, `os.replace`/`os.rename`,
`write_text`, `write_bytes` e `open(..., "w"|"a")`, nomeando o arquivo. Fora de `config.py`
e do autoteste, reprova também o import de `RAIZ`: a raiz vem da `Configuracao`.

Prova de que reprova: um módulo sintético com cada proibição, injetado no conjunto conferido,
é acusado; o mesmo texto em `arquivos/`, `autoteste/` e o import de `RAIZ` em `config.py` são
permitidos (o controle).
"""

import ast
import pathlib

from .sintaxe import nos

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# Pastas que podem gravar e ler TOML; `autoteste/` fica de fora por causa das demonstrações
# que trocam nomes dos módulos internos do pacote.
COM_ARQUIVOS = ("arquivos", "autoteste")

# Import de módulo proibido fora do pacote.
MODULOS = ("tomllib", "tempfile")
# Nomes de `os` que gravam arquivo fora do pacote.
OS_DE_GRAVACAO = ("replace", "rename")


def _importados(fonte, partes):
    """[(caminho, nomes)] dos imports do texto, com os relativos resolvidos pelas `partes` do
    módulo que importa (o nome do módulo incluído). `nomes` é None em `import a.b`."""
    saida = []
    for no in nos(fonte):
        if isinstance(no, ast.Import):
            saida += [(tuple(a.name.split(".")), None) for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            base = partes[:-no.level] if no.level else ()
            caminho = base + (tuple(no.module.split(".")) if no.module else ())
            saida.append((caminho, [a.name for a in no.names]))
    return saida


def _modo_de_abertura(no, posicao):
    """O modo literal de `open(...)`/`Path.open(...)`, quando é constante de texto."""
    modo = no.args[posicao] if len(no.args) > posicao else next(
        (k.value for k in no.keywords if k.arg == "mode"), None)
    if isinstance(modo, ast.Constant) and isinstance(modo.value, str):
        return modo.value
    return None


def violacoes(fonte, caminho):
    """As proibições do cabeçalho deste módulo que o texto do módulo `caminho` (relativo ao pacote) faz,
    ordenadas. `arquivos/` e `autoteste/` não têm proibição; o import de `RAIZ` é permitido
    em `config.py`."""
    partes = tuple(pathlib.PurePosixPath(caminho).with_suffix("").parts)
    if partes and partes[0] in COM_ARQUIVOS:
        return []
    achados = set()
    for caminho_imp, nomes in _importados(fonte, partes):
        if caminho_imp and caminho_imp[0] in MODULOS:
            achados.add(caminho_imp[0])
        for nome in nomes or ():
            if nome.split(".")[0] in MODULOS:
                achados.add(nome.split(".")[0])
        if caminho_imp == ("os",):
            achados.update(f"os.{n}" for n in (nomes or ()) if n in OS_DE_GRAVACAO)
        if partes != ("config",) and caminho_imp and caminho_imp[-1] == "config" \
                and "RAIZ" in (nomes or ()):
            achados.add("RAIZ")
    for no in nos(fonte):
        if isinstance(no, ast.Attribute):
            if isinstance(no.value, ast.Name) and no.value.id == "os" \
                    and no.attr in OS_DE_GRAVACAO:
                achados.add(f"os.{no.attr}")
            if no.attr in ("write_text", "write_bytes"):
                achados.add(no.attr)
        elif isinstance(no, ast.Call):
            alvo = no.func
            if isinstance(alvo, ast.Name) and alvo.id == "open" or \
                    isinstance(alvo, ast.Attribute) and alvo.attr == "open":
                modo = _modo_de_abertura(no, 1 if isinstance(alvo, ast.Name) else 0)
                if modo and modo[0] in ("w", "a"):
                    achados.add(f'open(..., "{modo}")')
    return sorted(achados)


def fora_do_pacote(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. Devolve {caminho: violações} dos que
    não podem gravar, ler TOML ou importar `RAIZ`."""
    achados = {}
    for caminho, fonte in modulos.items():
        encontrados = violacoes(fonte, caminho)
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


def casos(_ctx, g):
    """O pacote real aprova; cada proibição num módulo sintético reprova; o mesmo texto nas
    pastas permitidas, e o `RAIZ` em `config.py`, passam."""
    arvore = _arvore()
    g.testa("a árvore do pacote tem módulos conferidos e o pacote de arquivos existe",
            len(arvore) > 50 and any(c.startswith("arquivos/") for c in arvore),
            f"{len(arvore)}")
    real = fora_do_pacote(arvore)
    g.testa("nenhum módulo fora de `arquivos/` e de `autoteste/` grava arquivo, lê TOML "
            "direto ou importa `RAIZ` fora de `config.py`", not real, f"{real}")
    proibicoes = (
        ("import tomllib", "tomllib"),
        ("from tomllib import loads", "tomllib"),
        ("import tempfile", "tempfile"),
        ("from tempfile import TemporaryDirectory", "tempfile"),
        ("import os\nos.replace('a', 'b')\n", "os.replace"),
        ("from os import replace", "os.replace"),
        ("import os\nos.rename('a', 'b')\n", "os.rename"),
        ('pathlib.Path("x").write_text("y")\n', "write_text"),
        ('pathlib.Path("x").write_bytes(b"y")\n', "write_bytes"),
        ('open("x", "w")\n', 'open(..., "w")'),
        ('open("x", mode="a")\n', 'open(..., "a")'),
        ('pathlib.Path("x").open("wb")\n', 'open(..., "wb")'),
    )
    for fonte, esperado in proibicoes:
        sintetico = {**arvore, "sintetico.py": fonte}
        achado = fora_do_pacote(sintetico)
        g.testa(f"módulo sintético fora do pacote com `{fonte.strip()}`: a conferência "
                f"reprova, nomeando-o", achado.get("sintetico.py") == [esperado], f"{achado}")
        dentro = fora_do_pacote({"arquivos/sintetico.py": fonte})
        g.testa(f"o mesmo `{fonte.strip()}` em `arquivos/` é permitido (o controle)",
                not dentro, f"{dentro}")
    for fonte in ("from ..config import RAIZ\n", "from rsl.config import RAIZ\n",
                  "from .config import RAIZ\n"):
        sintetico = fora_do_pacote({"sintetico.py": fonte})
        g.testa(f"módulo sintético com `{fonte.strip()}`: a conferência reprova, nomeando-o",
                sintetico.get("sintetico.py") == ["RAIZ"], f"{sintetico}")
        permitido = fora_do_pacote({"config.py": fonte})
        g.testa(f"o mesmo `{fonte.strip()}` em `config.py` é permitido (o controle)",
                not permitido, f"{permitido}")
    controle = fora_do_pacote({
        "sintetico.py": "from rsl.arquivos import grava, le_toml\n",
        "autoteste/sintetico.py": "import tomllib\nimport tempfile\n",
        "busca/sintetico.py": 'pathlib.Path("x").open("r")\n'})
    g.testa("o import do pacote de arquivos, a gravação no autoteste e a abertura para leitura "
            "não são achado (o controle)", not controle, f"{controle}")
