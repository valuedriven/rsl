"""Consultas registradas: leitura do registro de execuções, coleta das exportações,
deduplicação e recorte temporal."""

import datetime
import hashlib
import json
import re

from ..dominio.expressoes import PAPEL_CONTROLE
from ..config import relativo
from ..dados import CMD_IMPORTAR
from ..erros import DadosInvalidos, Reprovado
from ..markdown import normaliza
from ..adaptadores import arquivo as nome_do_arquivo, le_exportacao
from .registro_toml import grava as grava_toml, le as le_toml

STATUS_VALIDOS = ("valida", "divergente_justificada")
ESTADOS = ("ativa", "vencido", "expurgada")


# Indicação de quem obtém a exportação do cache.
OBTER_DO_ZOTERO = "reobter com  python3 -m rsl buscas obter --base <base> --expressao <expressao>"


def exportacao(cfg, c):
    """O ponto único de resolução da exportação de uma execução, sem consultar o Zotero.

    `c` é a execução do registro, com a sigla da base em `base`. A exportação é a do cache:
    `<[temporarios] execucoes>/<sigla>/<identificador>.ris`. Execução sem `identificador` é DADOS:
    o registro das execuções não guarda caminho de arquivo."""
    ident = str(c.get("identificador") or "").strip()
    if not ident:
        raise DadosInvalidos(f"execução {c.get('id') or '?'} sem identificador: reimporte-a "
                             f"com  {CMD_IMPORTAR}")
    return cfg.caminho("temporarios.execucoes") / str(c.get("base") or "") / f"{ident}.ris"


def falta_exportacao(caminho, execucao):
    """A mensagem da exportação ausente no cache, nomeando a execução e o que a obtém."""
    return (f"execução {execucao}: exportação {relativo(caminho)} ausente no cache — "
            f"{OBTER_DO_ZOTERO}")


def exige_exportacao(c):
    """O caminho resolvido da consulta, ou DADOS quando ausente no disco."""
    caminho = c["exportacao"]
    if not caminho.exists():
        raise DadosInvalidos(f"consulta {c.get('id')}: "
                             + falta_exportacao(caminho, c.get("execucao")))
    return caminho


def vazia(c):
    """A execução de retorno zero: sem exportação e sem coleção no Zotero (design, decisão 1).

    É o único predicado do caso vazio: `registros_lidos` zero. Nenhuma marca nova entra no
    registro das execuções."""
    return int(c.get("registros_lidos") or 0) == 0


def registros_da_consulta(c, memo=None):
    """Os registros da consulta, num único ponto de leitura.

    A execução de retorno zero tem zero registros e não toca o disco; as demais leem o cache
    da exportação, ou DADOS quando ele falta. Assim nenhum leitor novo pode esquecer o caso
    vazio (design, decisão 3). Com `memo`, a leitura fica cacheada por caminho, tamanho e
    mtime dentro do cálculo."""
    if vazia(c):
        return []
    return le_exportacao(exige_exportacao(c), memo=memo)


def estado_gravado(e):
    """O `estado` da execução normalizado; ausente é None.

    `nao executado`, ausente do contrato e dos dados, lê-se como `vencido` durante a
    transição (design, decisão 6)."""
    estado = normaliza(e.get("estado"))
    if estado == "nao executado":
        return "vencido"
    return estado or None


def _consulta(b, bd, nome, e):
    """A execução do registro como consulta, sem resolver a exportação."""
    ident = str(e.get("identificador") or "").strip()
    try:
        removidas = int(e.get("duplicatas_removidas") or 0)
    except (TypeError, ValueError):
        removidas = 0
    return {
        "id": f"{nome}-{e.get('expressao')}-{ident}",
        "execucao": f"{bd}/{e.get('id') or '?'}",
        "execucao_id": e.get("id") or "?",
        "base": nome,
        "expressao": e.get("expressao"),
        "data_hora": e.get("data_hora") or e.get("data") or "",
        "retorno_declarado": e.get("retorno"),
        "registros_lidos": e.get("registros_lidos"),
        "duplicatas_removidas": removidas,
        "duplicatas": e.get("duplicatas") or [],
        "identificador": ident,
        "colecao_zotero": e.get("colecao_zotero", ""),
        "status": e.get("status") or "valida",
        "justificativa_divergencia": e.get("justificativa_divergencia", ""),
        "texto": str(e.get("texto") or ""),
        "estado": estado_gravado(e),
    }


