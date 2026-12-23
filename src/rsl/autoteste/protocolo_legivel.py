"""Autoteste do protocolo de busca legível (`protocolo-legivel`).

`protocolo gerar` monta o Markdown consolidado dos dez arquivos de `[protocolo]` e do modelo
de `[gestao] modelo_protocolo`; `documentos validar` reprova o gerado que difere da geração.
Por conferência, dois passos: o caso com a conferência ligada tem de reprovar ou recusar; o
mesmo caso com ela desligada tem de passar. Sem o segundo passo o caso aprovaria mesmo que a
conferência não existisse.

Os casos que gravam rodam numa cópia temporária da pasta `[protocolo]` e numa pasta de relato
vazia: o projeto nunca é tocado. O modelo é montado em memória a partir de `SECOES_LEGIVEIS`,
nunca lido do arquivo do projeto. A cópia de um arquivo do protocolo sai do dado lido
(`tomllib`) do arquivo em uso e é escrita por `toml_texto`, nunca de literal do texto vigente.
"""

import contextlib
import copy
import pathlib
import tempfile
import tomllib

from .. import coerencia as CO
from ..dominio import SECOES_LEGIVEIS
from ..dominio.controle_terminologico import I_CT, NIVEL_CT
from ..dominio.criterios import T_C_CRITERIOS
from ..dominio.esquema import CHAVES_PROTOCOLO
from ..dominio.fontes import T_F_BASES
from ..dominio.procedimentos import I_PROC, T_P_PROCEDIMENTOS
from ..dominio.questoes import I_FCT, T_Q_FACETAS
from .. import protocolo_legivel as PL
from .. import arquivos as A
from ..config import Configuracao
from ..contexto import Contexto
from ..erros import ProtocoloInvalido
from ..saida import Saida, em_verboso
from . import acoes_de, copia_da_entidade, entidade_em, resultado

CHAVE = "criterios"
MARCA = "critério alterado pelo autoteste"
CABECALHO_DO_ENSAIO = "| Revisão Sistemática Banyan[^1] \\| Versão de ensaio |  |"
MARCA_ANALISE = "nível alterado pelo autoteste"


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


def _grupo_da_secao(secao):
    """O título de agrupamento do modelo a que a seção pertence."""
    if secao.chave == "geral":
        return "Informações gerais"
    if secao.chave == "analise":
        return "Análise"
    return "Protocolo de busca"


def _modelo(*, cabecalho=CABECALHO_DO_ENSAIO, secoes=SECOES_LEGIVEIS, omitir=(),
            repetir=(), extras=(), omitir_grupos=()):
    """Modelo do protocolo em memória: texto fixo de ensaio, os títulos de agrupamento e um
    marcador por seção declarada, em linha própria, na ordem de `SECOES_LEGIVEIS`."""
    linhas = [cabecalho, "", "# Protocolo", ""]
    grupo_atual = None
    for secao in secoes:
        grupo = _grupo_da_secao(secao)
        if grupo != grupo_atual:
            if grupo not in omitir_grupos:
                linhas += [f"## {grupo}", ""]
            grupo_atual = grupo
        if secao.id in omitir:
            continue
        linhas += [f"${{{secao.id}}}", ""]
        if secao.id in repetir:
            linhas += [f"${{{secao.id}}}", ""]
    for extra in extras:
        linhas += [extra, ""]
    return "\n".join(linhas).rstrip("\n") + "\n"


def _erro_de_monta(textos, modelo, **opcoes):
    """A mensagem do ProtocoloInvalido que `monta` levanta; None se não levanta."""
    try:
        PL.monta(textos, modelo, **opcoes)
    except ProtocoloInvalido as e:
        return str(e)
    return None


