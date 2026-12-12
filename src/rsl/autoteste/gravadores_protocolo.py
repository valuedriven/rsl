"""Autoteste dos gravadores sobre os arquivos TOML do protocolo (`arquivos-do-protocolo`).

`strings gerar --gravar` edita o campo `string` de `[protocolo] expressoes`; `termos validar
--gravar` e `termos padronizar --gravar` editam as listas de `[protocolo] controle_terminologico`
e regeneram as strings. Cada caso roda numa cópia temporária da pasta `[protocolo]` e da pasta
`[execucao]`: o projeto nunca é tocado.

Por conferência, dois passos: o caso com a conferência ligada tem de recusar e deixar o arquivo
byte a byte como estava; o mesmo caso com ela desligada tem de gravar. Sem o segundo passo o
caso aprovaria mesmo que a conferência não existisse. As conferências são duas: a releitura do
texto editado contra o dado esperado (`toml_edicao.confere`) e a recusa do arquivo que mudou
depois da leitura (`Contexto._mesmo_texto`, desligada trocando-a por `staticmethod(lambda
lido, corrente: True)`). A troca de `localiza` é feita no módulo `toml_edicao`, não no nome
reexportado pelo pacote: `troca` resolve `localiza` no próprio módulo, e só a troca ali
desloca o trecho.
"""

import contextlib
import copy
import pathlib
import tempfile
import tomllib

from .. import geracao as GE
from .. import arquivos as A
from ..arquivos import toml_edicao as TE
from ..config import Configuracao
from ..contexto import Contexto
from ..saida import Saida
from ..termos import quadro as Q
from ..termos import registro as R
from ..termos import validacao as V
from . import copia_da_entidade

CHAVE_QUADRO, CHAVE_STRINGS = "controle_terminologico", "expressoes"
TERMO = "termo incluido pelo autoteste"


@contextlib.contextmanager
def _trocado(modulo, nome, nova):
    original = getattr(modulo, nome)
    setattr(modulo, nome, nova)
    try:
        yield
    finally:
        setattr(modulo, nome, original)


@contextlib.contextmanager
def _sem(*trocas):
    """Várias trocas de atributo de módulo, desfeitas ao sair: `(módulo, nome, nova)`."""
    with contextlib.ExitStack() as pilha:
        for m, n, nova in trocas:
            pilha.enter_context(_trocado(m, n, nova))
        yield


def _localiza_deslocado(original):
    """`localiza` que devolve o trecho de todo valor deslocado um caractere à frente: o defeito
    de uma varredura que erra o trecho. Só a releitura o pega."""
    def deslocada(texto):
        return {k: (i + 1, f + 1) for k, (i, f) in original(texto).items()}
    return deslocada


def _ctx_temporario(ctx, pasta):
    """Contexto sobre cópias das pastas `[protocolo]` e `[execucao]` em `pasta`."""
    dado = copy.deepcopy(ctx.config.dado)
    copia_da_entidade(dado, "protocolo", pathlib.Path(pasta) / "protocolo")
    copia_da_entidade(dado, "execucao", pathlib.Path(pasta) / "execucao")
    # O caso prova a gravação sobre o instantâneo (`--copia`), não o modo cache.
    dado["temporarios"]["usar_cache"] = False
    return Contexto(Configuracao(dado, ctx.config.arquivo))


def _caminho(ctx, chave):
    return ctx.config.arquivos_do_protocolo()[chave]


def _linhas(d):
    return {f["id"]: copy.deepcopy(f["linhas"]) for f in d["tabelas"]}


def _com_termo_no_quadro(ctx, termo=TERMO):
    """(linhas com `termo` acrescentado à primeira linha do primeiro idioma da primeira faceta,
    faceta, idioma, linha)."""
    d = ctx.protocolo()
    linhas = _linhas(d)
    fid, idioma, c = d["tabelas"][0]["id"], next(iter(d["idiomas"])), Q.LINHAS[0]
    linhas[fid][idioma][c].append(termo)
    return linhas, fid, idioma, c


def _tabelas(ctx):
    return R.sincroniza(ctx.protocolo(), R.le(ctx.texto_validacao, ctx.caminhos_termos))


def _bytes(ctx, *chaves):
    return {c: _caminho(ctx, c).read_bytes() for c in chaves}


def _quieto(funcao):
    saidas = []
    try:
        return funcao(saidas.append), saidas
    except Exception as e:                                          # noqa: BLE001
        return e, saidas


