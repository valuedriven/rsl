"""Casos de uso das sementes no Zotero: o complemento da coleção (`sementes completar`) e a
sincronização (`sementes sincronizar`).

Ficam fora da integração: decidem o que gravar, imprimem o plano e encadeiam as etapas, e só
pedem à integração (`integracoes/zotero/`) as leituras e as gravações. O arquivo de sementes
comanda a pertença à coleção de sementes; o Zotero guarda os dados. `sementes sincronizar`
compara os dois, acrescenta à coleção o item da biblioteca com o DOI da semente, cria o item
pelo registro do DOI quando a biblioteca não o tem, retira da coleção (nunca da biblioteca) o
item de topo fora do arquivo e, com `--gravar`, encadeia a cópia da coleção, os metadados
(OpenAlex e Crossref) e o complemento do Zotero.
"""

import datetime
import json
import pathlib
import shutil
import time

from . import cache
from .dominio.comum import normaliza

from .erros import DadosInvalidos, ErroRSL, FonteExterna
from .integracoes.metadados import (CROSSREF, FONTES, OPENALEX, PAUSA, RESUMO, Pausa,
                                     estado, grava_resultado, palavras_chave_openalex, pasta,
                                     registro_do_doi, respostas_gravadas, resumo_crossref,
                                     resumo_openalex)
from .integracoes.zotero.biblioteca import (confere_colecao, cria_item, interrompe, le_colecao,
                                            procura_doi)
from .integracoes.zotero.cliente import Conflito, acesso, configurado
from .integracoes.zotero.copia import (CMD_COPIAR, copia, grava_json, le_copia, via_da_copia)
from .integracoes.zotero.item import (ETIQUETA_AUTOMATICA, campos, campos_vazios,
                                      linha_proveniencia, por_doi, rotulo_do_item)
from .saida import Saida, registra_resumo


def plano(itens, pedidos, respostas, dois=None):
    """O que o complemento grava, por item.

    `itens`: os itens do alvo; `pedidos`: os campos de `[metadados] campos` (ou de
    `--campos`); `respostas`: {DOI: {campo: valor, "fonte_resumo": fonte}} do cache de
    metadados; `dois`, quando dado, restringe os itens a esses DOIs (o arquivo de sementes).
    Só entra no plano o item com campo pedido vazio, e só o campo que a resposta preenche.
    Devolve (ações, fora, sem_doi): `fora`, os itens cujo DOI não está em `dois`; `sem_doi`,
    os itens sem DOI que não são de `fora` (o alvo do complemento os relata por título)."""
    acoes, fora, sem_doi = [], [], []
    for item in itens:
        c = campos(item)
        if dois is not None and c["doi"] not in dois:
            fora.append(c)
            continue
        if not c["doi"]:
            sem_doi.append(c)
            continue
        vazios = campos_vazios(c, pedidos)
        if not vazios:
            continue
        r = respostas.get(c["doi"]) or {}
        acao = {"item": item, "campos": c, "resumo": None, "etiquetas": [],
                "idioma": None, "proveniencia": []}
        if "resumo" in vazios and r.get("resumo"):
            acao["resumo"] = r["resumo"]
            acao["proveniencia"].append(("resumo", r.get("fonte_resumo") or "fonte externa"))
        if "palavras_chave" in vazios and r.get("palavras_chave"):
            acao["etiquetas"] = [t for t in r["palavras_chave"] if t]
            if acao["etiquetas"]:
                acao["proveniencia"].append(("palavras_chave", "OpenAlex"))
        if "idioma" in vazios and r.get("idioma"):
            acao["idioma"] = r["idioma"]
            acao["proveniencia"].append(("idioma", "OpenAlex"))
        if acao["proveniencia"]:
            acoes.append(acao)
    return acoes, fora, sem_doi


