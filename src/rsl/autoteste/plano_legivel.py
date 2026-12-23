"""Autoteste do plano legível (`plano-legivel`).

`projeto gerar --plano` monta o Markdown do modelo de `[gestao] modelo_plano` e dos arquivos
de `[gestao.plano]`; o ensaio reprova o gerado ausente ou defasado. Por conferência, o caso
com a regra ligada tem de reprovar ou recusar; o mesmo caso com ela desligada tem de passar.
Sem o segundo passo o caso aprovaria mesmo que a conferência não existisse.

Os casos que gravam rodam numa cópia temporária da pasta `[gestao]` e numa pasta de relato
vazia: o projeto nunca é tocado. O modelo é montado em memória a partir das chaves de
`[gestao.plano]`, nunca lido do arquivo do projeto. As chaves vêm de
`config.folhas("gestao.plano")`, sem lista própria.
"""

import contextlib
import copy
import pathlib
import tempfile

from .. import config as C
from .. import plano_legivel as PL
from ..config import Configuracao
from ..contexto import Contexto
from ..erros import ProtocoloInvalido
from ..saida import Saida, em_verboso
from . import acoes_de, copia_da_entidade, entidade_em

MARCA = "alteração do autoteste no plano"
MARCA_FONTE = "mudança da fonte durante a gravação"
MARCA_MODELO = "mudança do modelo durante a gravação"


@contextlib.contextmanager
def _trocado(modulo, nome, nova):
    original = getattr(modulo, nome)
    setattr(modulo, nome, nova)
    try:
        yield
    finally:
        setattr(modulo, nome, original)


def _ctx_temporario(ctx, pasta):
    """Contexto sobre uma cópia da pasta `[gestao]` e sobre uma pasta de relato vazia."""
    pasta = pathlib.Path(pasta)
    dado = copy.deepcopy(ctx.config.dado)
    copia_da_entidade(dado, "gestao", pasta / "gestao")
    entidade_em(dado, "relato", pasta / "relato")
    return Contexto(Configuracao(dado, ctx.config.arquivo))


def _alvo(ctx):
    return ctx.config.caminho(PL.CHAVE)


def _quieto(funcao):
    saidas = []
    return funcao(saidas.append), saidas


def _chaves():
    return tuple(c.rsplit(".", 1)[1] for c in C.folhas("gestao.plano"))


def _modelo(*, cabecalho="# Plano de revisão do ensaio", omitir=(), repetir=(), extras=()):
    """Modelo do plano em memória: texto fixo de ensaio e um marcador por chave de
    `[gestao.plano]`, em linha própria, na ordem do esquema."""
    linhas = [cabecalho, ""] if cabecalho else []
    for chave in _chaves():
        if chave in omitir:
            continue
        linhas += [f"${{{chave}}}", ""]
        if chave in repetir:
            linhas += [f"${{{chave}}}", ""]
    for extra in extras:
        linhas += [extra, ""]
    return "\n".join(linhas).rstrip("\n") + "\n"


def _erro_de_monta(fontes, modelo, **opcoes):
    """A mensagem do ProtocoloInvalido que `monta` levanta; None se não levanta."""
    try:
        PL.monta(fontes, modelo, **opcoes)
    except ProtocoloInvalido as e:
        return str(e)
    return None


