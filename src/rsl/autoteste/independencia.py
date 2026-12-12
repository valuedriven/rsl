"""Garantia por construção da independência do autoteste do estado local do projeto.

A montagem do contexto-base e dos cenários sintéticos (`_executa*`, `_roda_grupo`,
`_contexto_hermetico`, `_cenario_*`) é a única em que `ctx` é a configuração do projeto.
Ali, nenhum módulo de `autoteste/` pode:

- pôr o contexto-base em `--copia` (`copia=True`);
- ler o instantâneo das sementes do projeto (`le_copia` de caminho que deriva de `ctx`);
- montar `caminho("temporarios.…")`/`caminho("saidas.…")` sobre `ctx`/`ctx.config`, nem
  copiar com `copytree` o cache real.

A leitura do registro das execuções do projeto é proibida em **todo** o módulo, e não só na
montagem: `arquivos_das_bases(ctx, …)`, `Registro.le(ctx, …)`/`Registro(ctx, …)`,
`caminho_do_registro(ctx.config, …)`, `arquivo_da_base(ctx.…, "execucoes")` e o acesso a
`["execucoes"]` a partir de `ctx.fonte_bruta(…)` são acusados onde estiverem. A leitura
legítima parte de um contexto de cenário (`cx`) ou da configuração (`cfg`), nunca do `ctx`
herdado da montagem.

Fora da montagem, `ctx.config` é a configuração do processo de grupo, cuja pasta de
temporários é própria e sintética: os casos que provam a leitura de cópia e de cache usam
`cx`/`cfg` e passam (o controle). Por isso a conferência restringe as formas de
`[temporarios]`/`[saidas]` ao escopo em que `ctx` é a configuração do projeto, e não ao texto
do módulo inteiro.

Prova de que reprova: cada forma num módulo sintético é acusada, nomeando o arquivo e a
linha; os controles — a gravação do instantâneo sintético em `cfg`, o cenário em `--copia` e
a leitura de cópia e do registro em `cx` — passam.
"""

import ast
import pathlib
import types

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


def _fonte_bruta_do_projeto(no):
    """A expressão é, ou deriva de, `ctx.fonte_bruta(...)` sobre a configuração do projeto."""
    if isinstance(no, ast.Call):
        if _chamada(no) == "fonte_bruta" and isinstance(no.func, ast.Attribute) \
                and _sobre_ctx(no.func.value):
            return True
        return (isinstance(no.func, (ast.Attribute, ast.Subscript))
                and _fonte_bruta_do_projeto(no.func.value))
    if isinstance(no, (ast.Attribute, ast.Subscript)):
        return _fonte_bruta_do_projeto(no.value)
    if isinstance(no, ast.BoolOp):
        return any(_fonte_bruta_do_projeto(x) for x in no.values)
    if isinstance(no, ast.IfExp):
        return any(_fonte_bruta_do_projeto(x) for x in (no.body, no.orelse))
    return False


def _da_bruta(no, brutas):
    """A expressão deriva de um nome marcado como `ctx.fonte_bruta(...)`."""
    if isinstance(no, ast.Name):
        return no.id in brutas
    if isinstance(no, (ast.Attribute, ast.Subscript)):
        return _da_bruta(no.value, brutas)
    if isinstance(no, ast.Call):
        if _chamada(no) == "fonte_bruta" and isinstance(no.func, ast.Attribute) \
                and _sobre_ctx(no.func.value):
            return True
        return (isinstance(no.func, (ast.Attribute, ast.Subscript))
                and _da_bruta(no.func.value, brutas))
    if isinstance(no, ast.BoolOp):
        return any(_da_bruta(x, brutas) for x in no.values)
    if isinstance(no, ast.IfExp):
        return any(_da_bruta(x, brutas) for x in (no.body, no.orelse))
    return False


def _le_execucoes(no, brutas):
    """O nó lê a chave `execucoes` de uma fonte bruta do projeto: `fonte[...]["execucoes"]`
    ou `fonte...get("execucoes")`."""
    if isinstance(no, ast.Subscript):
        return _constante(no.slice, "execucoes") and _da_bruta(no.value, brutas)
    if isinstance(no, ast.Call) and _chamada(no) == "get" and no.args \
            and _constante(no.args[0], "execucoes"):
        return _da_bruta(no.func.value, brutas)
    return False


def _registro_do_projeto(no):
    """`Registro(ctx, ...)`, `X.Registro(ctx, ...)` ou `Registro.le(ctx, ...)` — a leitura do
    registro parte do `ctx` do projeto, e não de um contexto de cenário (`cx`) nem de `cfg`."""
    if not no.args or not _sobre_ctx(no.args[0]):
        return False
    if _chamada(no) == "Registro":
        return True
    func = no.func
    return (isinstance(func, ast.Attribute) and func.attr == "le"
            and isinstance(func.value, ast.Name) and func.value.id == "Registro")