# ---------------------------------------------------------------- ordem e conteúdo
def conteudo(ctx, g):
    modelo = _modelo()
    textos = ctx.arquivos_do_protocolo
    gerado = PL.monta(textos, modelo)
    linhas = gerado.splitlines()
    g.testa("o protocolo legível sai dos dez arquivos e termina em quebra de linha",
            bool(gerado) and gerado.endswith("\n") and not gerado.endswith("\n\n"))

    dados = PL.dados_do_protocolo(textos)
    posicoes, achado = [], True
    for secao in SECOES_LEGIVEIS:
        if not secao.titulo:
            continue
        cabecalho = f"{'#' * secao.nivel} {secao.titulo}"
        i = next((k for k, x in enumerate(linhas) if x == cabecalho), None)
        if i is None:
            if secao.opcional and not PL.CORPO[secao.id](dados[secao.chave]):
                continue
            achado = False
            g.falha(f"seção ausente do protocolo legível: {cabecalho!r}")
            continue
        posicoes.append(i)
    g.testa("as seções aparecem na ordem de `SECOES_LEGIVEIS`, com o nível declarado",
            achado and posicoes == sorted(posicoes) and len(set(posicoes)) == len(posicoes))

    # O título de cada quadro terminológico fica um nível abaixo da seção que o contém; sem
    # esta conferência um QTn no mesmo nível da seção passaria pela ordem das seções.
    secao_ct = next(s for s in SECOES_LEGIVEIS if s.id == "quadros_terminologicos")
    cabecalho_ct = f"{'#' * secao_ct.nivel} {secao_ct.titulo}"
    inicio_ct = next((k for k, x in enumerate(linhas) if x == cabecalho_ct), None)
    fim_ct = len(linhas)
    if inicio_ct is not None:
        for k in range(inicio_ct + 1, len(linhas)):
            marca = len(linhas[k]) - len(linhas[k].lstrip("#"))
            if linhas[k].startswith("#") and marca <= secao_ct.nivel:
                fim_ct = k
                break
    dentro_ct = linhas[inicio_ct:fim_ct] if inicio_ct is not None else []
    titulos_qt = [
        f"{'#' * NIVEL_CT} {I_CT.prefixo}{q['faceta'].removeprefix(I_FCT.prefixo)} "
        f"({q['faceta']})"
        for q in dados["controle_terminologico"]["quadros"]]
    g.testa(f"cada QTn fica um nível abaixo da seção {secao_ct.titulo!r}",
            inicio_ct is not None and NIVEL_CT > secao_ct.nivel and bool(titulos_qt)
            and all(t in dentro_ct for t in titulos_qt),
            f"títulos QT fora da seção: {[t for t in titulos_qt if t not in dentro_ct][:3]}")
    declarados = {s.id for s in SECOES_LEGIVEIS}
    g.testa("todo id de `CORPO` é uma seção declarada em `SECOES_LEGIVEIS`",
            set(PL.CORPO) <= declarados, f"{sorted(set(PL.CORPO) - declarados)}")

    # Cada texto dos arquivos que o documento monta está no documento (a tabela escapa a
    # barra e junta as quebras); a remissão é conferida à parte, e aqui o texto é o anterior a
    # ela. As chaves vêm de `SECOES_LEGIVEIS`, a mesma declaração que dirige `monta`.
    sem_remissao = PL.monta(textos, modelo, resolver=False)
    corpo = " ".join(sem_remissao.split())
    rendidas = {secao.chave for secao in SECOES_LEGIVEIS if secao.chave}
    faltam = [v for c in rendidas for v in _valores(dados[c])
              if " ".join(v.split()).replace("|", "\\|") not in corpo]
    g.testa("todo texto dos arquivos que o protocolo legível monta está no documento",
            not faltam, f"ausentes: {[x[:40] for x in faltam[:5]]}")

    # Uma linha de tabela por item de cada tabela do protocolo.
    contagens = {
        T_Q_FACETAS.exibicao: (len(dados["questoes"]["facetas"]), "| FCT"),
        T_C_CRITERIOS.exibicao: (len(dados["criterios"]["criterios"]), "| CE"),
        T_F_BASES.exibicao: (len(dados["fontes"]["bases"]), "| BD"),
        T_P_PROCEDIMENTOS.exibicao: (len(dados["procedimentos"]["procedimentos"]),
                                     f"| {I_PROC.prefixo}"),
    }
    for nome, (esperado, prefixo) in contagens.items():
        lidas = _linhas_da_tabela(linhas, nome, prefixo)
        g.testa(f"a tabela {nome!r} tem uma linha por item dos arquivos", lidas == esperado,
                f"{lidas} linhas, esperado {esperado}")

    # Nenhum caminho configurado: o documento nomeia chaves.
    caminhos = [ctx.config.valor(f"protocolo.{c}") for c in CHAVES_PROTOCOLO]
    caminhos.append(ctx.config.valor(PL.CHAVE))
    caminhos.append(ctx.config.valor("gestao.modelo_protocolo"))
    achados = [c for c in caminhos if c in gerado]
    g.testa("o protocolo legível não contém caminho configurado", not achados, f"{achados}")

    # Determinismo: duas gerações iguais.
    g.testa("a geração é determinística", PL.monta(textos, modelo) == gerado)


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
    modelo = _modelo()
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t = _ctx_temporario(ctx, tmp).com_modelo_protocolo(modelo)
        alvo = _alvo(ctx_t)
        cod, saida = _quieto(lambda s: PL.gera(ctx_t, gravar=False, saida=s))
        g.testa("ensaio com o arquivo ausente: reprova, diz que não existe e não grava",
                cod == Saida.REPROVADO and not alvo.exists() and
                any("não existe" in x for x in saida), f"código {cod}")

        cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        g.testa("gravação cria o arquivo de `[relato] protocolo`, igual à geração",
                cod == Saida.OK and alvo.read_text(encoding="utf-8") ==
                PL.monta(ctx_t.arquivos_do_protocolo, modelo), f"código {cod}")
        g.testa("a gravação não deixa temporário ao lado",
                [x.name for x in alvo.parent.iterdir()] == [alvo.name])

        ctx_t = Contexto(ctx_t.config).com_modelo_protocolo(modelo)
        antes = alvo.read_bytes()
        marca = alvo.stat().st_mtime_ns
        with em_verboso(True):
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
        ctx_t = Contexto(ctx_t.config).com_modelo_protocolo(modelo)
        cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=False, saida=s))
        g.testa("ensaio com o critério alterado: reprova e não grava",
                cod == Saida.REPROVADO and alvo.read_bytes() == antes, f"código {cod}")
        cod, _texto_a, acoes_a = acoes_de(lambda: PL.gera(ctx_t, gravar=False))
        g.testa("ensaio com diferença declara executar `protocolo gerar --gravar`",
                cod == Saida.REPROVADO and len(acoes_a) == 1
                and acoes_a[0] == "executar `python3 -m rsl protocolo gerar --gravar` para "
                                   "gravar o documento gerado", f"{cod} {acoes_a!r}")

        # Modelo que muda entre a leitura e a gravação: a releitura o relê e recusa.
        modelo_outro = _modelo(cabecalho="| Revisão Sistemática Banyan[^1] \\| Outro |  |")
        with _trocado(PL, "releitura",
                      lambda c: Contexto(c.config).com_modelo_protocolo(modelo_outro)):
            cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        g.testa("modelo alterado durante a execução: a gravação é recusada e nada se grava",
                cod == Saida.REPROVADO and alvo.read_bytes() == antes, f"código {cod}")
        with _trocado(PL, "releitura",
                      lambda c: Contexto(c.config).com_modelo_protocolo(modelo_outro)):
            cod, _texto_r, acoes_r = acoes_de(lambda: PL.gera(ctx_t, gravar=True))
        g.testa("gravação recusada pela releitura declara a causa na fonte e a repetição",
                cod == Saida.REPROVADO and len(acoes_r) == 1
                and "corrigir a causa da mudança na fonte de `[protocolo]`" in acoes_r[0]
                and "repetir `python3 -m rsl protocolo gerar --gravar`" in acoes_r[0],
                f"{cod} {acoes_r!r}")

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
        ctx_t = Contexto(ctx_t.config).com_modelo_protocolo(modelo)
        alvo.unlink()
        with _trocado(PL, "releitura", lambda c: mudado):
            cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        g.testa("arquivo de `[protocolo]` alterado durante a execução: a gravação é recusada e "
                "nada se grava", cod == Saida.REPROVADO and not alvo.exists(), f"código {cod}")
        with _trocado(PL, "releitura", lambda c: c):
            cod, _ = _quieto(lambda s: PL.gera(ctx_t, gravar=True, saida=s))
        g.testa("sem a releitura antes de gravar, a gravação segue sobre a leitura defasada",
                cod == Saida.OK and alvo.exists(), f"código {cod}")


