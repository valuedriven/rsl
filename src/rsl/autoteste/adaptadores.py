"""Autoteste da garantia por construção da interface do pacote de adaptadores.

Só `rsl/adaptadores/` e `rsl/autoteste/` importam os submódulos do pacote
(`rsl.adaptadores.pasta`, `...composicao`, ...): de fora, vale só a interface
(`from ..adaptadores import da_base, le_exportacao, ...`). A conferência percorre a árvore do
pacote, resolve os imports relativos e reprova o import de submódulo fora das duas pastas,
nomeando o arquivo; a exceção do autoteste existe por causa das demonstrações `_desligada`,
que trocam nomes dos módulos internos. Prova de que reprova: um módulo sintético com o import,
injetado no conjunto conferido, é acusado; sem ele, e com o mesmo import dentro de
`autoteste/`, não é.
"""

import ast
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# Os submódulos saem da própria pasta: um módulo novo passa a ser conferido sem lista à parte.
SUBMODULOS = tuple(sorted(p.stem for p in (RAIZ / "adaptadores").glob("*.py")
                          if p.stem != "__init__"))


def _importados(fonte, partes):
    """[(caminho, nomes)] dos imports do texto, com os relativos resolvidos pelas `partes` do
    módulo que importa (o nome do módulo incluído). `nomes` é None em `import a.b`."""
    saida, arvore = [], ast.parse(fonte)
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            saida += [(tuple(a.name.split(".")), None) for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            base = partes[:-no.level] if no.level else ()
            caminho = base + (tuple(no.module.split(".")) if no.module else ())
            saida.append((caminho, [a.name for a in no.names]))
    return saida


def violacoes(fonte, partes):
    """Os imports de submódulo de `adaptadores` que o texto faz, resolvidos: o próprio caminho
    (`rsl.adaptadores.pasta`, `from rsl.adaptadores.pasta import x`) ou o nome importado do
    pacote (`from rsl.adaptadores import pasta`)."""
    achados = set()
    for caminho, nomes in _importados(fonte, partes):
        if "adaptadores" not in caminho:
            continue
        depois = caminho[caminho.index("adaptadores") + 1:]
        if depois:
            achados.add(".".join(caminho))
        for nome in nomes or ():
            if nome.split(".")[0] in SUBMODULOS:
                achados.add(".".join(caminho + (nome,)))
    return sorted(achados)


def fora_das_pastas(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. Devolve {caminho: violações} dos que
    estão fora de `adaptadores/` e de `autoteste/` e importam um submódulo do pacote."""
    achados = {}
    for caminho, fonte in modulos.items():
        partes = tuple(pathlib.PurePosixPath(caminho).with_suffix("").parts)
        if partes[0] in ("adaptadores", "autoteste"):
            continue
        encontrados = violacoes(fonte, partes)
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


def casos(_ctx, g):
    """O pacote real aprova; o módulo sintético fora das pastas reprova; o mesmo import em
    `autoteste/` é permitido."""
    arvore = _arvore()
    init = (RAIZ / "adaptadores" / "__init__.py").read_text(encoding="utf-8")
    g.testa("a árvore do pacote tem módulos conferidos, e o pacote importa os seus submódulos",
            len(arvore) > 50 and SUBMODULOS
            and violacoes(init, ("adaptadores", "__init__")), f"{SUBMODULOS}")
    real = fora_das_pastas(arvore)
    g.testa("nenhum módulo fora de `adaptadores/` e de `autoteste/` importa submódulo do "
            "pacote", not real, f"{real}")
    for imp in ("from rsl.adaptadores import pasta",
                "from rsl.adaptadores import derivado as D",
                "import rsl.adaptadores.pasta",
                "from rsl.adaptadores.composicao import Composicao",
                "from rsl.adaptadores.pasta import le_fonte"):
        sintetico = {**arvore, "sintetico.py": f"{imp}\n"}
        achado = fora_das_pastas(sintetico)
        g.testa(f"módulo sintético com `{imp}` fora das pastas: a conferência reprova, "
                "nomeando-o", set(achado) == {"sintetico.py"}, f"{achado}")
        dentro = fora_das_pastas({"autoteste/sintetico.py": f"{imp}\n"})
        g.testa(f"o mesmo `{imp}` em `autoteste/` é permitido (o controle)",
                not dentro, f"{dentro}")
    for fonte, rotulo in (
            ("from ..adaptadores import pasta\n", "relativo"),
            ("from .adaptadores import inicio\n", "relativo de rsl"),
            ("from ..adaptadores.procedimento import gera\n", "relativo")):
        achado = fora_das_pastas({"busca/x.py": fonte})
        g.testa(f"import {rotulo} de submódulo (`{fonte.strip()}`) é acusado",
                set(achado) == {"busca/x.py"}, f"{achado}")
    controle = fora_das_pastas({
        "sintetico.py": "from rsl.adaptadores import da_base, le_exportacao\n",
        "busca/x.py": "from ..adaptadores import da_base, le_exportacao\n"})
    g.testa("import da interface (nomes do pacote) não é achado (o controle)",
            not controle, f"{controle}")