def _violacoes_da_funcao(funcao, caminho):
    achados = []

    def marca(no, motivo):
        achados.append(f"{caminho}:{no.lineno}: {motivo}")

    montagem = _de_montagem(funcao.name)
    # Nome atribuído a um caminho proibido (`copytree(real, ...)` sobre o cache real) e nome
    # atribuído a uma fonte bruta do projeto (a chave `execucoes` lida dela).
    taint = {}
    brutas = set()
    for no in _nos_proprios(funcao):
        if not isinstance(no, (ast.Assign, ast.AnnAssign)):
            continue
        valor = no.value
        alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
        if montagem:
            chave = _chave_do_caminho(valor)
            if chave:
                marca(valor, f'caminho("{chave}") sobre a configuração do projeto')
                for alvo in alvos:
                    if isinstance(alvo, ast.Name):
                        taint[alvo.id] = chave
        if _fonte_bruta_do_projeto(valor):
            for alvo in alvos:
                if isinstance(alvo, ast.Name):
                    brutas.add(alvo.id)
    for no in _nos_proprios(funcao):
        if isinstance(no, ast.Call):
            nome = _chamada(no)
            chave = _chave_do_caminho(no)
            if montagem and chave:
                marca(no, f'caminho("{chave}") sobre a configuração do projeto')
                continue
            if montagem and funcao.name in BASE \
                    and any(k.arg == "copia" and _verdadeiro(k.value) for k in no.keywords):
                marca(no, MOTIVO_COPIA)
            if montagem and nome == "le_copia" and any(_do_projeto(a, taint) for a in no.args):
                marca(no, MOTIVO_INSTANTANEO)
            if montagem and nome == "copytree":
                origem = no.args[0] if no.args else None
                chave = (taint.get(origem.id) if isinstance(origem, ast.Name)
                         else _chave_do_caminho(origem) if origem is not None else None)
                if chave and chave.startswith("temporarios.execucoes"):
                    marca(no, MOTIVO_CACHE)
            if montagem and nome == "caminho_do_registro" and no.args \
                    and _do_projeto(no.args[0], taint):
                marca(no, MOTIVO_REGISTRO)
            if montagem and nome == "arquivo_da_base" and len(no.args) > 1 \
                    and _constante(no.args[1], "execucoes") and _sobre_ctx(no.func.value):
                marca(no, MOTIVO_REGISTRO)
            # A leitura do registro das execuções do projeto é proibida em todo o módulo, e
            # não só na montagem: um caso fora dela também não pode partir do registro real.
            if nome == "arquivos_das_bases" and no.args \
                    and _do_projeto(no.args[0], taint):
                marca(no, MOTIVO_REGISTRO)
            if _registro_do_projeto(no):
                marca(no, MOTIVO_REGISTRO)
        if _le_execucoes(no, brutas):
            marca(no, MOTIVO_REGISTRO)
    return achados


def _linha(achado):
    return int(achado.split(":")[1])


def violacoes(fonte, caminho):
    """As formas proibidas que o módulo `caminho` (relativo ao pacote) faz, nomeando arquivo e
    linha, ordenadas por linha. As de `caminho(...)`, `copytree` e `le_copia` são da montagem;
    a leitura do registro do projeto é proibida em todo o módulo, e a varredura parte da raiz
    — inclusive o que está fora de função."""
    if not caminho.startswith(PASTA + "/"):
        return []
    arvore = ast.parse(fonte)
    achados = []
    for no in ast.walk(arvore):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
            achados += _violacoes_da_funcao(no, caminho)
    soltos = [s for s in arvore.body
              if not isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    if soltos:
        achados += _violacoes_da_funcao(types.SimpleNamespace(body=soltos, name=""), caminho)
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
    # A leitura do registro do projeto fora da montagem, e pelas formas que a fazem sem
    # `caminho_do_registro`: a varredura parte da raiz e não do nome da função.
    ('def casos(ctx, g):\n'
     '    return arquivos_das_bases(ctx, ctx.protocolo()["bases"])\n', MOTIVO_REGISTRO),
    ('def _cenario_de_registro(ctx, pasta):\n'
     '    return Registro.le(ctx, ctx.protocolo()["bases"])\n', MOTIVO_REGISTRO),
    ('def casos(ctx, g):\n'
     '    return Registro(ctx, ctx.protocolo()["bases"], {})\n', MOTIVO_REGISTRO),
    ('def casos(ctx, g):\n'
     '    bruta = ctx.fonte_bruta("wos", ctx.config.fonte("wos"))\n'
     '    return bruta["arquivos"]["execucoes"]\n', MOTIVO_REGISTRO),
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
    # As leituras legítimas partem de `cx`/`cfg`: passam onde as formas proibidas reprovam.
    ('def casos(ctx, g):\n'
     '    cx = ctx.com_config(ctx.config)\n'
     '    return arquivos_das_bases(cx, cx.protocolo()["bases"])\n'),
    ('def casos(ctx, g):\n'
     '    cx = ctx.com_config(ctx.config)\n'
     '    return Registro(cx, cx.protocolo()["bases"], {})\n'),
    ('def casos(ctx, g):\n'
     '    cx = ctx.com_config(ctx.config)\n'
     '    bruta = cx.fonte_bruta("wos", cx.config.fonte("wos"))\n'
     '    return bruta["arquivos"]["execucoes"]\n'),
    ('def casos(ctx, g):\n'
     '    bruta = ctx.fonte_bruta("wos", ctx.config.fonte("wos"))\n'
     '    return bruta["arquivos"]["sondagens"]\n'),
)


def casos(_ctx, g):
    """O pacote real aprova; cada proibição num módulo sintético reprova, nomeando arquivo e
    linha; os controles passam."""
    arvore = _arvore()
    g.testa("a árvore conferida é a de `src/rsl/autoteste` e tem módulos",
            len(arvore) > 20 and all(c.startswith(PASTA + "/") for c in arvore),
            f"{len(arvore)}")
    real = fora_da_independencia(arvore)
    g.testa("nenhum módulo do autoteste lê o instantâneo, o cache, os metadados ou o "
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
