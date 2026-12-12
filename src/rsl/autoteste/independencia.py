"""Garantia por construção da independência do autoteste do estado local do projeto.

A montagem do contexto-base e dos cenários sintéticos (`_executa*`, `_roda_grupo`,
`_contexto_hermetico`, `_cenario_*`) é a única em que `ctx` é a configuração do projeto.
Ali, nenhum módulo de `autoteste/` pode:

- pôr o contexto-base em `--copia` (`copia=True`);
- ler o instantâneo das sementes do projeto (`le_copia` de caminho que deriva de `ctx`);
- montar `caminho("temporarios.…")`/`caminho("saidas.…")` sobre `ctx`/`ctx.config`, nem
  copiar com `copytree` o cache real;
- ler o registro das execuções do projeto (`caminho_do_registro`/`arquivo_da_base(...,
  "execucoes")` sobre `ctx`).

Fora da montagem, `ctx.config` é a configuração do processo de grupo, cuja pasta de
temporários é própria e sintética: os casos que provam a leitura de cópia e de cache usam
`cx`/`cfg` e passam (o controle). Por isso a conferência restringe as formas ao escopo em
que `ctx` é a configuração do projeto, e não ao texto do módulo inteiro.

Prova de que reprova: cada forma num módulo sintético de montagem é acusada, nomeando o
arquivo e a linha; os controles — a gravação do instantâneo sintético em `cfg`, o cenário em
`--copia` e a leitura de cópia em `cx` — passam.
"""

import ast
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PASTA = "autoteste"

# O contexto-base: `ctx` é a configuração do projeto.
BASE = ("_executa", "_executa_hermetico", "_contexto_hermetico", "_roda_grupo")
# Os construtores de cenário: recebem o contexto-base e criam a cópia do caso.
CENARIO = ("_cenario_de_registro", "_cenario_de_registro_em_memoria", "_cenario_sintetico",
           "_com_registro_do_projeto", "_cenario_com_registro_real", "_cenario_com_cache_real")

CHAVES = ("temporarios", "saidas")
MOTIVO_COPIA = "contexto-base em `--copia`"
MOTIVO_INSTANTANEO = "leitura do instantâneo real"
MOTIVO_CACHE = "cópia do cache real"
MOTIVO_REGISTRO = "leitura do registro das execuções do projeto"


def _de_montagem(nome):
    return nome in BASE or nome in CENARIO or nome.startswith("_cenario_")


def _nome(no):
    """O nome pontuado de uma expressão (`ctx.config`); None quando não é nome nem atributo."""
    partes = []
    while isinstance(no, ast.Attribute):
        partes.append(no.attr)
        no = no.value
    if isinstance(no, ast.Name):
        partes.append(no.id)
        return ".".join(reversed(partes))
    return None


def _sobre_ctx(no):
    """A expressão é `ctx` ou um atributo de `ctx` (a configuração do projeto)."""
    nome = _nome(no)
    return nome == "ctx" or (nome or "").startswith("ctx.")


def _constante(no, valor=None):
    return isinstance(no, ast.Constant) and (valor is None or no.value == valor)


def _chamada(no):
    if isinstance(no, ast.Call):
        if isinstance(no.func, ast.Name):
            return no.func.id
        if isinstance(no.func, ast.Attribute):
            return no.func.attr
    return None


def _chave_do_caminho(no):
    """A chave de `[temporarios]`/`[saidas]` de um `caminho("…")` sobre `ctx`; None nos demais."""
    if not isinstance(no, ast.Call) or _chamada(no) != "caminho" or not no.args:
        return None
    arg = no.args[0]
    if not (_constante(arg) and isinstance(arg.value, str)):
        return None
    chave = arg.value
    return chave if chave.split(".")[0] in CHAVES and _sobre_ctx(no.func.value) else None


def _verdadeiro(no):
    return isinstance(no, ast.Constant) and no.value is True


def _do_projeto(no, taint):
    """A expressão é a configuração do projeto (`ctx` ou atributo dela) ou deriva de um nome
    marcado com um caminho dela. `cx`/`cfg` — a configuração do cenário ou do processo — não
    é do projeto e passa."""
    if _sobre_ctx(no) or _chave_do_caminho(no):
        return True
    if isinstance(no, ast.Name):
        return no.id in taint
    if isinstance(no, ast.Attribute):
        return _do_projeto(no.value, taint)
    if isinstance(no, (ast.BinOp, ast.Subscript, ast.Compare, ast.IfExp)):
        return any(_do_projeto(filho, taint) for filho in ast.iter_child_nodes(no))
    return False


def _nos_proprios(funcao):
    """Os nós do corpo da função, sem descer às funções aninhadas (cada uma é conferida por
    si, quando for de montagem)."""
    pilha = list(funcao.body)
    while pilha:
        no = pilha.pop()
        yield no
        for filho in ast.iter_child_nodes(no):
            if isinstance(filho, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda,
                                  ast.ClassDef)):
                continue
            pilha.append(filho)