def corpo_da_acao(acao, colecao=None, data=None):
    """O PATCH de uma ação: só os campos que mudam; etiquetas e `Extra` anteriores
    preservados, e a linha de proveniência de cada campo acrescentada ao `Extra`."""
    dado = acao["item"].get("data") or {}
    corpo = {}
    if acao.get("resumo"):
        corpo["abstractNote"] = acao["resumo"]
    if acao.get("etiquetas"):
        corpo["tags"] = list(dado.get("tags") or []) + [
            {"tag": t, "type": ETIQUETA_AUTOMATICA} for t in acao["etiquetas"]]
    if acao.get("idioma"):
        corpo["language"] = acao["idioma"]
    if acao.get("proveniencia"):
        anterior = (dado.get("extra") or "").strip("\n")
        linhas = [linha_proveniencia(campo, fonte, data)
                  for campo, fonte in acao["proveniencia"]]
        corpo["extra"] = (anterior + "\n" if anterior else "") + "\n".join(linhas)
    if acao.get("retirar"):
        corpo["collections"] = [c for c in dado.get("collections") or [] if c != colecao]
    if acao.get("acrescentar"):
        atuais = list(dado.get("collections") or [])
        corpo["collections"] = atuais + ([] if colecao in atuais else [colecao])
    return corpo


def imprime_plano(acoes, fora=(), sem_doi=(), nao_consultados=0):
    """O plano por item: campos a gravar e a fonte de cada um; itens sem DOI e DOIs ainda
    não consultados, quando o alvo os tem."""
    print(f"Plano: {len(acoes)} item(ns) com algo a gravar.")
    for x in acoes:
        c = x["campos"]
        partes = []
        for campo, fonte in x.get("proveniencia") or []:
            if campo == "resumo":
                partes.append(f"resumo ({len(x['resumo'].split())} palavras, {fonte})")
            elif campo == "palavras_chave":
                partes.append(f"{len(x['etiquetas'])} etiqueta(s) automática(s) ({fonte}): "
                              + "; ".join(x["etiquetas"]))
            else:
                partes.append(f"idioma {x['idioma']} ({fonte})")
        print(f"  {c['doi']}: " + " + ".join(partes))
    if fora:
        print(f"Itens da coleção fora do arquivo de sementes ({len(fora)}), só relatados:")
        for c in fora:
            print(f"  {rotulo_do_item(c['doi'], c)} — {c['titulo'][:70]}")
    if sem_doi:
        print(f"Itens sem DOI ({len(sem_doi)}), não consultados nem gravados:")
        for c in sem_doi:
            print(f"  {c['chave_item']} — {c['titulo'][:70] or '(sem título)'}")
    if nao_consultados:
        print(f"DOIs ainda não consultados no cache de metadados: {nao_consultados} "
              f"(com --gravar, a consulta é uma por DOI, com pausa).")


def aplica(cliente, biblioteca, colecao, acoes, feitas=None,
           depois="da cópia", refazer=f"Rodar  {CMD_COPIAR}  e refazer o plano"):
    """Grava as ações item a item, com o controle de versão do item. Para no primeiro
    conflito, limite ou pedido de espera, sem nova tentativa. Devolve as ações gravadas;
    `feitas`, quando dada, é a lista das já gravadas na mesma execução, que a interrupção
    nomeia e que recebe as novas."""
    feitas = [] if feitas is None else feitas
    for x in acoes:
        c = x["campos"]
        rotulo = rotulo_do_item(c["doi"], c)
        caminho = f"{biblioteca}/items/{c['chave_item']}"
        try:
            status, h, _ = cliente.pedido(
                "PATCH", caminho, corpo_da_acao(x, colecao),
                {"If-Unmodified-Since-Version": str(c["versao_item"])})
        except Conflito:
            interrompe(feitas, f"conflito de versão no item {rotulo}: o item mudou no "
                                f"Zotero depois {depois}. {refazer}")
        except FonteExterna as e:
            interrompe(feitas, f"no item {rotulo}: {e}")
        if status != 204:
            interrompe(feitas, f"resposta HTTP {status} no item {rotulo}")
        feitas.append(x)
        print(f"  gravado: {rotulo}")
        if h.get("backoff") or h.get("retry-after"):
            interrompe(feitas, f"pedido de espera do Zotero depois do item {rotulo}")
    return feitas


def ponto_de_restauracao(ctx, destino, lida=None):
    """Guarda a cópia corrente em `[temporarios] restauracao`, dentro da pasta de temporários,
    antes da primeira gravação. Sem cópia gravada, guarda `lida`, a coleção lida antes da
    gravação."""
    agora = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
    pasta = ctx.config.caminho("temporarios.restauracao")
    pasta.mkdir(parents=True, exist_ok=True)
    alvo = pasta / f"{pathlib.Path(destino).stem}_antes_{agora}.json"
    if pathlib.Path(destino).exists() or lida is None:
        shutil.copyfile(destino, alvo)
    else:
        grava_json(alvo, lida)
    return alvo