# ---------------------------------------------------------------- ordem e conteúdo
def conteudo(ctx, g):
    modelo = _modelo()
    with tempfile.TemporaryDirectory() as tmp:
        fontes = _ctx_temporario(ctx, tmp).arquivos_do_plano
    gerado = PL.monta(fontes, modelo)
    g.testa("o plano legível sai das fontes de `[gestao.plano]` e termina em quebra de linha",
            bool(gerado) and gerado.endswith("\n") and not gerado.endswith("\n\n"))

    # Ordem das seções: cada texto aparece, sem alteração, na ordem dos marcadores do modelo.
    posicoes = [gerado.find(fontes[chave]) for chave in _chaves()]
    g.testa("as seções aparecem na ordem do modelo, com o texto literal de cada arquivo",
            all(p >= 0 for p in posicoes) and posicoes == sorted(posicoes)
            and len(set(posicoes)) == len(posicoes), f"posições {posicoes}")
    invertido = "\n\n".join(f"${{{chave}}}" for chave in reversed(_chaves())) + "\n"
    doc_inv = PL.monta(fontes, invertido)
    pos_inv = [doc_inv.find(fontes[chave]) for chave in reversed(_chaves())]
    g.testa("a ordem do documento é a dos marcadores do modelo",
            pos_inv == sorted(pos_inv) and doc_inv.startswith(fontes[_chaves()[-1]]),
            f"posições {pos_inv}")

    # Nenhum caminho configurado: o documento nomeia as fontes pelo conteúdo.
    caminhos = [ctx.config.valor(f"gestao.plano.{chave}") for chave in _chaves()]
    caminhos += [ctx.config.valor(PL.CHAVE), ctx.config.valor(PL.CHAVE_MODELO)]
    achados = [c for c in caminhos if c in gerado]
    g.testa("o plano legível não contém caminho configurado", not achados, f"{achados}")

    g.testa("a geração é determinística", PL.monta(fontes, modelo) == gerado)


# ------------------------------------------------------------------ ensaio e gravação
def ensaio_e_gravacao(ctx, g):
    modelo = _modelo()
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t = _ctx_temporario(ctx, tmp).com_modelo_plano(modelo)
        alvo = _alvo(ctx_t)

        cod, saida = _quieto(lambda s: PL.gera(ctx_t, gravar=False, saida=s))
        g.testa("ensaio com o arquivo ausente: reprova, diz que não existe e não grava",
                cod == Saida.REPROVADO and not alvo.exists()
                and any("não existe" in x for x in saida), f"código {cod}")

        cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        g.testa("gravação cria `[relato] plano` igual à geração",
                cod == Saida.OK and alvo.read_text(encoding="utf-8") ==
                PL.monta(ctx_t.arquivos_do_plano, modelo), f"código {cod}")

        # Gerado atualizado: ensaio sai OK, não grava, não altera mtime.
        ctx_u = Contexto(ctx_t.config).com_modelo_plano(modelo)
        antes = alvo.read_bytes()
        marca = alvo.stat().st_mtime_ns
        with em_verboso(True):
            cod, saida = _quieto(lambda s: PL.gera(ctx_u, gravar=False, saida=s))
        g.testa("ensaio com o gerado atualizado: sai OK, informa que nada mudaria e não grava",
                cod == Saida.OK and alvo.read_bytes() == antes
                and alvo.stat().st_mtime_ns == marca
                and any("nada mudaria" in x for x in saida), f"código {cod}")

        # Seção alterada: um arquivo de `[gestao.plano]` muda no disco temporário.
        caminho = ctx_u.config.caminho("gestao.plano.riscos")
        caminho.write_text(caminho.read_text(encoding="utf-8") + f"\n{MARCA}\n",
                           encoding="utf-8")
        ctx_d = Contexto(ctx_u.config).com_modelo_plano(modelo)
        cod, saida = _quieto(lambda s: PL.gera(ctx_d, gravar=False, saida=s))
        g.testa("seção alterada: o ensaio reprova, mostra a diferença da seção e não grava",
                cod == Saida.REPROVADO and alvo.read_bytes() == antes
                and any(MARCA in x for x in saida), f"código {cod}")
        cod, _texto_a, acoes_a = acoes_de(lambda: PL.gera(ctx_d, gravar=False))
        g.testa("ensaio com diferença declara executar `projeto gerar --plano --gravar`",
                cod == Saida.REPROVADO and len(acoes_a) == 1
                and acoes_a[0] == "executar `python3 -m rsl projeto gerar --plano --gravar` "
                                   "para gravar o documento gerado", f"{cod} {acoes_a!r}")

        # Modelo que muda entre a leitura e a gravação: a releitura o relê e recusa.
        modelo_outro = _modelo(cabecalho=f"# {MARCA_MODELO}")
        with _trocado(PL, "releitura",
                      lambda c: Contexto(c.config).com_modelo_plano(modelo_outro)):
            cod, _ = _quieto(lambda s: PL.gera(ctx_d, gravar=True, saida=s))
        g.testa("modelo alterado durante a execução: a gravação é recusada e nada se grava",
                cod == Saida.REPROVADO and alvo.read_bytes() == antes, f"código {cod}")
        with _trocado(PL, "releitura",
                      lambda c: Contexto(c.config).com_modelo_plano(modelo_outro)):
            cod, _texto_r, acoes_r = acoes_de(lambda: PL.gera(ctx_d, gravar=True))
        g.testa("gravação recusada pela releitura declara a causa na fonte e a repetição",
                cod == Saida.REPROVADO and len(acoes_r) == 1
                and "corrigir a causa da mudança na fonte de `[gestao.plano]`" in acoes_r[0]
                and "repetir `python3 -m rsl projeto gerar --plano --gravar`" in acoes_r[0],
                f"{cod} {acoes_r!r}")

        cod, _ = _quieto(lambda s: PL.gera(ctx_d, gravar=True, saida=s))
        depois = alvo.read_text(encoding="utf-8")
        g.testa("gravação com a seção alterada: o arquivo traz o texto novo",
                cod == Saida.OK and MARCA in depois, f"código {cod}")

        # Arquivo de `[gestao.plano]` que muda entre a leitura e a gravação.
        base = Contexto(ctx_d.config).com_modelo_plano(modelo)
        mudado = base.com_arquivo_do_plano(
            "riscos", base.arquivos_do_plano["riscos"] + f"\n{MARCA_FONTE}\n")
        alvo.unlink()
        with _trocado(PL, "releitura", lambda c: mudado):
            cod, _ = _quieto(lambda s: PL.gera(base, gravar=True, saida=s))
        g.testa("arquivo de `[gestao.plano]` alterado durante a execução: a gravação é "
                "recusada e nada se grava", cod == Saida.REPROVADO and not alvo.exists(),
                f"código {cod}")
        with _trocado(PL, "releitura", lambda c: c):
            cod, _ = _quieto(lambda s: PL.gera(base, gravar=True, saida=s))
        g.testa("sem a releitura antes de gravar, a gravação segue sobre a leitura defasada",
                cod == Saida.OK and alvo.exists(), f"código {cod}")


