"""Arquivos alimentados: conferência contra o protocolo e relato de pendências.

Nada aqui é derivado de Markdown. São arquivos que se alimentam (`[execucao]` do
config.toml): o registro documental das execuções e a evidência bruta. O que o protocolo
ou o arquivo de sementes (`[protocolo] sementes`) já dizem não se copia para JSON —
lê-se do documento, por `ctx.protocolo()`.

Arquivo ausente ou ilegível sai com o código DADOS; conteúdo incoerente com o protocolo,
com REPROVADO; procedimento de busca fora da gramática, com PROTOCOLO_ILEGIVEL, só na sua base.
"""

import json
import pathlib

from .dominio.sementes import C_ALINHAMENTO, C_VERIFICACAO
from . import adaptadores as A
from . import config as _config
from .config import relativo
from .coerencia import Problema, Resultado, imprime_problemas, problemas_bases
from .erros import DadosInvalidos, ProtocoloInvalido
from .adaptadores import da_base, linhas_da_prosa
from .markdown import normaliza
from .saida import Saida, imprime_json

CMD_PENDENCIAS = "python3 -m rsl projeto mostrar --pendencias"
CMD_IMPORTAR = "python3 -m rsl buscas importar"
CMD_VALIDAR = "python3 -m rsl termos validar --gravar"
CMD_BUSCAR = "python3 -m rsl termos buscar --gravar"
STATUS_EXECUCAO = ("valida", "divergente_justificada")
ESTADOS_EXECUCAO = ("ativa", "vencido", "expurgada")


