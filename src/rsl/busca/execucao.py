"""Registro de uma execução no registro das execuções, com a conferência do retorno
declarado pela base contra o arquivo exportado, a importação para a coleção do Zotero e o
cache da exportação. `busca obter` recompõe o cache a partir da coleção viva e dos itens que
a deduplicação moveu."""

import datetime
import json
import pathlib
import tempfile

from .. import zotero as Z
from ..config import RAIZ, relativo
from ..erros import DadosInvalidos, Uso
from ..geracao import grava_atomico
from ..procedimentos import composicao_da_base
from ..saida import Saida
from . import Busca
from .importacao import importa
from .leitores import le_arquivo, ris_de
from .registro import (ESTADOS_EXCLUIDOS, STATUS_VALIDOS, chave_dedup, le_registro,
                       identificador_execucao)


def _filtros(pares):
    """{chave: valor} dos `--filtro CHAVE=VALOR`; sem nenhum é USO. Um dicionário já
    montado (autoteste e migração) passa pela mesma conferência."""
    if isinstance(pares, dict):
        filtros = {str(k).strip(): str(v).strip() for k, v in pares.items()}
        if not filtros or any(not k or not v for k, v in filtros.items()):
            raise Uso("`filtros` vazio: informe ao menos um filtro aplicado. Nada foi "
                      "registrado.")
        return filtros
    filtros = {}
    for par in pares or []:
        if "=" not in par:
            raise Uso(f"--filtro {par!r}: use CHAVE=VALOR")
        chave, valor = par.split("=", 1)
        chave, valor = chave.strip(), valor.strip()
        if not chave or not valor:
            raise Uso(f"--filtro {par!r}: chave e valor não podem ser vazios")
        if chave in filtros:
            raise Uso(f"--filtro {chave!r}: repetido")
        filtros[chave] = valor
    if not filtros:
        raise Uso("Informe ao menos um --filtro CHAVE=VALOR: o PRISMA-S exige os filtros "
                  "aplicados. Nada foi registrado.")
    return filtros


def _texto_vigente(b, sigla, expressao):
    """O texto da expressão na fonte da base, como padrão quando `--texto` não vem."""
    _, comp = composicao_da_base(b.ctx, b.d, sigla)
    return comp.texto_da_expressao(expressao)


def _registro_ou_novo(b):
    if b.registro.exists():
        dado = le_registro(b)
    else:
        dado = {"bases": {}}
    dado.setdefault("bases", {})
    for x in b.d["bases"]:
        dado["bases"].setdefault(x["id"], {"base": x["sigla"], "execucoes": []})
    return dado


def _grava_registro(b, dado):
    b.registro.parent.mkdir(parents=True, exist_ok=True)
    grava_atomico(b.registro, json.dumps(dado, ensure_ascii=False, indent=2) + "\n")


def _cache(b, sigla, identificador):
    return b.config.caminho("dados.execucoes") / sigla / f"{identificador}.ris"


def _conteudo_original(caminho, regs):
    """O texto RIS a guardar no cache: o original quando já é RIS; senão, os registros
    relidos na forma RIS."""
    if caminho.suffix.lower() == ".ris":
        # newline="": sem tradução de fim de linha, o CR isolado que a WoS usa entre os
        # valores de um mesmo campo chega ao cache como veio, e o cache é o original.
        with caminho.open(encoding="utf-8", newline="") as fh:
            return fh.read()
    return ris_de(regs)