# --------------------------------------------------- modelo: texto fixo e completude
def texto_fixo_do_modelo(ctx, g):
    """Mudar o título do plano no modelo muda o gerado, sem edição de código."""
    modelo = _modelo()
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t = _ctx_temporario(ctx, tmp).com_modelo_plano(modelo)
        alvo = _alvo(ctx_t)
        qual = {}
        PL.gera(ctx_t, gravar=True, saida=qual.setdefault)
        antes = alvo.read_text(encoding="utf-8").splitlines()
        novo_titulo = "# Plano de revisão novo do ensaio"
        ctx_n = Contexto(ctx_t.config).com_modelo_plano(_modelo(cabecalho=novo_titulo))
        cod = PL.gera(ctx_n, gravar=True, saida=qual.setdefault)
        depois = alvo.read_text(encoding="utf-8").splitlines()
        g.testa("título novo no modelo: a gravação traz o texto fixo novo do modelo",
                cod == Saida.OK and depois[0] == novo_titulo
                and depois[1:] == antes[1:], f"código {cod}, primeira linha {depois[0]!r}")
        dolar = PL.monta(ctx_t.arquivos_do_plano,
                         _modelo(cabecalho="Cabeçalho com $$ literal"))
        g.testa("`$$` do modelo vira `$` no documento",
                dolar.splitlines()[0] == "Cabeçalho com $ literal",
                dolar.splitlines()[0])