def le_json(caminho):
    """Carrega um JSON alimentado. Devolve (dado, erro); erro None quando legível."""
    caminho = pathlib.Path(caminho)
    if not caminho.exists():
        return None, f"{relativo(caminho)} ausente"
    try:
        return json.loads(caminho.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as e:
        return None, f"{relativo(caminho)} ilegível: {e}"


def le_registro(caminho):
    """O registro das execuções (TOML). Devolve (dado, erro); erro None quando legível."""
    from .busca.registro_toml import le                             # noqa: PLC0415
    return le(caminho)


def exige_json(caminho):
    """O JSON alimentado, ou DadosInvalidos nomeando o arquivo."""
    dado, erro = le_json(caminho)
    if erro:
        raise DadosInvalidos(erro)
    return dado


Obrigatorios = ("id", "identificador", "expressao", "texto", "filtros", "data_hora",
                "retorno", "registros_lidos", "colecao_zotero", "duplicatas_removidas",
                "estado")
RETIRADOS = ("forma", "mede", "origem", "arquivo", "vinculo", "edicao", "observacao")
# Esquema fechado de cada `execucoes.toml`: qualquer outra chave reprova.
CHAVES_DO_ARQUIVO = frozenset(("execucoes",))


def problemas_registro(ctx, arquivos, bases):
    """Confere o registro das execuções: campos de D2, cache e coleção de cada execução.

    `arquivos` é {BDn: dado lido do `execucoes.toml` da base, ou None}; `bases`, a tabela de
    bases do protocolo. A base sem arquivo não reprova e não entra na conferência de versão."""
    from .busca.registro import exportacao, falta_exportacao        # noqa: PLC0415
    nome = A.arquivo("execucoes")
    problemas = []
    agregado = {"bases": {}}
    for b in bases:
        bd, sigla = b["id"], b["sigla"]
        onde = relativo(ctx.config.raiz / ctx.config.arquivo_da_base(sigla, "execucoes"))
        base = arquivos.get(bd)
        if base is None:
            continue
        if not isinstance(base, dict):
            problemas.append(f"{onde}: o registro não é um objeto TOML")
            continue
        alheias = sorted(set(base) - CHAVES_DO_ARQUIVO)
        if alheias:
            problemas.append(f"{onde}: traz chave fora do esquema {alheias}; o {nome} tem só "
                             f"{sorted(CHAVES_DO_ARQUIVO)}")
        execucoes = base.get("execucoes")
        if not isinstance(execucoes, list):
            problemas.append(f"{onde}: sem a lista `execucoes`")
            continue
        agregado["bases"][bd] = {"base": sigla, "execucoes": execucoes}
        ids = [e.get("id") for e in execucoes if isinstance(e, dict)]
        repetidos = sorted({x for x in ids if ids.count(x) > 1})
        if repetidos:
            problemas.append(f"{onde}: {bd} com execuções repetidas {repetidos}")
        for e in execucoes:
            if not isinstance(e, dict):
                problemas.append(f"{onde}: {bd} com execução que não é objeto")
                continue
            faltam = [c for c in Obrigatorios if c not in e]
            if faltam:
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem {faltam}")
                continue
            if A.e_id_de_sondagem(e.get("id")):
                problemas.append(f"{onde}: {bd}/{e.get('id')}: id na forma reservada aos "
                                 f"resultados de sondagem ({A.FORMA_ID_RES_SONDAGEM})")
            retirados = [c for c in RETIRADOS if c in e]
            if retirados:
                problemas.append(f"{onde}: {bd}/{e.get('id')} traz campo retirado "
                                 f"{retirados}")
            if not isinstance(e.get("filtros"), dict):
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem `filtros` declarados")
            if not isinstance(e.get("retorno"), int) or isinstance(e.get("retorno"), bool):
                problemas.append(f"{onde}: {bd}/{e.get('id')} com `retorno` que não é inteiro")
            # A execução de retorno zero é a única sem exportação e sem coleção no Zotero;
            # fora dela, `colecao_zotero` vazio e cache ausente reprovam.
            lidos = e.get("registros_lidos")
            vazia = isinstance(lidos, int) and not isinstance(lidos, bool) and lidos == 0
            if not isinstance(lidos, int) or isinstance(lidos, bool):
                problemas.append(f"{onde}: {bd}/{e.get('id')} com `registros_lidos` que não "
                                 f"é inteiro")
            if not isinstance(e.get("duplicatas_removidas"), int) \
                    or isinstance(e.get("duplicatas_removidas"), bool):
                problemas.append(f"{onde}: {bd}/{e.get('id')} com `duplicatas_removidas` que "
                                 f"não é inteiro")
            if not isinstance(e.get("duplicatas"), list):
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem a lista `duplicatas`")
            if not str(e.get("texto") or "").strip():
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem `texto`")
            if not str(e.get("colecao_zotero") or "").strip() and not vazia:
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem `colecao_zotero`")
            if not str(e.get("identificador") or "").strip():
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem `identificador`")
            elif not vazia and not (caminho := exportacao(
                    ctx.config, {**e, "base": sigla})).exists():
                problemas.append(f"{onde}: " + falta_exportacao(
                    caminho, f"{bd}/{e.get('id')} — reobter com  python3 -m rsl buscas obter "
                             f"--base {sigla} --expressao {e.get('expressao')}"))
            status = e.get("status")
            if status and status not in STATUS_EXECUCAO:
                problemas.append(f"{onde}: {bd}/{e.get('id')} com status {status!r} "
                                 f"desconhecido")
            estado = e.get("estado")
            if estado not in ESTADOS_EXECUCAO:
                problemas.append(f"{onde}: {bd}/{e.get('id')} com estado {estado!r} fora de "
                                 f"{list(ESTADOS_EXECUCAO)}")
    sigla_de = {b["id"]: b["sigla"] for b in bases}
    problemas += _problemas_versao_ativa(agregado, sigla_de, nome)
    return problemas


def _problemas_versao_ativa(dado, sigla_de, nome):
    """Confere o `estado` gravado contra a versão ativa calculada.

    O grupo de maior `data_hora` de cada par tem de estar `ativa`; as anteriores, `vencido`
    ou `expurgada`; e nenhuma `expurgada` pode ser mais recente que o grupo ativo. O estado
    ausente já reprova como campo obrigatório e não entra na coerência, para não repetir o
    mesmo defeito."""
    from types import SimpleNamespace                                # noqa: PLC0415
    from .busca.registro import consultas_todas, instante, versao_ativa  # noqa: PLC0415
    try:
        todas = consultas_todas(SimpleNamespace(sigla_de_bd=sigla_de), dado)
        ativas, vencidas, expurgadas, sem_ativa = versao_ativa(todas)
    except DadosInvalidos as e:
        return [f"{nome}: {e}"]
    problemas = []

    def divergencia(c, calculado):
        return (f"{nome}: {c['execucao']} ({c['base']} {c['expressao']}): estado gravado "
                f"{c['estado']!r}, calculado {calculado!r}")

    for c in ativas:
        if c["estado"] is not None and c["estado"] != "ativa":
            problemas.append(divergencia(c, "ativa"))
    for c in vencidas:
        if c["estado"] is not None and c["estado"] not in ("vencido", "expurgada"):
            problemas.append(divergencia(c, "vencido"))
    for par, execucoes in sem_ativa.items():
        nomes = ", ".join(f"{c['execucao']} (status {c.get('status')!r})"
                          for c in execucoes)
        problemas.append(f"{nome}: {par[0]} {par[1]} sem versão ativa: a execução mais "
                         f"recente tem status inválido ({nomes})")
    grupos = {}
    for c in ativas:
        grupos.setdefault((c["base"], c["expressao"]), []).append(c)
    for c in expurgadas:
        grupo = grupos.get((c["base"], c["expressao"]))
        if not grupo:
            continue
        try:
            quando, maior = instante(c), max(instante(x) for x in grupo)
        except DadosInvalidos as e:
            problemas.append(f"{nome}: {e}")
            continue
        if quando > maior:
            problemas.append(
                f"{nome}: {c['execucao']} ({c['base']} {c['expressao']}): execução expurgada "
                f"em {c.get('data_hora')}, mais recente que o grupo ativo "
                f"({', '.join(x['execucao'] for x in grupo)}); o expurgo só vale para a versão "
                f"vencida")
    return problemas


def _ids(arquivo, chave):
    """{BDn: ids da lista `chave` de cada base} do registro das execuções: o registro
    responde só pelas suas citações."""
    ids = {}
    if isinstance(arquivo, dict) and isinstance(arquivo.get("bases"), dict):
        for bd, base in arquivo["bases"].items():
            if isinstance(base, dict) and isinstance(base.get(chave), list):
                ids.setdefault(bd, set()).update(
                    e.get("id") for e in base[chave] if isinstance(e, dict))
    return ids


def _ids_das_sondagens(ctx, d):
    """{BDn: ids dos resultados do bloco de resultados do `sondagens.toml` da base}: cada
    base responde pelas citações de sondagem da sua prosa só com o seu bloco. A base cuja
    fonte não se lê fica sem ids (ela já reprova pela leitura)."""
    ids = {}
    for b in d["bases"]:
        try:
            fonte = da_base(ctx, d, b["sigla"]).fonte
        except ProtocoloInvalido:
            continue
        ids[b["id"]] = {r.get("id") for r in fonte["resultados_registrados"]
                        if isinstance(r, dict)}
    return ids


def _textos_da_fonte(ctx, d, sigla):
    """[(onde, texto)] de toda a fonte da base: cada campo de texto e, nos campos de
    `[prosa]`, cada linha."""
    fonte = da_base(ctx, d, sigla).fonte
    saida = []

    def percorre(valor, caminho):
        if isinstance(valor, str):
            if caminho.startswith(f"{A.T_PROSA.chave}."):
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
            citacoes = [(cb, ident) for cb, ident in A.F_CITACAO.padrao.findall(texto)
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
                    problemas.append(f"{where}: cita {ref}, inexistente em {nome_lista} "
                                     f"(`{caminho}`)")
    return [p if isinstance(p, Problema) else Problema(p) for p in problemas]


def problemas_citacoes_execucoes(ctx, d, registro):
    """Citação de execução sem lastro: a de `id` fora da forma de resultado de sondagem
    resolve só em `execucoes` do registro das execuções; não lê o arquivo de sondagens."""
    return _problemas_citacoes(ctx, d, A.arquivo("execucoes"),
                               _ids(registro, "execucoes"),
                               lambda ident: not A.e_id_de_sondagem(ident), "`execucoes`")


def problemas_citacoes_sondagens(ctx, d):
    """Citação de sondagem sem lastro: a de `id` na forma de resultado de sondagem resolve só
    no bloco de resultados do `sondagens.toml` da própria base; não lê o registro das
    execuções."""
    return _problemas_citacoes(ctx, d, A.arquivo("sondagens"), _ids_das_sondagens(ctx, d),
                               A.e_id_de_sondagem,
                               f"bloco de resultados do {A.arquivo('sondagens')}")


def campos_fora_do_esquema(resultado):
    """Chaves do resultado de sondagem que a gramática não declara (inclusive `resultado` e
    `estado`, que vêm do roteiro, e `evidencia`, retirado porque o resultado é a evidência).
    Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    return sorted(set(resultado) - {c.chave for c in A.T_RES_SONDAGEM.campos})


def origem_fora_do_dominio(resultado):
    """O valor de `leitura_origem`, quando presente e fora de {calculada, declarada}; senão
    None. Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    if "leitura_origem" not in resultado:
        return None
    o = resultado["leitura_origem"]
    return None if o in (A.LEITURA_CALCULADA, A.LEITURA_DECLARADA) else o


def exportacao_divergente(cfg, resultado):
    """(arquivo, sha256 do arquivo) quando a exportação nomeada no resultado existe em
    `[temporarios] pasta` e o SHA-256 dela difere do registrado; None quando confere ou
    quando o arquivo não existe (num clone, a ausência é o estado esperado). Nomeada para que
    o autoteste a desligue e prove que o caso falharia."""
    from .sondagens import sha256                                   # noqa: PLC0415
    exp = resultado.get("exportacao")
    if not isinstance(exp, dict) or not isinstance(exp.get("arquivo"), str):
        return None
    arq = cfg.caminho("temporarios.pasta") / exp["arquivo"]
    if not arq.is_file():
        return None
    atual = sha256(arq)
    return None if atual == exp.get("sha256") else (arq, atual)


def problemas_sondagens_registradas(ctx, d):
    """Problemas dos resultados do bloco de resultados do `sondagens.toml` de cada base:
    campo exigido ausente, campo fora do esquema, `id` fora da forma ou repetido, sondagem
    repetida ou inexistente no roteiro, leitura não inteira ou fora das declaradas, selo
    ausente ou divergente e exportação alterada. Lê só a pasta da base e a exportação em
    `[temporarios] pasta`: o registro das execuções não entra. A situação dos elementos é
    calculada na leitura: não há resultado a levar à fonte."""
    from .sondagens import selo_divergente                          # noqa: PLC0415
    problemas = []
    exigidos = [c.chave for c in A.T_RES_SONDAGEM.campos if c.exigido]
    for b in d["bases"]:
        sigla = b["sigla"]
        try:
            fonte = da_base(ctx, d, sigla).fonte
        except ProtocoloInvalido:
            continue                      # a base já reprova pela leitura
        arquivo = fonte["arquivos"]["sondagens"]
        vistos = set()
        sondagens_vistas = set()
        for r in fonte["resultados_registrados"]:
            if not isinstance(r, dict):
                problemas.append(f"{sigla}: {arquivo}: resultado de sondagem que não é "
                                 f"tabela")
                continue
            rid = r.get("id")
            faltam = [c for c in exigidos if c not in r]
            if faltam:
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r} sem {faltam}")
                continue
            alheios = campos_fora_do_esquema(r)
            for campo in (x for x in alheios if x in A.T_RES_SONDAGEM.retirados):
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r} com o campo retirado "
                                 f"`{campo}` — {A.T_RES_SONDAGEM.retirados[campo]}")
            alheios = [x for x in alheios if x not in A.T_RES_SONDAGEM.retirados]
            if alheios:
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r} com campo fora do "
                                 f"esquema {alheios}; o resultado de sondagem tem só "
                                 f"{[c.chave for c in A.T_RES_SONDAGEM.campos]}")
            if selo_divergente(r):
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r} com selo ausente ou "
                                 f"divergente — editado à mão; o resultado se refaz por "
                                 f"`python3 -m rsl buscas sondar`, e não à mão")
            if "exportacao" in r and not isinstance(r["exportacao"], dict):
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r}: `exportacao` não é "
                                 f"tabela")
            elif (div := exportacao_divergente(ctx.config, r)):
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r}: a exportação "
                                 f"{ctx.config.relativo(div[0])} tem SHA-256 {div[1][:12]}…, diferente "
                                 f"do registrado ({str(r['exportacao'].get('sha256'))[:12]}…): "
                                 f"o arquivo mudou depois do registro")
            if (o := origem_fora_do_dominio(r)) is not None:
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r}: `leitura_origem` = "
                                 f"{o!r} fora do domínio "
                                 f"{[A.LEITURA_CALCULADA, A.LEITURA_DECLARADA]}")
            if not A.e_id_de_sondagem(rid):
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r} fora da forma de "
                                 f"resultado de sondagem ({A.FORMA_ID_RES_SONDAGEM})")
            if rid in vistos:
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r} repetido")
            vistos.add(rid)
            if r["sondagem"] in sondagens_vistas:
                problemas.append(f"{sigla}: {arquivo}: sondagem {r['sondagem']!r} repetida — "
                                 f"um resultado por sondagem")
            sondagens_vistas.add(r["sondagem"])
            sd = fonte["sondagens"].get(r["sondagem"])
            if sd is None:
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r} da sondagem "
                                 f"{r['sondagem']!r}, que não existe no roteiro")
                continue
            k = r["leitura"]
            if not isinstance(k, int) or isinstance(k, bool) \
                    or not 1 <= k <= len(sd["leituras"]):
                problemas.append(f"{sigla}: {arquivo}: resultado {rid!r}: leitura {k!r} não é "
                                 f"nenhuma das {len(sd['leituras'])} declaradas em "
                                 f"{r['sondagem']}")
    return problemas