def completa(ctx, cliente, gravar=False):
    """A etapa de complemento das sementes: imprime o plano e, com `gravar`, aplica-o e
    regrava a cópia. Os campos vêm de `[metadados] campos`, e só o campo vazio no item entra
    no plano. Não devolve nada: o plano, para inspeção, é `plano()`."""
    biblioteca, colecao = configurado(ctx)
    destino = cache.caminho_das_sementes(ctx.config)
    doc = le_copia(destino)
    if (doc["biblioteca"], doc["colecao"]) != (biblioteca, colecao):
        raise DadosInvalidos(f"a cópia {ctx.config.relativo(destino)} é de {doc['colecao']} em "
                             f"{doc['biblioteca']}, e [zotero] aponta {colecao} em "
                             f"{biblioteca} — rodar  {CMD_COPIAR}")
    if via_da_copia(doc) != cliente.via:
        raise DadosInvalidos(f"a cópia {ctx.config.relativo(destino)} foi lida pela via "
                             f"{via_da_copia(doc)}, e [zotero] acesso é {cliente.via}: as "
                             f"versões de item só valem na via que as leu, e o plano daria "
                             f"conflito em todo item. Manter a mesma via em toda a sessão, ou "
                             f"rodar  {CMD_COPIAR}  pela via {cliente.via}. Nada foi pedido ao "
                             f"Zotero")
    sementes = [e for e in ctx.protocolo()["sementes"] if e.get("doi")]
    dois = {normaliza(e["doi"]) for e in sementes}
    pedidos = ctx.config.valor("metadados.campos")
    sem_cache = not any(tem_resultado(ctx, f, sementes) for f in (OPENALEX, CROSSREF))
    # Cache ausente não é "nada a completar": relata a falta, e o plano não traz campo algum.
    respostas = {} if sem_cache else respostas_gravadas(ctx, dois)
    acoes, fora, _ = plano(doc.get("itens") or [], pedidos, respostas, dois)
    print(f"Cópia lida: versão {doc['versao']}, lida em {doc['lida_em']}.")
    print(f"Campos do complemento: {', '.join(pedidos)}.")
    if sem_cache:
        print(f"Nenhuma resposta da OpenAlex nem do Crossref no cache "
              f"{ctx.config.relativo(cache.pasta_dos_metadados(ctx.config))} ([temporarios] metadados) para as "
              f"sementes: o plano não completa campo algum. A etapa de metadados de  "
              f"{CMD_COPIAR}  as consulta antes do complemento.")
    imprime_plano(acoes, fora)
    if not gravar:
        print("Sem --gravar: nada foi gravado no Zotero.")
        return
    if not acoes:
        print("Nada a gravar.")
        return
    alvo = ponto_de_restauracao(ctx, destino)
    print(f"Ponto de restauração: {ctx.config.relativo(alvo)}  ({acesso(cliente)})")
    aplica(cliente, biblioteca, colecao, acoes)
    copia(ctx, cliente)


# O arquivo de sementes comanda a pertença à coleção de sementes; o Zotero guarda os dados.
# `sementes sincronizar` compara os dois, acrescenta à coleção o item da biblioteca com o DOI
# da semente, cria o item pelo registro do DOI quando a biblioteca não o tem, retira da coleção
# (nunca da biblioteca) o item de topo fora do arquivo e, com `--gravar`, encadeia a cópia da
# coleção, os metadados (OpenAlex e Crossref) e o complemento do Zotero.
CMD_SINCRONIZAR = "python3 -m rsl sementes sincronizar"


ETAPAS = ("cópia da coleção", "metadados pela OpenAlex",
          "complemento do resumo pelo Crossref", "complemento do Zotero")


