"""Complemento dos estudos pelo Zotero: planeja e grava, no item, o resumo, as
palavras-chave e o idioma que faltam.

O alvo é um de três: as coleções das execuções válidas de uma base (opcionalmente de uma
expressão e de uma execução), uma coleção do Zotero ou um item do Zotero. Os itens são lidos
no Zotero, nunca da cópia em cache, porque a gravação precisa da chave e da versão correntes
de cada item.

Só o item com o campo pedido vazio entra no plano, e a fonte externa só é consultada para o
DOI desse item. Sem `--gravar`, o plano é impresso e nada se consulta nem se grava. Com
`--gravar`, as fontes são consultadas uma vez por DOI sem resultado no cache, o alvo é
guardado em `[dados] restauracao` e a gravação é item a item, com controle de versão.
"""

import datetime

from .. import metadados as M
from .. import zotero as Z
from ..config import CAMPOS_METADADOS, biblioteca_zotero, chave_zotero, relativo
from ..erros import DadosInvalidos, Uso
from ..saida import Saida
from . import Busca
from .registro import (ESTADOS_EXCLUIDOS, STATUS_VALIDOS, le_registro, vazia)


def _campos(valor, configurados):
    """A lista de campos pedidos: `--campos` separado por vírgulas, ou a configuração."""
    if valor is None:
        return list(configurados)
    nomes = [x.strip() for x in str(valor).split(",") if x.strip()]
    if not nomes:
        raise Uso("--campos vazio: informe ao menos um de " + ", ".join(CAMPOS_METADADOS))
    fora = [n for n in nomes if n not in CAMPOS_METADADOS]
    if fora:
        raise Uso(f"--campos nomeia {', '.join(fora)}, fora dos campos aceitos: "
                  f"{', '.join(CAMPOS_METADADOS)}")
    repetidos = sorted({n for n in nomes if nomes.count(n) > 1})
    if repetidos:
        raise Uso(f"--campos repete {', '.join(repetidos)}")
    return nomes


def _biblioteca(valor, cfg):
    """A biblioteca do alvo: `--biblioteca`, ou a das buscas."""
    if valor is None:
        return cfg.biblioteca("zotero.search_library")
    biblioteca = biblioteca_zotero(valor)
    if biblioteca is None:
        raise Uso(f"--biblioteca {valor!r} fora da forma groups/<id> ou users/<id>")
    return biblioteca


def _alvos(a):
    """Os alvos declarados na linha de comando, como (tipo, valor)."""
    alvos = []
    if a.base:
        alvos.append(("base", a.base))
    if a.colecao:
        alvos.append(("colecao", a.colecao))
    if a.item:
        alvos.append(("item", a.item))
    if len(alvos) != 1:
        raise Uso("Informe exatamente um alvo: <BASE> [<EXPRESSAO>] [--execucao <id>], "
                  "--colecao <chave> ou --item <chave>. Nada foi lido")
    if a.execucao and alvos[0][0] != "base":
        raise Uso("--execucao só vale com o alvo <BASE>")
    if a.expressao and alvos[0][0] != "base":
        raise Uso("EXPRESSAO só vale com o alvo <BASE>")
    return alvos[0]


def _valida(e):
    return ((e.get("status") or "valida") in STATUS_VALIDOS
            and (e.get("estado") or "") not in ESTADOS_EXCLUIDOS)


def _motivo_exclusao(e):
    if (e.get("estado") or "") in ESTADOS_EXCLUIDOS:
        return e["estado"]
    return f"status {e.get('status')}"


def _execucoes_da_base(b, base, expressao, execucao):
    """(válidas, excluídas) das execuções da base, filtradas por expressão e execução."""
    bd, sigla = b.exige_bd(base)
    dado = le_registro(b)
    item = ((dado.get("bases") or {}).get(bd) or {})
    if not isinstance(item, dict):
        raise DadosInvalidos(f"{relativo(b.registro)}: a base {bd} não é um objeto")
    todas = [e for e in item.get("execucoes") or [] if isinstance(e, dict)]
    alvo = None
    if expressao:
        alvo = b.exige_expressao(expressao)
        todas = [e for e in todas if e.get("expressao") == alvo]
    if execucao:
        todas = [e for e in todas if e.get("id") == execucao]
        if not todas:
            ids = ", ".join(str(e.get("id")) for e in
                            ((dado.get("bases") or {}).get(bd) or {}).get("execucoes") or []
                            if isinstance(e, dict)) or "nenhuma"
            raise DadosInvalidos(f"{bd}: execução {execucao!r} não registrada na base; "
                                 f"disponíveis: {ids}")
    if not todas:
        raise DadosInvalidos(
            f"{bd}{' ' + alvo if alvo else ''}: nenhuma execução registrada em "
            f"{relativo(b.registro)}")
    validas = [e for e in todas if _valida(e)]
    excluidas = [(e, _motivo_exclusao(e)) for e in todas if not _valida(e)]
    if not validas:
        nomes = "; ".join(f"{e.get('id')} ({motivo})" for e, motivo in excluidas)
        raise DadosInvalidos(f"{bd}{' ' + alvo if alvo else ''}: nenhuma execução válida; "
                             f"excluídas: {nomes}")
    return bd, sigla, validas, excluidas


def _le_coluna(cliente, biblioteca, colecao, nome="coleção"):
    doc = Z.le_colecao(cliente, biblioteca, colecao)
    print(f"{nome.capitalize()} {colecao} na biblioteca {biblioteca}: {len(doc['itens'])} "
          f"item(ns), versão {doc['versao']} da biblioteca, lida em {doc['lida_em']}.")
    return doc["itens"]


