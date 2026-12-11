"""Autoteste da garantia por construção do domínio do protocolo (decisão 6 do design).

Duas conferências. A primeira percorre `src/rsl/dominio/` e reprova o módulo que importa uma
camada de cima (`adaptadores`, `busca`, `termos`, `avaliacao`, `contexto`, `contrato`,
`__main__`), nomeando o arquivo; a segunda confere que todo elemento de `ELEMENTOS`, depois de
importar `contrato`, pertence a um grupo exibido em `gramatica mostrar`. Ficam fora da segunda
as declarações da forma Markdown retirada (`documento == "protocolo"`), que os leitores TOML
ainda usam como forma e que não são fonte configurável nem contrato.

Prova de que reprovam: um módulo sintético dentro de `dominio/` com o import de uma camada de
cima é acusado, e o mesmo import fora do domínio não entra na conferência; um elemento
sintético com documento fora do contrato, com rótulo ausente dele ou presente só na prosa,
sem a linha do elemento, é acusado, e o mesmo elemento com documento da forma Markdown não é.
"""

import ast
import pathlib
import types

from .. import contrato as CT
from ..dominio import esquema as DE
from .sintaxe import nos

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CAMADAS_DE_CIMA = ("adaptadores", "busca", "termos", "avaliacao", "contexto", "contrato",
                   "__main__")


def _partes_do_modulo(caminho):
    return tuple(pathlib.PurePosixPath(caminho).with_suffix("").parts)


def _alvos(no, partes):
    """Os caminhos absolutos (a partir de `rsl`) que o nó importa, com os relativos
    resolvidos pelas `partes` do módulo que importa, inclusive o nome trazido do pacote."""
    if isinstance(no, ast.Import):
        return [tuple(a.name.split(".")) for a in no.names]
    if not isinstance(no, ast.ImportFrom):
        return []
    base = (("rsl",) + partes[:-no.level]) if no.level else ()
    modulo = tuple(no.module.split(".")) if no.module else ()
    return [base + modulo] + [base + modulo + (a.name,) for a in no.names]


def violacoes(fonte, partes):
    """As camadas de cima que o texto importa, resolvidas: o import absoluto
    (`import rsl.adaptadores...`), o relativo (`from ..adaptadores import x`) e o nome
    trazido do pacote (`from .. import adaptadores`)."""
    achados = set()
    for no in nos(fonte):
        for alvo in _alvos(no, partes):
            if len(alvo) > 1 and alvo[0] == "rsl" and alvo[1] in CAMADAS_DE_CIMA:
                achados.add(".".join(alvo))
    return sorted(achados)


def fora_do_dominio(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. Devolve {caminho: violações} dos
    módulos de `dominio/` que importam uma camada de cima."""
    achados = {}
    for caminho, fonte in modulos.items():
        partes = _partes_do_modulo(caminho)
        if partes[0] != "dominio":
            continue
        encontrados = violacoes(fonte, partes)
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


def _linha_do_elemento(elemento):
    """A primeira linha do elemento no contrato: exigência e rótulo, como
    `contrato._linhas_do_elemento` a monta."""
    return f"  [{elemento.exigencia:<9}] {elemento.rotulo}"


def fora_dos_grupos(contrato, elementos):
    """Os rótulos dos elementos que deviam ter o grupo exibido e não têm: a linha do elemento,
    como o contrato a monta, tem de estar no texto. A forma Markdown retirada
    (`documento == "protocolo"`) fica fora, por não ser contrato."""
    exibidos = (set(DE.DOCUMENTOS) - {DE.PROTOCOLO}) | set(DE.DOC.values())
    return [e.rotulo for e in elementos
            if e.documento != DE.PROTOCOLO
            and (e.documento not in exibidos or _linha_do_elemento(e) not in contrato)]


def casos(_ctx, g):
    arvore = _arvore()
    modulos = {c: f for c, f in arvore.items() if c.startswith("dominio/")}
    g.testa("a árvore do domínio tem módulos conferidos",
            len(modulos) > 5, f"{sorted(modulos)[:3]}")
    real = fora_do_dominio(arvore)
    g.testa("nenhum módulo de `dominio/` importa camada de cima", not real, f"{real}")

    for imp in ("from ..adaptadores import pasta",
                "from ..termos import registro",
                "from ..avaliacao import esquema",
                "from ..busca import composicao",
                "import rsl.contrato",
                "from .. import contexto",
                "import rsl.__main__"):
        sintetico = {**arvore, "dominio/sintetico.py": f"{imp}\n"}
        achado = fora_do_dominio(sintetico)
        g.testa(f"módulo sintético do domínio com `{imp}`: a conferência reprova, "
                "nomeando-o", set(achado) == {"dominio/sintetico.py"}, f"{achado}")
        fora = fora_do_dominio({"autoteste/sintetico.py": f"{imp}\n"})
        g.testa(f"o mesmo `{imp}` fora do domínio não entra na conferência (o controle)",
                not fora, f"{fora}")
    controle = fora_do_dominio({"dominio/x.py": "from ..arquivos import le_toml\n"
                                            "from ..erros import ProtocoloInvalido\n"
                                            "from . import esquema as DE\n"})
    g.testa("import das camadas de baixo não é achado (o controle)", not controle,
            f"{controle}")

    contrato = CT.contrato()
    real = fora_dos_grupos(contrato, DE.ELEMENTOS)
    g.testa("todo elemento registrado, exceto a forma Markdown retirada, tem grupo exibido",
            not real, f"fora: {real[:3]}")
    for caso, elemento in (
            ("documento fora do contrato",
             types.SimpleNamespace(documento="documento inexistente",
                                   rotulo="elemento sintético")),
            ("rótulo ausente do contrato",
             types.SimpleNamespace(documento=DE.FONTE, exigencia="exigido",
                                   rotulo="elemento sintético")),
            ("rótulo só na prosa, sem a linha do elemento",
             types.SimpleNamespace(documento=DE.FONTE, exigencia="exigido",
                                   rotulo="forma"))):
        achado = fora_dos_grupos(contrato, [elemento])
        g.testa(f"elemento sintético com {caso}: a conferência reprova",
                achado == [elemento.rotulo], f"{achado}")
    markdown = types.SimpleNamespace(documento=DE.PROTOCOLO, rotulo="elemento sintético")
    g.testa("elemento da forma Markdown retirada não é acusado (a exceção documentada)",
            not fora_dos_grupos(contrato, [markdown]), "acusado")