def plano_sincronizacao(ctx, cliente, sementes, doc, pausa=None):
    """O plano da sincronização: {"acrescentar", "criar", "retirar", "pendencia"}, cada um
    uma lista, a partir das sementes lidas, da coleção lida (`doc`) e, para cada semente sem
    item na coleção, da busca do DOI na biblioteca e, sem achado, do registro do DOI
    (`registro_do_doi`, com `pausa`, em segundos, entre as consultas).
    Mais de um item com o DOI é
    pendência, sem escolha; o item de topo fora do arquivo, com ou sem DOI, é retirado."""
    biblioteca, colecao = doc["biblioteca"], doc["colecao"]
    pausa = Pausa(PAUSA if pausa is None else pausa)
    p = {"acrescentar": [], "criar": [], "retirar": [], "pendencia": []}
    indice = por_doi(doc)
    dois = set()
    for e in sementes:
        alvo = normaliza(e["doi"])
        dois.add(alvo)
        na_colecao = indice.get(alvo) or []
        if len(na_colecao) == 1:
            continue
        if na_colecao:
            p["pendencia"].append({"semente": e, "motivo": (
                f"{len(na_colecao)} itens da coleção têm esse DOI: "
                f"{', '.join(c['chave_item'] for c in na_colecao)}; nenhum foi escolhido")})
            continue
        achados = procura_doi(cliente, biblioteca, e["doi"])
        if len(achados) == 1:
            p["acrescentar"].append({"semente": e, "item": achados[0],
                                     "campos": campos(achados[0])})
            continue
        if achados:
            p["pendencia"].append({"semente": e, "motivo": (
                f"{len(achados)} itens da biblioteca têm esse DOI: "
                f"{', '.join(i.get('key', '?') for i in achados)}; nenhum foi escolhido")})
            continue
        try:
            r = registro_do_doi(ctx, e["doi"], pausa)
        except FonteExterna as erro:
            raise FonteExterna(f"semente {e['id']} ({e['doi']}): {erro}; nenhuma nova "
                               f"tentativa nem consulta a outra fonte para essa semente, e "
                               f"nada foi gravado no Zotero") from None
        if r["fonte"] is None:
            p["pendencia"].append({"semente": e, "motivo": (
                f"o DOI não está na biblioteca, e o item não se cria: "
                f"{'; '.join(r['tentadas'])} — falta {', '.join(r['faltam'])}")})
            continue
        dado, notas = item_do_registro(r["registro"], e["doi"], colecao)
        p["criar"].append({"semente": e, "dado": dado, "fonte": FONTES[r["fonte"]]["nome"],
                           "notas": r["tentadas"] + notas})
    for item in doc.get("itens") or []:
        c = campos(item)
        if c["doi"] not in dois:
            p["retirar"].append({"item": item, "campos": c})
    return p


def a_gravar(p):
    return len(p["acrescentar"]) + len(p["criar"]) + len(p["retirar"])


def _autoria_do_dado(dado):
    nomes = [c.get("lastName") or c.get("name") or "" for c in dado.get("creators") or []]
    return "; ".join(nomes[:3]) + ("; …" if len(nomes) > 3 else "")


def imprime_sincronizacao(p, colecao):
    """O plano por semente e por item."""
    if not a_gravar(p) and not p["pendencia"]:
        print("Coleção alinhada ao arquivo de sementes: não há alinhamento a fazer.")
        return
    print(f"Plano: {len(p['acrescentar'])} a acrescentar da biblioteca, {len(p['criar'])} a "
          f"criar, {len(p['retirar'])} a retirar da coleção, {len(p['pendencia'])} "
          f"pendência(s).")
    for x in p["acrescentar"]:
        e, c = x["semente"], x["campos"]
        outras = [k for k in c["colecoes"] if k != colecao]
        print(f"  {e['id']} {e['doi']}: acrescentar à coleção o item {c['chave_item']} da "
              f"biblioteca — {c['titulo'][:70]}"
              + (f" (o item continua também em {', '.join(outras)})" if outras else ""))
    for x in p["criar"]:
        e, d = x["semente"], x["dado"]
        print(f"  {e['id']} {e['doi']}: criar item ({d['itemType']}) pelo registro "
              f"{'do' if x['fonte'] == 'Crossref' else 'da'} {x['fonte']} — "
              f"{_autoria_do_dado(d)} ({d['date']}). {d['title'][:70]}")
        for n in x["notas"]:
            print(f"      {n}")
    for x in p["retirar"]:
        c = x["campos"]
        print(f"  item {c['chave_item']} ({c['doi'] or 'sem DOI'}): retirar da coleção (o "
              f"item continua na biblioteca) — {c['titulo'][:70] or '(sem título)'}")
    for x in p["pendencia"]:
        e = x["semente"]
        print(f"  {e['id']} {e['doi']}: pendência — {x['motivo']}")