def _itens_do_alvo(a, b, cliente, biblioteca):
    """(itens, marca) do alvo, lidos no Zotero e sem repetição de chave."""
    tipo, valor = _alvos(a)
    if tipo == "base":
        bd, sigla, validas, excluidas = _execucoes_da_base(b, valor, a.expressao, a.execucao)
        print(f"Alvo: execuções válidas de {sigla} ({bd})"
              + (f", expressão {a.expressao}" if a.expressao else "")
              + (f", execução {a.execucao}" if a.execucao else "") + ".")
        for e, motivo in excluidas:
            print(f"  excluída: {bd}/{e.get('id')} {e.get('expressao')} — {motivo}")
        vistos = {}
        for e in validas:
            if vazia(e):
                print(f"  {bd}/{e.get('id')} {e.get('expressao')}: retorno zero, sem coleção.")
                continue
            colecao = str(e.get("colecao_zotero") or "")
            if not colecao:
                print(f"  {bd}/{e.get('id')} {e.get('expressao')}: sem coleção no Zotero.")
                continue
            for item in _le_coluna(cliente, biblioteca, colecao,
                                   f"coleção da execução {bd}/{e.get('id')}"):
                chave = str(item.get("key") or (item.get("data") or {}).get("key") or "")
                if not chave:
                    raise DadosInvalidos(f"item sem chave na coleção {colecao}")
                vistos.setdefault(chave, item)
        return list(vistos.values()), (
            f"{sigla}" + (f"_{a.expressao}" if a.expressao else "")
            + (f"_{a.execucao}" if a.execucao else ""))
    if tipo == "colecao":
        if chave_zotero(valor) is None:
            raise Uso(f"--colecao {valor!r} fora da forma da chave de coleção do Zotero "
                      f"(oito caracteres maiúsculos)")
        print(f"Alvo: coleção {valor} na biblioteca {biblioteca}.")
        return _le_coluna(cliente, biblioteca, valor), f"colecao_{valor}"
    if chave_zotero(valor) is None:
        raise Uso(f"--item {valor!r} fora da forma da chave de item do Zotero "
                  f"(oito caracteres maiúsculos)")
    print(f"Alvo: item {valor} na biblioteca {biblioteca}.")
    return [Z.le_item(cliente, biblioteca, valor)], f"item_{valor}"


def _dois_dos_itens(itens):
    """DOIs dos itens, normalizados e sem repetição."""
    dois = set()
    for item in itens:
        doi = Z.campos(item)["doi"]
        if doi:
            dois.add(doi)
    return sorted(dois)


def _nao_consultados(ctx, itens, pedidos):
    """DOIs que a consulta com --gravar ainda faria: sem resultado na fonte devida."""
    pendentes = set()
    for doi in M.dois_para_fonte(ctx, itens, pedidos, M.OPENALEX):
        if M.estado(ctx, M.OPENALEX, doi)[0] == "não consultada":
            pendentes.add(doi)
    if "resumo" in pedidos:
        for doi in M.dois_para_fonte(ctx, itens, pedidos, M.CROSSREF):
            if M.estado(ctx, M.CROSSREF, doi)[0] == "não consultada":
                pendentes.add(doi)
    return len(pendentes)


def _ponto_de_restauracao(ctx, marca, biblioteca, itens):
    """O alvo lido guardado em `[dados] restauracao`, antes da primeira gravação."""
    agora = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
    pasta = ctx.config.caminho("dados.restauracao")
    pasta.mkdir(parents=True, exist_ok=True)
    alvo = pasta / f"complementar_{marca}_antes_{agora}.json"
    Z.grava_json(alvo, {"biblioteca": biblioteca, "alvo": marca, "itens": itens})
    return alvo


def _plano(ctx, itens, pedidos):
    respostas = M.respostas_gravadas(ctx, _dois_dos_itens(itens))
    return Z.plano(itens, pedidos, respostas)


def complementar(ctx, a, cliente=None, abrir=None, pausa=M.PAUSA):
    """`registros complementar`: o plano e, com `--gravar`, a gravação do complemento."""
    tipo, _ = _alvos(a)
    b = None
    if tipo == "base":
        b = Busca(ctx)
    pedidos = _campos(a.campos, ctx.config.valor("metadados.campos"))
    biblioteca = _biblioteca(a.biblioteca, ctx.config)
    cliente = cliente or Z.cliente(ctx)
    itens, marca = _itens_do_alvo(a, b, cliente, biblioteca)
    print(f"Campos do complemento: {', '.join(pedidos)}.")
    print(f"Biblioteca {biblioteca}, via {cliente.via}: {len(itens)} item(ns) no alvo "
          f"(chaves repetidas contam uma vez).")

    acoes, fora, sem_doi = _plano(ctx, itens, pedidos)
    pendentes = _nao_consultados(ctx, itens, pedidos)
    Z.imprime_plano(acoes, fora=fora, sem_doi=sem_doi, nao_consultados=pendentes)
    if not a.gravar:
        print("Sem --gravar: nenhuma fonte externa foi consultada e nada foi gravado no "
              "Zotero.")
        return Saida.OK

    if pendentes:
        M.consulta_itens(ctx, itens, pedidos, abrir=abrir, pausa=pausa)
    acoes, fora, sem_doi = _plano(ctx, itens, pedidos)
    Z.imprime_plano(acoes, fora=fora, sem_doi=sem_doi,
                    nao_consultados=_nao_consultados(ctx, itens, pedidos))
    if not acoes:
        print("Nada a gravar.")
        return Saida.OK
    alvo = _ponto_de_restauracao(ctx, marca, biblioteca, itens)
    print(f"Ponto de restauração: {relativo(alvo)}")
    Z.aplica(cliente, biblioteca, None, acoes,
             refazer="Rodar  registros complementar  e refazer o plano")
    return Saida.OK


def cmd_complementar(ctx, a):
    return complementar(ctx, a)