def consultas_todas(b, dado):
    """Todas as execuções do registro, com a base canonicalizada e sem resolver a
    exportação. A versão ativa é calculada a partir daqui (design, decisão 3)."""
    consultas = []
    for bd, base in (dado.get("bases") or {}).items():
        if not isinstance(base, dict):
            continue
        nome = b.sigla_de_bd.get(bd, base.get("base") or bd)
        for e in base.get("execucoes") or []:
            if not isinstance(e, dict):
                continue
            consultas.append(_consulta(b, bd, nome, e))
    return consultas


def versao_ativa(consultas):
    """(ativas, vencidas, expurgadas, sem_ativa) por par `(base, expressao)`.

    A versão ativa é o grupo de execuções do par com o maior `data_hora`, empates
    incluídos; as anteriores ficam `vencidas`. A execução `expurgada` não concorre. Se o
    grupo de maior `data_hora` tiver status inválido, o par fica sem versão ativa — a
    anterior não é reativada (design, decisão 4) —, e o par e as execuções do grupo voltam
    em `sem_ativa`."""
    grupos, expurgadas = {}, []
    for c in consultas:
        if c.get("estado") == "expurgada":
            expurgadas.append(c)
            continue
        grupos.setdefault((c.get("base"), c.get("expressao")), []).append(c)
    ativas, vencidas, sem_ativa = [], [], {}
    for par, grupo in grupos.items():
        maior = max(instante(c) for c in grupo)
        do_grupo = [c for c in grupo if instante(c) == maior]
        anteriores = [c for c in grupo if instante(c) != maior]
        invalidas = [c for c in do_grupo if c.get("status") not in STATUS_VALIDOS]
        if invalidas:
            sem_ativa[par] = invalidas
            vencidas.extend(anteriores)
        else:
            ativas.extend(do_grupo)
            vencidas.extend(anteriores)
    return ativas, vencidas, expurgadas, sem_ativa


def exige_ativa(sem_ativa):
    """DADOS quando algum par tem a execução mais recente com status inválido."""
    if not sem_ativa:
        return
    par, execucoes = next(iter(sem_ativa.items()))
    nomes = ", ".join(f"{c['execucao']} (status {c.get('status')!r})"
                      for c in execucoes)
    raise DadosInvalidos(
        f"{par[0]} {par[1]}: a execução mais recente tem status inválido ({nomes}) — o "
        f"par fica sem versão ativa e nenhuma execução anterior é reativada. Corrija o "
        f"status no registro das execuções e reimporte ou justifique a divergência.")


def consultas_do_registro(b, dado):
    """A versão ativa de cada par, com a exportação resolvida no cache.

    O cálculo é do registro e não do campo `estado` (design, decisão 3). A leitura de um
    par sem versão ativa reprova com DADOS (decisão 4)."""
    todas = consultas_todas(b, dado)
    ativas, _, _, sem_ativa = versao_ativa(todas)
    exige_ativa(sem_ativa)
    ativas_ids = {id(c) for c in ativas}
    ativas = [c for c in todas if id(c) in ativas_ids]
    for c in ativas:
        c["exportacao"] = exportacao(b.config, c)
    return ativas


def recalcula_par(dado, bd, expressao):
    """Grava o `estado` de um par no próprio registro e devolve `(ativas, vencidas)`.

    O grupo de maior `data_hora` fica `ativa`; as anteriores, `vencido`; a `expurgada` não
    muda e não disputa. O par sem versão ativa (maior grupo com status inválido) não tem
    estado gravado, porque não há versão a materializar."""
    base = (dado.get("bases") or {}).get(bd)
    if not isinstance(base, dict):
        return [], []
    nome = base.get("base") or bd
    entradas = [e for e in base.get("execucoes") or []
                if isinstance(e, dict) and e.get("expressao") == expressao]
    por_execucao = {f"{bd}/{e.get('id') or '?'}": e for e in entradas}
    consultas = [_consulta(None, bd, nome, e) for e in entradas]
    ativas, vencidas, _, _ = versao_ativa(consultas)
    for c in ativas:
        por_execucao[c["execucao"]]["estado"] = "ativa"
    for c in vencidas:
        por_execucao[c["execucao"]]["estado"] = "vencido"
    return ([por_execucao[c["execucao"]] for c in ativas],
            [por_execucao[c["execucao"]] for c in vencidas])