def _violacoes_da_funcao(funcao, caminho):
    achados = []

    def marca(no, motivo):
        achados.append(f"{caminho}:{no.lineno}: {motivo}")

    base = funcao.name in BASE
    # Nome atribuído a um caminho proibido: `copytree(real, ...)` sobre o cache real.
    taint = {}
    for no in _nos_proprios(funcao):
        valor = no.value if isinstance(no, (ast.Assign, ast.AnnAssign)) else None
        chave = _chave_do_caminho(valor) if valor is not None else None
        if not chave:
            continue
        marca(valor, f'caminho("{chave}") sobre a configuração do projeto')
        alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
        for alvo in alvos:
            if isinstance(alvo, ast.Name):
                taint[alvo.id] = chave
    for no in _nos_proprios(funcao):
        if not isinstance(no, ast.Call):
            continue
        nome = _chamada(no)
        chave = _chave_do_caminho(no)
        if chave:
            marca(no, f'caminho("{chave}") sobre a configuração do projeto')
            continue
        if base and any(k.arg == "copia" and _verdadeiro(k.value) for k in no.keywords):
            marca(no, MOTIVO_COPIA)
        if nome == "le_copia" and any(_do_projeto(a, taint) for a in no.args):
            marca(no, MOTIVO_INSTANTANEO)
        if nome == "copytree":
            origem = no.args[0] if no.args else None
            chave = (taint.get(origem.id) if isinstance(origem, ast.Name)
                     else _chave_do_caminho(origem) if origem is not None else None)
            if chave and chave.startswith("temporarios.execucoes"):
                marca(no, MOTIVO_CACHE)
        if nome == "caminho_do_registro" and no.args \
                and _do_projeto(no.args[0], taint):
            marca(no, MOTIVO_REGISTRO)
        if nome == "arquivo_da_base" and len(no.args) > 1 \
                and _constante(no.args[1], "execucoes") and _sobre_ctx(no.func.value):
            marca(no, MOTIVO_REGISTRO)
    return achados


def _linha(achado):
    return int(achado.split(":")[1])


def violacoes(fonte, caminho):
    """As formas proibidas da montagem que o módulo `caminho` (relativo ao pacote) faz,
    nomeando arquivo e linha, ordenadas por linha."""
    if not caminho.startswith(PASTA + "/"):
        return []
    achados = []
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)) and _de_montagem(no.name):
            achados += _violacoes_da_funcao(no, caminho)
    return sorted(set(achados), key=lambda x: (_linha(x), x))


def fora_da_independencia(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. {caminho: violações} dos que reprovam."""
    achados = {}
    for caminho, fonte in modulos.items():
        encontrados = violacoes(fonte, caminho)
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted((RAIZ / PASTA).rglob("*.py"))}


SINTETICO = "autoteste/sintetico.py"

PROIBICOES = (
    ('def _contexto_hermetico(ctx, pasta):\n'
     '    return ctx.com_config(ctx.config)._copia(copia=True)\n', MOTIVO_COPIA),
    ('def _cenario_de_registro(ctx, pasta):\n'
     '    return ZP.le_copia(ctx.config.caminho("temporarios.zotero"))\n', MOTIVO_INSTANTANEO),
    ('def _cenario_de_registro(ctx, pasta):\n'
     '    return ctx.config.caminho("temporarios.zotero")\n',
     'caminho("temporarios.zotero") sobre a configuração do projeto'),
    ('def _cenario_sintetico(ctx, pasta):\n'
     '    return ctx.config.caminho("saidas.pasta")\n',
     'caminho("saidas.pasta") sobre a configuração do projeto'),
    ('def _cenario_com_cache_real(ctx, pasta):\n'
     '    real = ctx.config.caminho("temporarios.execucoes")\n'
     '    return shutil.copytree(real, pasta)\n', MOTIVO_CACHE),
    ('def _com_registro_do_projeto(ctx, cx):\n'
     '    return caminho_do_registro(ctx.config, "wos").read_text()\n', MOTIVO_REGISTRO),
)

CONTROLES = (
    ('def _contexto_hermetico(ctx, pasta):\n'
     '    cfg = ctx.com_config(ctx.config)\n'
     '    return cfg.caminho("temporarios.zotero")\n'),
    ('def _contexto_copia(ctx, cfg):\n'
     '    return ctx.com_config(cfg)._copia(copia=True)\n'),
    ('def _cenario_de_registro(ctx, pasta):\n'
     '    return cx.config.caminho("temporarios.execucoes")\n'),
    ('def _cenario_de_registro(ctx, pasta):\n'
     '    return ZP.le_copia(cx.config.caminho("temporarios.zotero"))\n'),
    ('def _com_registro_do_projeto(ctx, cx):\n'
     '    return caminho_do_registro(cx.config, "wos").read_text()\n'),
    ('def sementes(ctx):\n'
     '    return le_copia(caminho)\n'),
    ('def casos(ctx, g):\n'
     '    g.testa("x", ctx.config.caminho("temporarios.zotero").exists())\n'),
)


def casos(_ctx, g):
    """O pacote real aprova; cada proibição num módulo sintético de montagem reprova,
    nomeando arquivo e linha; os controles passam."""
    arvore = _arvore()
    g.testa("a árvore conferida é a de `src/rsl/autoteste` e tem módulos",
            len(arvore) > 20 and all(c.startswith(PASTA + "/") for c in arvore),
            f"{len(arvore)}")
    real = fora_da_independencia(arvore)
    g.testa("nenhuma montagem do autoteste lê o instantâneo, o cache, os metadados ou o "
            "registro das execuções do projeto", not real, f"{real}")
    for fonte, esperado in PROIBICOES:
        achado = fora_da_independencia({SINTETICO: fonte})
        violacoes_do_modulo = achado.get(SINTETICO) or []
        g.testa(f"módulo sintético com `{fonte.splitlines()[1].strip()}`: a conferência "
                f"reprova, nomeando a linha",
                any(esperado in x for x in violacoes_do_modulo)
                and all(x.startswith(SINTETICO + ":") for x in violacoes_do_modulo),
                f"{violacoes_do_modulo}")
    for fonte in CONTROLES:
        achado = fora_da_independencia({SINTETICO: fonte})
        g.testa(f"controle `{fonte.splitlines()[1].strip()}` passa", not achado, f"{achado}")