def grava_sincronizacao(cliente, biblioteca, colecao, p):
    """Grava o plano item a item, na ordem acrescentar → criar → retirar: interrompida, a
    coleção nunca fica com menos sementes do arquivo do que tinha. Devolve os gravados."""
    feitas = []
    refazer = f"Refazer o plano com  {CMD_SINCRONIZAR}"
    aplica(cliente, biblioteca, colecao,
           [{"item": x["item"], "campos": x["campos"], "resumo": None, "etiquetas": [],
             "retirar": False, "acrescentar": True} for x in p["acrescentar"]],
           feitas, "da busca na biblioteca", refazer)
    for x in p["criar"]:
        cria_item(cliente, biblioteca, x["dado"], f"{x['semente']['id']} "
                                                  f"({x['semente']['doi']})", feitas)
    aplica(cliente, biblioteca, colecao,
           [{"item": x["item"], "campos": x["campos"], "resumo": None, "etiquetas": [],
             "retirar": True} for x in p["retirar"]],
           feitas, "da leitura da coleção", refazer)
    return feitas


def sincroniza(ctx, cliente, sementes, gravar=False, pausa=None):
    """Lê a coleção, imprime o plano e, com `gravar` e algo a alinhar, guarda o ponto de
    restauração e grava. Sem `gravar`, nada vai ao Zotero nem à cópia (só o cache de
    metadados recebe as respostas consultadas). Devolve o plano."""
    biblioteca, colecao = configurado(ctx)
    confere_colecao(cliente, biblioteca, colecao)
    doc = le_colecao(cliente, biblioteca, colecao)
    print(f"Coleção {colecao} de {biblioteca}: {len(doc['itens'])} itens, versão "
          f"{doc['versao']} da biblioteca, lida em {doc['lida_em']} ({acesso(cliente)}); "
          f"arquivo de sementes {ctx.caminho_sementes}: {len(sementes)} sementes.")
    p = plano_sincronizacao(ctx, cliente, sementes, doc, pausa)
    imprime_sincronizacao(p, colecao)
    if not gravar:
        return p
    if not a_gravar(p):
        print("Nada a alinhar: nenhum ponto de restauração.")
        return p
    destino = cache.caminho_das_sementes(ctx.config)
    alvo = ponto_de_restauracao(ctx, destino, doc)
    print(f"Ponto de restauração: {ctx.config.relativo(alvo)}  ({acesso(cliente)})")
    grava_sincronizacao(cliente, biblioteca, colecao, p)
    return p


def _etapa(nome, funcao):
    """Executa uma etapa encadeada; a falha sobe com o código dela, prefixada pelo nome."""
    print(f"\n== {nome}")
    try:
        return funcao()
    except ErroRSL as e:
        e.args = (f"etapa \"{nome}\" de `sementes sincronizar --gravar`: {e}",)
        raise


def encadeia(ctx, cliente, p, pausa=None):
    """As etapas depois do alinhamento, em ordem, com o mesmo arquivo de sementes e um
    contexto novo depois da cópia (o anterior guarda em memória a cópia velha). A semente
    pendente para o comando com DADOS depois da cópia, antes de `metadados`."""
    texto, caminho = ctx.texto_sementes, ctx.caminho_sementes

    def novo():
        return ctx.com_sementes(texto, caminho).com_zotero(None)

    # As etapas seguintes leem a cópia recém-gravada, injetada no contexto: o padrão de
    # `ctx.zotero` agora é a leitura viva, e não se relê a coleção para cada etapa.
    doc = _etapa(ETAPAS[0], lambda: copia(novo(), cliente))
    cx = novo().com_zotero(doc)
    if p["pendencia"]:
        raise DadosInvalidos(
            "semente(s) ainda sem item na coleção depois do alinhamento — "
            + "; ".join(f"{x['semente']['id']} ({x['semente']['doi']}): {x['motivo']}"
                        for x in p["pendencia"])
            + f". A cópia foi regravada; as etapas de metadados e de complemento não "
              f"rodaram. Resolver no Zotero ou no arquivo de sementes e rodar  "
              f"{CMD_SINCRONIZAR} --gravar")
    espera = PAUSA if pausa is None else pausa
    _etapa(ETAPAS[1], lambda: executa(cx, OPENALEX, pausa=espera))
    if "resumo" in cx.config.valor("metadados.campos"):
        _etapa(ETAPAS[2], lambda: executa(cx, CROSSREF, pausa=espera))
    _etapa(ETAPAS[3], lambda: completa(cx, cliente, gravar=True))