def caminho_do_registro(b, sigla):
    """O `execucoes.toml` da pasta da base `sigla`."""
    return b.config.raiz / b.config.arquivo_da_base(sigla, "execucoes")


def registros_por_base(b):
    """[(bd, sigla, caminho)] das bases do protocolo."""
    return [(x["id"], x["sigla"], caminho_do_registro(b, x["sigla"]))
            for x in b.d["bases"]]


def existe_registro(b):
    """Alguma base do protocolo tem `execucoes.toml`."""
    return any(caminho.exists() for _, _, caminho in registros_por_base(b))


def arquivos_das_bases(config, bases):
    """({BDn: dado lido do `execucoes.toml` da base ou None}, {BDn: erro de leitura}).

    A base sem arquivo entra com None e não reprova: o arquivo nasce na primeira execução
    importada. O erro é a mensagem do leitor TOML, com o caminho relativo."""
    arquivos, erros = {}, {}
    for x in bases:
        caminho = config.raiz / config.arquivo_da_base(x["sigla"], "execucoes")
        if not caminho.exists():
            arquivos[x["id"]] = None
            continue
        lido, erro = le_toml(caminho)
        if erro:
            arquivos[x["id"]] = None
            erros[x["id"]] = erro
        else:
            arquivos[x["id"]] = lido
    return arquivos, erros


def agrega_registro(arquivos, bases):
    """A forma em memória que o registro central dava, a partir dos arquivos das bases:
    `{"bases": {BDn: {"base": sigla, "execucoes": [...]}}}`. O arquivo sem a lista
    `execucoes` fica de fora (a conferência o reprova)."""
    dado = {"bases": {}}
    for x in bases:
        lido = arquivos.get(x["id"])
        if not isinstance(lido, dict) or not isinstance(lido.get("execucoes"), list):
            continue
        # O `id` é único na base; o arquivo não guarda a sigla, que vem da pasta.
        dado["bases"][x["id"]] = {"base": x["sigla"], "execucoes": lido["execucoes"]}
    return dado


def le_registro_agregado(config, bases):
    """A leitura agregada dos `execucoes.toml` das bases: a mesma estrutura em memória que o
    registro central dava, `{"bases": {BDn: {"base": sigla, "execucoes": [...]}}}`. A base
    sem arquivo não entra; a ausência não reprova. Arquivo ilegível ou sem a lista
    `execucoes` é DadosInvalidos."""
    from ..config import relativo                                     # noqa: PLC0415
    arquivos, erros = arquivos_das_bases(config, bases)
    if erros:
        raise DadosInvalidos(next(iter(erros.values())))
    for x in bases:
        lido = arquivos.get(x["id"])
        if lido is None:
            continue
        if not isinstance(lido, dict):
            raise DadosInvalidos(
                f"{relativo(config.raiz / config.arquivo_da_base(x['sigla'], 'execucoes'))}: "
                f"o registro não é um objeto TOML")
        if not isinstance(lido.get("execucoes"), list):
            raise DadosInvalidos(
                f"{relativo(config.raiz / config.arquivo_da_base(x['sigla'], 'execucoes'))}: "
                f"sem a lista `execucoes`")
    return agrega_registro(arquivos, bases)


def le_registro(b):
    """O registro agregado das execuções, ou DadosInvalidos quando nenhuma base tem arquivo."""
    dado = le_registro_agregado(b.config, b.d["bases"])
    if not dado["bases"]:
        pastas = ", ".join(b.config.relativo(b.config.raiz / b.config.busca(x["sigla"]))
                           for x in b.d["bases"])
        raise DadosInvalidos(
            f"nenhum {nome_do_arquivo('execucoes')} nas pastas das bases ({pastas}): registre "
            f"cada execução com  {CMD_IMPORTAR}  antes de derivar")
    return dado


def bases_a_gravar(b, sigla=None):
    """As bases cujo `execucoes.toml` a gravação toca: só a pedida, ou todas sem `sigla`.
    Nomeada para o autoteste desligar a seleção e provar que o arquivo das demais seria
    gravado."""
    return [x for x in b.d["bases"] if sigla is None or x["sigla"] == sigla]


