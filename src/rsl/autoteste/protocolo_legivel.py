"""Autoteste do protocolo de busca legível (`protocolo-legivel`).

`protocolo gerar` monta o Markdown só dos arquivos de `[protocolo]`; `documentos validar`
reprova o gerado que difere da geração. Por conferência, dois passos: o caso com a conferência
ligada tem de reprovar ou recusar; o mesmo caso com ela desligada tem de passar. Sem o segundo
passo o caso aprovaria mesmo que a conferência não existisse.

Os casos que gravam rodam numa cópia temporária da pasta `[protocolo]` e numa pasta de relato
vazia: o projeto nunca é tocado. A cópia de um arquivo do protocolo sai do dado lido
(`tomllib`) do arquivo em uso e é escrita por `toml_texto`, nunca de literal do texto vigente.
"""

import contextlib
import copy
import pathlib
import tempfile
import tomllib

from .. import coerencia as CO
from ..dominio import SECOES_LEGIVEIS
from ..dominio.criterios import T_C_CRITERIOS
from ..dominio.esquema import CHAVES_PROTOCOLO
from ..dominio.fontes import T_F_BASES
from ..dominio.procedimentos import T_P_PROCEDIMENTOS
from ..dominio.questoes import T_Q_FACETAS
from .. import protocolo_legivel as PL
from .. import arquivos as A
from ..config import Configuracao
from ..contexto import Contexto
from ..saida import Saida
from . import copia_da_entidade, entidade_em

CHAVE = "criterios"
MARCA = "critério alterado pelo autoteste"


@contextlib.contextmanager
def _trocado(modulo, nome, nova):
    original = getattr(modulo, nome)
    setattr(modulo, nome, nova)
    try:
        yield
    finally:
        setattr(modulo, nome, original)


def _ctx_temporario(ctx, pasta):
    """Contexto sobre uma cópia da pasta `[protocolo]` e sobre uma pasta de relato vazia."""
    pasta = pathlib.Path(pasta)
    dado = copy.deepcopy(ctx.config.dado)
    copia_da_entidade(dado, "protocolo", pasta / "protocolo")
    entidade_em(dado, "relato", pasta / "relato")
    return Contexto(Configuracao(dado, ctx.config.arquivo))


def _alvo(ctx):
    return ctx.config.caminho(PL.CHAVE)


def _com_criterio_alterado(ctx):
    """O contexto com o texto do primeiro critério alterado no arquivo `[protocolo] criterios`
    (em memória) e o id do critério."""
    dado = tomllib.loads(ctx.arquivos_do_protocolo[CHAVE])
    dado["criterios"][0]["criterio"] += f" {MARCA}"
    return ctx.com_arquivo(CHAVE, A.documento(dado)), dado["criterios"][0]["id"]


def _valores(dado):
    """Todo texto de um dado lido, folha a folha (lista e tabela inclusive)."""
    if isinstance(dado, str):
        yield dado
    elif isinstance(dado, dict):
        for v in dado.values():
            yield from _valores(v)
    elif isinstance(dado, list):
        for v in dado:
            yield from _valores(v)


