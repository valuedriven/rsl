"""Deduplicação dos registros recuperados, feita sobre as coleções de execução do Zotero.

O corpus é o mesmo da derivação: só as execuções da expressão que o protocolo declara
geral, com status válido e estado não excluído. As execuções diretas das
complementares ficam de fora e não são tocadas no Zotero.

A identidade é a mesma das análises: DOI normalizado ou, sem DOI, título normalizado. A
primeira ocorrência na ordem do corpus (bases na ordem da tabela do protocolo; execuções na
ordem do registro) permanece na coleção da execução; as demais são movidas para a
subcoleção `duplicatas` da coleção das buscas. Nada é apagado da biblioteca, e a contagem de
removidas fica no registro da execução. Registro sem DOI e sem título não se agrupa, e título
igual com DOI diferente é par duvidoso: os dois ficam, e o relato os nomeia.

O mesmo item em mais de uma coleção de execução é mesclagem feita no Zotero: o plano não o
move, o comando reprova e a coleção viva deixa de ser lida como retrato de execução. As
análises leem o cache da exportação.
"""

from dataclasses import dataclass, field

from ..integracoes.zotero import biblioteca as ZB, item as ZI
from ..adaptadores import arquivo as nome_do_arquivo
from ..erros import DadosInvalidos, FonteExterna
from ..markdown import normaliza
from ..saida import Saida, detalhe, registra_resumo, reprova
from . import Busca
from .importacao import chave_vazia
from .registro import (chave_dedup, versao_ativa, vazia)

NOME_DUPLICATAS = "duplicatas"


def corpus(b, registro):
    """As execuções do corpus, na ordem do corpus, com o relato das deixadas de fora; DADOS
    se nenhuma execução da executada está registrada.

    A leitura é a do registro (`corpus()`): a versão ativa de cada par (o grupo de maior
    `data_hora`, empates incluídos); as vencidas e as expurgadas ficam de fora e o relato as
    nomeia, junto com as defasagens da cadeia."""
    leitura = registro.corpus()
    lidas = list(leitura.execucoes)
    fora = list(leitura.fora)
    _, vencidas, expurgadas, _ = versao_ativa(registro.consultas())
    fora += [(c, "versão vencida") for c in vencidas]
    fora += [(c, "expurgada") for c in expurgadas]
    ordem = {x["sigla"]: k for k, x in enumerate(b.d["bases"])}
    lidas.sort(key=lambda c: ordem.get(c["base"], len(ordem)))
    leitura.relata()
    detalhe(f"Execuções deduplicadas (geral, {b.geral}):")
    for c in lidas:
        detalhe(f"  {c['execucao']}  {c['base']} {c['expressao']}")
    if fora:
        detalhe("Execuções registradas deixadas de fora (não tocadas no Zotero):")
        for c, motivo in fora:
            detalhe(f"  {c['execucao']}  {c['base']} {c['expressao']} — {motivo}")
    if not lidas:
        raise DadosInvalidos(f"nenhuma execução de {b.geral} (a geral) registrada em "
                             f"`{nome_do_arquivo('execucoes')}` das pastas das bases: não há "
                             f"corpus a deduplicar")
    return lidas


def _entradas(b, cliente, consultas):
    """Os itens das coleções de execução do corpus, na ordem dele, com a coleção de onde
    vieram. A consulta de retorno zero não tem coleção e não é aberta; sem nenhuma consulta
    com registros, o Zotero não é acessado."""
    uteis = [c for c in consultas if not vazia(c)]
    if not uteis:
        return []
    biblioteca, busca = ZB.colecao_das_buscas(b.ctx, cliente)
    entradas, bases = [], {}
    for c in uteis:
        bd, execucao = c["execucao"].split("/", 1)
        if c["base"] not in bases:
            bases[c["base"]] = ZB.subcolecao(cliente, biblioteca, busca, c["base"])
        col = ZB.subcolecao(cliente, biblioteca, bases[c["base"]], "",
                           identificador=c["identificador"])
        for item in ZB.le_colecao(cliente, biblioteca, col)["itens"]:
            entradas.append({
                "bd": bd, "base": c["base"], "execucao": execucao,
                "identificador": c["identificador"], "colecao": col,
                "item": item, "campos": ZI.campos(item),
            })
    return entradas


@dataclass
class Plano:
    """Grupos a mover [(mantido, movido, chave)], entradas sem chave, pares duvidosos e
    itens mesclados (o mesmo item em mais de uma coleção de execução)."""
    grupos: list = field(default_factory=list)
    vazios: list = field(default_factory=list)
    duvidosos: list = field(default_factory=list)
    mesclados: list = field(default_factory=list)


def _reg(e):
    return {"doi": e["campos"]["doi"], "titulo": e["campos"]["titulo"]}