def _chaves_da_entidade(cfg, entidade):
    """Valores de caminho das chaves da entidade (a subseção `[gestao.plano]` inclusive), sem
    a `pasta`."""
    alvo = cfg.dado[entidade]
    for chave, valor in alvo.items():
        if isinstance(valor, dict):
            yield from (v for v in valor.values() if isinstance(v, str))
        elif chave != "pasta" and isinstance(valor, str):
            yield valor


def admitidos(cfg, entidade, siglas=()):
    """Caminhos admitidos sob a pasta da entidade: o de cada chave dela, com `{sigla}` e
    `{base}` expandidos para as siglas do protocolo. Um caminho admite só a si mesmo, salvo a
    pasta de uma base, cujo conteúdo é conferido pela sua própria regra (arquivos de nome
    fixo)."""
    pasta = cfg.caminho(f"{entidade}.pasta").resolve()
    caminhos = set()
    for valor in _chaves_da_entidade(cfg, entidade):
        if "{" not in valor:
            caminhos.add((cfg.raiz / valor).resolve())
            continue
        for sigla in siglas:
            caminhos.add((cfg.raiz / valor.replace("{sigla}", sigla)
                          .replace("{base}", sigla.lower())).resolve())
    return pasta, {c for c in caminhos if c.is_relative_to(pasta)}