def registrar(b, base, expressao, arquivo, retorno, data_hora=None, justificar="",
              filtros=None, texto=None, cliente=None):
    """Registra uma execução, importa a exportação e grava o cache.

    Retorno divergente sem justificativa é RECUSADO (REPROVADO): nada é gravado. Falha na
    importação interrompe sem gravar a execução; a coleção criada fica relatada e a repetição
    só acrescenta o que falta.
    """
    id_expr = b.exige_expressao(expressao)
    bd, nome = b.exige_bd(base)
    filtros = _filtros(filtros)

    caminho = pathlib.Path(arquivo)
    if not caminho.is_absolute():
        caminho = pathlib.Path.cwd() / caminho
    if not caminho.exists():
        raise DadosInvalidos(f"Arquivo não encontrado: {arquivo}")
    regs = le_arquivo(caminho)
    if not regs:
        raise DadosInvalidos(f"Nenhum registro legível em {arquivo}. Nada foi registrado.")

    lidos = len(regs)
    status, just = "valida", ""
    if retorno is None:
        raise Uso("Informe --retorno com o número que a base exibiu. Nada foi registrado.")
    if int(retorno) != lidos:
        if not justificar:
            print(f"RECUSADO: a base declarou {retorno} registros e o arquivo traz {lidos}.\n"
                  "  Arquivo trocado, exportação parcial ou teto de retorno da base.\n"
                  "  Se a diferença for conhecida e aceitável, repita com --justificar "
                  "\"motivo\".")
            return Saida.REPROVADO
        status, just = "divergente_justificada", justificar.strip()

    agora = data_hora or datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    dia = agora[:10]
    ident = identificador_execucao(nome, id_expr, agora, regs)
    texto = (texto or "").strip() or _texto_vigente(b, nome, id_expr)

    dado = _registro_ou_novo(b)
    item = dado.setdefault("bases", {}).setdefault(bd, {"base": nome, "execucoes": []})
    if not isinstance(item, dict):
        raise DadosInvalidos(f"{relativo(b.registro)}: a base {bd} não é um objeto")
    execucoes = item.setdefault("execucoes", [])
    if not isinstance(execucoes, list):
        raise DadosInvalidos(f"{relativo(b.registro)}: {bd} sem a lista `execucoes`")
    achado = next((e for e in execucoes
                   if isinstance(e, dict) and e.get("identificador") == ident), None)
    if achado and int(achado.get("duplicatas_removidas") or 0) > 0:
        raise DadosInvalidos(
            f"{bd}/{achado.get('id')} já passou pela deduplicação "
            f"({achado['duplicatas_removidas']} removida(s)); repetir a importação reimportaria a "
            f"duplicata. Use `busca obter` para recompor o cache")

    cliente = cliente or Z.cliente(b.ctx)
    biblioteca, busca = Z.colecao_das_buscas(b.ctx, cliente)
    base_col = Z.garante(cliente, biblioteca, busca, nome)
    nome_col = f"{ident} {nome} {id_expr} {dia}"
    colecao = Z.garante(cliente, biblioteca, base_col, nome_col, identificador=ident)
    importa(cliente, biblioteca, colecao, regs)
    Z.grava_texto(_cache(b, nome, ident), _conteudo_original(caminho, regs), cliente.chave)

    if achado is None:
        ids = {e.get("id") for e in execucoes if isinstance(e, dict)}
        n = 1
        while f"EX{n}" in ids:
            n += 1
        achado = {"id": f"EX{n}", "identificador": ident, "duplicatas": [],
                  "duplicatas_removidas": 0}
        execucoes.append(achado)
    achado.update({
        "expressao": id_expr,
        "texto": texto,
        "filtros": filtros,
        "data_hora": agora,
        "retorno": int(retorno),
        "registros_lidos": lidos,
        "colecao_zotero": colecao,
        "status": status,
        "justificativa_divergencia": just,
    })
    _grava_registro(b, dado)

    print(f"Execução registrada em {relativo(b.registro)}:\n"
          f"  {bd} {achado['id']} — {nome} {id_expr} em {agora}\n"
          f"  identificador {ident}; coleção Zotero {colecao}\n"
          f"  retorno declarado {retorno}, registros lidos {lidos} — {status}")
    if status != "valida":
        print(f"  divergência justificada: {just}")
    print("  A data oficial de execução continua sendo a do cronograma.")
    return Saida.OK