def grava_registro(b, dado, sigla=None):
    """Grava o `execucoes.toml` da base (ou de todas, sem `sigla`), só o arquivo dela. A base
    cuja execução mudou tem o arquivo reescrito; o das demais fica byte a byte."""
    for x in bases_a_gravar(b, sigla):
        base = (dado.get("bases") or {}).get(x["id"])
        if base is None:
            continue
        caminho = caminho_do_registro(b, x["sigla"])
        execucoes = base.get("execucoes") or []
        if not execucoes and not caminho.exists():
            continue
        grava_toml(caminho, execucoes)


def _descreve_registro(b):
    """As pastas das bases, para a mensagem de um registro vazio."""
    return ", ".join(b.config.relativo(b.config.raiz / b.config.busca(x["sigla"]))
                     for x in b.d["bases"])


def carrega_consultas(b, exigir=True):
    dado = le_registro(b)
    validas = [c for c in consultas_do_registro(b, dado) if c.get("status") in STATUS_VALIDOS]
    if exigir and not validas:
        raise DadosInvalidos(
            f"nenhuma execução com exportação registrada em `{nome_do_arquivo('execucoes')}` "
            f"das pastas das bases ({_descreve_registro(b)}).\n"
            f"  Registre a execução primeiro:\n"
            f"  {CMD_IMPORTAR} --base <base> --expressao <expressao> --arquivo <arquivo> "
            f"--retorno <n> --data-hora <data-hora>")
    return dado, validas


def exige_vigentes(b, sigla, expressoes, validas):
    """Reprova a leitura de execução cujo texto registrado não é o vigente da expressão.

    A defasagem é a mesma do relatório (`defasagens`): texto diferente do vigente, sem texto
    registrado ou texto vigente indeterminável. Uma linha por execução (base, expressão,
    execução, identificador, motivo), seguida da ação que a corrige: reexecutar pelo
    procedimento vigente e importar. Sem texto vigente, a igualdade não se confere.
    """
    from .indicadores import defasagens                            # noqa: PLC0415
    alvo = {str(e) for e in expressoes}
    consultas = [c for c in validas
                 if c.get("base") == sigla and c.get("expressao") in alvo]
    achados = defasagens(b, consultas)
    if not achados:
        return
    identificador_de = {str(c.get("execucao") or c.get("id") or ""):
                         c.get("identificador", "") for c in consultas}
    linhas = [f"execução defasada — o texto registrado não é o vigente da expressão na "
              f"base {sigla}:"]
    linhas += [f"  - {s} {e} {x} ({identificador_de.get(x, '')}): {m}"
               for s, e, x, m in achados]
    linhas.append(f"Reexecute pelo procedimento vigente ({b.config.procedimento(sigla)}) e "
                  f"importe: {CMD_IMPORTAR} --base {sigla} --expressao <expressão> --arquivo <arquivo> "
                  f"--retorno <n> --data-hora <data-hora>")
    raise Reprovado("\n".join(linhas))


MOTIVO_CONTROLE = PAPEL_CONTROLE
MOTIVO_CONFERENCIA = "execução direta de conferência"


def selecao_do_corpus(b, validas):
    """(lidas, deixadas de fora): o corpus é só a expressão executada.

    A expressão de controle fica fora do corpus pelo protocolo, e as execuções diretas das expressões de
    conferência são subconjuntos da executada: lidas, inflariam as contagens brutas e a
    coluna `duplicata_de` sem acrescentar registro. Cada deixada de fora leva o motivo."""
    lidas, fora = [], []
    for c in validas:
        if c.get("expressao") == b.executada:
            lidas.append(c)
        else:
            motivo = MOTIVO_CONTROLE if c.get("expressao") == b.controle else MOTIVO_CONFERENCIA
            fora.append((c, motivo))
    return lidas, fora