def completude_do_modelo(ctx, g):
    """O modelo traz exatamente um marcador por chave de `[gestao.plano]`; falta, repetição
    e desconhecido reprovam com PROTOCOLO_ILEGIVEL, nomeando a chave e o marcador."""
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t = _ctx_temporario(ctx, tmp)
        fontes = ctx_t.arquivos_do_plano
    modelo = _modelo()
    g.testa("o modelo de ensaio é aceito", PL.monta(fontes, modelo).endswith("\n"))

    # Seção sem marcador: falta `riscos`.
    sem_riscos = _modelo(omitir=("riscos",))
    erro = _erro_de_monta(fontes, sem_riscos)
    g.testa("seção do plano sem marcador: reprova nomeando `[gestao] modelo_plano` e a chave",
            erro is not None and "[gestao] modelo_plano" in erro and "riscos" in erro,
            f"{erro}")
    with tempfile.TemporaryDirectory() as tmp:
        ctx_f = _ctx_temporario(ctx, tmp).com_modelo_plano(sem_riscos)
        alvo = _alvo(ctx_f)
        try:
            PL.gera(ctx_f, gravar=True, saida=lambda s: None)
            levantou = False
        except ProtocoloInvalido:
            levantou = True
        g.testa("seção do plano sem marcador: `projeto gerar --plano --gravar` reprova e nada "
                "é gravado", levantou and not alvo.exists(),
                f"levantou={levantou}, alvo existe={alvo.exists()}")

    # Completude desligada: o mesmo modelo passa, e o documento não traz o texto da seção.
    try:
        sem_conferencia = PL.monta(fontes, sem_riscos, conferir_falta=False, resolver=False)
        passou = fontes["riscos"].rstrip("\n") not in sem_conferencia
    except ProtocoloInvalido:
        passou = False
    g.testa("completude do plano desligada: o caso da seção sem marcador falha (passa sem a "
            "conferência)", passou, "ainda reprovou")

    # Marcador desconhecido: `${orcamento}`.
    desconhecido = _modelo(extras=("${orcamento}",))
    erro = _erro_de_monta(fontes, desconhecido)
    g.testa("marcador desconhecido no plano: reprova nomeando o marcador e as chaves "
            "declaradas",
            erro is not None and "${orcamento}" in erro and "riscos" in erro
            and "introducao" in erro, f"{erro}")

    # Marcador repetido: `${riscos}` duas vezes.
    repetido = _modelo(repetir=("riscos",))
    erro = _erro_de_monta(fontes, repetido)
    g.testa("marcador repetido no plano: reprova nomeando o marcador",
            erro is not None and "${riscos}" in erro and "repetido" in erro, f"{erro}")


# -------------------------------------------------------------------- remissões
def remissoes(ctx, g):
    """A citação de chave de `[gestao.plano]` vira o primeiro título do arquivo no documento
    gerado; a chave de outra seção fica intacta; título com escape `\\.` é resolvido sem
    escape na citação; a fonte continua citando a chave."""
    modelo = _modelo()
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t = _ctx_temporario(ctx, tmp).com_modelo_plano(modelo)
        fontes = ctx_t.arquivos_do_plano
        alvo = _alvo(ctx_t)
        intro = fontes["introducao"] + (
            "\nVer `[gestao.plano] escopo` §2.2 e `[gestao.plano] recursos`.\n")
        ctx_f = ctx_t.com_arquivo_do_plano("introducao", intro)
        qual = {}
        cod = PL.gera(ctx_f, gravar=True, saida=qual.setdefault)
        gerado = alvo.read_text(encoding="utf-8") if alvo.exists() else ""
        g.testa("remissão a seção do plano: a citação vira o título, sem crase, mantendo §2.2",
                cod == Saida.OK and "2. Escopo §2.2" in gerado
                and "`[gestao.plano] escopo`" not in gerado,
                f"código {cod}")
        g.testa("a fonte de `[gestao.plano] introducao` continua citando a chave",
                "`[gestao.plano] escopo`" in ctx_f.arquivos_do_plano["introducao"],
                "fonte perdeu a citação")
        g.testa("remissão a seção com título em escape: a citação sai sem o escape",
                "4. Recursos" in gerado and "`[gestao.plano] recursos`" not in gerado,
                "citação não substituída pelo título sem escape")

        escopo = fontes["escopo"] + "\nCita também `[protocolo] criterios`.\n"
        ctx_p = ctx_t.com_arquivo_do_plano("escopo", escopo)
        doc_p = PL.monta(ctx_p.arquivos_do_plano, modelo)
        g.testa("remissão ao protocolo no plano: a chave fica intacta no gerado",
                "`[protocolo] criterios`" in doc_p, "chave de `[protocolo]` foi alterada")

        sem_resolver = PL.monta(ctx_f.arquivos_do_plano, modelo, resolver=False)
        g.testa("resolução desligada: o caso da remissão a seção do plano falha (a citação "
                "fica como chave)",
                "`[gestao.plano] escopo`" in sem_resolver
                and "2. Escopo §2.2" not in sem_resolver, "remissão resolvida")


