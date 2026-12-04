"""Registro de uma execução no registro das execuções, com a conferência do retorno
declarado pela base contra o arquivo exportado, a importação para a coleção do Zotero e o
cache da exportação. `busca obter` recompõe o cache a partir da coleção viva e dos itens que
a deduplicação moveu."""

import datetime
import json
import pathlib
import tempfile
import tomllib

from .. import zotero as Z
from ..config import RAIZ, relativo
from ..erros import DadosInvalidos, ErroRSL, Recusas, Reprovado, Uso
from ..geracao import grava_atomico
from ..procedimentos import composicao_da_base
from ..saida import Saida
from . import Busca
from .importacao import importa
from .leitores import le_arquivo, ris_de
from .registro import (ESTADOS_EXCLUIDOS, STATUS_VALIDOS, chave_dedup, le_registro,
                       identificador_execucao, vazia)


def _filtros(pares, sem_filtro=False):
    """{chave: valor} dos `--filtro CHAVE=VALOR`; sem nenhum é USO, salvo `--sem-filtro`,
    que declara a execução sem filtro e grava `filtros` vazio. Um dicionário já montado
    (autoteste e migração) passa pela mesma conferência."""
    if isinstance(pares, dict):
        filtros = {str(k).strip(): str(v).strip() for k, v in pares.items()}
        if any(not k or not v for k, v in filtros.items()):
            raise Uso("`filtros` com chave ou valor vazio. Nada foi registrado.")
        if sem_filtro and filtros:
            raise Uso("`sem_filtro` com `filtros`: declare um ou outro. Nada foi registrado.")
        if not filtros and not sem_filtro:
            raise Uso("`filtros` vazio: informe os filtros aplicados ou `sem_filtro`. Nada "
                      "foi registrado.")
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
    if sem_filtro and filtros:
        raise Uso("--sem-filtro com --filtro: declare um ou outro. Nada foi registrado.")
    if not filtros and not sem_filtro:
        raise Uso("Informe os filtros aplicados com --filtro CHAVE=VALOR, ou --sem-filtro "
                  "quando a base se executa sem filtro. Nada foi registrado.")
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


class Divergente(Reprovado):
    """Retorno declarado diferente do lido, sem justificativa: a execução é recusada."""


def problemas_defasagem(ctx, d, sigla, ligada=True):
    """[texto] das divergências entre a execução e a geração, pelas conferências que já
    existem: cada STR do protocolo contra a STR gerada do quadro e o procedimento gravado da
    base da execução contra a geração. A STR defasada bloqueia toda base; o procedimento
    defasado bloqueia só a sua. `ligada=False` desliga a guarda (para o autoteste provar que
    o caso falharia sem ela)."""
    if not ligada:
        return []
    from ..geracao import problemas_str                            # noqa: PLC0415
    from ..procedimentos import problemas_igualdade                 # noqa: PLC0415
    return list(problemas_str(d)) + [texto for s, texto in problemas_igualdade(ctx, d)
                                     if s == sigla]


def exige_arquivo_ou_retorno_zero(arquivo, retorno):
    """Sem ARQUIVO, só a execução de retorno zero. Nomeada para o autoteste desligá-la e provar
    que o caso falharia sem a guarda."""
    if (arquivo is None or str(arquivo) == "") and int(retorno or 0) != 0:
        raise Uso("Sem ARQUIVO só se registra a execução de retorno zero (--retorno 0). "
                  "Nada foi registrado.")