def consultas_do_corpus(b):
    """As consultas da executada, com o relato das lidas e das deixadas de fora; DADOS se
    nenhuma execução da executada está registrada."""
    _, validas = carrega_consultas(b)
    lidas, fora = selecao_do_corpus(b, validas)
    print(f"Execuções lidas (expressão executada, {b.executada}):")
    for c in lidas:
        print(f"  {c['execucao']}  {c['base']} {c['expressao']}")
    if fora:
        print("Execuções registradas deixadas de fora do corpus:")
        for c, motivo in fora:
            print(f"  {c['execucao']}  {c['base']} {c['expressao']} — {motivo}")
    if not lidas:
        raise DadosInvalidos(
            f"nenhuma execução de {b.executada} (a executada) registrada em "
            f"`{nome_do_arquivo('execucoes')}` das pastas das bases: o corpus é só a "
            f"executada.\n  {CMD_IMPORTAR} --base <base> --expressao {b.executada} --arquivo "
            f"<arquivo> --retorno <n> --data-hora <data-hora>")
    return lidas


MOTIVO_ANTERIOR = "anterior à execução mais recente"


def instante(c):
    """A data e hora da execução como instante; a sem fuso recebe o fuso local, como
    `buscas importar` grava. Vazia ou ilegível é DADOS, nomeando a execução: ordenar por
    texto ou supor a ordem esconderia uma execução trocada."""
    texto = str(c.get("data_hora") or "").strip()
    try:
        quando = datetime.datetime.fromisoformat(texto) if texto else None
    except ValueError:
        quando = None
    if quando is None:
        raise DadosInvalidos(
            f"execução {c.get('execucao') or c.get('id') or '?'} ({c.get('base')} "
            f"{c.get('expressao')}): data e hora ilegível ({texto!r}) — sem ela não se sabe "
            f"qual é a execução mais recente. Corrija `data_hora` no registro das execuções.")
    return quando if quando.tzinfo else quando.astimezone()


def mais_recentes(validas, expressao):
    """(lidas, deixadas de fora) da `expressao`: por base, só as execuções de maior instante,
    que são as partes de uma mesma execução. As anteriores vão para as deixadas de fora com o
    motivo; a ordem do registro se mantém."""
    das = [(c, instante(c)) for c in validas if c.get("expressao") == expressao]
    maior = {}
    for c, quando in das:
        if c.get("base") not in maior or quando > maior[c.get("base")]:
            maior[c.get("base")] = quando
    lidas = [c for c, quando in das if quando == maior[c.get("base")]]
    fora = [(c, MOTIVO_ANTERIOR) for c, quando in das if quando != maior[c.get("base")]]
    return lidas, fora


def coleta(b, consultas, saida=print, retirados=None, memo=None):
    """Lê as exportações registradas e reconfere a contagem de cada uma.

    Na base que declara o recorte local, o registro fora da janela do protocolo sai da
    leitura depois de conferida a contagem do arquivo inteiro. `retirados`, quando dado,
    recebe esses registros (marcados com `recorte = "local"`). Com `b.conferir`, a cópia de
    cada consulta é conferida com o Zotero antes da leitura (ponto único). A leitura usa o
    memo do cálculo (caminho, tamanho e mtime do arquivo)."""
    memo = b.memo if memo is None else memo
    if getattr(b, "conferir", False):
        from .copias import confere_execucoes                       # noqa: PLC0415
        confere_execucoes(b, consultas, force=getattr(b, "force", False))
    tudo = []
    for c in consultas:
        caminho = c["exportacao"]
        regs = registros_da_consulta(c, memo=memo)
        if len(regs) != int(c.get("registros_lidos", -1)):
            raise DadosInvalidos(
                f"consulta {c.get('id')}: o arquivo tem {len(regs)} registros e o registro "
                f"diz {c.get('registros_lidos')}. Arquivo trocado ou reexportado: "
                f"reimporte antes de derivar.")
        for r in regs:
            r["base"] = c.get("base", "?")
            r["arquivo_origem"] = caminho.name
            r["consulta"] = c.get("id", "")
        mantidos, fora = recorta_local(b, c.get("base", "?"), regs)
        if retirados is not None:
            retirados.extend(fora)
        saida(f"  {c.get('id')}: {len(regs)} registros")
        tudo += mantidos
    return tudo


def chave_dedup(reg):
    d = (reg.get("doi") or "").strip().lower()
    return "doi:" + d if d else "ti:" + normaliza(reg.get("titulo"))[:120]


# Hexadecimais do SHA-256 que formam o identificador da execução (48 bits).
TAMANHO_IDENTIFICADOR = 12