# ---------------------------------------------------------------- ordem e conteúdo
def conteudo(ctx, g):
    textos = ctx.arquivos_do_protocolo
    gerado = PL.monta(textos)
    linhas = gerado.splitlines()
    g.testa("o protocolo legível sai dos dez arquivos e termina em quebra de linha",
            bool(gerado) and gerado.endswith("\n") and not gerado.endswith("\n\n"))

    dados = PL.dados_do_protocolo(textos)
    posicoes, achado = [], True
    for nivel, titulo, chave, _ in SECOES_LEGIVEIS:
        cabecalho = f"{'#' * nivel} {titulo}"
        i = next((k for k, x in enumerate(linhas) if x == cabecalho), None)
        if i is None:
            if titulo in PL.OPCIONAIS and not PL.CORPO[titulo](dados[chave]):
                continue
            achado = False
            g.falha(f"seção ausente do protocolo legível: {cabecalho!r}")
            continue
        posicoes.append(i)
    g.testa("as seções aparecem na ordem de `SECOES_LEGIVEIS`, com o nível declarado",
            achado and posicoes == sorted(posicoes) and len(set(posicoes)) == len(posicoes))

    # Cada texto dos arquivos que o documento monta está no documento (a tabela escapa a
    # barra e junta as quebras). As chaves vêm de `SECOES_LEGIVEIS`, a mesma declaração que
    # dirige `monta`: `geral` e `analise` não têm seção no legível (entram na change 32), e
    # o caso passa a cobri-las quando ganharem seção, sem mudar aqui.
    corpo = " ".join(gerado.split())
    rendidas = {chave for _, _, chave, _ in SECOES_LEGIVEIS if chave}
    faltam = [v for c in rendidas for v in _valores(dados[c])
              if " ".join(v.split()).replace("|", "\\|") not in corpo]
    g.testa("todo texto dos arquivos que o protocolo legível monta está no documento",
            not faltam, f"ausentes: {[x[:40] for x in faltam[:5]]}")

    # Uma linha de tabela por item de cada tabela do protocolo.
    contagens = {
        T_Q_FACETAS.exibicao: (len(dados["questoes"]["facetas"]), "| FCT"),
        T_C_CRITERIOS.exibicao: (len(dados["criterios"]["criterios"]), "| CE"),
        T_F_BASES.exibicao: (len(dados["fontes"]["bases"]), "| BD"),
        T_P_PROCEDIMENTOS.exibicao: (len(dados["procedimentos"]["procedimentos"]), "| P"),
    }
    for nome, (esperado, prefixo) in contagens.items():
        lidas = _linhas_da_tabela(linhas, nome, prefixo)
        g.testa(f"a tabela {nome!r} tem uma linha por item dos arquivos", lidas == esperado,
                f"{lidas} linhas, esperado {esperado}")

    # Nenhum caminho configurado: o documento nomeia chaves.
    caminhos = [ctx.config.valor(f"protocolo.{c}") for c in CHAVES_PROTOCOLO]
    caminhos.append(ctx.config.valor(PL.CHAVE))
    achados = [c for c in caminhos if c in gerado]
    g.testa("o protocolo legível não contém caminho configurado", not achados, f"{achados}")

    # Determinismo: duas gerações iguais.
    g.testa("a geração é determinística", PL.monta(textos) == gerado)


def _linhas_da_tabela(linhas, titulo, prefixo):
    """Quantas linhas de dado, começadas por `prefixo`, a tabela sob o título tem."""
    inicio = next(k for k, x in enumerate(linhas) if x.endswith(f" {titulo}")
                  and x.startswith("#"))
    n = 0
    for x in linhas[inicio + 1:]:
        if x.startswith("#"):
            break
        if x.startswith(prefixo):
            n += 1
    return n


# ------------------------------------------------------------------ ensaio e gravação
def _quieto(funcao):
    saidas = []
    return funcao(saidas.append), saidas


def ensaio_e_gravacao(ctx, g):
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t = _ctx_temporario(ctx, tmp)
        alvo = _alvo(ctx_t)
        cod, saida = _quieto(lambda s: PL.gera(ctx_t, gravar=False, saida=s))
        g.testa("ensaio com o arquivo ausente: reprova, diz que não existe e não grava",
                cod == Saida.REPROVADO and not alvo.exists() and
                any("não existe" in x for x in saida), f"código {cod}")

        cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        g.testa("gravação cria o arquivo de `[relato] protocolo`, igual à geração",
                cod == Saida.OK and alvo.read_text(encoding="utf-8") ==
                PL.monta(ctx_t.arquivos_do_protocolo), f"código {cod}")
        g.testa("a gravação não deixa temporário ao lado",
                [x.name for x in alvo.parent.iterdir()] == [alvo.name])

        ctx_t = Contexto(ctx_t.config)
        antes = alvo.read_bytes()
        marca = alvo.stat().st_mtime_ns
        cod, saida = _quieto(lambda s: PL.gera(ctx_t, gravar=False, saida=s))
        g.testa("ensaio com o gerado atualizado: sai OK, informa que nada mudaria e não grava",
                cod == Saida.OK and alvo.read_bytes() == antes and
                alvo.stat().st_mtime_ns == marca and any("nada mudaria" in x for x in saida),
                f"código {cod}")

        # Um critério muda no arquivo: só o trecho dele difere do gerado anterior.
        caminho = ctx_t.config.arquivos_do_protocolo()[CHAVE]
        dado = tomllib.loads(caminho.read_text(encoding="utf-8"))
        dado["criterios"][0]["criterio"] += f" {MARCA}"
        caminho.write_text(A.documento(dado), encoding="utf-8")
        ctx_t = Contexto(ctx_t.config)
        cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=False, saida=s))
        g.testa("ensaio com o critério alterado: reprova e não grava",
                cod == Saida.REPROVADO and alvo.read_bytes() == antes, f"código {cod}")
        cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        depois = alvo.read_text(encoding="utf-8")
        velhas, novas = antes.decode("utf-8").splitlines(), depois.splitlines()
        diferem = [x for x in novas if x not in velhas]
        g.testa("gravação com o critério alterado: o arquivo traz o critério novo e só a "
                "linha dele difere",
                cod == Saida.OK and len(velhas) == len(novas) and len(diferem) == 1 and
                MARCA in diferem[0], f"código {cod}, {len(diferem)} linha(s) diferentes")

        # Arquivo de `[protocolo]` que muda entre a leitura e a gravação.
        outro = copy.deepcopy(dado)
        outro["criterios"][0]["criterio"] += " mudou durante a execução"
        mudado = ctx_t.com_arquivo(CHAVE, A.documento(outro))
        antes = alvo.read_bytes()
        caminho.write_text(A.documento(dado), encoding="utf-8")
        ctx_t = Contexto(ctx_t.config)
        alvo.unlink()
        with _trocado(PL, "releitura", lambda c: mudado):
            cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        g.testa("arquivo de `[protocolo]` alterado durante a execução: a gravação é recusada e "
                "nada se grava", cod == Saida.REPROVADO and not alvo.exists(), f"código {cod}")
        with _trocado(PL, "releitura", lambda c: c):
            cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        g.testa("sem a releitura antes de gravar, a gravação segue sobre a leitura defasada",
                cod == Saida.OK and alvo.exists(), f"código {cod}")