# ------------------------------------------------------------------ strings gerar --gravar
def _strings(ctx, g):
    """`strings gerar --gravar`: troca só o valor da string divergente."""
    with tempfile.TemporaryDirectory() as tmp:
        base = _ctx_temporario(ctx, tmp)
        linhas, fid, idioma, c = _com_termo_no_quadro(base)
        quadro = Q.toml_com(base.arquivos_do_protocolo[CHAVE_QUADRO], base.protocolo(), linhas)
        _caminho(base, CHAVE_QUADRO).write_text(quadro, encoding="utf-8")
        ctx_t = Contexto(base.config)
        d = ctx_t.protocolo()
        antes = _bytes(ctx_t, CHAVE_STRINGS)[CHAVE_STRINGS].decode("utf-8")
        i = next(k for k, s in enumerate(tomllib.loads(antes)["strings"]) if s["faceta"] == fid)
        nova = GE.texto_str(GE.esperada(next(f for f in d["tabelas"] if f["id"] == fid),
                                        d["idiomas"])[0])
        esperado = A.troca(antes, ("strings", i, "string"), A.valor(nova))

        cod, _ = _quieto(lambda s: GE.gera(ctx_t, gravar=True, saida=s))
        depois = _caminho(ctx_t, CHAVE_STRINGS).read_text(encoding="utf-8")
        g.testa("`strings gerar --gravar` troca só o valor da string divergente, byte a byte "
                "no resto", cod == Saida.OK and depois == esperado and depois != antes,
                f"código {cod}")
        g.testa("o arquivo gravado, relido, traz a string esperada na faceta e as demais "
                "intactas",
                tomllib.loads(depois)["strings"][i]["string"] == nova and
                [s for k, s in enumerate(tomllib.loads(depois)["strings"]) if k != i] ==
                [s for k, s in enumerate(tomllib.loads(antes)["strings"]) if k != i])

        # Trecho mal localizado: a releitura recusa e o arquivo fica como estava; sem a
        # releitura, o texto errado é gravado. O arquivo volta ao texto que a execução leu
        # e o contexto é refeito: a recusa deste caso é a do `toml_edicao` sobre o texto
        # editado, não a do arquivo alterado — a conferência do `Contexto` não interfere.
        _caminho(ctx_t, CHAVE_STRINGS).write_text(antes, encoding="utf-8")
        ctx_t = Contexto(base.config)
        desloca = (TE, "localiza", _localiza_deslocado(TE.localiza))
        with _sem(desloca):
            cod, _ = _quieto(lambda s: GE.gera(ctx_t, gravar=True, saida=s))
        intacto = _caminho(ctx_t, CHAVE_STRINGS).read_text(encoding="utf-8") == antes
        g.testa("trecho mal localizado: a gravação é recusada e o arquivo fica intacto",
                cod == Saida.REPROVADO and intacto, f"código {cod}")
        with _sem(desloca, (A, "confere", lambda *_: True)):
            cod, _ = _quieto(lambda s: GE.gera(ctx_t, gravar=True, saida=s))
        gravado = _caminho(ctx_t, CHAVE_STRINGS).read_text(encoding="utf-8")
        g.testa("sem a releitura, o trecho mal localizado é gravado (a releitura é o que "
                "recusa)", gravado != antes and gravado != esperado, f"código {cod}")

        # Arquivo alterado depois da leitura: o arquivo volta ao texto lido e a edição do
        # pesquisador é simulada no destino em memória (design D4). A recusa é a conferência
        # do `Contexto` (`_mesmo_texto`).
        ctx_t = Contexto(base.config)
        _caminho(ctx_t, CHAVE_STRINGS).write_text(antes, encoding="utf-8")
        ctx_t.arquivos_do_protocolo
        mem = ctx_t.com_destino_em_memoria()
        editado = antes + "\n# edição do pesquisador\n"
        mem._destino[("protocolo", "expressoes")] = editado
        cod, _ = _quieto(lambda s: GE.gera(mem, gravar=True, saida=s))
        g.testa("arquivo alterado depois da leitura: a gravação é recusada e a edição fica",
                cod == Saida.REPROVADO and
                mem._destino[("protocolo", "expressoes")] == editado,
                f"código {cod}")
        original_confere = Contexto._mesmo_texto
        Contexto._mesmo_texto = staticmethod(lambda lido, corrente: True)
        try:
            cod, _ = _quieto(lambda s: GE.gera(mem, gravar=True, saida=s))
        finally:
            Contexto._mesmo_texto = staticmethod(original_confere)
        g.testa("sem a conferência do arquivo alterado, a gravação segue sobre a leitura "
                "defasada", cod == Saida.OK and
                mem._destino[("protocolo", "expressoes")] != editado, f"código {cod}")