def fora_das_chaves(cfg, siglas=()):
    """[(entidade, caminho relativo)] de todo arquivo ou pasta sob a pasta de uma entidade que
    não é o de uma chave dela (nem pasta que contém um), com `{sigla}` e `{base}` expandidos.
    Chave cujo arquivo não existe não reprova. Nomeada para que o autoteste a desligue e prove
    que o caso falharia."""
    fora = []
    for entidade in _config.ENTIDADES:
        pasta, aceitos = admitidos(cfg, entidade, siglas)
        if not pasta.is_dir():
            continue
        pilha = sorted(pasta.iterdir(), reverse=True)
        while pilha:
            arq = pilha.pop()
            r = arq.resolve()
            if r in aceitos:
                continue
            if arq.is_dir() and any(a.is_relative_to(r) for a in aceitos):
                pilha.extend(sorted(arq.iterdir(), reverse=True))
                continue
            fora.append((entidade, f"{'pasta' if arq.is_dir() else 'arquivo'} "
                                   f"{cfg.relativo(arq)}{'/' if arq.is_dir() else ''}"))
    return fora


def problemas_pasta_fechada(cfg, siglas=()):
    """As pastas das entidades fechadas, como problemas: cada caminho nomeia a entidade; a
    correção vem uma vez, no último."""
    fora = fora_das_chaves(cfg, siglas)
    if not fora:
        return []
    return [Problema(f"[{e}] fechada: {x} fora das chaves de `[{e}]`") for e, x in fora] + [
        Problema(f"{len(fora)} caminho(s) fora das chaves das entidades — o artefato novo "
                 f"ganha chave no `{cfg.nome}`, a saída, o cache e a exportação vão para "
                 f"`[temporarios] pasta`; o resto se remove")]