def _execucoes(b, sigla, expressao):
    bd, _ = b.exige_bd(sigla)
    dado = le_registro(b)
    base = (dado.get("bases") or {}).get(bd) or {}
    return [e for e in base.get("execucoes") or []
            if isinstance(e, dict) and e.get("expressao") == expressao
            and (e.get("status") or "valida") in STATUS_VALIDOS
            and (e.get("estado") or "") not in ESTADOS_EXCLUIDOS]


def _ris_do_item(cliente, biblioteca, item):
    caminho = f"{biblioteca}/items/{item}?format=ris"
    status, h, texto = cliente.pedido("GET", caminho)
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        raise DadosInvalidos(f"item {item}, registrado em `duplicatas`, não existe mais na "
                             f"biblioteca ({rotulo}); o cache não foi alterado")
    if status != 200:
        raise Z.FonteExterna(f"resposta HTTP {status} em {rotulo}")
    Z._sem_espera(h, rotulo)
    return texto


def obter(b, base, expressao, execucao=None, cliente=None):
    """Recompõe o cache da execução: a coleção viva mais os itens que `duplicatas` registra.

    Exige `registros_lidos` registros e não sobrescreve o cache anterior quando a conta não
    fecha."""
    id_expr = b.exige_expressao(expressao)
    bd, sigla = b.exige_bd(base)
    candidatas = _execucoes(b, sigla, id_expr)
    if execucao:
        candidatas = [e for e in candidatas if e.get("id") == execucao]
    if len(candidatas) != 1:
        ids = ", ".join(str(e.get("id")) for e in candidatas) or "nenhuma"
        raise DadosInvalidos(f"{sigla} {id_expr}: {len(candidatas)} execução(ões) no registro "
                             f"({ids}); use --execucao <id> para escolher uma")
    c = candidatas[0]
    ident = str(c.get("identificador") or "").strip()
    if not ident:
        raise DadosInvalidos(f"{bd}/{c.get('id')} sem identificador: reimporte a execução "
                             f"com  python3 -m rsl busca importar")

    cliente = cliente or Z.cliente(b.ctx)
    biblioteca, busca = Z.colecao_das_buscas(b.ctx, cliente)
    base_col = Z.subcolecao(cliente, biblioteca, busca, sigla)
    colecao = Z.subcolecao(cliente, biblioteca, base_col, "", identificador=ident)
    with tempfile.TemporaryDirectory() as tmp:
        provisorio = pathlib.Path(tmp) / "execucao.ris"
        Z.obtem_exportacao(cliente, biblioteca, colecao, provisorio)
        partes = [provisorio.read_text(encoding="utf-8")]
    for d in c.get("duplicatas") or []:
        if not isinstance(d, dict) or not d.get("item"):
            continue
        partes.append(_ris_do_item(cliente, biblioteca, d["item"]).strip("\n"))
    texto = "\n\n".join(p for p in partes if p.strip()) + "\n"
    n = sum(1 for linha in texto.splitlines() if linha.startswith("ER  -"))
    if n != int(c.get("registros_lidos", -1)):
        raise DadosInvalidos(
            f"{bd}/{c.get('id')}: o cache recomposto tem {n} registros e o registro diz "
            f"{c.get('registros_lidos')}; nada foi gravado")
    Z.grava_texto(_cache(b, sigla, ident), texto, cliente.chave)
    print(f"Cache recomposto: {relativo(_cache(b, sigla, ident))} — {n} registros "
          f"({len(c.get('duplicatas') or [])} movido(s) pela deduplicação).")
    return Saida.OK


def cmd_importar(ctx, a):
    return registrar(Busca(ctx), a.base, a.expressao, a.arquivo, a.retorno, a.data_hora,
                     a.justificar, a.filtro, a.texto)


def cmd_obter(ctx, a):
    return obter(Busca(ctx), a.base, a.expressao, a.execucao)