def plano(entradas):
    """A primeira ocorrência de cada chave fica, as demais são duplicatas. Registro sem DOI e
    sem título não se agrupa; título igual com DOI diferente é par duvidoso, não duplicata.
    O mesmo item em mais de uma coleção de execução é mesclagem no Zotero e não entra no
    plano: moveria o item que também é o mantido."""
    p, vistos, por_item = Plano(), {}, {}
    for e in entradas:
        item = e["campos"]["chave_item"]
        anterior = por_item.get(item)
        if anterior is not None and anterior["colecao"] != e["colecao"]:
            p.mesclados.append((anterior, e))
            continue
        por_item[item] = e
        if chave_vazia(_reg(e)):
            p.vazios.append(e)
            continue
        k = chave_dedup(_reg(e))
        if k in vistos:
            p.grupos.append((vistos[k], e, k))
        else:
            vistos[k] = e
    por_titulo = {}
    for e in vistos.values():
        if e["campos"]["doi"] and normaliza(e["campos"]["titulo"]):
            por_titulo.setdefault(normaliza(e["campos"]["titulo"]), []).append(e)
    for titulo, mesmas in por_titulo.items():
        for outra in mesmas[1:]:
            p.duvidosos.append((mesmas[0], outra, titulo))
    return p


def _execucao(registro, bd, ident):
    arquivos = getattr(registro, "arquivos", None)
    base = (arquivos if arquivos is not None else (registro.get("bases") or {})).get(bd) or {}
    return next((e for e in base.get("execucoes") or []
                 if isinstance(e, dict) and e.get("id") == ident), None)


def aplica(b, cliente, grupos, registro):
    """Move os itens do plano, um pedido por vez, e grava o registro a cada movimento."""
    if not grupos:
        return []
    biblioteca, busca = ZB.colecao_das_buscas(b.ctx, cliente)
    duplicatas = ZB.garante(cliente, biblioteca, busca, NOME_DUPLICATAS)
    feitos = []
    for mantido, movido, chave in grupos:
        c = movido["campos"]
        novas = [x for x in c["colecoes"] if x != movido["colecao"]]
        if duplicatas not in novas:
            novas.append(duplicatas)
        caminho = f"{biblioteca}/items/{c['chave_item']}"
        status, h, _ = cliente.pedido(
            "PATCH", caminho, {"collections": novas},
            {"If-Unmodified-Since-Version": str(c["versao_item"])})
        if status != 204:
            raise FonteExterna(f"resposta HTTP {status} no item {c['chave_item']} "
                               f"({cliente.rotulo('PATCH', caminho)})")
        if _execucao(registro, movido["bd"], movido["execucao"]) is None:
            raise DadosInvalidos(f"execução {movido['bd']}/{movido['execucao']} desapareceu "
                                 f"do registro durante a deduplicação")
        registro.acrescenta_duplicata(movido["base"], movido["execucao"],
                                      c["chave_item"], mantido["campos"]["chave_item"])
        registro.salva()
        feitos.append((mantido, movido, chave))
        print(f"  movido: {c['chave_item']} ({c['doi'] or c['titulo'][:50]!r}) — "
              f"{movido['base']} {movido['execucao']} → {NOME_DUPLICATAS}")
        if h.get("backoff") or h.get("retry-after"):
            raise FonteExterna(
                f"item {c['chave_item']} movido e o Zotero pediu espera "
                f"({h.get('backoff') or h.get('retry-after')} s): nenhum pedido depois dele")
    return feitos


def _nome(e):
    c = e["campos"]
    return f"{c['chave_item']} ({e['base']} {e['execucao']}, coleção {e['colecao']})"


def contagem(registro, consultas):
    """(lidos, removidas) das execuções do corpus."""
    lidos = removidas = 0
    for c in consultas:
        bd, execucao = c["execucao"].split("/", 1)
        e = _execucao(registro, bd, execucao) or {}
        lidos += int(e.get("registros_lidos") or 0)
        removidas += int(e.get("duplicatas_removidas") or 0)
    return lidos, removidas


def _relato(p, registro, consultas, verbo):
    print(f"Duplicatas: {len(p.grupos)}.")
    for mantido, movido, chave in p.grupos:
        print(f"  {chave}: fica {_nome(mantido)}; {verbo} {_nome(movido)}")
    if p.vazios:
        print(f"Registros sem DOI e sem título, fora de qualquer grupo: {len(p.vazios)}.")
        for e in p.vazios:
            print(f"  {_nome(e)}")
    if p.duvidosos:
        print(f"Pares duvidosos (mesmo título, DOI diferente), mantidos como dois registros: "
              f"{len(p.duvidosos)}.")
        for a, d, titulo in p.duvidosos:
            print(f"  {titulo[:60]!r}: {_nome(a)} [{a['campos']['doi']}] e {_nome(d)} "
                  f"[{d['campos']['doi']}]")
    if p.mesclados:
        print(f"Itens em mais de uma coleção de execução (mesclagem no Zotero), fora do "
              f"plano: {len(p.mesclados)}.")
        for a, d in p.mesclados:
            print(f"  {a['campos']['chave_item']}: {_nome(a)} e {_nome(d)}")
    lidos, removidas = contagem(registro, consultas)
    print(f"Registros lidos: {lidos}; duplicatas removidas: {removidas}; únicos: "
          f"{lidos - removidas} — o número que segue para a primeira filtragem.")


