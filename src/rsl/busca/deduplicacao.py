"""Deduplicação dos registros recuperados, feita sobre as coleções de execução do Zotero.

A identidade é a mesma das análises: DOI normalizado ou, sem DOI, título normalizado. A
primeira ocorrência na ordem do corpus permanece na coleção da execução; as demais são
movidas para a subcoleção `duplicatas` da coleção das buscas. Nada é apagado da biblioteca,
e a contagem de removidas fica no registro da execução.
"""

from .. import zotero as Z
from ..config import relativo
from ..erros import DadosInvalidos, FonteExterna
from ..saida import Saida
from . import Busca
from .execucao import _grava_registro
from .importacao import chave_vazia
from .registro import chave_dedup, le_registro

NOME_DUPLICATAS = "duplicatas"


def _entradas(b, cliente, registro):
    """Os itens das coleções de execução, na ordem do corpus (bases do protocolo, execuções
    do registro), com a coleção de onde vieram."""
    biblioteca, busca = Z.colecao_das_buscas(b.ctx, cliente)
    entradas = []
    for base in b.d["bases"]:
        bd, sigla = base["id"], base["sigla"]
        execucoes = ((registro.get("bases") or {}).get(bd) or {}).get("execucoes") or []
        if not execucoes:
            continue
        base_col = Z.subcolecao(cliente, biblioteca, busca, sigla)
        for e in execucoes:
            if not isinstance(e, dict) or not e.get("identificador"):
                continue
            col = Z.subcolecao(cliente, biblioteca, base_col, "",
                               identificador=e["identificador"])
            doc = Z.le_colecao(cliente, biblioteca, col)
            for item in doc["itens"]:
                campos = Z.campos(item)
                entradas.append({
                    "bd": bd, "base": sigla, "execucao": e.get("id"),
                    "identificador": e["identificador"], "colecao": col,
                    "item": item, "campos": campos,
                })
    return entradas


def plano(entradas):
    """[(mantido, movido, chave)]: a primeira ocorrência fica, as demais são duplicatas."""
    vistos, grupos = {}, []
    for e in entradas:
        if chave_vazia({"doi": e["campos"]["doi"], "titulo": e["campos"]["titulo"]}):
            continue
        k = chave_dedup({"doi": e["campos"]["doi"], "titulo": e["campos"]["titulo"]})
        if k in vistos:
            grupos.append((vistos[k], e, k))
        else:
            vistos[k] = e
    return grupos


def _execucao(registro, bd, ident):
    base = (registro.get("bases") or {}).get(bd) or {}
    return next((e for e in base.get("execucoes") or []
                 if isinstance(e, dict) and e.get("id") == ident), None)


def aplica(b, cliente, grupos, registro):
    """Move os itens do plano, um pedido por vez, e grava o registro a cada movimento."""
    if not grupos:
        return []
    biblioteca, busca = Z.colecao_das_buscas(b.ctx, cliente)
    duplicatas = Z.garante(cliente, biblioteca, busca, NOME_DUPLICATAS)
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
        e = _execucao(registro, movido["bd"], movido["execucao"])
        if e is None:
            raise DadosInvalidos(f"execução {movido['bd']}/{movido['execucao']} desapareceu "
                                 f"do registro durante a deduplicação")
        e.setdefault("duplicatas", []).append(
            {"item": c["chave_item"], "mantido": mantido["campos"]["chave_item"]})
        e["duplicatas_removidas"] = len(e["duplicatas"])
        _grava_registro(b, registro)
        feitos.append((mantido, movido, chave))
        print(f"  movido: {c['chave_item']} ({c['doi'] or c['titulo'][:50]!r}) — "
              f"{movido['base']} {movido['execucao']} → {NOME_DUPLICATAS}")
        if h.get("backoff") or h.get("retry-after"):
            raise FonteExterna(
                f"item {c['chave_item']} movido e o Zotero pediu espera "
                f"({h.get('backoff') or h.get('retry-after')} s): nenhum pedido depois dele")
    return feitos


def _relato(grupos, registro, b):
    print(f"Duplicatas encontradas: {len(grupos)}.")
    for mantido, movido, chave in grupos:
        print(f"  {chave}: fica {mantido['campos']['chave_item']} "
              f"({mantido['base']} {mantido['execucao']}); moveria "
              f"{movido['campos']['chave_item']} ({movido['base']} {movido['execucao']})")
    lidos = removidas = 0
    for base in (registro.get("bases") or {}).values():
        for e in base.get("execucoes") or []:
            if isinstance(e, dict):
                lidos += int(e.get("registros_lidos") or 0)
                removidas += int(e.get("duplicatas_removidas") or 0)
    print(f"Registros lidos: {lidos}; duplicatas removidas: {removidas}; "
          f"únicos: {lidos - removidas}.")


def deduplicar(b, gravar=False, cliente=None):
    registro = le_registro(b)
    cliente = cliente or Z.cliente(b.ctx)
    entradas = _entradas(b, cliente, registro)
    grupos = plano(entradas)
    _relato(grupos, registro, b)
    if not gravar:
        print("Ensaio seco: nada foi movido nem gravado. Repita com --gravar.")
        return Saida.OK
    if not grupos:
        print("Nenhuma duplicata a mover.")
        return Saida.OK
    aplica(b, cliente, grupos, registro)
    restantes = plano(_entradas(b, cliente, registro))
    if restantes:
        _relato(restantes, registro, b)
        print("REPROVADO: restaram duplicatas nas coleções de execução.")
        return Saida.REPROVADO
    print(f"Registro atualizado em {relativo(b.registro)}.")
    return Saida.OK


def cmd_deduplicar(ctx, a):
    return deduplicar(Busca(ctx), a.gravar)