# --------------------------------------------------------- o gerado não é fonte
def nao_e_fonte(ctx, g):
    modelo = _modelo()
    with tempfile.TemporaryDirectory() as tmp:
        base = _ctx_temporario(ctx, tmp).com_modelo_plano(modelo)
        fontes = base.arquivos_do_plano
        gerado = PL.monta(fontes, modelo)
        em_dia = base.com_relato_plano(gerado)
        g.testa("o plano gerado atualizado não reprova",
                PL.problema_do_gerado(em_dia) is None)

        # Edição à mão: um trecho corrigido direto no gerado.
        linha = next(x for x in fontes["riscos"].splitlines() if x.strip())
        editado = gerado.replace(linha, linha + " (corrigido à mão)", 1)
        g.testa("a edição à mão altera mesmo o gerado de teste", editado != gerado)
        ctx_e = base.com_relato_plano(editado)
        problema = PL.problema_do_gerado(ctx_e) or ""
        g.testa("edição à mão: `projeto gerar --plano` reprova, nomeando `[relato] plano` e "
                "`projeto gerar --plano --gravar`",
                "[relato] plano" in problema and "projeto gerar --plano --gravar" in problema,
                problema)
        cod, _ = _quieto(lambda s: PL.gera(ctx_e, gravar=False, saida=s))
        g.testa("edição à mão: o ensaio sai REPROVADO e o gerado não é lido com as fontes",
                cod == Saida.REPROVADO and ctx_e.arquivos_do_plano == fontes
                and PL.monta(ctx_e.arquivos_do_plano, modelo) == gerado, f"código {cod}")
        sem = PL.problema_do_gerado(ctx_e, ligada=False)
        g.testa("conferência desligada: a edição à mão passa (o caso falha sem a conferência)",
                sem is None, f"{sem}")

        # Gerado defasado: uma fonte muda e o gerado fica para trás.
        ctx_d = em_dia.com_arquivo_do_plano("riscos", fontes["riscos"] + f"\n{MARCA}\n")
        p_d = PL.problema_do_gerado(ctx_d) or ""
        g.testa("gerado defasado (seção alterada na fonte): reprova, nomeando o comando",
                "projeto gerar --plano --gravar" in p_d, p_d)
        g.testa("conferência desligada: o gerado defasado passa",
                PL.problema_do_gerado(ctx_d, ligada=False) is None)
        p_a = PL.problema_do_gerado(base.com_relato_plano(None)) or ""
        g.testa("gerado ausente: reprova, dizendo que não existe",
                "não existe" in p_a, p_a)
        g.testa("conferência desligada: o gerado ausente passa",
                PL.problema_do_gerado(base.com_relato_plano(None), ligada=False) is None)


def casos(ctx, g):
    conteudo(ctx, g)
    ensaio_e_gravacao(ctx, g)
    texto_fixo_do_modelo(ctx, g)
    completude_do_modelo(ctx, g)
    remissoes(ctx, g)
    nao_e_fonte(ctx, g)