def arquivo_de_sementes(ctx, caminho):
    """(contexto, aviso): com `--sementes CAMINHO`, o contexto com o texto desse arquivo, e o
    aviso quando ele não é o de `[protocolo] sementes`. Caminho fora da raiz do projeto,
    inexistente ou ilegível é DADOS, antes de qualquer pedido."""
    if not caminho:
        return ctx, None
    raiz = ctx.config.raiz.resolve()
    alvo = (ctx.config.raiz / caminho).resolve()
    if not alvo.is_relative_to(raiz):
        raise DadosInvalidos(f"--sementes {caminho}: fora da raiz do projeto ({raiz}); o "
                             f"arquivo de sementes fica dentro dela. Nada foi pedido ao Zotero")
    if not alvo.is_file():
        raise DadosInvalidos(f"--sementes {caminho}: arquivo inexistente. Nada foi pedido ao "
                             f"Zotero")
    try:
        texto = alvo.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise DadosInvalidos(f"--sementes {caminho}: arquivo ilegível ({e}). Nada foi pedido "
                             f"ao Zotero") from None
    rotulo = ctx.config.relativo(alvo)
    configurado = ctx.config.caminho("protocolo.sementes").resolve()
    aviso = None if alvo == configurado else (
        f"AVISO: o arquivo de sementes desta execução é {rotulo}, e não o de [protocolo] "
        f"sementes ({ctx.config.valor('protocolo.sementes')}). A coleção passa a refletir "
        f"{rotulo}; os demais comandos leem o arquivo configurado e podem reprovar com DADOS.")
    return ctx.com_sementes(texto, rotulo), aviso


def sincronizar(ctx, gravar=False, caminho=None, pausa=None):
    """`sementes sincronizar`: o arquivo (DADOS) e a leitura das sementes
    (PROTOCOLO_ILEGIVEL) antes de qualquer pedido; depois, o plano e, com `gravar`, a
    gravação e as etapas encadeadas. As fontes externas vêm de `ctx.integracoes`."""
    from .dominio import sementes_do_arquivo                        # noqa: PLC0415
    ctx, aviso = arquivo_de_sementes(ctx, caminho)
    if aviso:
        print(aviso)
    sementes = sementes_do_arquivo(ctx)
    cli = ctx.integracoes.zotero()
    p = sincroniza(ctx, cli, sementes, gravar, pausa)
    plano = (f"{len(p['acrescentar'])} a acrescentar, {len(p['criar'])} a criar, "
             f"{len(p['retirar'])} a retirar, {len(p['pendencia'])} pendência(s)")
    if not gravar:
        registra_resumo(f"conferido: alinhamento da coleção; {plano}; sem --gravar, nada "
                        f"foi gravado no Zotero nem na cópia")
        print("Sem --gravar: nada foi gravado no Zotero nem na cópia, e as etapas encadeadas "
              f"({', '.join(ETAPAS)}) não rodaram.")
    else:
        encadeia(ctx, cli, p, pausa)
        registra_resumo(f"gravado: alinhamento da coleção ({plano}); coleção, cópia e "
                        f"etapas encadeadas concluídas")
        print("\nSincronização concluída: a coleção reflete o arquivo de sementes, e os itens "
              "criados ou acrescentados continuam com a conferência (`verificacao`) a cargo do "
              "pesquisador.")
    if aviso:
        print(aviso)
    return p


def cmd_sincronizar(ctx, a):
    sincronizar(ctx, gravar=a.gravar, caminho=a.arquivo)
    return Saida.OK


# ------------------------------------------------- metadados das sementes (OpenAlex e Crossref)
# São etapas de `sementes sincronizar --gravar`: a de metadados consulta a OpenAlex; a de
# complemento do resumo consulta o Crossref só para as sementes ainda sem resumo em fonte
# nenhuma. Só se leem as respostas dos DOIs do arquivo de sementes: a de semente retirada não
# entra em cálculo nenhum. Por padrão, só se consulta o DOI sem resultado registrado na fonte;
# cache ausente é refeito por `sementes sincronizar --gravar`. A semente sem resumo em fonte
# nenhuma fica para o pesquisador, que o preenche no Zotero.
# O comando que consulta as fontes (etapas de metadados de `sementes sincronizar --gravar`).
CMD = "python3 -m rsl sementes sincronizar --gravar"


def resumos_do_zotero(ctx):
    """{DOI: resumo do item} das sementes lidas (coleção viva ou instantâneo)."""
    return {d: cs[0]["resumo"] for d, cs in por_doi(ctx.zotero).items() if d and cs}