# -------------------------------------------------------- listas do quadro (termos --gravar)
def _lista_do_quadro(ctx, g):
    """`Q.toml_com`: troca só a lista alterada do quadro."""
    d = ctx.protocolo()
    texto = ctx.arquivos_do_protocolo[CHAVE_QUADRO]
    linhas, fid, idioma, c = _com_termo_no_quadro(ctx)
    i = next(k for k, q in enumerate(tomllib.loads(texto)["quadros"]) if q["faceta"] == fid)
    lista = list(linhas[fid][idioma][c])
    esperado = A.troca(texto, ("quadros", i, c, idioma), A.valor(lista))
    novo = Q.toml_com(texto, d, linhas)
    g.testa("o quadro regravado troca só a lista alterada, byte a byte no resto",
            novo == esperado and novo != texto)
    g.testa("o quadro regravado, relido, traz a lista nova e o resto igual",
            tomllib.loads(novo)["quadros"][i][c][idioma] == lista)
    g.testa("sem alteração no quadro, o texto não muda", Q.toml_com(texto, d, _linhas(d)) == texto)

    desloca = (TE, "localiza", _localiza_deslocado(TE.localiza))
    try:
        with _sem(desloca):
            Q.toml_com(texto, d, linhas)
        g.falha("trecho mal localizado no quadro não foi recusado")
    except ValueError:
        g.ok("trecho mal localizado no quadro é recusado pela releitura")
    try:
        with _sem(desloca, (A, "confere", lambda *_: True)):
            errado = Q.toml_com(texto, d, linhas)
        g.testa("sem a releitura, o quadro mal localizado é devolvido (a releitura é o que "
                "recusa)", errado != esperado)
    except ValueError as e:
        g.falha(f"a recusa do quadro mal localizado não depende da releitura: {e}")


# ---------------------------------------- gravação dos dois arquivos (termos validar|padronizar)
def _grava_quadro(ctx, g):
    """`termos padronizar --gravar` e `termos validar --gravar`: o quadro e as strings se
    gravam juntos; o arquivo que mudou depois da leitura recusa os dois."""
    chamadas = {
        "termos padronizar --gravar": lambda c, d, linhas, tabelas, **_: V._grava_quadro_padronizado(
            c, d, linhas, tabelas, V._excecoes(c))[3],
        "termos validar --gravar": lambda c, d, linhas, tabelas, **k: V.edita_protocolo(
            c, d, tabelas, incluir=[k["incluir"]])[4],
    }
    for nome, chama in chamadas.items():
        with tempfile.TemporaryDirectory() as tmp:
            ctx_t = _ctx_temporario(ctx, tmp)
            d = ctx_t.protocolo()
            linhas, fid, idioma, c = _com_termo_no_quadro(ctx_t)
            tabelas = _tabelas(ctx_t)
            antes = _bytes(ctx_t, CHAVE_QUADRO, CHAVE_STRINGS)
            inclui = {"incluir": (fid, idioma, c, TERMO)}

            recusa = chama(ctx_t, d, linhas, tabelas, **inclui)
            depois = _bytes(ctx_t, CHAVE_QUADRO, CHAVE_STRINGS)
            q = tomllib.loads(depois[CHAVE_QUADRO].decode("utf-8"))
            qa = tomllib.loads(antes[CHAVE_QUADRO].decode("utf-8"))
            i = next(k for k, x in enumerate(q["quadros"]) if x["faceta"] == fid)
            q["quadros"][i][c][idioma].remove(TERMO)
            g.testa(f"{nome}: grava a lista alterada do quadro e regenera a string, e mais "
                    f"nada no quadro", recusa is None and q == qa and
                    depois[CHAVE_QUADRO] != antes[CHAVE_QUADRO] and
                    depois[CHAVE_STRINGS] != antes[CHAVE_STRINGS], f"recusa: {recusa}")

        with tempfile.TemporaryDirectory() as tmp:
            ctx_t = _ctx_temporario(ctx, tmp)
            d = ctx_t.protocolo()
            linhas, fid, idioma, c = _com_termo_no_quadro(ctx_t)
            tabelas = _tabelas(ctx_t)
            inclui = {"incluir": (fid, idioma, c, TERMO)}
            caminho = _caminho(ctx_t, CHAVE_STRINGS)
            caminho.write_text(caminho.read_text(encoding="utf-8") + "\n# edição\n",
                               encoding="utf-8")
            antes = _bytes(ctx_t, CHAVE_QUADRO, CHAVE_STRINGS)
            recusa = chama(ctx_t, d, linhas, tabelas, **inclui)
            g.testa(f"{nome}: arquivo alterado depois da leitura recusa a gravação dos dois "
                    f"arquivos", bool(recusa) and _bytes(ctx_t, CHAVE_QUADRO, CHAVE_STRINGS) == antes,
                    f"recusa: {recusa}")
            original_confere = Contexto._mesmo_texto
            Contexto._mesmo_texto = staticmethod(lambda lido, corrente: True)
            try:
                recusa = chama(ctx_t, d, linhas, tabelas, **inclui)
            finally:
                Contexto._mesmo_texto = staticmethod(original_confere)
            g.testa(f"{nome}: sem a recusa do arquivo alterado, a gravação segue sobre a "
                    f"leitura defasada", not recusa and
                    _bytes(ctx_t, CHAVE_QUADRO, CHAVE_STRINGS) != antes, f"recusa: {recusa}")


def casos(ctx, g):
    _strings(ctx, g)
    _lista_do_quadro(ctx, g)
    _grava_quadro(ctx, g)
