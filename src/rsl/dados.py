"""Arquivos alimentados: conferência contra o protocolo e relato de pendências.

Nada aqui é derivado de Markdown. São arquivos que se alimentam (`[dados]` do
config.toml): o registro documental das execuções e a evidência bruta. O que o protocolo
ou o arquivo de sementes (`[documentos] sementes`) já dizem não se copia para JSON —
lê-se do documento, por `ctx.protocolo()`.

Arquivo ausente ou ilegível sai com o código DADOS; conteúdo incoerente com o protocolo,
com REPROVADO; procedimento de busca fora da gramática, com PROTOCOLO_ILEGIVEL, só na sua base.
"""

import json
import pathlib

from . import gramatica as G
from .config import RAIZ, relativo
from .coerencia import Problema, Resultado, imprime_problemas, problemas_bases
from .erros import DadosInvalidos, ProtocoloInvalido
from .derivado import base_derivada
from .fonte import le_fonte, linhas_da_prosa
from .markdown import normaliza
from .saida import Saida

CMD_PENDENCIAS = "python3 -m rsl projeto pendencias"
CMD_REGISTRAR = "python3 -m rsl busca registrar"
CMD_EXPORTAR = "python3 -m rsl termos exportar"
CMD_VALIDAR = "python3 -m rsl termos validar"
STATUS_EXECUCAO = ("valida", "divergente_justificada")