def deduplicar(b, gravar=False):
    registro = b.registro
    if registro.erros:
        raise DadosInvalidos(next(iter(registro.erros.values())))
    if not registro.existe:
        raise DadosInvalidos(
            f"nenhuma execução de {b.geral} (a geral) registrada em "
            f"`{nome_do_arquivo('execucoes')}` das pastas das bases: não há corpus a "
            f"deduplicar")
    # A Leitura do corpus é construída antes de qualquer acesso ao Zotero, também no ensaio
    # sem `--gravar` (D5): a defasagem é registrada e o comando prossegue.
    consultas = corpus(b, registro)
    cliente = b.ctx.integracoes.zotero()
    p = plano(_entradas(b, cliente, consultas))
    if p.mesclados:
        _relato(p, registro, consultas, "moveria")
        print("REPROVADO: o mesmo item está em mais de uma coleção de execução; a "
              "mesclagem no Zotero impede distinguir o item mantido do movido, e nada "
              "foi alterado. Desfaça a mesclagem ou adapte o Zotero antes de deduplicar.")
        registra_resumo(f"reprovado: deduplicação; {len(p.mesclados)} item(ns) em mais de "
                        f"uma coleção de execução; nada foi movido nem gravado")
        return reprova(
            "desfazer no Zotero a mesclagem dos itens das coleções de execução ou adaptar as "
            "coleções (a execução no Zotero é do pesquisador) e repetir "
            "`python3 -m rsl corpus deduplicar --gravar`")
    if not gravar:
        _relato(p, registro, consultas, "moveria")
        lidos, removidas = contagem(registro, consultas)
        if p.grupos:
            print(f"Com o plano aplicado, os únicos seriam {lidos - removidas - len(p.grupos)}.")
        print("Ensaio seco: nada foi movido nem gravado. Repita com --gravar.")
        registra_resumo(
            f"conferido: deduplicação; {len(p.grupos)} duplicata(s) a mover, "
            f"{len(p.vazios)} sem chave, {len(p.duvidosos)} par(es) duvidoso(s); "
            f"{lidos} registro(s) lido(s), {removidas} duplicata(s) removida(s) no registro, "
            f"{lidos - removidas} único(s); ensaio, nada foi movido nem gravado")
        return Saida.OK
    movidas = len(p.grupos)
    if p.grupos:
        print(f"Movendo {movidas} duplicata(s) para `{NOME_DUPLICATAS}`:")
        aplica(b, cliente, p.grupos, registro)
        p = plano(_entradas(b, cliente, consultas))
    else:
        detalhe("Nenhuma duplicata a mover.")
    _relato(p, registro, consultas, "restou")
    lidos, removidas = contagem(registro, consultas)
    if p.grupos:
        print("REPROVADO: restaram duplicatas nas coleções de execução.")
        registra_resumo(f"movido: {movidas} duplicata(s) para `{NOME_DUPLICATAS}`; restaram "
                        f"{len(p.grupos)} duplicata(s) nas coleções de execução")
        return reprova(
            "revisar no Zotero as duplicatas restantes nas coleções de execução (a execução "
            "no Zotero é do pesquisador) e repetir `python3 -m rsl corpus deduplicar "
            "--gravar`")
    detalhe(f"Registro: `{nome_do_arquivo('execucoes')}` das pastas das bases.")
    if movidas:
        registra_resumo(f"gravado: {movidas} duplicata(s) movida(s) para "
                        f"`{NOME_DUPLICATAS}`; {lidos} registro(s) lido(s), {removidas} "
                        f"duplicata(s) removida(s) no registro, {lidos - removidas} único(s)")
    else:
        registra_resumo(f"conferido: nenhuma duplicata a mover; {lidos} registro(s) "
                        f"lido(s), {removidas} duplicata(s) removida(s) no registro, "
                        f"{lidos - removidas} único(s); nada foi movido nem gravado")
    return Saida.OK


def cmd_deduplicar(ctx, a):
    # Sem as sementes: nenhuma leitura do Zotero antes da Leitura do corpus (D5).
    return deduplicar(Busca(ctx, com_zotero=False), a.gravar)