def _pasta_das_buscas(ctx):
    """A pasta que contém as pastas das bases, para as mensagens."""
    raiz = ctx.config.raiz_das_buscas()
    return ctx.config.relativo(ctx.config.raiz / (raiz or ctx.config.valor("execucao.pasta")))


def _arquivos_dos_registros(ctx, d):
    """({BDn: dado do `execucoes.toml` da base ou None}, [Problema de leitura]).

    A base sem arquivo entra com None e não reprova; arquivo ilegível sai como DADOS."""
    from .busca.registro import arquivos_das_bases                     # noqa: PLC0415
    arquivos, erros = arquivos_das_bases(ctx.config, d["bases"])
    return arquivos, [Problema(x, Saida.DADOS) for x in erros.values()]


def problemas_do_corpus(ctx):
    """Problemas do mapeamento das etapas e do instantâneo das chaves.

    Os dois arquivos podem faltar: com nenhuma etapa no Zotero, o mapeamento nasce quando o
    pesquisador criar a primeira coleção ou etiqueta, e o instantâneo, na primeira gravação.
    O arquivo presente fora da gramática é PROTOCOLO_ILEGIVEL; ilegível é DADOS."""
    from .auditoria_corpus.esquema import (le_arquivo, le_instantaneo,       # noqa: PLC0415
                                           le_mapeamento)
    problemas = []
    for chave, leitor in (("mapeamento_zotero", le_mapeamento),
                          ("instantaneo_prisma", le_instantaneo)):
        caminho = ctx.config.caminho(f"execucao.{chave}")
        dado, erro = le_arquivo(caminho, ctx.config.relativo(caminho))
        if erro:
            problemas.append(Problema(erro, Saida.DADOS))
            continue
        if dado is None:
            continue
        try:
            leitor(dado)
        except ProtocoloInvalido as e:
            problemas.append(Problema(str(e), e.codigo))
    return problemas