def elegiveis_crossref(ctx, sementes):
    """Sementes sem resumo em fonte nenhuma, com resultado da OpenAlex registrado (resposta
    sem resumo ou 404). A não consultada na OpenAlex não é elegível: falta a primeira fonte,
    e o Crossref não substitui consulta interrompida."""
    no_zotero = resumos_do_zotero(ctx)
    saida = []
    for e in sementes:
        k, r = estado(ctx, OPENALEX, e["doi"])
        if k == "não consultada" or resumo_openalex(r):
            continue
        if no_zotero.get(normaliza(e["doi"])):
            continue
        saida.append(e)
    return saida


def tem_resultado(ctx, fonte, sementes):
    """O cache tem resultado da fonte (resposta ou marcador de 404) de alguma das sementes."""
    return any(estado(ctx, fonte, e["doi"])[0] != "não consultada"
               for e in sementes if e.get("doi"))


def pendencias(ctx, d):
    """Linhas de `projeto mostrar --pendencias`, calculadas das respostas, dos marcadores e da cópia.
    Sem resultado da OpenAlex de semente nenhuma, o cache é tratado como ausente, e não como
    consulta interrompida para todas: nenhuma pendência que dependa dela se relata, e só o
    resumo ausente no item, calculado da cópia. A semente cujo item já tem todos os campos
    de `[metadados] campos` não entra: nenhuma fonte externa seria consultada para ela."""
    campos = ctx.config.valor("metadados.campos")
    sementes = [e for e in d["sementes"]
                if e.get("doi") and campos_vazios(e.get("zotero") or {}, campos)]
    if not tem_resultado(ctx, OPENALEX, sementes):
        return [f"[semente {e['id']} {e['chave']}] dados: resumo ausente no item do Zotero — "
                f"{CMD} consulta as fontes"
                for e in sementes
                if not (e.get("zotero") or {}).get("resumo")]
    no_zotero = resumos_do_zotero(ctx)
    linhas = []
    for e in sementes:
        abertos = []
        k_oa, r_oa = estado(ctx, OPENALEX, e["doi"])
        k_cr, r_cr = estado(ctx, CROSSREF, e["doi"])
        if k_oa == "não consultada":
            abertos.append(f"sem resposta da OpenAlex (não consultada ou interrompida) — "
                           f"{CMD}")
        else:
            if k_oa == "sem registro":
                abertos.append("sem registro na OpenAlex")
            tem_resumo = (resumo_openalex(r_oa) or resumo_crossref(r_cr)
                          or no_zotero.get(normaliza(e["doi"])))
            de_fonte = resumo_openalex(r_oa) or resumo_crossref(r_cr)
            if de_fonte and not no_zotero.get(normaliza(e["doi"])):
                abertos.append(f"resumo ausente no item do Zotero, disponível na fonte — "
                               f"{CMD}")
            if not tem_resumo and k_cr == "não consultada":
                abertos.append(f"resumo ausente na OpenAlex, Crossref não consultado — {CMD}")
            elif not tem_resumo:
                abertos.append("resumo ausente em todas as fontes (OpenAlex, Crossref, "
                               "Zotero) — o pesquisador preenche o resumo no Zotero")
        if abertos:
            linhas.append(f"[semente {e['id']} {e['chave']}] dados: {'; '.join(abertos)}")
    return linhas