# --------------------------------------------------------- o gerado não é fonte
def nao_e_fonte(ctx, g):
    gerado = PL.monta(ctx.arquivos_do_protocolo)
    em_dia = ctx.com_relato(gerado)
    g.testa("o gerado atualizado não reprova",
            CO.problemas_protocolo_legivel(em_dia) == [])

    # Edição à mão: um termo corrigido direto no gerado.
    editado = gerado.replace("Domínio educacional", "Domínio educacional (corrigido à mão)", 1)
    g.testa("a edição à mão altera mesmo o gerado de teste", editado != gerado)
    ctx_e = ctx.com_relato(editado)
    problemas = CO.problemas_protocolo_legivel(ctx_e)
    texto = " ".join(problemas)
    g.testa("edição à mão: `documentos validar` reprova, nomeando `[relato] protocolo` e "
            "`protocolo gerar --gravar`",
            len(problemas) == 1 and "[relato] protocolo" in texto
            and "protocolo gerar --gravar" in texto and problemas[0].codigo == Saida.REPROVADO,
            texto)
    g.testa("edição à mão: a leitura do protocolo não vê a correção",
            ctx_e.protocolo() == ctx.protocolo())
    g.testa("edição à mão: o problema entra na conferência do projeto, com orientação",
            any("[relato] protocolo" in x for x in CO.conferir(ctx_e)))
    sem = CO.problemas_protocolo_legivel(ctx_e, ligada=False)
    g.testa("conferência desligada: a edição à mão passa (o caso falha sem a conferência)",
            sem == [], f"{sem}")

    # Gerado defasado: um arquivo de [protocolo] muda e o gerado fica para trás.
    ctx_d, ident = _com_criterio_alterado(ctx.com_relato(gerado))
    problemas = CO.problemas_protocolo_legivel(ctx_d)
    g.testa("gerado defasado (critério alterado no arquivo): reprova, nomeando o comando",
            len(problemas) == 1 and "protocolo gerar --gravar" in problemas[0],
            f"{ident}: {problemas}")
    g.testa("conferência desligada: o gerado defasado passa",
            CO.problemas_protocolo_legivel(ctx_d, ligada=False) == [])

    # Gerado ausente.
    problemas = CO.problemas_protocolo_legivel(ctx.com_relato(None))
    g.testa("gerado ausente: reprova, dizendo que não existe",
            len(problemas) == 1 and "não existe" in problemas[0], f"{problemas}")
    g.testa("conferência desligada: o gerado ausente passa",
            CO.problemas_protocolo_legivel(ctx.com_relato(None), ligada=False) == [])


def casos(ctx, g):
    conteudo(ctx, g)
    ensaio_e_gravacao(ctx, g)
    nao_e_fonte(ctx, g)