def identificador_execucao(sigla, expressao, data_hora, registros, texto=None):
    """O identificador de uma execução, calculado (D4): os primeiros hexadecimais do SHA-256
    da sigla da base, do identificador da expressão, da data e hora da execução e da lista
    ordenada das chaves de deduplicação dos registros, com as repetições. Indiferente à ordem
    dos registros; diferente com um registro a mais ou com outra data e hora.

    Na execução de retorno zero não há chaves: o texto submetido entra no lugar da lista, para
    duas consultas vazias da mesma expressão, na mesma base e na mesma data e hora, com textos
    diferentes, receberem identificadores distintos. Com registros, `texto` não é lido e o
    cálculo é o de sempre (design, decisão 4)."""
    chaves = (sorted(chave_dedup(r) for r in registros) if registros
              else str(texto or ""))
    objeto = json.dumps([sigla, expressao, data_hora, chaves],
                        ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(objeto.encode("utf-8")).hexdigest()[:TAMANHO_IDENTIFICADOR]


def identifica(regs, saida=print):
    """Dá identificador a cada registro e marca a duplicata, sem apagar nada."""
    for i, r in enumerate(regs, 1):
        r["registro"] = f"R{i:05d}"
        r["duplicata_de"] = ""
    vistos = {}
    for r in regs:
        k = chave_dedup(r)
        if k in vistos:
            r["duplicata_de"] = vistos[k]
        else:
            vistos[k] = r["registro"]
    dup = sum(1 for r in regs if r["duplicata_de"])
    if dup:
        saida(f"\nDeduplicação: {dup} registro(s) repetido(s) no mesmo DOI ou título, "
              f"marcados em `duplicata_de`. Nenhum foi apagado.")
    return regs


def exige_registros(regs):
    if not regs:
        raise DadosInvalidos("Nenhum registro lido.")
    return regs


def ano_de(reg):
    """Ano publicado como inteiro; 0 quando não há ano legível no registro."""
    m = re.search(r"(19|20)\d{2}", reg.get("ano") or "")
    return int(m.group(0)) if m else 0


def recorta_local(b, sigla, regs):
    """(mantidos, retirados) do recorte local da base, pelo ano do registro exportado.

    Só age na base que declara o critério de intervalo com `destino = "local"`; nas demais,
    devolve os registros como vieram. Registro sem ano legível é mantido e marcado, como na
    regra geral."""
    if sigla not in b.bases_recorte_local:
        return regs, []
    mantidos, retirados = [], []
    for r in regs:
        a = ano_de(r)
        if a == 0:
            r["recorte"] = "ano ausente"
            mantidos.append(r)
        elif b.ano_min <= a <= b.ano_max:
            mantidos.append(r)
        else:
            r["recorte"] = "local"
            retirados.append(r)
    return mantidos, retirados


def aplica_recorte(b, regs):
    """Aplica o recorte temporal e devolve (dentro, fora), com relatório."""
    dentro, fora, sem_ano = [], [], []
    for r in regs:
        a = ano_de(r)
        if a == 0:
            r["recorte"] = "ano ausente"
            sem_ano.append(r)
        elif b.ano_min <= a <= b.ano_max:
            r["recorte"] = "dentro"
            dentro.append(r)
        else:
            r["recorte"] = "fora"
            fora.append(r)
    print(f"\nRecorte temporal {b.ano_min}-{b.ano_max} (conferência):")
    print(f"  dentro ......... {len(dentro)}")
    print(f"  fora ........... {len(fora)}  (retirados)")
    print(f"  ano ausente .... {len(sem_ano)}  (MANTIDOS e marcados: decidir um a um "
          f"na 1ª filtragem)")
    if fora:
        bases = sorted({r.get("base", "?") for r in fora})
        print(f"  bases de origem dos retirados: {', '.join(bases)}")
        print("  O recorte é aplicado na busca em todas as bases — na consulta ou no filtro")
        print("  da página, como o procedimento de busca de cada base declara. Esta linha "
              "deveria ser zero:")
        print("  registro fora da janela")
        print("  indica divergência entre o declarado e o devolvido. Investigar antes de")
        print("  prosseguir, e não apenas registrar.")
    print("  Registrar os três números nas contagens da busca.")
    return dentro + sem_ano, fora