def prepara(b, base, expressao, arquivo, retorno, data_hora=None, justificar="",
            filtros=None, texto=None, sem_filtro=False):
    """A execução conferida pelas regras que não dependem do Zotero: expressão, base,
    filtros, arquivo legível, retorno contra o arquivo, defasagem da STR e do procedimento
    da base, texto e identificador. Nada grava e não acessa o Zotero.

    Sem ARQUIVO, só aceita a execução de retorno zero: valem regs vazios, `registros_lidos`
    zero e o texto no lugar das chaves do identificador (design, decisões 2 e 4). A guarda de
    defasagem e a exigência de texto continuam valendo."""
    id_expr = b.exige_expressao(expressao)
    bd, nome = b.exige_bd(base)
    filtros = _filtros(filtros, sem_filtro)

    if retorno is None:
        raise Uso("Informe --retorno com o número que a base exibiu. Nada foi registrado.")
    sem_arquivo = arquivo is None or str(arquivo) == ""
    exige_arquivo_ou_retorno_zero(arquivo, retorno)
    if sem_arquivo:
        caminho, regs = None, []
    else:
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
    if int(retorno) != lidos:
        if not justificar:
            raise Divergente(f"RECUSADO: a base declarou {retorno} registros e o arquivo traz "
                             f"{lidos}.\n  Arquivo trocado, exportação parcial ou teto de "
                             f"retorno da base.\n  Se a diferença for conhecida e aceitável, "
                             f"repita com --justificar \"motivo\".")
        status, just = "divergente_justificada", justificar.strip()

    defasagem = problemas_defasagem(b.ctx, b.d, nome)
    if defasagem:
        raise Reprovado(
            f"importação recusada: a execução da {nome} não corresponde à geração, e nada "
            f"foi registrado nem levado ao Zotero:\n" +
            "\n".join(f"  - {x}" for x in defasagem))

    agora = data_hora or datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    texto = (texto or "").strip() or _texto_vigente(b, nome, id_expr)
    ident = identificador_execucao(nome, id_expr, agora, regs, texto=texto)
    return {"bd": bd, "nome": nome, "id_expr": id_expr, "filtros": filtros,
            "caminho": caminho, "regs": regs, "lidos": lidos, "status": status,
            "justificativa": just, "agora": agora, "identificador": ident, "texto": texto,
            "retorno": int(retorno)}


def registrada(b, p):
    """A execução de identificador `p["identificador"]` já está no registro das execuções."""
    if not b.registro.exists():
        return None
    base = ((le_registro(b).get("bases") or {}).get(p["bd"]) or {})
    return next((e for e in base.get("execucoes") or []
                 if isinstance(e, dict) and e.get("identificador") == p["identificador"]),
                None)


def importa_preparada(b, p, cliente=None):
    """Importa a execução preparada para a coleção do Zotero, grava o cache e registra a
    execução. Falha na importação interrompe sem gravar a execução; a coleção criada fica, e
    a repetição só acrescenta o que falta.

    A execução de retorno zero não acessa o Zotero, não cria coleção e não grava cache: a
    entrada sai com `colecao_zotero` vazio, e o cliente só é construído nas execuções com
    registros (design, decisão 5)."""
    bd, nome, id_expr, ident = p["bd"], p["nome"], p["id_expr"], p["identificador"]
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

    if p["lidos"] == 0:
        colecao = ""
    else:
        cliente = cliente or Z.cliente(b.ctx)
        biblioteca, busca = Z.colecao_das_buscas(b.ctx, cliente)
        base_col = Z.garante(cliente, biblioteca, busca, nome)
        nome_col = f"{ident} {nome} {id_expr} {p['agora'][:10]}"
        colecao = Z.garante(cliente, biblioteca, base_col, nome_col, identificador=ident)
        importa(cliente, biblioteca, colecao, p["regs"])
        Z.grava_texto(_cache(b, nome, ident), _conteudo_original(p["caminho"], p["regs"]),
                      cliente.chave)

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
        "texto": p["texto"],
        "filtros": p["filtros"],
        "data_hora": p["agora"],
        "retorno": p["retorno"],
        "registros_lidos": p["lidos"],
        "colecao_zotero": colecao,
        "status": p["status"],
        "justificativa_divergencia": p["justificativa"],
    })
    _grava_registro(b, dado)

    print(f"Execução registrada em {relativo(b.registro)}:\n"
          f"  {bd} {achado['id']} — {nome} {id_expr} em {p['agora']}\n"
          f"  identificador {ident}; coleção Zotero {colecao or '— (sem exportação)'}\n"
          f"  retorno declarado {p['retorno']}, registros lidos {p['lidos']} — {p['status']}")
    if p["status"] != "valida":
        print(f"  divergência justificada: {p['justificativa']}")
    return achado


