"""Autoteste da garantia do ponto único de acesso aos caches locais de `[temporarios]`.

Fora de `cache.py` (e de `autoteste/`), nenhum módulo monta o caminho do instantâneo das
sementes (`temporarios.zotero`), da cópia de cada execução (`temporarios.execucoes`) ou das
respostas de metadados (`temporarios.metadados`): o caminho sai do `cache.py`, que o resolve
de `[temporarios]`, e a leitura e a gravação ficam nos módulos de integração.

Igual garantia para a leitura da cópia de execução: só o ponto único a lê. Chamar
`registros_da_consulta` fora do `_coleta` de `busca/registro.py`, ou `le_exportacao` sobre o
caminho do cache (`exige_exportacao`, `cache.caminho_da_execucao`, `c["exportacao"]`,
`c.get("exportacao")`) fora de `registros_da_consulta`, é leitura fora do ponto único.
Ler exportação submetida (arquivo informado pelo pesquisador) não é leitura de cópia.

Prova de que reprova: cada forma num módulo sintético é acusada, nomeando o arquivo e a
linha; o mesmo texto em `cache.py` e em `autoteste/` é permitido (o controle), a chamada às
funções do `cache.py` não é achado, e a leitura no lugar do ponto único também não.
"""

import ast
import pathlib

from .sintaxe import nos

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DONO = "cache.py"
PASTA = "autoteste"
CHAVES = ("temporarios.zotero", "temporarios.execucoes", "temporarios.metadados")
MOTIVO = "caminho de `[temporarios]` fora do `cache.py`"


def violacoes(fonte, caminho):
    """Os acessos aos caminhos dos caches que o texto do módulo `caminho` (relativo ao
    pacote) faz, nomeando arquivo e linha. O `cache.py` e `autoteste/` não têm proibição."""
    if caminho == DONO or caminho.startswith(PASTA + "/"):
        return []
    achados = set()
    for no in nos(fonte):
        if isinstance(no, ast.Constant) and isinstance(no.value, str) \
                and no.value in CHAVES:
            achados.add(f"{caminho}:{no.lineno}: {MOTIVO}: `{no.value}`")
    return sorted(achados, key=lambda x: (int(x.split(":")[1]), x))