# --------------------------------------------------- modelo: consolidado e texto fixo
def consolidado(ctx, g):
    """Informações gerais e análise entram no consolidado, e a mudança de um nível de
    formalização em `[protocolo] analise` altera só o trecho dele."""
    modelo = _modelo()
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t = _ctx_temporario(ctx, tmp).com_modelo_protocolo(modelo)
        alvo = _alvo(ctx_t)
        qual = {}
        cod = PL.gera(ctx_t, gravar=True, saida=qual.setdefault)
        antes = alvo.read_text(encoding="utf-8").splitlines()
        g.testa("o consolidado traz Informações gerais e Análise do modelo",
                cod == Saida.OK and "## Informações gerais" in antes and "## Análise" in antes,
                f"código {cod}")
        caminho = ctx_t.config.arquivos_do_protocolo()["analise"]
        dado = tomllib.loads(caminho.read_text(encoding="utf-8"))
        niveis = dado["parametros"]["niveis_formalizacao"]
        niveis[0]["nome"] += f" {MARCA_ANALISE}"
        caminho.write_text(A.documento(dado), encoding="utf-8")
        ctx_t = Contexto(ctx_t.config).com_modelo_protocolo(modelo)
        cod = PL.gera(ctx_t, gravar=True, saida=qual.setdefault)
        depois = alvo.read_text(encoding="utf-8").splitlines()
        diferem = [x for x in depois if x not in antes]
        g.testa("nível de formalização alterado em análise: a gravação traz o nível novo e só "
                "o trecho dele difere",
                cod == Saida.OK and len(antes) == len(depois) and len(diferem) == 1 and
                MARCA_ANALISE in diferem[0], f"código {cod}, {len(diferem)} linha(s)")


