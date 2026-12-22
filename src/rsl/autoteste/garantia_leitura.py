"""Garantia por construção da `Leitura` (D3): execuções só por ela, e com o relato.

`coleta`, `identifica`, `registros_da_expressao`, `mais_recentes`, `selecao_do_corpus` e
`carrega_consultas` não são interface do registro: nenhum módulo fora de `busca/registro.py`
os importa, nem direto nem pelo módulo. O único caminho para os registros de uma execução é a
`Leitura`, e todo módulo que a constrói (`registro.leitura`/`registro.corpus`) relata as suas
`defasagens`. O relato por comando é provado pelos casos que desligam `RELATA_DEFASAGENS`.

Prova de que reprova: um módulo sintético em `busca/` que importa `coleta` (direto ou pelo
módulo) é acusado, e uma leitura sem relato também; o dono (`busca/registro.py`), a importação
de um nome público e a leitura que relata passam (o controle).
"""

import ast
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
REGISTRO = "busca/registro.py"
INTERNOS = ("coleta", "_coleta", "identifica", "_identifica", "registros_da_expressao",
            "mais_recentes", "selecao_do_corpus", "_selecao_do_corpus",
            "carrega_consultas")
RELATOS = ("relata_defasagens", "relata_corpus")


def _pacote(caminho):
    """O nome absoluto do pacote que contém o módulo do `caminho`."""
    return ["rsl", *pathlib.PurePosixPath(caminho).parent.parts]


def _internos_importados(arvore, caminho):
    """Nomes internos do registro importados pelo módulo, direto ou pelo módulo."""
    pacote = _pacote(caminho)
    importados, modulo_registro = [], set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            modulo_registro |= {a.asname or a.name for a in no.names
                                if a.name == "rsl.busca.registro"}
        elif isinstance(no, ast.ImportFrom):
            base = pacote[:len(pacote) - (no.level - 1)] if no.level else []
            modulo = ".".join(base + ([no.module] if no.module else []))
            if modulo == "rsl.busca.registro":
                importados += [a.name for a in no.names]
            elif modulo == "rsl.busca":
                modulo_registro |= {a.asname or a.name for a in no.names
                                    if a.name == "registro"}
    for no in ast.walk(arvore):
        if (isinstance(no, ast.Attribute) and isinstance(no.value, ast.Name)
                and no.value.id in modulo_registro and no.attr in INTERNOS):
            importados.append(no.attr)
    return [n for n in importados if n in INTERNOS]


def _consome_leitura(arvore):
    """O módulo constrói uma `Leitura`: chama `registro.leitura(` ou `registro.corpus(`."""
    for no in ast.walk(arvore):
        if (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
                and no.func.attr in ("leitura", "corpus")
                and isinstance(no.func.value, ast.Attribute)
                and no.func.value.attr == "registro"):
            return True
    return False


def _relata(arvore):
    """O módulo relata as defasagens: `.relata(` ou um dos relatos do registro."""
    for no in ast.walk(arvore):
        if not isinstance(no, ast.Call):
            continue
        if isinstance(no.func, ast.Attribute) and no.func.attr == "relata":
            return True
        if isinstance(no.func, ast.Name) and no.func.id in RELATOS:
            return True
    return False


def violacoes(fonte, caminho):
    """Os motivos da violação da garantia; vazio quando o módulo a respeita."""
    if caminho == REGISTRO:
        return []
    arvore = ast.parse(fonte)
    achados = [f"importa `{n}` de busca/registro.py"
               for n in _internos_importados(arvore, caminho)]
    if _consome_leitura(arvore) and not _relata(arvore):
        achados.append("consome execuções sem relatar as defasagens")
    return achados


def fora_da_garantia(modulos):
    """{caminho: [violações]} dos módulos que violam a garantia."""
    achados = {}
    for caminho, fonte in modulos.items():
        encontrados = violacoes(fonte, caminho)
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


DIRETOS = (
    "from .registro import coleta\n",
    "from .registro import _coleta\n",
    "from ..busca.registro import identifica\n",
    "from rsl.busca.registro import carrega_consultas\n",
    "from ..busca.registro import registros_da_expressao\n",
)
PELO_MODULO = (
    "from . import registro\nregistro.coleta([])\n",
    "from ..busca import registro as R\nR.mais_recentes([], 'expressao')\n",
)
SINTETICO = "busca/sintetico.py"


def casos(_ctx, g):
    """O pacote real aprova; cada import de interno em `busca/` reprova; dono, nome público e
    leitura com relato passam; a leitura sem relato reprova."""
    real = fora_da_garantia(_arvore())
    g.testa("`busca/registro.py` existe na árvore conferida", REGISTRO in _arvore(),
            "árvore de src/rsl")
    g.testa("nenhum módulo fora de `busca/registro.py` importa os internos, e toda leitura "
            "relata as defasagens", not real, f"{real}")
    for fonte in DIRETOS:
        achado = violacoes(fonte, SINTETICO)
        g.testa(f"módulo sintético em `busca/` com `{fonte.strip()}`: a conferência reprova, "
                "nomeando o import",
                any("busca/registro.py" in x for x in achado), f"{achado}")
    for fonte in PELO_MODULO:
        achado = violacoes(fonte, SINTETICO)
        g.testa(f"módulo sintético em `busca/` com `{fonte.splitlines()[1]}`: a conferência "
                "reprova pelo uso do interno",
                any("busca/registro.py" in x for x in achado), f"{achado}")
    g.testa("o dono (`busca/registro.py`) pode usar os internos (o controle)",
            not violacoes("from . import registro\nregistro.coleta([])\n", REGISTRO))
    g.testa("importar nome público do registro é permitido (o controle)",
            not violacoes("from .registro import Leitura, versao_ativa\n"
                          "Leitura(None, [], [], [])\n", SINTETICO))
    g.testa("leitura que relata as defasagens passa (o controle)",
            not violacoes("def f(b):\n    b.registro.corpus().relata()\n", SINTETICO))
    sem_relato = violacoes("def f(b):\n    return b.registro.corpus()\n", SINTETICO)
    g.testa("leitura sem relato reprova, nomeando o módulo",
            "consome execuções sem relatar as defasagens" in sem_relato, f"{sem_relato}")