def problemas_das_buscas(ctx, d):
    """Conferências da operação da busca para `buscas validar [--base B]`: registro das
    execuções, citações de execução e de sondagem sem lastro e resultados registrados das
    sondagens. Recebe o documento já restrito à base quando o comando traz `--base`."""
    from .busca.registro import agrega_registro                       # noqa: PLC0415
    problemas = Resultado()
    arquivos, erros = _arquivos_dos_registros(ctx, d)
    problemas += erros
    problemas += [Problema(x) for x in problemas_registro(ctx, arquivos, d["bases"])]
    registro = agrega_registro(arquivos, d["bases"])
    # Cada arquivo confere as suas citações, sem ler o do outro; a fonte ilegível sairia nas
    # duas, e se relata uma vez.
    vistos = set(problemas)
    for p in (problemas_citacoes_execucoes(ctx, d, registro)
              + problemas_citacoes_sondagens(ctx, d)):
        if p not in vistos:
            vistos.add(p)
            problemas.append(p)
    problemas += [Problema(x) for x in problemas_sondagens_registradas(ctx, d)]
    return problemas


def conferir_dados(ctx):
    """Confere os arquivos alimentados contra o documento. Devolve (Resultado, avisos)."""
    from .busca.registro import agrega_registro                       # noqa: PLC0415
    d = ctx.protocolo()
    problemas, avisos = Resultado(), []

    arquivos, erros = _arquivos_dos_registros(ctx, d)
    problemas += erros
    problemas += [Problema(x) for x in problemas_registro(
        ctx, arquivos, d["bases"])]
    problemas += problemas_do_corpus(ctx)
    registro = agrega_registro(arquivos, d["bases"])

    problemas += problemas_bases(ctx, d, igualdade=False)
    # Cada arquivo confere as suas citações, sem ler o do outro; a fonte ilegível sairia nas
    # duas, e se relata uma vez.
    vistos = set(problemas)
    for p in (problemas_citacoes_execucoes(ctx, d, registro)
              + problemas_citacoes_sondagens(ctx, d)):
        if p not in vistos:
            vistos.add(p)
            problemas.append(p)
    problemas += [Problema(x) for x in problemas_sondagens_registradas(ctx, d)]
    problemas += problemas_pasta_fechada(ctx.config, [b["sigla"] for b in d["bases"]])
    return problemas, avisos