def le_json(caminho):
    """Carrega um JSON alimentado. Devolve (dado, erro); erro None quando legível."""
    caminho = pathlib.Path(caminho)
    if not caminho.exists():
        return None, f"{relativo(caminho)} ausente"
    try:
        return json.loads(caminho.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as e:
        return None, f"{relativo(caminho)} ilegível: {e}"


def exige_json(caminho):
    """O JSON alimentado, ou DadosInvalidos nomeando o arquivo."""
    dado, erro = le_json(caminho)
    if erro:
        raise DadosInvalidos(erro)
    return dado


Obrigatorios = ("id", "identificador", "expressao", "texto", "filtros", "data_hora",
                "retorno", "registros_lidos", "colecao_zotero", "duplicatas_removidas")
RETIRADOS = ("forma", "mede", "origem", "arquivo", "vinculo", "edicao", "observacao")
# Esquema fechado da base do registro das execuções: qualquer outra chave reprova.
CHAVES_DA_BASE = frozenset(("base", "execucoes"))


def problemas_registro(ctx, dado, bds):
    """Confere o registro das execuções: campos de D2, cache e coleção de cada execução.

    `bds` são os identificadores da tabela de bases do protocolo.
    """
    nome = ctx.config.caminho("dados.registro").name
    if not isinstance(dado, dict):
        return [f"{nome} não é um objeto"]
    bases = dado.get("bases")
    if not isinstance(bases, dict):
        return [f"{nome} sem a chave `bases`"]
    faltam = [b for b in bds if b not in bases]
    if faltam:
        return [f"{nome} sem as bases {faltam}"]

    from .busca.registro import exportacao, falta_exportacao        # noqa: PLC0415
    sigla_de = {b["id"]: b["sigla"] for b in ctx.protocolo()["bases"]}
    problemas = []
    for bd in bds:
        base = bases[bd]
        if not isinstance(base, dict):
            problemas.append(f"{nome}: {bd} não é um objeto")
            continue
        alheias = sorted(set(base) - CHAVES_DA_BASE)
        if alheias:
            problemas.append(f"{nome}: {bd} traz chave fora do esquema da base {alheias}; a "
                             f"base do registro das execuções tem só {sorted(CHAVES_DA_BASE)}")
        execucoes = base.get("execucoes")
        if not isinstance(execucoes, list):
            problemas.append(f"{nome}: {bd} sem a lista `execucoes`")
            continue
        ids = [e.get("id") for e in execucoes if isinstance(e, dict)]
        repetidos = sorted({x for x in ids if ids.count(x) > 1})
        if repetidos:
            problemas.append(f"{nome}: {bd} com execuções repetidas {repetidos}")
        for e in execucoes:
            if not isinstance(e, dict):
                problemas.append(f"{nome}: {bd} com execução que não é objeto")
                continue
            faltam = [c for c in Obrigatorios if c not in e]
            if faltam:
                problemas.append(f"{nome}: {bd}/{e.get('id')} sem {faltam}")
                continue
            if G.e_id_de_sondagem(e.get("id")):
                problemas.append(f"{nome}: {bd}/{e.get('id')}: id na forma reservada aos "
                                 f"resultados de sondagem ({G.FORMA_ID_RES_SONDAGEM})")
            retirados = [c for c in RETIRADOS if c in e]
            if retirados:
                problemas.append(f"{nome}: {bd}/{e.get('id')} traz campo retirado "
                                 f"{retirados}")
            if not isinstance(e.get("filtros"), dict) or not e["filtros"]:
                problemas.append(f"{nome}: {bd}/{e.get('id')} sem `filtros` declarados")
            if not isinstance(e.get("retorno"), int) or isinstance(e.get("retorno"), bool):
                problemas.append(f"{nome}: {bd}/{e.get('id')} com `retorno` que não é inteiro")
            if not isinstance(e.get("registros_lidos"), int) \
                    or isinstance(e.get("registros_lidos"), bool):
                problemas.append(f"{nome}: {bd}/{e.get('id')} com `registros_lidos` que não "
                                 f"é inteiro")
            if not isinstance(e.get("duplicatas_removidas"), int) \
                    or isinstance(e.get("duplicatas_removidas"), bool):
                problemas.append(f"{nome}: {bd}/{e.get('id')} com `duplicatas_removidas` que "
                                 f"não é inteiro")
            if not isinstance(e.get("duplicatas"), list):
                problemas.append(f"{nome}: {bd}/{e.get('id')} sem a lista `duplicatas`")
            if not str(e.get("texto") or "").strip():
                problemas.append(f"{nome}: {bd}/{e.get('id')} sem `texto`")
            if not str(e.get("colecao_zotero") or "").strip():
                problemas.append(f"{nome}: {bd}/{e.get('id')} sem `colecao_zotero`")
            if not str(e.get("identificador") or "").strip():
                problemas.append(f"{nome}: {bd}/{e.get('id')} sem `identificador`")
            elif not (caminho := exportacao(ctx.config,
                                            {**e, "base": sigla_de.get(bd, bd)})).exists():
                problemas.append(f"{nome}: " + falta_exportacao(
                    caminho, f"{bd}/{e.get('id')} — reobter com  python3 -m rsl busca "
                             f"obter {sigla_de.get(bd, bd)} {e.get('expressao')}"))
            status = e.get("status")
            if status and status not in STATUS_EXECUCAO:
                problemas.append(f"{nome}: {bd}/{e.get('id')} com status {status!r} "
                                 f"desconhecido")
    return problemas


def _ids(arquivo, chave):
    """{BDn: ids da lista `chave` de cada base} de um arquivo alimentado (registro das
    execuções ou arquivo de sondagens): cada arquivo responde só pelas suas citações."""
    ids = {}
    if isinstance(arquivo, dict) and isinstance(arquivo.get("bases"), dict):
        for bd, base in arquivo["bases"].items():
            if isinstance(base, dict) and isinstance(base.get(chave), list):
                ids.setdefault(bd, set()).update(
                    e.get("id") for e in base[chave] if isinstance(e, dict))
    return ids


def _textos_da_fonte(ctx, d, sigla):
    """[(onde, texto)] de toda a fonte da base: cada campo de texto e, nos campos de
    `[prosa]`, cada linha."""
    fonte = le_fonte(ctx, d, sigla)
    saida = []

    def percorre(valor, caminho):
        if isinstance(valor, str):
            if caminho.startswith(f"{G.T_PROSA.chave}."):
                saida.extend((f"{caminho}:{n}", linha)
                             for n, linha in enumerate(linhas_da_prosa(valor), 1))
            else:
                saida.append((caminho, valor))
        elif isinstance(valor, list):
            for i, x in enumerate(valor, 1):
                percorre(x, f"{caminho}[{i}]")
        elif isinstance(valor, dict):
            for k, v in valor.items():
                percorre(v, f"{caminho}.{k}" if caminho else k)
    percorre(fonte["dado"], "")
    return fonte, saida


def _problemas_citacoes(ctx, d, caminho, ids, do_arquivo, nome_lista):
    """Citações de um só arquivo alimentado, por base, em toda a fonte: a menção a `caminho`
    sem citação deste arquivo, e a citação deste arquivo (`do_arquivo(id)`) com `BDn` de
    outra base ou sem lastro em `ids`. Sem o arquivo, `ids` é vazio e a citação já é sem
    lastro. As fontes vêm do contexto, que pode trazer cópias alteradas (autoteste)."""
    problemas = []
    for b in d["bases"]:
        sigla, bd = b["sigla"], b["id"]
        try:
            fonte, textos = _textos_da_fonte(ctx, d, sigla)
        except ProtocoloInvalido as e:
            problemas.append(Problema(f"{sigla}: {e}", e.codigo))
            continue
        for onde, texto in textos:
            citacoes = [(cb, ident) for cb, ident in G.F_CITACAO.padrao.findall(texto)
                        if do_arquivo(ident)]
            if caminho not in texto and not citacoes:
                continue
            where = f"{sigla}: fonte {fonte['arquivo']} ({onde})"
            if not citacoes:
                problemas.append(f"{where}: menção a `{caminho}` sem identificador "
                                 f"`BDn/<id>` de {nome_lista}")
                continue
            for cit_bd, ident in citacoes:
                ref = f"{cit_bd}/{ident}"
                if cit_bd != bd:
                    problemas.append(f"{where}: cita {ref}, de outra base; a citação tem de "
                                     f"ser de {bd}")
                elif ident not in ids.get(bd, set()):
                    problemas.append(f"{where}: cita {ref}, inexistente em {nome_lista} de "
                                     f"`{caminho}`")
    return [p if isinstance(p, Problema) else Problema(p) for p in problemas]


def problemas_citacoes_execucoes(ctx, d, registro):
    """Citação de execução sem lastro: a de `id` fora da forma de resultado de sondagem
    resolve só em `execucoes` do registro das execuções; não lê o arquivo de sondagens."""
    return _problemas_citacoes(ctx, d, str(ctx.config.valor("dados.registro")),
                               _ids(registro, "execucoes"),
                               lambda ident: not G.e_id_de_sondagem(ident), "`execucoes`")


def problemas_citacoes_sondagens(ctx, d, sondagens):
    """Citação de sondagem sem lastro: a de `id` na forma de resultado de sondagem resolve só
    em `sondagens` do arquivo de sondagens; não lê o registro das execuções."""
    return _problemas_citacoes(ctx, d, str(ctx.config.valor("dados.sondagens")),
                               _ids(sondagens, "sondagens"), G.e_id_de_sondagem,
                               "`sondagens`")


def nao_incorporado(item, estado, citacao):
    """O elemento da fonte não aplica o resultado: situação diferente da leitura, ou, na
    leitura de `medicao`, citação diferente da do resultado. Nomeada para que o autoteste a
    desligue e prove que o caso falharia."""
    return item["situacao"] != estado or (
        estado == G.SITUACAO_MEDICAO and item.get("citacao") != citacao)


def campos_fora_do_esquema(resultado):
    """Chaves do resultado de sondagem que a gramática não declara (inclusive `resultado` e
    `estado`, retirados porque vêm da fonte, e `evidencia`, retirado porque o resultado é a
    evidência). Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    return sorted(set(resultado) - {c.chave for c in G.T_RES_SONDAGEM.campos})


def exportacao_divergente(cfg, resultado):
    """(arquivo, sha256 do arquivo) quando a exportação nomeada no resultado existe em
    `[dados] temporarios` e o SHA-256 dela difere do registrado; None quando confere ou
    quando o arquivo não existe (num clone, a ausência é o estado esperado). Nomeada para que
    o autoteste a desligue e prove que o caso falharia."""
    from .sondagens import sha256                                   # noqa: PLC0415
    exp = resultado.get("exportacao")
    if not isinstance(exp, dict) or not isinstance(exp.get("arquivo"), str):
        return None
    arq = cfg.caminho("dados.temporarios") / exp["arquivo"]
    if not arq.is_file():
        return None
    atual = sha256(arq)
    return None if atual == exp.get("sha256") else (arq, atual)


def problemas_sondagens_registradas(ctx, d, sondagens):
    """Problemas dos resultados de `bases.BDn.sondagens` do arquivo de sondagens: campo
    exigido ausente, campo fora do esquema, `id` repetido, sondagem repetida ou inexistente
    na fonte, leitura não inteira ou fora das declaradas; e o resultado ainda não levado à
    fonte."""
    problemas = []
    if not isinstance(sondagens, dict) or not isinstance(sondagens.get("bases"), dict):
        return problemas
    exigidos = [c.chave for c in G.T_RES_SONDAGEM.campos if c.exigido]
    for b in d["bases"]:
        sigla, bd = b["sigla"], b["id"]
        lista = (sondagens["bases"].get(bd) or {}).get("sondagens")
        if lista is None:
            continue
        if not isinstance(lista, list):
            problemas.append(f"{sigla}: `bases.{bd}.sondagens` do arquivo de sondagens não é "
                             f"lista")
            continue
        try:
            fonte = le_fonte(ctx, d, sigla)
        except ProtocoloInvalido:
            continue                      # a base já reprova pela leitura
        situacao = {s["elemento"]: s for s in fonte["dado"]["sintaxe"]}
        situacao.update({r["texto"]: r for r in fonte["dado"].get("regras_de_montagem", [])})
        vistos = set()
        sondagens_vistas = set()
        for r in lista:
            if not isinstance(r, dict):
                problemas.append(f"{sigla}: resultado de sondagem que não é objeto")
                continue
            rid = r.get("id")
            faltam = [c for c in exigidos if c not in r]
            if faltam:
                problemas.append(f"{sigla}: sondagem registrada {rid!r} sem {faltam}")
                continue
            alheios = campos_fora_do_esquema(r)
            for campo in (x for x in alheios if x in G.T_RES_SONDAGEM.retirados):
                problemas.append(f"{sigla}: resultado {rid!r} em {bd} com o campo retirado "
                                 f"`{campo}` — {G.T_RES_SONDAGEM.retirados[campo]}")
            alheios = [x for x in alheios if x not in G.T_RES_SONDAGEM.retirados]
            if alheios:
                problemas.append(f"{sigla}: resultado {rid!r} em {bd} com campo fora do "
                                 f"esquema {alheios}; o resultado de sondagem tem só "
                                 f"{[c.chave for c in G.T_RES_SONDAGEM.campos]}")
            if "exportacao" in r and not isinstance(r["exportacao"], dict):
                problemas.append(f"{sigla}: resultado {rid!r} em {bd}: `exportacao` não é "
                                 f"tabela")
            elif (div := exportacao_divergente(ctx.config, r)):
                problemas.append(f"{sigla}: resultado {rid!r} em {bd}: a exportação "
                                 f"{relativo(div[0])} tem SHA-256 {div[1][:12]}…, diferente "
                                 f"do registrado ({str(r['exportacao'].get('sha256'))[:12]}…): "
                                 f"o arquivo mudou depois do registro")
            if not G.e_id_de_sondagem(rid):
                problemas.append(f"{sigla}: resultado {rid!r} em {bd} fora da forma de "
                                 f"resultado de sondagem ({G.FORMA_ID_RES_SONDAGEM})")
            if rid in vistos:
                problemas.append(f"{sigla}: sondagem registrada {rid!r} repetida em {bd}")
            vistos.add(rid)
            if r["sondagem"] in sondagens_vistas:
                problemas.append(f"{sigla}: sondagem {r['sondagem']!r} repetida em {bd} — uma "
                                 f"entrada por base e sondagem")
            sondagens_vistas.add(r["sondagem"])
            sd = fonte["sondagens"].get(r["sondagem"])
            if sd is None:
                problemas.append(f"{sigla}: resultado {rid!r} da sondagem {r['sondagem']!r}, "
                                 f"que não existe na fonte")
                continue
            k = r["leitura"]
            if not isinstance(k, int) or isinstance(k, bool) \
                    or not 1 <= k <= len(sd["leituras"]):
                problemas.append(f"{sigla}: resultado {rid!r}: leitura {k!r} não é nenhuma "
                                 f"das {len(sd['leituras'])} declaradas em {r['sondagem']}")
                continue
            estado = sd["leituras"][k - 1]["estado"]
            for el in sd["elementos"]:
                item = situacao.get(el)
                cit = f"{bd}/{rid}"
                if item and nao_incorporado(item, estado, cit):
                    problemas.append(f"{sigla}: resultado {cit} ({r['sondagem']}, leitura {k}) "
                                     f"ainda não levado à fonte — {el!r}: situacao = "
                                     f"{estado!r}" + (f", citacao = {cit!r}"
                                                      if estado == G.SITUACAO_MEDICAO else ""))
    return problemas


def admitidos(cfg):
    """Caminhos admitidos sob `[dados] pasta`: o de cada chave de `[dados]` (resolvido) e os
    de `[dados] reservados`, relativos à pasta. Um caminho admite só a si mesmo: o conteúdo
    de uma pasta de chave não é admitido por ela."""
    pasta = cfg.caminho("dados.pasta").resolve()
    caminhos = {(RAIZ / v).resolve() for k, v in cfg.dado["dados"].items()
                if k not in ("pasta", "reservados") and isinstance(v, str)}
    caminhos |= {(pasta / n).resolve() for n in cfg.valor("dados.reservados")}
    return pasta, {c for c in caminhos if c.is_relative_to(pasta)}


def fora_das_chaves(cfg):
    """A pasta dos registros é fechada: todo arquivo sob `[dados] pasta` que não é o de uma
    chave de `[dados]` nem reservado, e toda pasta que não contém arquivo admitido, com o
    caminho relativo. Chave cujo arquivo não existe não reprova. Nomeada para que o autoteste
    a desligue e prove que o caso falharia."""
    pasta, aceitos = admitidos(cfg)
    if not pasta.is_dir():
        return []
    fora = []
    for arq in sorted(pasta.rglob("*")):
        r = arq.resolve()
        if arq.is_file() and r not in aceitos:
            fora.append(f"arquivo {relativo(arq)}")
        elif arq.is_dir() and r not in aceitos and not any(
                a.is_relative_to(r) for a in aceitos if a.is_file()):
            fora.append(f"pasta {relativo(arq)}/")
    return fora


def problemas_pasta_fechada(cfg):
    """A pasta dos registros fechada, como problemas; a correção vem uma vez, no último."""
    fora = fora_das_chaves(cfg)
    if not fora:
        return []
    nome = relativo(cfg.caminho("dados.pasta"))
    return [Problema(f"{nome}/ fechada: {x} fora das chaves de `[dados]` e de "
                     f"`[dados] reservados`") for x in fora] + [Problema(
        f"{nome}/ fechada: {len(fora)} caminho(s) fora das chaves — o juízo do pesquisador vai "
        f"para `[analise] pasta`, a saída, o cache e a exportação para `[dados] temporarios`; "
        f"o resto se remove")]


def conferir_dados(ctx):
    """Confere os arquivos alimentados contra o documento. Devolve (Resultado, avisos)."""
    d = ctx.protocolo()
    problemas, avisos = Resultado(), []

    registro, erro = le_json(ctx.config.caminho("dados.registro"))
    if erro:
        problemas.append(Problema(erro, Saida.DADOS))
    else:
        problemas += [Problema(x) for x in problemas_registro(
            ctx, registro, [b["id"] for b in d["bases"]])]

    # Arquivo de sondagens ausente não reprova: base ausente é base sem resultado.
    sondagens, erro_sondagens = le_json(ctx.config.caminho("dados.sondagens"))
    if erro_sondagens and not erro_sondagens.endswith(" ausente"):
        problemas.append(Problema(erro_sondagens, Saida.DADOS))

    problemas += problemas_bases(ctx, d, igualdade=False)
    # Cada arquivo confere as suas citações, sem ler o do outro; a fonte ilegível sairia nas
    # duas, e se relata uma vez.
    vistos = set(problemas)
    for p in (problemas_citacoes_execucoes(ctx, d, registro)
              + problemas_citacoes_sondagens(ctx, d, sondagens)):
        if p not in vistos:
            vistos.add(p)
            problemas.append(p)
    problemas += [Problema(x) for x in problemas_sondagens_registradas(ctx, d, sondagens)]
    problemas += problemas_pasta_fechada(ctx.config)
    return problemas, avisos


def cmd_conferir_dados(ctx, a=None):
    problemas, avisos = conferir_dados(ctx)
    for v in avisos:
        print("AVISO:", v)
    if problemas:
        imprime_problemas(problemas)
        return problemas.codigo
    pasta = relativo(ctx.config.caminho("dados.registro").parent)
    z = ctx.protocolo()["zotero"]
    print(f"Arquivos alimentados de {pasta}/ na forma esperada (cópia da coleção do Zotero: "
          f"versão {z['versao']}, lida em {z['lida_em']}).")
    return Saida.OK


# ---------------------------------------------------------------------- pendências
# Campos de conferência cujo valor diferente de `true` é conferência ainda não feita.
CAMPOS_PENDENTES = ((G.C_VERIFICACAO.chave, "verificação"),)


def campo_pendente(valor):
    """Conferência pendente: o campo é booleano, e só `true` a encerra."""
    return valor is not True


def pendencias_sementes(d):
    """Juízo ainda não feito e dado ainda não obtido, por semente, sem reprovar.

    Alinhamento a informar; alinhamento sem nenhuma faceta âncora (a regra fica em branco:
    só se relata) — com o alinhamento vazio, só "alinhamento a informar", porque a falta de
    âncora é consequência dele; verificação pendente; palavras-chave ausentes no item; e os
    itens da cópia fora do arquivo de sementes. O resumo é relatado pelas fontes (`metadados.pendencias`).
    """
    ancoras_ = set(d["ancoras"])
    linhas = []
    for e in d["sementes"]:
        abertos = []
        alinhamento = e.get(G.C_ALINHAMENTO.chave) or {}
        if not alinhamento:
            abertos.append(f"alinhamento a informar ({G.C_ALINHAMENTO.chave})")
        elif not ancoras_ & set(alinhamento):
            abertos.append(f"sem faceta âncora ({', '.join(d['ancoras'])}) — "
                           f"regra em branco; só se relata")
        abertos += [rotulo for campo, rotulo in CAMPOS_PENDENTES
                    if campo_pendente(e.get(campo))]
        z = e.get("zotero")
        if z and not z["palavras_chave"]:
            abertos.append("palavras-chave ausentes no item do Zotero — "
                           "`sementes completar --gravar`")
        if abertos:
            linhas.append(f"[semente {e['id']} {e['chave']}] pendente: {', '.join(abertos)}")
    for c in (d.get("zotero") or {}).get("fora", []):
        linhas.append(f"[zotero] item {c['doi'] or c['chave_item']} na coleção e fora do arquivo "
                      f"de sementes — `sementes completar --retirar <DOI> --gravar`, ou "
                      f"acrescentar a semente")
    return linhas


def pendencias_artefatos(ctx):
    """As pendências dos artefatos, derivadas do protocolo e dos registros, sem escrever.

    Devolve `(linhas, d)`. É a mesma leitura de `projeto pendencias`; o panorama a reusa
    para não manter uma segunda descrição das pendências.
    """
    from .termos import registro as R                              # noqa: PLC0415
    from .termos.planejamento import STATUS_MANUAL                  # noqa: PLC0415
    d = ctx.protocolo()
    linhas = []
    registro_ = ctx.config.caminho("dados.registro")
    decisoes_ = ctx.config.caminho("dados.validacao")
    resultado_ = ctx.config.caminho("dados.consulta_terminologica")

    if not registro_.exists():
        linhas.append(f"[ausente] {relativo(registro_)} — registre a primeira execução com  "
                      f"{CMD_REGISTRAR}")

    linhas += pendencias_sementes(d)
    from .metadados import pendencias as pendencias_metadados       # noqa: PLC0415
    linhas += pendencias_metadados(ctx, d)

    registro, erro = le_json(registro_)
    if erro is not None:
        linhas.append(erro)
    else:
        bases = registro.get("bases") or {}
        com_arquivo = 0
        for bd in [b["id"] for b in d["bases"]]:
            base = bases.get(bd) or {}
            nome = base.get("base") or bd
            for p in base.get("pendencias") or []:
                linhas.append(f"[{bd} {nome}] {p}")
            for e in base.get("execucoes") or []:
                if not isinstance(e, dict):
                    continue
                if e.get("identificador"):
                    com_arquivo += 1
                    if e.get("status") not in STATUS_EXECUCAO:
                        linhas.append(
                            f"[{bd} {e.get('id')}] execução registrada com status "
                            f"{e.get('status')!r} — reconferir ou reregistrar")
                    if not e.get("colecao_zotero"):
                        linhas.append(
                            f"[{bd} {e.get('id')}] execução sem `colecao_zotero` — "
                            f"reregistrar com {CMD_REGISTRAR}")
        if not com_arquivo:
            linhas.append(f"[registro] nenhuma execução com exportação registrada — use  "
                          f"{CMD_REGISTRAR}")

    if not decisoes_.exists():
        linhas.append(f"[validação] {relativo(decisoes_)} ausente: nenhum termo tem decisão do "
                      f"ReT, e todo termo do controle terminológico fica em 'Termo livre' "
                      f"até a validação — rode  {CMD_EXPORTAR}")
    decisoes_lidas = R.le_decisoes(ctx.texto_decisoes, relativo(decisoes_))
    resultado_lido = R.le_resultado(ctx.texto_resultado, relativo(resultado_))
    # A ausência da linha no resultado técnico significa "aguardando consulta": a chave do
    # protocolo sem objeto, ou com objeto interrompido sem `status_proposto`, está a validar.
    resultado_por_chave = {R.chave(r["faceta"], r["idioma"], r["termo"], r["instrumento"]): r
                           for r in resultado_lido}
    sem_status = sum(
        1 for fid, idioma, termo, i in R.chaves_do_protocolo(d)
        if i["modo"] == G.MODO_AUTOMATICO
        and not (resultado_por_chave.get(R.chave(fid, idioma, termo, i["sigla"]), {})
                 .get("status_proposto") or "").strip())
    if sem_status:
        linhas.append(f"[validação] {sem_status} linha(s) sem `status_proposto` — rode  "
                      f"{CMD_VALIDAR} <sigla>")
    # A pendência manual é derivada do protocolo; nenhuma linha dela é gravada no resultado
    # técnico. Só fica pendente a chave que ainda não tem decisão registrada.
    decididas = {R.chave(r["faceta"], r["idioma"], r["termo"], r["instrumento"])
                 for r in decisoes_lidas if (r.get("decisao_ReT") or "").strip()}
    manuais = sum(1 for fid, idioma, termo, i in R.chaves_do_protocolo(d)
                  if i["modo"] == G.MODO_MANUAL
                  and R.chave(fid, idioma, termo, i["sigla"]) not in decididas)
    if manuais:
        linhas.append(f"[validação] {manuais} linha(s) {STATUS_MANUAL} — consultar o "
                      f"instrumento e registrar a decisão em {relativo(decisoes_)}")

    # Lacuna que o próprio procedimento de busca declara e deixa em aberto. A decisão é do
    # pesquisador: acrescentar o termo à string, com nova execução e novo teste de
    # aderência, ou manter a perda e declará-la no relatório.
    for base in d["bases"]:
        try:
            b = base_derivada(ctx, d, base["sigla"])
        except ProtocoloInvalido as e:
            linhas.append(f"[{base['sigla']}] procedimento de busca ilegível: {e}")
            continue
        pendentes = [e for e in b["declaracao"]["exclusoes"]
                     if G.MOTIVO_PENDENTE in normaliza(e["motivo"])]
        if pendentes:
            linhas.append(
                f"[{b['base']['nome']}] {len(pendentes)} termo(s) declarado(s) como lacuna, "
                f"com decisão pendente: " +
                ", ".join(f"{e['termo']} ({e['faceta']})" for e in pendentes[:6]))
    return linhas, d


def cmd_pendencias(ctx, a=None):
    """Relata o que está aberto, sem escrever arquivo algum."""
    linhas, d = pendencias_artefatos(ctx)
    z = d["zotero"]
    print(f"Cópia da coleção do Zotero: {z['arquivo']}, versão {z['versao']}, lida em "
          f"{z['lida_em']}.")
    pasta = relativo(ctx.config.caminho("dados.registro").parent)
    if not linhas:
        print(f"Nenhuma pendência detectada nos artefatos de {pasta}/.")
    else:
        print(f"{len(linhas)} pendência(s) detectada(s) — relato, nada foi escrito:\n")
        for l in linhas:
            print("  " + l)
    return Saida.OK
