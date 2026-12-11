"""Autoteste da direção das dependências entre `termos` e `coerencia`.

`termos/*` nunca importa `rsl.coerencia`, nem no topo nem dentro de função. A direção contrária
(`coerencia` importando `termos`) é permitida e é como `coerencia` chama as regras do QT.

Prova de que reprova: um módulo sintético em `termos/` com cada forma de import de `coerencia`,
injetado no conjunto conferido, é acusado; o mesmo texto em `coerencia.py` e em outro módulo
fora de `termos/` é permitido (o controle), e `coerencia` importando `termos` não é achado.
"""

import ast
import pathlib

from .sintaxe import nos

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PACOTE = "rsl"
PROIBIDO = "importa rsl.coerencia"


def _importados(fonte, caminho):
    """Nomes absolutos dos módulos importados por `fonte`, inclusive `rsl.<pkg> import x`
    (que importa `rsl.<pkg>.x` se for módulo)."""
    pacote = [PACOTE, *pathlib.PurePosixPath(caminho).parent.parts]
    achados = []
    for no in nos(fonte):
        if isinstance(no, ast.Import):
            achados += [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            base = pacote[:len(pacote) - (no.level - 1)] if no.level else []
            modulo = ".".join(base + ([no.module] if no.module else []))
            achados.append(modulo)
            achados += [f"{modulo}.{a.name}" for a in no.names]
    return achados


def violacoes(fonte, caminho):
    if not caminho.startswith("termos/"):
        return []
    alvo = f"{PACOTE}.coerencia"
    return [PROIBIDO] if any(m == alvo or m.startswith(alvo + ".")
                             for m in _importados(fonte, caminho)) else []


def fora_da_direcao(modulos):
    achados = {}
    for caminho, fonte in modulos.items():
        encontrados = violacoes(fonte, caminho)
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


PROIBICOES = (
    "from .. import coerencia\n",
    "from ..coerencia import Resultado\n",
    "from rsl.coerencia import problemas_sincronia\n",
    "from rsl import coerencia\n",
    "import rsl.coerencia\n",
    "def f():\n    from ..coerencia import mesma_forma\n",
)


def casos(_ctx, g):
    """O pacote real aprova; cada forma de import reprova em `termos/`; o mesmo texto fora de
    `termos/` e `coerencia` importando `termos` passam."""
    arvore = _arvore()
    g.testa("`coerencia.py` e módulos de `termos/` existem na árvore conferida",
            "coerencia.py" in arvore and any(c.startswith("termos/") for c in arvore),
            f"{len(arvore)}")
    real = fora_da_direcao(arvore)
    g.testa("nenhum módulo de `termos/` importa `rsl.coerencia`", not real, f"{real}")
    for fonte in PROIBICOES:
        achado = fora_da_direcao({**arvore, "termos/sintetico.py": fonte})
        g.testa(f"módulo sintético em `termos/` com `{fonte.strip()}`: a conferência reprova, "
                "nomeando-o", achado.get("termos/sintetico.py") == [PROIBIDO], f"{achado}")
        fora = fora_da_direcao({"coerencia.py": fonte.replace("..coerencia", ".coerencia")
                                .replace("from .. import", "from . import"),
                                "sintetico.py": fonte})
        g.testa(f"o mesmo `{fonte.strip()}` fora de `termos/` é permitido (o controle)",
                not fora, f"{fora}")
    controle = fora_da_direcao({
        "coerencia.py": ("from .termos import decisao, registro\n"
                         "from .termos.quadro import mesma_forma\n"
                         "from rsl.termos import consistencia\n"),
        "termos/sintetico.py": ("from . import quadro\nfrom .. import achados\n"
                                "from ..termos.registro import x\n")})
    g.testa("`coerencia` importando `termos`, e `termos` importando irmãos e outros módulos, "
            "não são achado (o controle)", not controle, f"{controle}")