def cmd_conferir_dados(ctx, a=None):
    problemas, avisos = conferir_dados(ctx)
    for v in avisos:
        print("AVISO:", v)
    if problemas:
        imprime_problemas(problemas, ctx.config)
        return problemas.codigo
    pasta = _pasta_das_buscas(ctx)
    z = ctx.protocolo()["zotero"]
    from .integracoes.zotero.copia import origem_das_sementes                            # noqa: PLC0415
    print(f"Arquivos alimentados de {pasta}/ na forma esperada (sementes: "
          f"{origem_das_sementes(z)}).")
    return Saida.OK


def cmd_validar_corpus(ctx, a=None):
    """`corpus validar`: o mapeamento das etapas e o instantâneo das chaves."""
    problemas = Resultado(problemas_do_corpus(ctx))
    if getattr(a, "json", False):
        imprime_json({"problemas": [str(p) for p in problemas],
                      "relatos": [], "codigo": int(problemas.codigo)})
        return problemas.codigo
    if problemas:
        imprime_problemas(problemas, ctx.config)
        return problemas.codigo
    print("Arquivos do corpus na forma esperada.")
    return Saida.OK


# ---------------------------------------------------------------------- pendências
# Campos de conferência cujo valor diferente de `true` é conferência ainda não feita.
CAMPOS_PENDENTES = ((C_VERIFICACAO.chave, "verificação"),)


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
        alinhamento = e.get(C_ALINHAMENTO.chave) or {}
        if not alinhamento:
            abertos.append(f"alinhamento a informar ({C_ALINHAMENTO.chave})")
        elif not ancoras_ & set(alinhamento):
            abertos.append(f"sem faceta âncora ({', '.join(d['ancoras'])}) — "
                           f"regra em branco; só se relata")
        abertos += [rotulo for campo, rotulo in CAMPOS_PENDENTES
                    if campo_pendente(e.get(campo))]
        z = e.get("zotero")
        if z and not z["palavras_chave"]:
            abertos.append("palavras-chave ausentes no item do Zotero — "
                           "`sementes sincronizar --gravar`")
        if abertos:
            linhas.append(f"[semente {e['id']} {e['chave']}] pendente: {', '.join(abertos)}")
    for c in (d.get("zotero") or {}).get("fora", []):
        linhas.append(f"[zotero] item {c['doi'] or c['chave_item']} na coleção e fora do arquivo "
                      f"de sementes — `sementes sincronizar --gravar` o retira da coleção, "
                      f"ou acrescentar a semente")
    return linhas