def registrar(b, base, expressao, arquivo, retorno, data_hora=None, justificar="",
              filtros=None, texto=None, cliente=None, sem_filtro=False):
    """Registra uma execução, importa a exportação e grava o cache.

    Retorno divergente sem justificativa é RECUSADO (REPROVADO): nada é gravado. STR ou
    procedimento da base defasados também recusam antes do Zotero (REPROVADO). Falha na
    importação interrompe sem gravar a execução; a coleção criada fica relatada e a repetição
    só acrescenta o que falta.
    """
    try:
        p = prepara(b, base, expressao, arquivo, retorno, data_hora, justificar, filtros,
                    texto, sem_filtro)
    except Divergente as e:
        print(e)
        return Saida.REPROVADO
    importa_preparada(b, p, cliente)
    print("  A data oficial de execução continua sendo a do cronograma.")
    return Saida.OK


# ------------------------------------------------------------------ manifesto
OBRIGATORIOS_DO_MANIFESTO = ("base", "expressao", "retorno", "data_hora", "filtros")
OPCIONAIS_DO_MANIFESTO = ("texto", "justificar", "sem_filtro")


def _entrada_do_manifesto(e):
    """Os argumentos da importação individual de uma `[[execucoes]]` do manifesto.

    `arquivo` é obrigatório salvo na entrada de retorno zero, em que é dispensado. Sem ele e
    com retorno diferente de zero, a entrada é recusada por USO."""
    if not isinstance(e, dict):
        raise Uso("entrada que não é tabela")
    admitidos = OBRIGATORIOS_DO_MANIFESTO + ("arquivo",) + OPCIONAIS_DO_MANIFESTO
    fora = sorted(set(e) - set(admitidos))
    if fora:
        raise Uso(f"campo(s) {fora} fora do manifesto (admitidos: {list(admitidos)})")
    faltam = [c for c in OBRIGATORIOS_DO_MANIFESTO if c not in e]
    if faltam:
        raise Uso(f"falta(m) {faltam}")
    data_hora = e["data_hora"]
    if isinstance(data_hora, (datetime.datetime, datetime.date)):
        data_hora = data_hora.isoformat()
    if not isinstance(data_hora, str) or not data_hora.strip():
        raise Uso(f"`data_hora` = {e['data_hora']!r}: data e hora ISO 8601")
    if not isinstance(e["retorno"], int) or isinstance(e["retorno"], bool):
        raise Uso(f"`retorno` = {e['retorno']!r}: inteiro")
    if "arquivo" not in e:
        exige_arquivo_ou_retorno_zero(None, e["retorno"])
    if not isinstance(e["filtros"], dict):
        raise Uso(f"`filtros` = {e['filtros']!r}: tabela {{ CHAVE = \"VALOR\" }}")
    if "sem_filtro" in e and not isinstance(e["sem_filtro"], bool):
        raise Uso(f"`sem_filtro` = {e['sem_filtro']!r}: booleano")
    for c in ("base", "expressao", "arquivo", "texto", "justificar"):
        if c in e and not isinstance(e[c], str):
            raise Uso(f"`{c}` = {e[c]!r}: texto")
    return dict(base=e["base"], expressao=e["expressao"], arquivo=e.get("arquivo"),
                retorno=e["retorno"], data_hora=data_hora,
                justificar=e.get("justificar", ""), filtros=e["filtros"],
                texto=e.get("texto"), sem_filtro=e.get("sem_filtro", False))


def _rotulo(i, e):
    if isinstance(e, dict):
        return f"execucoes[{i}] ({e.get('base')} {e.get('expressao')} {e.get('arquivo')})"
    return f"execucoes[{i}]"


