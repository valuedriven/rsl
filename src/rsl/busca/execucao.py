"""Registro de uma execução no registro das execuções, com a conferência do retorno
declarado pela base contra o arquivo exportado, a importação para a coleção do Zotero e o
cache da exportação. `buscas obter` recompõe o cache a partir da coleção viva e dos itens que
a deduplicação moveu."""

import datetime
import json
import pathlib

from .. import achados
from ..integracoes.zotero import biblioteca as ZB
from ..arquivos import TOMLDecodeError, caminho_do_manifesto, le_toml
from ..erros import DadosInvalidos, ErroRSL, FonteExterna, Recusas, Reprovado, Uso
from ..adaptadores import da_base
from ..adaptadores import arquivo as nome_do_arquivo
from ..saida import Saida, detalhe, registra_resumo, reprova
from . import Busca
from .copias import baixa_execucao
from .importacao import importa
from ..adaptadores import le_exportacao
from .registro import (EXPURGADA, caminho_do_cache, caminho_do_registro, exige_ativa,
                       identificador_execucao, problemas_defasagem, versao_ativa, vazia)


def _filtros(pares, sem_filtro=False):
    """{chave: valor} dos `--filtro CAMPO=VALOR`; sem nenhum é USO, salvo `--sem-filtro`,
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
            raise Uso(f"--filtro {par!r}: use CAMPO=VALOR")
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
        raise Uso("Informe os filtros aplicados com --filtro CAMPO=VALOR, ou --sem-filtro "
                  "quando a base se executa sem filtro. Nada foi registrado.")
    return filtros


def _texto_vigente(b, sigla, expressao):
    """O texto da expressão na fonte da base, como padrão quando `--texto` não vem."""
    comp = da_base(b.ctx, b.d, sigla).composicao
    return comp.texto_da_expressao(expressao)


def _onde(b, sigla):
    """O `execucoes.toml` da base, para as mensagens."""
    return b.config.relativo(caminho_do_registro(b.config, sigla))


NOME_OBSOLETAS = "obsoletas"
NOME_DUPLICATAS = "duplicatas"


def _nome_lido(cliente, biblioteca, chave, nomes):
    """O nome da coleção, lido só quando fora do mapa das coleções das buscas; falha de
    leitura volta como a própria chave, para o relato não interromper o plano."""
    if chave in nomes:
        return nomes[chave]
    caminho = f"{biblioteca}/collections/{chave}"
    try:
        status, _, texto = cliente.pedido("GET", caminho, aceitar=(404,))
        doc = json.loads(texto) if status == 200 else {}
        nome = str((doc.get("data") or {}).get("name") or "")
    except (ErroRSL, json.JSONDecodeError, AttributeError):
        nome = ""
    nomes[chave] = nome or chave
    return nomes[chave]


def _plano_do_expurgo(b, cliente, vencidas, biblioteca, busca):
    """(colecoes, itens, nomes) do expurgo: lê as coleções vencidas e classifica os itens.

    `colecoes` é [(consulta, itens)]; `itens` é {chave: (item, motivo ou None)}; `nomes` é
    {chave: nome} das coleções conhecidas."""
    nomes = {}

    def registra(filhas):
        for k, n in filhas:
            nomes[k] = n

    registra(ZB.subcolecoes(cliente, biblioteca, busca))
    for k, n in list(nomes.items()):
        if n not in (NOME_OBSOLETAS, NOME_DUPLICATAS):
            registra(ZB.subcolecoes(cliente, biblioteca, k))
    duplicatas = next((k for k, n in nomes.items() if n == NOME_DUPLICATAS), None)
    sementes = b.ctx.config.valor("zotero.seeds_collection")
    nomes.setdefault(sementes, "sementes")
    colecoes = []
    itens = {}
    for c in vencidas:
        chave = str(c.get("colecao_zotero") or "")
        if not chave:
            continue
        doc = ZB.le_colecao(cliente, biblioteca, chave)
        colecoes.append((c, doc["itens"]))
        for item in doc["itens"]:
            item = item if isinstance(item, dict) else {}
            k = str(item.get("key") or (item.get("data") or {}).get("key") or "")
            if k and k not in itens:
                itens[k] = item
    expurgo = {str(c.get("colecao_zotero")) for c in vencidas if c.get("colecao_zotero")}
    vencidas_ids = set()
    for c in vencidas:
        bd = b.bd_de.get(c.get("base"))
        vencidas_ids.add((bd, c.get("execucao_id")))
    em_duplicatas = set()
    for c in b.registro.consultas():
        if (b.bd_de.get(c.get("base")), c.get("execucao_id")) in vencidas_ids:
            continue
        if c.get("estado") == EXPURGADA:
            continue
        for d in c.get("duplicatas") or []:
            if isinstance(d, dict) and d.get("item"):
                em_duplicatas.add(str(d["item"]))
    plano = {}
    for k, item in itens.items():
        dado_item = item.get("data") or {}
        colecoes_do_item = {str(x) for x in dado_item.get("collections") or []}
        if (duplicatas and duplicatas in colecoes_do_item) or k in em_duplicatas:
            plano[k] = (item, "em `duplicatas` de execução preservada")
        elif sementes in colecoes_do_item:
            plano[k] = (item, "na coleção de sementes")
        else:
            fora = [x for x in colecoes_do_item if x not in expurgo]
            if fora:
                plano[k] = (item, "também na coleção "
                            + ", ".join(_nome_lido(cliente, biblioteca, x, nomes)
                                        for x in sorted(fora)))
            elif not colecoes_do_item:
                plano[k] = (item, "sem coleção no Zotero")
            else:
                plano[k] = (item, None)
    return colecoes, plano, nomes


def cmd_expurgar(ctx, a):
    """Planeja e, com `--gravar`, apaga itens e coleções das versões vencidas do escopo."""
    b = Busca(ctx)
    todas, pares = _pares_do_registro(b, a.base, a.expressao)
    alvo = {par for par, _ in pares}
    _, vencidas, _, _ = versao_ativa(todas)
    vencidas = [c for c in vencidas if (c.get("base"), c.get("expressao")) in alvo]
    onde = _onde(b, vencidas[0]["base"]) if vencidas else "as pastas das bases"
    print(f"Expurgo das versões — {onde}")
    if not vencidas:
        print("Nenhuma execução vencida no escopo; nada a expurgar.")
        registra_resumo("conferido: nenhuma execução vencida no escopo; nada foi apagado no "
                        "Zotero nem gravado no registro")
        return Saida.OK

    cliente = None
    colecoes, plano = [], {}
    if any(c.get("colecao_zotero") for c in vencidas):
        cliente = b.ctx.integracoes.zotero()
        biblioteca, busca = ZB.colecao_das_buscas(b.ctx, cliente)
        colecoes, plano, _ = _plano_do_expurgo(b, cliente, vencidas, biblioteca, busca)
    apagar = sorted(k for k, (_, motivo) in plano.items() if motivo is None)
    manter = sorted(k for k, (_, motivo) in plano.items() if motivo is not None)

    print(f"\nColeções vencidas no escopo ({len(colecoes)}):")
    for c, itens in colecoes:
        print(f"  {c.get('execucao')} ({c.get('colecao_zotero')}) — {c.get('base')} "
              f"{c.get('expressao')}, {len(itens)} item(ns)")
    print(f"\nItens a apagar ({len(apagar)}):")
    for k in apagar:
        item = plano[k][0]
        print(f"  {k} — {(item.get('data') or {}).get('title') or '(sem título)'}")
    print(f"\nItens mantidos ({len(manter)}), com o motivo:")
    for k in manter:
        item, motivo = plano[k]
        print(f"  {k} — {(item.get('data') or {}).get('title') or '(sem título)'} — {motivo}")
    if not a.gravar:
        print("\nSem --gravar: nada foi apagado no Zotero nem gravado no registro.")
        registra_resumo(
            f"conferido: expurgo planejado ({len(colecoes)} coleção(ões), {len(apagar)} "
            f"item(ns) a apagar, {len(manter)} mantido(s)); ensaio, nada foi apagado no "
            f"Zotero nem gravado no registro")
        return Saida.OK

    versao = None
    if apagar:
        _, versao = ZB.versao_biblioteca(cliente, biblioteca)
    for i in range(0, len(apagar), 50):
        lote = apagar[i:i + 50]
        _, atual = ZB.versao_biblioteca(cliente, biblioteca)
        if versao is not None and atual != versao:
            raise FonteExterna(
                f"a biblioteca mudou desde o plano; o lote {i // 50 + 1} "
                f"({len(lote)} item(ns), começa em {lote[0]}) não foi executado e nada foi "
                f"repetido")
        h = ZB.apagar_itens(cliente, biblioteca, lote, atual)
        try:
            versao = int(h["last-modified-version"])
        except (KeyError, TypeError, ValueError):
            _, versao = ZB.versao_biblioteca(cliente, biblioteca)
        for k in lote:
            existe, lixeira = ZB.item_na_lixeira(cliente, biblioteca, k)
            if lixeira:
                print(f"  item na lixeira (não esvaziada): {k}")
            elif existe:
                print(f"  item ainda presente na biblioteca: {k}")

    for c, _ in colecoes:
        chave = str(c.get("colecao_zotero"))
        ZB.apagar_colecao(cliente, biblioteca, chave)
        print(f"  coleção apagada: {c.get('execucao')} ({chave})")
    for c in vencidas:
        e = b.registro.entrada(c.get("base"), c.get("execucao_id"))
        if e is None:
            raise DadosInvalidos(f"execução {c.get('execucao')} desapareceu do registro "
                                 f"durante o expurgo")
        b.registro.marca(c.get("base"), c.get("execucao_id"), EXPURGADA)
        b.registro.salva()
        print(f"  expurgada: {c.get('execucao')} ({c.get('base')} {c.get('expressao')})")
    print(f"\nExpurgo gravado: {len(colecoes)} coleção(ões), {len(apagar)} item(ns) "
          f"apagado(s), {len(manter)} mantido(s).")
    registra_resumo(f"gravado: expurgo; {len(colecoes)} coleção(ões), {len(apagar)} "
                    f"item(ns) apagado(s), {len(manter)} mantido(s)")
    return Saida.OK


def _move_vencidas(b, cliente, escopo):
    """Acerta as coleções de `obsoletas`: move as vencidas e devolve as ativas.

    `escopo` é [(sigla, expressao)]; só as execuções desses pares entram. A coleção que já
    está em `obsoletas` não é movida de novo, e a coleção da ativa encontrada ali volta para
    a subcoleção da base. O cliente só é construído quando há coleção a acertar."""
    todas = b.registro.consultas()
    ativas, vencidas, _, _ = versao_ativa(todas)
    alvo = set(escopo)
    a_mover = [c for c in vencidas if (c.get("base"), c.get("expressao")) in alvo
               and c.get("colecao_zotero")]
    a_voltar = [c for c in ativas if (c.get("base"), c.get("expressao")) in alvo
                and c.get("colecao_zotero")]
    if not a_mover and not a_voltar:
        return
    cliente = cliente or b.ctx.integracoes.zotero()
    biblioteca, busca = ZB.colecao_das_buscas(b.ctx, cliente)
    obsoletas = ZB.localiza(ZB.subcolecoes(cliente, biblioteca, busca), NOME_OBSOLETAS)
    filhas_obsoletas = ZB.subcolecoes(cliente, biblioteca, obsoletas) if obsoletas else []
    bases = {}

    def filhas_da_base(sigla):
        if sigla not in bases:
            chave = ZB.garante(cliente, biblioteca, busca, sigla)
            bases[sigla] = (chave, ZB.subcolecoes(cliente, biblioteca, chave))
        return bases[sigla]

    for c in a_mover:
        chave = str(c.get("colecao_zotero"))
        _, filhas = filhas_da_base(c.get("base"))
        if any(k == chave for k, _ in filhas):
            if obsoletas is None:
                obsoletas = ZB.garante(cliente, biblioteca, busca, NOME_OBSOLETAS)
                filhas_obsoletas = []
            try:
                ZB.mover_colecao(cliente, biblioteca, chave, obsoletas)
            except FonteExterna as e:
                raise FonteExterna(
                    f"{e} — o registro já tem a versão; conclua a movimentação com  "
                    f"python3 -m rsl buscas versionar --gravar") from None
            print(f"  coleção da execução vencida movida para {NOME_OBSOLETAS}: "
                  f"{c.get('execucao')} ({chave})")
        elif any(k == chave for k, _ in filhas_obsoletas):
            detalhe(f"  coleção já em {NOME_OBSOLETAS}: {c.get('execucao')} ({chave})")
        else:
            detalhe(f"  coleção ausente na base e em {NOME_OBSOLETAS}: {c.get('execucao')} "
                    f"({chave}) — nada a mover")
    for c in a_voltar:
        chave = str(c.get("colecao_zotero"))
        base_col, filhas = filhas_da_base(c.get("base"))
        if any(k == chave for k, _ in filhas_obsoletas):
            try:
                ZB.mover_colecao(cliente, biblioteca, chave, base_col)
            except FonteExterna as e:
                raise FonteExterna(
                    f"{e} — o registro já tem a versão; conclua a movimentação com  "
                    f"python3 -m rsl buscas versionar --gravar") from None
            print(f"  coleção da execução ativa devolvida à base: {c.get('execucao')} "
                  f"({chave})")
        elif not any(k == chave for k, _ in filhas):
            detalhe(f"  coleção ausente na base e em {NOME_OBSOLETAS}: {c.get('execucao')} "
                    f"({chave}) — nada a devolver")


def _ordem_das_expressoes(b):
    return {e: k for k, e in enumerate(b.grupos)}


def _pares_do_registro(b, base=None, expressao=None):
    """(todas, pares) do escopo pedido; base ou expressão fora do protocolo é DADOS."""
    sigla = None
    if base:
        bd, sigla = b.bd(base)
        if bd is None:
            raise DadosInvalidos(f"base {base!r} não existe no protocolo; use "
                                 f"{b.bases_validas()}")
    id_expr = None
    if expressao:
        id_expr = b.id_expressao(expressao)
        if id_expr is None:
            raise DadosInvalidos(f"expressão {expressao!r} não existe no protocolo; use "
                                 f"{b.expressoes_validas()}")
    todas = [c for c in b.registro.consultas()
             if (sigla is None or c.get("base") == sigla)
             and (id_expr is None or c.get("expressao") == id_expr)]
    if not todas:
        alvo = " ".join(x for x in (sigla, id_expr) if x) or "o registro"
        raise DadosInvalidos(f"{alvo}: nenhuma execução registrada em "
                             f"`{nome_do_arquivo('execucoes')}` das pastas das bases")
    pares = {}
    for c in todas:
        pares.setdefault((c.get("base"), c.get("expressao")), []).append(c)
    ordem_base = {x["sigla"]: k for k, x in enumerate(b.d["bases"])}
    ordem_expr = _ordem_das_expressoes(b)
    return todas, sorted(pares.items(),
                         key=lambda p: (ordem_base.get(p[0][0], len(ordem_base)),
                                        ordem_expr.get(p[0][1], len(ordem_expr)),
                                        p[0][0], p[0][1]))


def _versao_do_par(execucoes):
    """(ativas, vencidas, expurgadas, sem_ativa) das execuções de um par."""
    return versao_ativa(execucoes)


def _linha_da_execucao(c, rotulo):
    data = str(c.get("data_hora") or "—")
    ident = str(c.get("identificador") or "—")
    return f"  {rotulo:<9} {c.get('execucao') or '?':<8} {data:<25} {ident}"


def cmd_versoes(ctx, a):
    """Planeja e, com `--gravar`, materializa a versão ativa de cada par no registro."""
    b = Busca(ctx)
    todas, pares = _pares_do_registro(b, a.base, a.expressao)
    ativas, vencidas, expurgadas, sem_ativa = versao_ativa(todas)
    alvo = {par for par, _ in pares}
    ativas = [c for c in ativas if (c.get("base"), c.get("expressao")) in alvo]
    vencidas = [c for c in vencidas if (c.get("base"), c.get("expressao")) in alvo]
    expurgadas = [c for c in expurgadas if (c.get("base"), c.get("expressao")) in alvo]
    sem_ativa = {par: x for par, x in sem_ativa.items() if par in alvo}

    print(f"Versões das execuções — as pastas das bases")
    divergencias = []
    for (base, expressao), execucoes in pares:
        at, ve, ex, sem = _versao_do_par(execucoes)
        print(f"\n{base} {expressao}")
        for c in at:
            print(_linha_da_execucao(c, "ativa"))
        for c in ve:
            print(_linha_da_execucao(c, "vencida"))
        for c in ex:
            print(_linha_da_execucao(c, EXPURGADA))
        for c in at:
            if c.get("estado") != "ativa":
                divergencias.append((c, "ativa"))
        for c in ve:
            if c.get("estado") != "vencido":
                divergencias.append((c, "vencido"))
        for c in ex:
            if c.get("estado") != EXPURGADA:
                divergencias.append((c, EXPURGADA))
        for par, invalidas in sem.items():
            nomes = ", ".join(f"{x.get('execucao')} (status {x.get('status')!r})"
                              for x in invalidas)
            print(f"  sem versão ativa: {par[0]} {par[1]} — a execução mais recente tem "
                  f"status inválido ({nomes}); nenhuma anterior é reativada")
    for c, calculado in divergencias:
        print(f"\nDivergência: {c.get('execucao')} ({c.get('base')} {c.get('expressao')}): "
              f"estado gravado {c.get('estado')!r}, calculado {calculado!r}")
    if not divergencias:
        detalhe("\nEstado gravado coerente com a versão calculada em todos os pares.")

    if not a.gravar:
        print("Sem --gravar: nada foi gravado no registro nem no Zotero.")
        registra_resumo(f"conferido: {len(ativas)} ativa(s), {len(vencidas)} vencida(s), "
                        f"{len(expurgadas)} expurgada(s), {len(sem_ativa)} par(es) sem versão "
                        f"ativa; nada foi gravado no registro nem no Zotero")
        return Saida.OK

    if sem_ativa:
        par, execucoes = next(iter(sem_ativa.items()))
        nomes = ", ".join(f"{c.get('execucao')} (status {c.get('status')!r})"
                          for c in execucoes)
        registra_resumo(f"gravação recusada: {len(sem_ativa)} par(es) sem versão ativa "
                        f"(status inválido no registro); nada foi gravado no registro")
        raise Reprovado(
            f"{par[0]} {par[1]}: a execução mais recente tem status inválido ({nomes}) — "
            f"o par fica sem versão ativa e nenhuma execução anterior é reativada. Nada foi "
            f"gravado; corrija o status no registro das execuções.",
            acao=(f"corrigir o `status` das execuções inválidas em "
                  f"`{b.config.busca(par[0])}/{nome_do_arquivo('execucoes')}` (o registro "
                  f"se grava por `{achados.CMD} buscas importar --gravar`) e repetir "
                  f"`{achados.CMD} buscas versionar --gravar` (a execução no Zotero é do "
                  f"pesquisador)"))

    alteradas = 0
    for (base, expressao), _ in pares:
        ids = [c.get("execucao_id") for c in b.registro.consultas()
               if c.get("base") == base and c.get("expressao") == expressao]
        antes = {ident: (b.registro.entrada(base, ident) or {}).get("estado")
                 for ident in ids}
        b.registro.recalcula(base, expressao)
        alteradas += sum(1 for ident in ids
                         if (b.registro.entrada(base, ident) or {}).get("estado")
                         != antes[ident])
    b.registro.salva()
    print(f"Gravado: estado de {alteradas} execução(ões) atualizado no registro.")
    _move_vencidas(b, None, [par for par, _ in pares])
    registra_resumo(f"gravado: versões das execuções; {len(ativas)} ativa(s), "
                    f"{len(vencidas)} vencida(s), {len(expurgadas)} expurgada(s), "
                    f"{len(sem_ativa)} par(es) sem versão ativa; estado de {alteradas} "
                    f"execução(ões) atualizado no registro")
    return Saida.OK


class Divergente(Reprovado):
    """Retorno declarado diferente do lido, sem justificativa: a execução é recusada."""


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
    zero e o texto no lugar das chaves do identificador. A guarda de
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
        regs = le_exportacao(caminho)
        if not regs:
            raise DadosInvalidos(f"Nenhum registro legível em {arquivo}. Nada foi registrado.")

    lidos = len(regs)
    status, just = "valida", ""
    if int(retorno) != lidos:
        if not justificar:
            raise Divergente(
                f"RECUSADO: a base declarou {retorno} registros e o arquivo traz "
                f"{lidos}.\n  Arquivo trocado, exportação parcial ou teto de "
                f"retorno da base.\n  Se a diferença for conhecida e aceitável, "
                f"repita com --justificar \"motivo\".",
                acao=(f"conferir o arquivo exportado e o retorno {retorno} da base {nome}; "
                      f"se a diferença for conhecida e aceitável, repetir "
                      f"`{achados.CMD} buscas importar --base {nome} --expressao {id_expr} "
                      f"--arquivo <arquivo> --retorno {retorno} --data-hora <data-hora> "
                      f"--justificar \"motivo\" --gravar` (a execução no Zotero é do "
                      f"pesquisador)"))
        status, just = "divergente_justificada", justificar.strip()

    defasagem = problemas_defasagem(b.ctx, b.d, nome)
    if defasagem:
        raise Reprovado(
            f"importação recusada: a execução da {nome} não corresponde à geração, e nada "
            f"foi registrado nem levado ao Zotero:\n" +
            "\n".join(f"  - {x}" for x in defasagem),
            acao=(f"corrigir a causa indicada acima: `{achados.CMD} termos validar --gravar` "
                  f"para a STR e `{achados.CMD} buscas gerar --base {nome} --gravar` para o "
                  f"procedimento; depois repetir `{achados.CMD} buscas importar --base "
                  f"{nome} --expressao {id_expr} --arquivo <arquivo> --retorno {retorno} "
                  f"--data-hora <data-hora> --gravar` (a execução no Zotero é do "
                  f"pesquisador)"))

    agora = data_hora or datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    texto = (texto or "").strip() or _texto_vigente(b, nome, id_expr)
    ident = identificador_execucao(nome, id_expr, agora, regs, texto=texto)
    return {"bd": bd, "nome": nome, "id_expr": id_expr, "filtros": filtros,
            "caminho": caminho, "regs": regs, "lidos": lidos, "status": status,
            "justificativa": just, "agora": agora, "identificador": ident, "texto": texto,
            "retorno": int(retorno)}


def registrada(b, p):
    """A execução de identificador `p["identificador"]` já está no registro das execuções."""
    if not b.registro.existe:
        return None
    return b.registro.por_identificador(p["nome"], p["identificador"])


def importa_preparada(b, p):
    """Importa a execução preparada para a coleção do Zotero, grava o cache e registra a
    execução. Falha na importação interrompe sem gravar a execução; a coleção criada fica, e
    a repetição só acrescenta o que falta.

    A execução de retorno zero não acessa o Zotero, não cria coleção e não grava cache: a
    entrada sai com `colecao_zotero` vazio, e o cliente só é construído nas execuções com
    registros."""
    bd, nome, id_expr, ident = p["bd"], p["nome"], p["id_expr"], p["identificador"]
    achado = b.registro.por_identificador(nome, ident)
    if achado and int(achado.get("duplicatas_removidas") or 0) > 0:
        raise DadosInvalidos(
            f"{bd}/{achado.get('id')} já passou pela deduplicação "
            f"({achado['duplicatas_removidas']} removida(s)); repetir a importação reimportaria a "
            f"duplicata. Use `buscas obter` para recompor o cache")

    cliente = None
    if p["lidos"] == 0:
        colecao = ""
    else:
        cliente = b.ctx.integracoes.zotero()
        biblioteca, busca = ZB.colecao_das_buscas(b.ctx, cliente)
        base_col = ZB.garante(cliente, biblioteca, busca, nome)
        nome_col = f"{ident} {nome} {id_expr} {p['agora'][:10]}"
        colecao = ZB.garante(cliente, biblioteca, base_col, nome_col, identificador=ident)
        importa(cliente, biblioteca, colecao, p["regs"])
        # O cache é a cópia baixada da coleção no Zotero, não a exportação da base: os
        # campos ficam como o Zotero os guarda, e a conferência seguinte tem marcador.
        c = {"id": ident, "base": nome, "identificador": ident,
             "exportacao": caminho_do_cache(b.config, nome, ident), "colecao_zotero": colecao,
             "registros_lidos": p["lidos"], "duplicatas": []}
        baixa_execucao(b, c, cliente)

    if achado is None:
        achado = b.registro.registra(nome, {"identificador": ident, "duplicatas": [],
                                            "duplicatas_removidas": 0})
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
        "estado": "ativa",
    })
    b.registro.recalcula(nome, id_expr)
    b.registro.salva()

    print(f"Execução registrada em {_onde(b, nome)}:\n"
          f"  {bd} {achado['id']} — {nome} {id_expr} em {p['agora']}\n"
          f"  identificador {ident}; coleção Zotero {colecao or '— (sem exportação)'}\n"
          f"  retorno declarado {p['retorno']}, registros lidos {p['lidos']} — {p['status']}")
    if p["status"] != "valida":
        print(f"  divergência justificada: {p['justificativa']}")
    _move_vencidas(b, cliente, [(nome, id_expr)])
    return achado


def registrar(b, base, expressao, arquivo, retorno, data_hora=None, justificar="",
              filtros=None, texto=None, sem_filtro=False):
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
        registra_resumo(f"importação recusada: retorno {retorno} divergente do arquivo "
                        f"para {base} {expressao}; nada foi gravado")
        return reprova(e.acao)
    importa_preparada(b, p)
    print("  A data oficial de execução continua sendo a do cronograma.")
    registra_resumo(
        f"gerado e gravado: execução {p['nome']} {p['id_expr']} (retorno {p['retorno']}, "
        f"{p['lidos']} registro(s), {p['status']}) "
        + ("no registro, sem coleção do Zotero" if p["lidos"] == 0
           else "no registro e na coleção do Zotero"))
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


def le_manifesto(raiz, manifesto):
    arq = caminho_do_manifesto(raiz, manifesto)
    try:
        dado = le_toml(arq.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise DadosInvalidos(f"--lote {manifesto!r} não existe") from None
    except TOMLDecodeError as e:
        raise DadosInvalidos(f"--lote {manifesto!r} não é TOML válido ({e})") from None
    entradas = dado.get("execucoes")
    fora = sorted(set(dado) - {"execucoes"})
    if fora or not isinstance(entradas, list) or not entradas:
        raise DadosInvalidos(f"--lote {manifesto!r}: o manifesto tem só `[[execucoes]]`, ao "
                             f"menos uma" + (f"; fora: {fora}" if fora else ""))
    return entradas


def importar_lote(b, manifesto, gravar=True):
    """Importa as execuções do manifesto, uma por vez, na ordem. Confere todas antes de
    acessar o Zotero (uma recusa impede todas); pula a já registrada; para, sem nova
    tentativa, na primeira falha de fonte externa, listando as que faltam. Sem `--gravar`,
    confere e mostra o plano, sem acessar o Zotero."""
    entradas = le_manifesto(b.config.raiz, manifesto)
    preparadas, recusas = [], []
    for i, e in enumerate(entradas, 1):
        try:
            preparadas.append((_rotulo(i, e), prepara(b, **_entrada_do_manifesto(e))))
        except ErroRSL as erro:
            recusas.append((_rotulo(i, e), erro))
    if recusas:
        raise Recusas(f"{len(recusas)} entrada(s) recusada(s) em {manifesto}; nenhuma foi "
                      f"importada, e o Zotero não foi acessado:", recusas)
    if not gravar:
        print(f"Sem --gravar: {len(preparadas)} execução(ões) do manifesto seriam importadas "
              f"e registradas; o Zotero não foi acessado:")
        for rotulo, p in preparadas:
            print(f"  {rotulo}: {p['nome']} {p['id_expr']} — retorno {p['retorno']}, "
                  f"{p['lidos']} registro(s), {p['status']}; {p['identificador']}")
        registra_resumo(f"conferido: {len(preparadas)} execução(ões) do manifesto seriam "
                        f"importadas; o Zotero não foi acessado e nada foi gravado")
        return Saida.OK
    importadas, puladas = [], []
    for j, (rotulo, p) in enumerate(preparadas):
        ja = registrada(b, p)
        if ja is not None:
            puladas.append(rotulo)
            print(f"Pulada, já registrada como {p['bd']}/{ja.get('id')}: {rotulo}.")
            continue
        try:
            importa_preparada(b, p)
        except ErroRSL as erro:
            faltam = [r for r, _ in preparadas[j:]]
            print(f"Importadas nesta chamada: {len(importadas)}; puladas: {len(puladas)}.")
            print("Não importadas (repetir o manifesto retoma daqui, pulando as "
                  "registradas):\n" + "\n".join(f"  - {r}" for r in faltam))
            registra_resumo(f"interrompido: {len(importadas)} execução(ões) importada(s), "
                            f"{len(puladas)} pulada(s); falha ao importar {rotulo}, e as "
                            f"restantes ficam para a repetição do manifesto")
            raise erro
        importadas.append(rotulo)
    print(f"Manifesto {manifesto}: {len(importadas)} importada(s), {len(puladas)} pulada(s) "
          f"por já registrada(s).")
    print("  A data oficial de execução continua sendo a do cronograma.")
    registra_resumo(f"gerado e gravado: {len(importadas)} execução(ões) do manifesto "
                    f"importada(s) no registro e no Zotero, {len(puladas)} pulada(s) por "
                    f"já registrada(s)")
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
    if a.lote is None and not a.data_hora:
        raise Uso("falta --data-hora, a data e a hora da consulta (ISO 8601). Nada foi "
                  "registrado.")


def _execucoes(b, sigla, expressao):
    """As execuções da versão ativa do par base e expressão."""
    ativas, _, _, sem_ativa = versao_ativa(b.registro.consultas())
    exige_ativa(sem_ativa)
    return [c for c in ativas
            if c.get("base") == sigla and c.get("expressao") == expressao]


def obter(b, base, expressao, execucao=None):
    """Recompõe o cache da execução: a coleção viva mais os itens que `duplicatas` registra.

    Exige `registros_lidos` registros e não sobrescreve o cache anterior quando a conta não
    fecha. É o `--force` de uma execução: baixa sempre e regrava o marcador."""
    id_expr = b.exige_expressao(expressao)
    _, sigla = b.exige_bd(base)
    candidatas = _execucoes(b, sigla, id_expr)
    if execucao:
        candidatas = [e for e in candidatas if e.get("execucao_id") == execucao]
    if len(candidatas) != 1:
        ids = ", ".join(str(e.get("execucao")) for e in candidatas) or "nenhuma"
        raise DadosInvalidos(f"{sigla} {id_expr}: {len(candidatas)} execução(ões) no registro "
                             f"({ids}); use --execucao <id> para escolher uma")
    c = candidatas[0]
    ident = str(c.get("identificador") or "").strip()
    if not ident:
        raise DadosInvalidos(f"{c.get('execucao')} sem identificador: reimporte a execução "
                             f"com  python3 -m rsl buscas importar")
    if vazia(c):
        print(f"{c.get('execucao')}: execução de retorno zero, sem exportação a reobter; "
              f"o Zotero não foi acessado.")
        registra_resumo(f"conferido: execução {c.get('execucao')} de retorno zero, sem "
                        f"exportação a reobter; o Zotero não foi acessado e nada foi gravado")
        return Saida.OK

    cliente = b.ctx.integracoes.zotero()
    consulta = {**c, "base": sigla, "exportacao": caminho_do_cache(b.config, sigla, ident)}
    n, _ = baixa_execucao(b, consulta, cliente)
    print(f"Cache recomposto: {b.config.relativo(caminho_do_cache(b.config, sigla, ident))} — {n} registros "
          f"({len(c.get('duplicatas') or [])} movido(s) pela deduplicação).")
    registra_resumo(f"gerado e gravado: cache recomposto da execução {c.get('execucao')} "
                    f"({sigla} {id_expr}), {n} registro(s), "
                    f"{len(c.get('duplicatas') or [])} movido(s) pela deduplicação")
    return Saida.OK


def cmd_importar(ctx, a):
    recusa_lote_com_individual(a)
    b = Busca(ctx)
    if a.lote is not None:
        return importar_lote(b, a.lote, gravar=a.gravar)
    p = prepara(b, a.base, a.expressao, a.arquivo, a.retorno, a.data_hora, a.justificar,
                a.filtro, a.texto, sem_filtro=a.sem_filtro)
    if not a.gravar:
        print("Sem --gravar: a execução seria importada e registrada; o Zotero não foi "
              "acessado:")
        print(f"  {p['nome']} {p['id_expr']} — retorno {p['retorno']}, {p['lidos']} "
              f"registro(s), {p['status']}; {p['identificador']}")
        registra_resumo(f"conferido: execução {p['nome']} {p['id_expr']} a importar "
                        f"(retorno {p['retorno']}, {p['lidos']} registro(s), "
                        f"{p['status']}); o Zotero não foi acessado e nada foi gravado")
        return Saida.OK
    achado = importa_preparada(b, p)
    print("  A data oficial de execução continua sendo a do cronograma.")
    registra_resumo(
        f"gerado e gravado: execução {achado['id']} ({p['nome']} {p['id_expr']}, retorno "
        f"{p['retorno']}, {p['lidos']} registro(s), {p['status']}) "
        + ("no registro, sem coleção do Zotero" if p["lidos"] == 0
           else "no registro e na coleção do Zotero"))
    return Saida.OK


def cmd_obter(ctx, a):
    return obter(Busca(ctx), a.base, a.expressao, a.execucao)