def fora_do_cache(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. {caminho: violações} dos que reprovam."""
    achados = {}
    for caminho, fonte in modulos.items():
        encontrados = violacoes(fonte, caminho)
        if encontrados:
            achados[caminho] = encontrados
    return achados


MOTIVO_LEITURA = "leitura de cópia de execução fora do ponto único"
PONTO_UNICO = "busca/registro.py"


def _nome_do_chamado(no):
    """O nome do chamado de `no`: o `Name` direto ou o atributo final de um `Attribute`."""
    if isinstance(no.func, ast.Name):
        return no.func.id
    if isinstance(no.func, ast.Attribute):
        return no.func.attr
    return ""


def _e_caminho_da_copia(arg):
    """`True` quando o argumento nomeia o caminho do cache da cópia de execução:
    `exige_exportacao(...)`, `cache.caminho_da_execucao(...)`, `c["exportacao"]` ou
    `c.get("exportacao")`."""
    if isinstance(arg, ast.Call) and _nome_do_chamado(arg) in ("exige_exportacao",
                                                               "caminho_da_execucao"):
        return True
    if isinstance(arg, ast.Subscript) and isinstance(arg.slice, ast.Constant):
        return arg.slice.value == "exportacao"
    if isinstance(arg, ast.Call) and _nome_do_chamado(arg) == "get" and arg.args:
        chave = arg.args[0]
        return isinstance(chave, ast.Constant) and chave.value == "exportacao"
    return False


def _leituras_da_copia(fonte, caminho):
    """As `(linha, detalhe)` das leituras de cópia de execução fora do ponto único.

    Vale só para cópia de execução: `registros_da_consulta` fora do `_coleta` de
    `busca/registro.py`, e `le_exportacao` sobre o caminho do cache fora de
    `registros_da_consulta`. O detalhe nomeia a função chamada e onde ela seria o ponto
    único. Exportação submetida (argumento sem o caminho do cache) não é leitura de cópia."""
    achados = []

    def percorre(no, envolvente):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
            envolvente = no.name
        for filho in ast.iter_child_nodes(no):
            if isinstance(filho, ast.Call):
                nome = _nome_do_chamado(filho)
                argumento = filho.args[0] if filho.args else None
                if nome == "registros_da_consulta":
                    if not (envolvente == "_coleta" and caminho == PONTO_UNICO):
                        achados.append((filho.lineno, f"`registros_da_consulta` chamada "
                                                       f"fora do `_coleta` do ponto único"))
                elif (nome == "le_exportacao" and argumento is not None
                        and _e_caminho_da_copia(argumento)
                        and not (envolvente == "registros_da_consulta"
                                 and caminho == PONTO_UNICO)):
                    achados.append((filho.lineno, "`le_exportacao` sobre o caminho do cache "
                                                  "chamada fora de `registros_da_consulta`"))
            percorre(filho, envolvente)

    for no in ast.parse(fonte).body:
        percorre(no, None)
    return sorted(set(achados))


def fora_do_ponto_unico(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. {caminho: violações} das leituras de
    cópia de execução fora do ponto único, nos módulos fora de `cache.py` e de `autoteste/`."""
    achados = {}
    for caminho, fonte in modulos.items():
        if caminho == DONO or caminho.startswith(PASTA + "/"):
            continue
        encontrados = [f"{caminho}:{linha}: {MOTIVO_LEITURA}: {detalhe}"
                       for linha, detalhe in _leituras_da_copia(fonte, caminho)]
        if encontrados:
            achados[caminho] = encontrados
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


SINTETICO = "sintetico.py"

PROIBICOES = (
    ('cfg.caminho("temporarios.zotero")\n', "temporarios.zotero"),
    ('cfg.valor("temporarios.execucoes")\n', "temporarios.execucoes"),
    ('ctx.config.caminho("temporarios.metadados")\n', "temporarios.metadados"),
    ('destino = cfg.caminho("temporarios.execucoes") / sigla / f"{ident}.ris"\n',
     "temporarios.execucoes"),
)

CONTROLES = (
    'cache.caminho_das_sementes(cfg)\n',
    'cache.caminho_da_execucao(cfg, sigla, ident)\n',
    'cache.pasta_dos_metadados(cfg)\n',
    'cache.caminho_da_resposta(cfg, "openalex", doi)\n',
    'cache.modo(cfg)\n',
    'cfg.caminho("temporarios.pasta")\n',
    'cfg.caminho("temporarios.restauracao")\n',
)

LEITURA_SINTETICA = "busca/x.py"

LEITURAS_PROIBIDAS = (
    ("regs = registros_da_consulta(c)\n", "registros_da_consulta"),
    ("def fora(d):\n    regs = registros_da_consulta(d)\n", "registros_da_consulta"),
    ("regs = le_exportacao(d['exportacao'])\n", "le_exportacao"),
    ("regs = le_exportacao(c.get('exportacao'))\n", "le_exportacao"),
    ("regs = le_exportacao(cache.caminho_da_execucao(cfg, sigla, ident))\n",
     "le_exportacao"),
    ("def fora(d):\n    regs = le_exportacao(exige_exportacao(d), memo=memo)\n",
     "le_exportacao"),
)

# No lugar do ponto único (função certa em `busca/registro.py`) a leitura é permitida, e a
# exportação submetida (argumento sem o caminho do cache) não é leitura de cópia.
LEITURAS_PERMITIDAS = (
    ("def _coleta(b, consultas, saida=print, retirados=None, memo=None):\n"
     "    regs = registros_da_consulta(c, memo=memo)\n", PONTO_UNICO,
     "registros_da_consulta"),
    ("def registros_da_consulta(c, memo=None):\n"
     "    return le_exportacao(exige_exportacao(c), memo=memo)\n", PONTO_UNICO,
     "le_exportacao"),
    ("regs = le_exportacao(arq)\n", LEITURA_SINTETICA, "le_exportacao"),
)


def casos(_ctx, g):
    """O pacote real aprova; cada proibição num módulo sintético reprova, nomeando arquivo e
    linha; o mesmo texto em `cache.py` e em `autoteste/` e a chamada ao `cache.py` passam."""
    arvore = _arvore()
    g.testa("o ponto único `cache.py` existe na árvore conferida e a árvore tem módulos",
            DONO in arvore and len(arvore) > 50, f"{len(arvore)}")
    real = fora_do_cache(arvore)
    g.testa("nenhum módulo fora de `cache.py` monta o caminho de `[temporarios] zotero`, "
            "`[temporarios] execucoes` ou `[temporarios] metadados`", not real, f"{real}")
    for fonte, chave in PROIBICOES:
        achado = fora_do_cache({SINTETICO: fonte})
        violacoes_do_modulo = achado.get(SINTETICO) or []
        g.testa(f"módulo sintético com `{fonte.strip()}`: a conferência reprova, nomeando "
                f"o arquivo e a linha de `{chave}`",
                len(violacoes_do_modulo) == 1
                and violacoes_do_modulo[0].startswith(SINTETICO + ":")
                and violacoes_do_modulo[0].split(":")[1].isdigit()
                and f"`{chave}`" in violacoes_do_modulo[0],
                f"{violacoes_do_modulo}")
        dentro = fora_do_cache({DONO: fonte, "autoteste/sintetico.py": fonte})
        g.testa(f"o mesmo `{fonte.strip()}` no `cache.py` e em `autoteste/` é permitido "
                f"(o controle)", not dentro, f"{dentro}")
    for fonte in CONTROLES:
        achado = fora_do_cache({SINTETICO: fonte})
        g.testa(f"controle `{fonte.strip()}` passa", not achado, f"{achado}")
    real_leitura = fora_do_ponto_unico(arvore)
    g.testa("nenhum módulo fora do ponto único lê cópia de execução (`registros_da_consulta` "
            "e `le_exportacao` sobre o caminho do cache), com arquivo e linha",
            not real_leitura, f"{real_leitura}")
    for fonte, nome in LEITURAS_PROIBIDAS:
        achado = fora_do_ponto_unico({LEITURA_SINTETICA: fonte})
        violacoes_do_modulo = achado.get(LEITURA_SINTETICA) or []
        g.testa(f"módulo sintético com `{fonte.strip()}`: a leitura fora do ponto único "
                f"reprova, nomeando arquivo, linha e `{nome}`",
                len(violacoes_do_modulo) == 1
                and violacoes_do_modulo[0].startswith(LEITURA_SINTETICA + ":")
                and violacoes_do_modulo[0].split(":")[1].isdigit()
                and MOTIVO_LEITURA in violacoes_do_modulo[0]
                and f"`{nome}`" in violacoes_do_modulo[0],
                f"{violacoes_do_modulo}")
    for fonte, caminho, nome in LEITURAS_PERMITIDAS:
        achado = fora_do_ponto_unico({caminho: fonte})
        g.testa(f"controle `{fonte.strip()}` passa", not achado, f"{achado}")