def texto_fixo_do_modelo(ctx, g):
    """Mudar o cabeçalho do modelo muda o gerado, sem edição de código."""
    modelo = _modelo()
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t = _ctx_temporario(ctx, tmp).com_modelo_protocolo(modelo)
        alvo = _alvo(ctx_t)
        qual = {}
        PL.gera(ctx_t, gravar=True, saida=qual.setdefault)
        antes = alvo.read_text(encoding="utf-8").splitlines()
        novo_cabecalho = "| Revisão Sistemática Banyan[^1] \\| Versão 2027 |  |"
        ctx_n = ctx_t.com_modelo_protocolo(_modelo(cabecalho=novo_cabecalho))
        cod = PL.gera(ctx_n, gravar=True, saida=qual.setdefault)
        depois = alvo.read_text(encoding="utf-8").splitlines()
        g.testa("cabeçalho novo no modelo: a gravação traz o texto fixo novo do modelo",
                cod == Saida.OK and depois[0] == novo_cabecalho
                and depois[1:] == antes[1:], f"código {cod}, primeira linha {depois[0]!r}")
        dolar = PL.monta(ctx_t.arquivos_do_protocolo,
                         _modelo(cabecalho="Cabeçalho com $$ literal"))
        g.testa("`$$` do modelo vira `$` no documento",
                dolar.splitlines()[0] == "Cabeçalho com $ literal",
                dolar.splitlines()[0])


def completude_do_modelo(ctx, g):
    """O modelo traz exatamente um marcador por seção declarada; falta, repetição e
    desconhecido reprovam com PROTOCOLO_ILEGIVEL, nomeando a chave e a seção ou o marcador."""
    modelo = _modelo()
    textos = ctx.arquivos_do_protocolo
    g.testa("o modelo de ensaio é aceito", PL.monta(textos, modelo).endswith("\n"))

    # Seção sem marcador: falta `criterios`.
    sem_criterios = _modelo(omitir=("criterios",))
    erro = _erro_de_monta(textos, sem_criterios)
    g.testa("seção sem marcador: reprova nomeando `[gestao] modelo_protocolo` e a seção",
            erro is not None and "[gestao] modelo_protocolo" in erro
            and "criterios" in erro, f"{erro}")
    with tempfile.TemporaryDirectory() as tmp:
        ctx_f = _ctx_temporario(ctx, tmp).com_modelo_protocolo(sem_criterios)
        alvo = _alvo(ctx_f)
        try:
            PL.gera(ctx_f, gravar=True, saida=lambda s: None)
            levantou = False
        except ProtocoloInvalido:
            levantou = True
        g.testa("seção sem marcador: `protocolo gerar --gravar` reprova e nada é gravado",
                levantou and not alvo.exists(),
                f"levantou={levantou}, alvo existe={alvo.exists()}")

    # Completude desligada: o mesmo modelo passa, e o documento não traz a seção. A resolução
    # de remissões também se desliga: sem a seção, o título de remissão dela falta por
    # consequência e é outra conferência.
    try:
        sem_conferencia = PL.monta(textos, sem_criterios, conferir_falta=False,
                                   resolver=False)
        passou = f"### {T_C_CRITERIOS.exibicao}" not in sem_conferencia
    except ProtocoloInvalido:
        passou = False
    g.testa("completude desligada: o caso da seção sem marcador falha (passa sem a "
            "conferência)", passou, "ainda reprovou")

    # Marcador desconhecido: `${criterio}`.
    desconhecido = _modelo(extras=("${criterio}",))
    erro = _erro_de_monta(textos, desconhecido)
    g.testa("marcador desconhecido: reprova nomeando o marcador e as seções declaradas",
            erro is not None and "${criterio}" in erro
            and "criterios" in erro and "facetas" in erro, f"{erro}")

    # Marcador repetido: `${facetas}` duas vezes.
    repetido = _modelo(repetir=("facetas",))
    erro = _erro_de_monta(textos, repetido)
    g.testa("marcador repetido: reprova nomeando o marcador",
            erro is not None and "${facetas}" in erro and "repetido" in erro, f"{erro}")

    # Modelo inválido também reprova em `protocolo validar` (mesma função), com
    # PROTOCOLO_ILEGIVEL.
    ctx_inv = ctx.com_modelo_protocolo(sem_criterios)
    cod, msgs = resultado(lambda: CO.problemas_protocolo_legivel(ctx_inv))
    g.testa("`protocolo validar` reprova o modelo inválido com PROTOCOLO_ILEGIVEL",
            cod == Saida.PROTOCOLO_ILEGIVEL
            and any("[gestao] modelo_protocolo" in m and "criterios" in m for m in msgs),
            f"{cod.name} {msgs[:1]}")