def metadados(ctx, fonte=OPENALEX, pausa=PAUSA):
    """Consulta a fonte para as sementes devidas, em ordem; grava as respostas 200 e os
    marcadores de 404. Só se consulta o DOI sem resultado registrado na fonte. Devolve (linhas do relato, ids sem registro). FonteExterna interrompe
    as restantes, depois de imprimir o já feito."""
    f = FONTES[fonte]
    destino = pasta(ctx, fonte)
    destino.mkdir(parents=True, exist_ok=True)
    pedidos = ctx.config.valor("metadados.campos")
    sementes = [e for e in ctx.protocolo()["sementes"] if e.get("doi")]
    if fonte == CROSSREF:
        if "resumo" not in pedidos:
            return [], []
        sementes = elegiveis_crossref(ctx, sementes)
    else:
        sementes = [e for e in sementes
                    if campos_vazios(e.get("zotero") or {}, pedidos)]
    sementes = [e for e in sementes if estado(ctx, fonte, e["doi"])[0] == "não consultada"]
    linhas, sem_registro = [], []
    for k, e in enumerate(sementes):
        if k and pausa:
            time.sleep(pausa)
        try:
            status, corpo = ctx.integracoes.metadados.consulta(fonte, e["doi"])
        except FonteExterna as erro:
            for l in linhas:
                print(l)
            raise FonteExterna(f"{e['id']}: {erro}. Consultas restantes não feitas: "
                               f"{len(sementes) - k - 1}; já registradas nesta execução: "
                               f"{len(linhas)}. Nenhuma nova tentativa nem outra fonte foi "
                               f"acionada") from None
        arq = grava_resultado(destino, e["doi"], status, corpo)
        if status == 404:
            sem_registro.append(e["id"])
            linhas.append(f"  {e['id']:>4} {e['doi']}: sem registro {f['na']} {f['nome']}")
            continue
        resposta = json.loads(corpo)
        resumo = RESUMO[fonte](resposta)
        texto = f"sim ({len(resumo.split())} palavras)" if resumo else "não"
        extra = (f", {len(palavras_chave_openalex(resposta))} palavra(s)-chave"
                 if fonte == OPENALEX else "")
        linhas.append(f"  {e['id']:>4} {e['doi']}: resumo {texto}{extra} → {ctx.config.relativo(arq)}")
    return linhas, sem_registro


def executa(ctx, fonte=OPENALEX, pausa=PAUSA):
    """A etapa de metadados de `sementes sincronizar --gravar`, com o relato."""
    linhas, sem_registro = metadados(ctx, fonte, pausa=pausa)
    f = FONTES[fonte]
    nome = f["nome"]
    if not linhas:
        print(f"{nome}: nenhuma semente a consultar (só as sem resultado registrado).")
    else:
        nota = (" (palavras-chave atribuídas pela OpenAlex, não pelo autor nem pela base)"
                if fonte == OPENALEX else " (só o resumo; o Crossref não traz palavras-chave)")
        print(f"Respostas {f['da']} {nome} por semente{nota}:")
        for l in linhas:
            print(l)
    if sem_registro:
        print(f"Sem registro {f['na']} {nome}: {', '.join(sem_registro)}")
    return Saida.OK


# Tipo do item do Zotero pelo tipo do registro (Crossref ou OpenAlex); tipo fora da lista vira
# `journalArticle`, com o tipo de origem no relato.
TIPOS = {"journal-article": "journalArticle", "article": "journalArticle",
         "proceedings-article": "conferencePaper", "book-chapter": "bookSection"}


TIPO_PADRAO = "journalArticle"


# Campos que cada tipo admite no Zotero, além de `title`, `creators`, `date` e `DOI`, comuns
# aos três: o veículo (primeiro), o volume, o número e as páginas (esquema da API do Zotero).
CAMPOS_DO_TIPO = {"journalArticle": ("publicationTitle", "volume", "issue", "pages"),
                  "conferencePaper": ("proceedingsTitle", "volume", "issue", "pages"),
                  "bookSection": ("bookTitle", "volume", "pages")}


_DO_REGISTRO = {"volume": "volume", "issue": "numero", "pages": "paginas"}


_NOMES = {"volume": "volume", "issue": "número", "pages": "páginas"}


def item_do_registro(reg, doi, colecao):
    """(dados do item novo do Zotero, notas do relato): só os campos que o tipo admite, e só
    os preenchidos; o DOI é o do arquivo de sementes, e a coleção, a de sementes."""
    tipo = TIPOS.get(reg["tipo"], TIPO_PADRAO)
    notas = [] if reg["tipo"] in TIPOS else [
        f"tipo {reg['tipo'] or '(vazio)'!r} da fonte sem correspondente: criado como {tipo}"]
    dado = {"itemType": tipo, "title": reg["titulo"], "creators": list(reg["autores"]),
            "date": str(reg["ano"]), "DOI": doi, "collections": [colecao]}
    veiculo, *outros = CAMPOS_DO_TIPO[tipo]
    if reg["veiculo"]:
        dado[veiculo] = reg["veiculo"]
    for campo in outros:
        if reg[_DO_REGISTRO[campo]]:
            dado[campo] = reg[_DO_REGISTRO[campo]]
    for campo, chave in _DO_REGISTRO.items():
        if reg[chave] and campo not in outros:
            notas.append(f"{_NOMES[campo]} {reg[chave]!r} descartado: o tipo {tipo} não tem "
                         f"esse campo")
    return dado, notas