def pendencias_artefatos(ctx):
    """As pendências dos artefatos, derivadas do protocolo e dos registros, sem escrever.

    Devolve `(linhas, d)`. É a mesma leitura de `projeto mostrar --pendencias`; o panorama a reusa
    para não manter uma segunda descrição das pendências.
    """
    from .termos import registro as R                              # noqa: PLC0415
    from .termos import decisao as D                               # noqa: PLC0415
    from .termos.planejamento import STATUS_MANUAL, automaticos, manuais  # noqa: PLC0415
    d = ctx.protocolo()
    linhas = []
    pasta = _pasta_das_buscas(ctx)
    validacao_ = ctx.config.caminho("execucao.consultas")
    termos_ = ctx.config.caminho("protocolo.termos")

    algum = any((ctx.config.raiz / ctx.config.arquivo_da_base(b["sigla"], "execucoes")).exists()
                for b in d["bases"])
    arquivos, erros = _arquivos_dos_registros(ctx, d)
    for erro in erros:
        linhas.append(str(erro))
    if not algum:
        linhas.append(f"[ausente] {pasta}: nenhum `{A.arquivo('execucoes')}` — registre a "
                      f"primeira execução com  {CMD_IMPORTAR}")

    linhas += pendencias_sementes(d)
    from .sincronizacao_sementes import pendencias as pendencias_metadados  # noqa: PLC0415
    linhas += pendencias_metadados(ctx, d)

    if algum:
        from .busca.registro import agrega_registro                    # noqa: PLC0415
        bases = agrega_registro(arquivos, d["bases"]).get("bases") or {}
        com_arquivo = 0
        for bd in [b["id"] for b in d["bases"]]:
            base = bases.get(bd) or {}
            nome = base.get("base") or bd
            for e in base.get("execucoes") or []:
                if not isinstance(e, dict):
                    continue
                lidos = e.get("registros_lidos")
                vazia = isinstance(lidos, int) and not isinstance(lidos, bool) and lidos == 0
                if e.get("identificador"):
                    com_arquivo += 1
                    if e.get("status") not in STATUS_EXECUCAO:
                        linhas.append(
                            f"[{bd} {e.get('id')}] execução registrada com status "
                            f"{e.get('status')!r} — reconferir ou reimportar")
                    if not e.get("colecao_zotero") and not vazia:
                        linhas.append(
                            f"[{bd} {e.get('id')}] execução sem `colecao_zotero` — "
                            f"reimportar com {CMD_IMPORTAR}")
        if not com_arquivo:
            linhas.append(f"[registro] nenhuma execução com exportação registrada — use  "
                          f"{CMD_IMPORTAR}")

    # Validação terminológica: o registro em memória é o sincronizado com o quadro, de
    # modo que o termo ainda sem tabela conta como aguardando consulta.
    for arq in (validacao_, termos_):
        if not arq.exists():
            linhas.append(f"[validação] {ctx.config.relativo(arq)} ausente: nenhum termo tem aceite "
                          f"do ReT — rode  {CMD_VALIDAR}")
    tabelas = R.sincroniza(d, R.le(ctx.texto_validacao, ctx.caminhos_termos))
    aguardando = sum(1 for t in tabelas
                     if automaticos(d, t["faceta"], t["idioma"]) and not R.consultado(t))
    if aguardando:
        linhas.append(f"[validação] {aguardando} termo(s) aguardando consulta — rode  "
                      f"{CMD_BUSCAR}")
    sem_aceite = sum(1 for t in tabelas if R.consultado(t) and not R.decidido(t)
                     and not D.so_sugestoes(t))
    if sem_aceite:
        linhas.append(f"[validação] {sem_aceite} termo(s) consultado(s) sem aceite do ReT — "
                      f"preencher `aceite_ReT` em {ctx.config.relativo(termos_)}; até todo termo ter "
                      f"aceite, a linha \"Descritores correspondentes\" é só relatada")
    # A pendência manual é derivada do protocolo: fica pendente o termo com instrumento
    # `Manual` planejado e sem aceite do ReT.
    pend_manual = sum(1 for t in tabelas
                      if manuais(d, t["faceta"], t["idioma"]) and not R.decidido(t))
    if pend_manual:
        linhas.append(f"[validação] {pend_manual} termo(s) {STATUS_MANUAL} — consultar o "
                      f"instrumento e registrar o aceite em {ctx.config.relativo(termos_)}")

    # Lacuna que o próprio procedimento de busca declara e deixa em aberto. A decisão é do
    # pesquisador: acrescentar o termo à string, com nova execução e nova medição da
    # recuperação das sementes, ou manter a perda e declará-la no relatório.
    for base in d["bases"]:
        try:
            b = da_base(ctx, d, base["sigla"]).derivado
        except ProtocoloInvalido as e:
            linhas.append(f"[{base['sigla']}] procedimento de busca ilegível: {e}")
            continue
        pendentes = [e for e in b["declaracao"]["exclusoes"]
                     if A.MOTIVO_PENDENTE in normaliza(e["motivo"])]
        if pendentes:
            linhas.append(
                f"[{b['base']['nome']}] {len(pendentes)} termo(s) declarado(s) como lacuna, "
                f"com decisão pendente: " +
                ", ".join(f"{e['termo']} ({e['faceta']})" for e in pendentes[:6]))
    return linhas, d


def cmd_pendencias(ctx, a=None):
    """Relata o que está aberto, sem escrever arquivo algum."""
    linhas, d = pendencias_artefatos(ctx)
    from .integracoes.zotero.copia import origem_das_sementes                          # noqa: PLC0415
    pasta = _pasta_das_buscas(ctx)
    if getattr(a, "json", False):
        imprime_json({"sementes": origem_das_sementes(d["zotero"]),
                      "pasta": pasta, "pendencias": linhas, "codigo": int(Saida.OK)})
        return Saida.OK
    print(f"Sementes: {origem_das_sementes(d['zotero'])}.")
    if not linhas:
        print(f"Nenhuma pendência detectada nos artefatos de {pasta}/.")
    else:
        print(f"{len(linhas)} pendência(s) detectada(s) — relato, nada foi escrito:\n")
        for l in linhas:
            print("  " + l)
    return Saida.OK