def le_manifesto(manifesto):
    arq = pathlib.Path(manifesto)
    arq = arq if arq.is_absolute() else pathlib.Path.cwd() / arq
    try:
        dado = tomllib.loads(arq.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise DadosInvalidos(f"--lote {manifesto!r} não existe") from None
    except tomllib.TOMLDecodeError as e:
        raise DadosInvalidos(f"--lote {manifesto!r} não é TOML válido ({e})") from None
    entradas = dado.get("execucoes")
    fora = sorted(set(dado) - {"execucoes"})
    if fora or not isinstance(entradas, list) or not entradas:
        raise DadosInvalidos(f"--lote {manifesto!r}: o manifesto tem só `[[execucoes]]`, ao "
                             f"menos uma" + (f"; fora: {fora}" if fora else ""))
    return entradas


def importar_lote(b, manifesto, cliente=None):
    """Importa as execuções do manifesto, uma por vez, na ordem. Confere todas antes de
    acessar o Zotero (uma recusa impede todas); pula a já registrada; para, sem nova
    tentativa, na primeira falha de fonte externa, listando as que faltam."""
    entradas = le_manifesto(manifesto)
    preparadas, recusas = [], []
    for i, e in enumerate(entradas, 1):
        try:
            preparadas.append((_rotulo(i, e), prepara(b, **_entrada_do_manifesto(e))))
        except ErroRSL as erro:
            recusas.append((_rotulo(i, e), erro))
    if recusas:
        raise Recusas(f"{len(recusas)} entrada(s) recusada(s) em {manifesto}; nenhuma foi "
                      f"importada, e o Zotero não foi acessado:", recusas)
    importadas, puladas = [], []
    for j, (rotulo, p) in enumerate(preparadas):
        ja = registrada(b, p)
        if ja is not None:
            puladas.append(rotulo)
            print(f"Pulada, já registrada como {p['bd']}/{ja.get('id')}: {rotulo}.")
            continue
        try:
            if p["lidos"]:
                cliente = cliente or Z.cliente(b.ctx)
            importa_preparada(b, p, cliente)
        except ErroRSL as erro:
            faltam = [r for r, _ in preparadas[j:]]
            print(f"Importadas nesta chamada: {len(importadas)}; puladas: {len(puladas)}.")
            print("Não importadas (repetir o manifesto retoma daqui, pulando as "
                  "registradas):\n" + "\n".join(f"  - {r}" for r in faltam))
            raise erro
        importadas.append(rotulo)
    print(f"Manifesto {manifesto}: {len(importadas)} importada(s), {len(puladas)} pulada(s) "
          f"por já registrada(s).")
    print("  A data oficial de execução continua sendo a do cronograma.")
    return Saida.OK


def recusa_lote_com_individual(a):
    """`--lote` com argumento posicional ou opção da importação individual sai com USO,
    nomeando-os; sem `--lote`, BASE e EXPRESSAO são exigidos, `--retorno` é obrigatório e
    ARQUIVO só se dispensa com retorno zero. Nomeada para que o autoteste a desligue e prove
    que o caso falharia."""
    individuais = [nome for nome, valor in (
        ("BASE", a.base), ("EXPRESSAO", a.expressao), ("ARQUIVO", a.arquivo),
        ("--retorno", a.retorno is not None), ("--data-hora", a.data_hora),
        ("--texto", a.texto), ("--filtro", a.filtro), ("--sem-filtro", a.sem_filtro),
        ("--justificar", a.justificar))
        if valor]
    if a.lote is not None and individuais:
        raise Uso(f"--lote com {', '.join(individuais)}: o manifesto declara cada execução "
                  f"e os seus campos. Nada foi importado")
    if a.lote is None and not (a.base and a.expressao):
        raise Uso("falta BASE EXPRESSAO, ou --lote MANIFESTO")
    if a.lote is None and a.retorno is None:
        raise Uso("falta --retorno, o número que a base exibiu. Nada foi registrado.")
    if a.lote is None:
        exige_arquivo_ou_retorno_zero(a.arquivo, a.retorno)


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
    if vazia(c):
        print(f"{bd}/{c.get('id')}: execução de retorno zero, sem exportação a reobter; "
              f"o Zotero não foi acessado.")
        return Saida.OK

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
    recusa_lote_com_individual(a)
    if a.lote is not None:
        return importar_lote(Busca(ctx), a.lote)
    return registrar(Busca(ctx), a.base, a.expressao, a.arquivo, a.retorno, a.data_hora,
                     a.justificar, a.filtro, a.texto, sem_filtro=a.sem_filtro)


def cmd_obter(ctx, a):
    return obter(Busca(ctx), a.base, a.expressao, a.execucao)