# -------------------------------------------------------------------- remissões
def remissoes(ctx, g):
    """A citação de chave do mapa vira título de seção no documento gerado; a chave fora do
    mapa fica intacta; título de remissão ausente reprova."""
    modelo = _modelo()
    textos = ctx.arquivos_do_protocolo
    gerado = PL.monta(textos, modelo)
    geral = tomllib.loads(textos["geral"])
    g.testa("a fonte de `[protocolo] geral` continua citando as chaves",
            "`[protocolo] criterios`" in geral["objeto_estudo"]
            and "`[protocolo] fontes`" in geral["objeto_estudo"],
            "fonte perdeu a citação")
    g.testa("remissão a seção do documento: a citação vira o título, sem crase, mantendo o "
            "que a segue",
            "(Critérios de elegibilidade)," in gerado
            and "(Fontes de informação)" in gerado and "`[protocolo] criterios`" not in gerado
            and "`[protocolo] fontes`" not in gerado,
            "citação não substituída pelo título")

    # Remissão a conteúdo fora do documento: chave que não é do mapa fica como chave.
    outro = copy.deepcopy(geral)
    outro["objeto_estudo"] += (" Cita também `[protocolo] sementes` e `[guia] fluxo`.")
    ctx_f = ctx.com_arquivo("geral", A.documento(outro))
    doc_f = PL.monta(ctx_f.arquivos_do_protocolo, modelo)
    g.testa("remissão a conteúdo fora do documento: a chave fica intacta no gerado",
            "`[protocolo] sementes`" in doc_f and "`[guia] fluxo`" in doc_f,
            "chave fora do mapa foi alterada")

    # Resolução desligada: a citação fica como chave, mesmo as do mapa.
    sem_resolver = PL.monta(textos, modelo, resolver=False)
    g.testa("resolução desligada: o caso da remissão a seção do documento falha (a citação "
            "fica como chave)",
            "`[protocolo] criterios`" in sem_resolver
            and "(Critérios de elegibilidade)," not in sem_resolver, "remissão resolvida")

    # Título de remissão ausente: o modelo deixa de trazer "Informações gerais".
    sem_geral = _modelo(omitir_grupos=("Informações gerais",))
    erro = _erro_de_monta(textos, sem_geral)
    g.testa("título de remissão ausente: reprova nomeando a chave e o título",
            erro is not None and "[protocolo] geral" in erro
            and "Informações gerais" in erro, f"{erro}")
    with tempfile.TemporaryDirectory() as tmp:
        ctx_f = _ctx_temporario(ctx, tmp).com_modelo_protocolo(sem_geral)
        alvo = _alvo(ctx_f)
        try:
            PL.gera(ctx_f, gravar=True, saida=lambda s: None)
            levantou = False
        except ProtocoloInvalido:
            levantou = True
        g.testa("título de remissão ausente: `protocolo gerar --gravar` reprova e nada é "
                "gravado", levantou and not alvo.exists(),
                f"levantou={levantou}, alvo existe={alvo.exists()}")


# --------------------------------------------------------- o gerado não é fonte
def nao_e_fonte(ctx, g):
    modelo = _modelo()
    ctx = ctx.com_modelo_protocolo(modelo)
    gerado = PL.monta(ctx.arquivos_do_protocolo, modelo)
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
    consolidado(ctx, g)
    texto_fixo_do_modelo(ctx, g)
    completude_do_modelo(ctx, g)
    remissoes(ctx, g)
    nao_e_fonte(ctx, g)
