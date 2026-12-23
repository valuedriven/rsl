"""Roteiro e registro do resultado de uma sondagem do roteiro de uma base.

`buscas sondar --base <sigla> --sondagem <id da sondagem>`, sem `--retorno`, imprime o roteiro completo da sondagem,
com o resultado vigente, e nada grava; opção de registro sem `--retorno` sai com USO, para
que um registro incompleto nunca vire impressão silenciosa. Com `--retorno`, grava o
resultado no bloco de resultados do `sondagens.toml` da pasta da base, delimitado pelos
marcadores da gramática, de forma atômica, com no máximo um resultado por sondagem: a
sondagem refeita substitui a anterior.
Só o bloco se reescreve: o roteiro, antes do marcador de início, se preserva byte a byte
(a biblioteca padrão não escreve TOML, e reescrever o arquivo perderia os comentários). Cada
resultado leva o selo (SHA-256 da forma canônica dos demais campos), e o bloco com selo
divergente — resultado editado à mão — recusa o registro com DADOS. A situação dos elementos
e o estado das capacidades são calculados na leitura da fonte: o comando os exibe, e não há
mudança a levar à fonte.

A data e a hora são obrigatórias, sem padrão "agora": a sondagem costuma ser registrada
depois de feita, e a data presumida seria falsa. O resultado registrado é a evidência da
sondagem: consultas, retornos, mensagem da interface (`--mensagem CONSULTA TEXTO`), data e hora,
leitura e observação, sem arquivo de transcrição. A exportação usada na sondagem, quando há,
fica em `[temporarios] pasta`, fora do controle de versão: `--exportacao ARQUIVO` grava o
nome, o SHA-256 e as contagens calculadas do arquivo pelo leitor das análises.

O texto submetido de cada consulta é o literal resolvido pela composição corrente da base
(`Composicao.sondagens`): o `texto` declarado, ou, na consulta por referência (`expressao`),
o texto da expressão com a transformação declarada, nunca a referência. Assim o registro
guarda o que foi à base naquela data, ainda que as strings mudem depois. `--submetido
CONSULTA TEXTO` substitui o texto da consulta CONSULTA, depois da resolução.
"""

import datetime
import hashlib
import pathlib
import re

from . import achados
from . import adaptadores as A
from .arquivos import TOMLDecodeError, caminho_do_manifesto, grava as grava_arquivo, le_toml
from .config import relativo
from .erros import (BlocoInvalido, DadosInvalidos, ErroRSL, ProtocoloInvalido, Recusas,
                    Reprovado, Uso)
from .adaptadores import (da_base, le_bloco, le_exportacao, le_relacao,
                          ordem_das_sondagens, relacao_verificada, selo_de)
from .saida import Saida, detalhe, registra_resumo


def _data(texto):
    try:
        return datetime.datetime.fromisoformat(texto)
    except (TypeError, ValueError):
        raise Uso(f"--data-hora {texto!r} não é ISO 8601 (AAAA-MM-DDTHH:MM)") from None


def exportacao_nos_temporarios(cfg, arquivo):
    """O arquivo de `--exportacao`, resolvido, dentro de `[temporarios] pasta`; fora dela,
    USO. Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    temporarios = cfg.caminho("temporarios.pasta").resolve()
    arq = pathlib.Path(arquivo)
    arq = (arq if arq.is_absolute() else cfg.raiz / arq).resolve()
    if not arq.is_relative_to(temporarios):
        raise Uso(f"--exportacao {arquivo!r} fora de `[temporarios] pasta` "
                  f"({cfg.valor('temporarios.pasta')!r}): a exportação da sondagem fica na "
                  f"pasta de temporários, fora do controle de versão, identificada pelo "
                  f"SHA-256 no resultado")
    return arq, temporarios


def sha256(caminho):
    return hashlib.sha256(pathlib.Path(caminho).read_bytes()).hexdigest()


def descreve_exportacao(cfg, arquivo):
    """O campo `exportacao` do resultado: nome relativo a `[temporarios] pasta`, SHA-256 e
    contagens calculadas pelo leitor das análises."""
    arq, temporarios = exportacao_nos_temporarios(cfg, arquivo)
    if not arq.is_file():
        raise DadosInvalidos(f"--exportacao {arquivo!r} não existe")
    regs = le_exportacao(arq)
    tem = lambda campo: sum(1 for r in regs if str(r.get(campo) or "").strip())  # noqa: E731
    return {"arquivo": arq.relative_to(temporarios).as_posix(), "sha256": sha256(arq),
            "registros": len(regs), "com_titulo": tem("titulo"), "com_resumo": tem("resumo"),
            "com_palavras_chave": tem("palavras_chave"), "com_doi": tem("doi")}


def _consulta(k, n, opcao, sd):
    try:
        idx = int(k)
    except ValueError:
        raise Uso(f"{opcao} {k!r}: CONSULTA é o número da consulta") from None
    if not 1 <= idx <= n:
        raise Uso(f"{opcao} {k}: {sd} tem as consultas 1 a {n}; a consulta {k} não existe")
    return idx


def retornos_por_consulta(sd, s, retornos):
    """Lista de retornos na ordem das consultas declaradas. Aceita a forma da interface
    (`--retorno CONSULTA RETORNO`, cada consulta uma vez, em qualquer ordem) e a lista plana
    na ordem (folha e chamadas internas). Nomeada para que o autoteste a desligue e prove que
    o caso falharia."""
    retornos = list(retornos)
    n = len(s["consultas"])
    if any(isinstance(x, (list, tuple)) for x in retornos):
        if not all(isinstance(x, (list, tuple)) and len(x) == 2 for x in retornos):
            raise Uso(f"--retorno {retornos!r}: esperado CONSULTA RETORNO por ocorrência")
        por_consulta = {}
        for k, valor in retornos:
            idx = _consulta(k, n, "--retorno", sd)
            if idx in por_consulta:
                raise Uso(f"--retorno {idx}: consulta repetida em {sd}; cada consulta recebe "
                          f"um --retorno CONSULTA RETORNO")
            if not isinstance(valor, int) or isinstance(valor, bool):
                raise Uso(f"--retorno {idx} {valor!r}: RETORNO é um número inteiro")
            por_consulta[idx] = valor
        faltam = [k for k in range(1, n + 1) if k not in por_consulta]
        if faltam:
            raise Uso(f"--retorno: faltam as consultas {faltam} de {sd}; cada consulta "
                      f"declarada recebe um --retorno CONSULTA RETORNO")
        return [por_consulta[k] for k in range(1, n + 1)]
    if len(retornos) != n:
        raise Uso(f"{sd} declara {n} consulta(s); vieram {len(retornos)} --retorno")
    if not all(isinstance(x, int) and not isinstance(x, bool) for x in retornos):
        raise Uso(f"--retorno {retornos!r}: a lista tem um inteiro por consulta")
    return retornos


def id_do_registro(lista, sd, quando):
    """O id do resultado: o da entrada vigente da mesma sondagem quando a data é a mesma
    (a citação na fonte continua valendo), senão o prefixo minúsculo da sondagem e a data."""
    novo = f"{sd.lower()}-{quando.date().isoformat()}"
    vigente = next((r for r in lista if isinstance(r, dict) and r.get("sondagem") == sd),
                   None)
    if vigente and A.e_id_de_sondagem(vigente.get("id")):
        try:
            mesma = datetime.datetime.fromisoformat(vigente.get("data_hora")).date() \
                == quando.date()
        except (TypeError, ValueError):
            mesma = False
        if mesma:
            return vigente["id"]
    return novo


# ------------------------------------------------------------ serialização do bloco
_CONTROLE = re.compile(r'[\x00-\x1f\x7f"\\]')
_ESCAPES = {'"': '\\"', "\\": "\\\\", "\b": "\\b", "\t": "\\t", "\n": "\\n", "\f": "\\f",
            "\r": "\\r"}
# Ordem dos campos no bloco: a da gramática.
ORDEM = [c.chave for c in A.T_RES_SONDAGEM.campos]


def campos_fora_do_esquema(resultado):
    """Chaves do resultado de sondagem que a gramática não declara (inclusive `resultado` e
    `estado`, que vêm do roteiro).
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


def _valor(v):
    """Um valor do resultado em TOML: texto, inteiro, tabela embutida ou lista."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return '"' + _CONTROLE.sub(lambda m: _ESCAPES.get(m.group(0),
                                                           f"\\u{ord(m.group(0)):04x}"),
                                   v) + '"'
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {_valor(x)}" for k, x in v.items()) + " }"
    if isinstance(v, list):
        if not v:
            return "[]"
        return "[\n" + "".join(f"  {_valor(x)},\n" for x in v) + "]"
    raise DadosInvalidos(f"valor de tipo {type(v).__name__} fora da forma do resultado: {v!r}")


def texto_do_resultado(r):
    """Uma tabela `[[resultados]]`, com os campos na ordem da gramática."""
    linhas = [f"[[{A.TABELA_RESULTADOS}]]"]
    for k in sorted(r, key=lambda x: ORDEM.index(x) if x in ORDEM else len(ORDEM)):
        linhas.append(f"{k} = {_valor(r[k])}")
    return "\n".join(linhas) + "\n"


def texto_do_bloco(resultados):
    """O bloco inteiro, com os marcadores: uma tabela por resultado, separadas por linha
    vazia."""
    corpo = "\n".join(texto_do_resultado(r) for r in resultados)
    return f"{A.BLOCO_RESULTADOS_INICIO}\n{corpo}{A.BLOCO_RESULTADOS_FIM}\n"


def selo_divergente(r):
    """O resultado tem selo ausente ou diferente do calculado (editado à mão). Nomeada para
    que o autoteste a desligue e prove que o caso falharia."""
    return not isinstance(r, dict) or r.get("selo") != selo_de(r)


def texto_com_bloco(texto, resultados, doc):
    """O texto do `sondagens.toml` com o bloco de resultados substituído: o roteiro, antes
    do marcador de início, fica igual byte a byte; sem bloco, o bloco vai ao fim. Confere a
    releitura antes de devolver: o roteiro igual e os resultados iguais aos gravados."""
    roteiro, _ = le_bloco(texto, doc)
    base = roteiro if roteiro.endswith("\n") or not roteiro else roteiro + "\n"
    if base and not base.endswith("\n\n"):
        base += "\n"
    novo = base + texto_do_bloco(resultados)
    relido_roteiro, relidos = le_bloco(novo, doc)
    if not novo.startswith(roteiro) or relidos != resultados:
        raise DadosInvalidos(f"{doc}: a releitura do bloco de resultados difere do gravado; "
                             f"nada foi gravado")
    try:
        le_toml(novo)
    except TOMLDecodeError as e:
        raise DadosInvalidos(f"{doc}: o arquivo com o bloco novo não é TOML válido ({e}); "
                             f"nada foi gravado") from None
    return novo


def leitura_inconclusiva(s):
    """O número da leitura inconclusiva (estado `nao_verificado`) da sondagem."""
    return next(k for k, l in enumerate(s["leituras"], 1)
                if l["estado"] == A.SITUACAO_NAO_VERIFICADO)


def leitura_calculavel(s):
    """Toda leitura não inconclusiva da sondagem declara `relacao`."""
    return all("relacao" in l for l in s["leituras"]
               if l["estado"] != A.SITUACAO_NAO_VERIFICADO)


def _acao_roteiro(cfg, sigla, sd, ponto):
    """Ação corretiva de um registro de sondagem recusado: o ponto da fonte e o comando."""
    onde = (f"`{cfg.busca(sigla)}/sondagens.toml`" if cfg is not None and sigla
            else "`sondagens.toml` da pasta da base")
    base = sigla or "<sigla>"
    return (f"{ponto} em {onde} e repetir o registro com `{achados.CMD} buscas sondar "
            f"--base {base} --sondagem {sd} --retorno <consulta> <retorno> "
            f"--data-hora <data-hora> --gravar`")


def leitura_calculada(sd, s, retornos, mensagens, cfg=None, sigla=None):
    """A leitura pelos retornos: a única cuja `relacao` se verifica; nenhuma, ou retorno com
    mensagem da interface, a inconclusiva. Mais de uma relação verificada reprova: o roteiro
    é ambíguo. Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    inconclusiva = leitura_inconclusiva(s)
    if mensagens:
        return inconclusiva
    verificadas = [k for k, l in enumerate(s["leituras"], 1) if "relacao" in l
                   and relacao_verificada(le_relacao(l["relacao"], len(s["consultas"])),
                                          retornos)]
    if len(verificadas) > 1:
        raise Reprovado(
            f"{sd}: as relações das leituras {verificadas} se verificam com os "
            f"retornos {list(retornos)} — roteiro ambíguo (as leituras devem ser "
            f"mutuamente exclusivas); corrigir a `relacao` na fonte. Nada foi "
            f"gravado",
            acao=_acao_roteiro(
                cfg, sigla, sd,
                "corrigir a `relacao` das leituras para que sejam mutuamente exclusivas"))
    return verificadas[0] if verificadas else inconclusiva


def leitura_do_registro(sd, s, retornos, leitura, conferido, observacao, mensagens,
                         cfg=None, sigla=None):
    """(leitura, origem) do registro. Calculável: a calculada, com `--conferido` quando ela
    declara `conferir`; `--leitura` diferente só apontando a inconclusiva, com
    `--observacao`. Não calculável: a declarada, obrigatória. Nomeada para que o autoteste a
    desligue e prove que o caso falharia."""
    n = len(s["leituras"])
    if leitura is not None and not 1 <= leitura <= n:
        raise Uso(f"--leitura {leitura!r}: {sd} declara as leituras 1 a {n}")
    if not leitura_calculavel(s):
        if leitura is None:
            raise Uso(f"--leitura {leitura!r}: {sd} declara as leituras 1 a {n}, e nem toda "
                      f"leitura não inconclusiva declara `relacao`: a leitura é declarada")
        return leitura, A.LEITURA_DECLARADA
    calculada = leitura_calculada(sd, s, retornos, mensagens, cfg, sigla)
    if leitura is not None and leitura != calculada:
        if leitura == leitura_inconclusiva(s) and observacao:
            return leitura, A.LEITURA_DECLARADA
        raise Reprovado(
            f"{sd}: --leitura {leitura} difere da leitura calculada pelos "
            f"retornos ({calculada}); só se rebaixa à inconclusiva "
            f"({leitura_inconclusiva(s)}), com --observacao dizendo a conferência "
            f"qualitativa que falhou. Nada foi gravado",
            acao=_acao_roteiro(
                cfg, sigla, sd,
                f"corrigir `--leitura` para a calculada ({calculada}) ou ajustar a "
                f"`relacao` das leituras"))
    conferir = s["leituras"][calculada - 1].get("conferir")
    if conferir and not conferido:
        raise Uso(f"{sd}: a leitura calculada ({calculada}) pede a conferência qualitativa: "
                  f"{conferir!r}. Conferida, passe --conferido; não conferida, passe "
                  f"--leitura {leitura_inconclusiva(s)} --observacao \"<o que falhou>\". "
                  f"Nada foi gravado")
    return calculada, A.LEITURA_CALCULADA


def _base(d, sigla):
    b = next((x for x in d["bases"] if x["sigla"] == sigla), None)
    if b is None:
        raise Uso(f"base {sigla!r} não consta da tabela de bases do protocolo "
                  f"({[x['sigla'] for x in d['bases']]})")
    return b


def prepara(ctx, d, fonte, comp, sigla, sd, retornos, leitura, data_hora, submetidos=(),
            observacao="", mensagens=(), exportacao=None, conferido=False):
    """O resultado de uma sondagem, sem `id` nem selo, validado pelas regras do registro;
    nada grava. `comp` é a composição corrente da base (para o texto por referência)."""
    if not data_hora:
        raise Uso("falta --data-hora: obrigatório, sem padrão, porque o registro costuma ser "
                  "posterior à sondagem")
    quando = _data(data_hora)
    s = fonte["sondagens"].get(sd)
    if s is None:
        raise ProtocoloInvalido(A.T_SONDAGENS, f"o roteiro de {sigla} não declara a sondagem "
                                               f"{sd!r} ({sorted(fonte['sondagens'])})",
                                fonte["doc"])
    n = len(s["consultas"])
    retornos = retornos_por_consulta(sd, s, retornos)
    mensagens_ = {}
    for k, texto in mensagens:
        mensagens_[_consulta(k, n, "--mensagem", sd)] = texto
    leitura, origem = leitura_do_registro(sd, s, list(retornos), leitura, conferido,
                                          observacao, mensagens_, cfg=ctx.config, sigla=sigla)
    exportado = descreve_exportacao(ctx.config, exportacao) if exportacao else None
    if comp.indecidiveis and any("expressao" in c for c in s["consultas"]):
        raise Reprovado(
            f"{sigla}: flexão indecidível — o texto de {sd} por referência não "
            f"se resolve; declarar a exceção em "
            f"`{ctx.config.valor('protocolo.termos')}`",
            acao=achados.ORIENTACAO[achados.FLEXAO_INDECIDIVEL]([sigla], ctx.config))
    textos = [r["texto"] for r in comp.sondagens[sd]]
    for k, texto in submetidos:
        textos[_consulta(k, len(textos), "--submetido", sd) - 1] = texto
    consultas = []
    for k, (t, r) in enumerate(zip(textos, retornos), 1):
        consultas.append({"texto": t, "retorno": r,
                          **({"mensagem": mensagens_[k]} if k in mensagens_ else {})})
    return {"sondagem": sd, "quando": quando, "consultas": consultas, "leitura": leitura,
            "leitura_origem": origem, "exportacao": exportado, "observacao": observacao}


def grava(ctx, fonte, preparados):
    """Grava os resultados preparados numa só escrita atômica do bloco de resultados; a
    sondagem refeita substitui a anterior. O texto atual vem do `ctx` (`fonte_bruta`), e
    `ctx.grava` confere o arquivo contra o lido antes de gravar: o arquivo editado depois da
    leitura recusa com `FonteMudou`. Devolve os resultados gravados, na ordem."""
    sigla = fonte["sigla"]
    doc = f"{fonte['arquivos']['sondagens']}"
    bruta = ctx.fonte_bruta(sigla, fonte["pasta"])
    texto_atual = None if bruta is None else bruta["arquivos"].get("sondagens")
    if texto_atual is None:
        raise FileNotFoundError(ctx.config.raiz / fonte["arquivos"]["sondagens"])
    try:
        _, lista = le_bloco(texto_atual, doc)
    except BlocoInvalido as e:
        raise DadosInvalidos(f"{e}; nada foi gravado") from None
    adulterados = [r.get("id") if isinstance(r, dict) else r for r in lista
                   if selo_divergente(r)]
    if adulterados:
        raise DadosInvalidos(f"{doc}: resultado(s) {adulterados} com selo divergente — "
                             f"editado(s) à mão; o resultado se refaz por `sondagem "
                             f"executar`, e não à mão. Nada foi gravado")
    gravados = []
    for p in preparados:
        sd, quando = p["sondagem"], p["quando"]
        # Um resultado por sondagem: a refeita substitui a anterior. Mesma data mantém o id
        # do vigente (inclusive o id com sufixo aceito, que a fonte pode citar).
        rid = id_do_registro(lista, sd, quando)
        lista = [r for r in lista if r.get("sondagem") != sd]
        resultado = {"id": rid, "sondagem": sd,
                     "data_hora": quando.isoformat(timespec="minutes"),
                     "consultas": p["consultas"], "leitura": p["leitura"],
                     "leitura_origem": p["leitura_origem"]}
        if p["exportacao"]:
            resultado["exportacao"] = p["exportacao"]
        resultado["observacao"] = p["observacao"]
        resultado["selo"] = selo_de(resultado)
        lista.append(resultado)
        gravados.append(resultado)
    novo = texto_com_bloco(texto_atual, lista, doc)
    ctx.grava(("fonte", sigla, "sondagens"), novo)
    return gravados


def relata(ctx, d, sigla, gravados, saida=print):
    """A citação e a situação e o estado calculados, da fonte relida, de cada resultado
    gravado: nada a levar à fonte. É detalhe da conferência, só no modo verboso."""
    b = _base(d, sigla)
    relida = da_base(ctx.com_fontes({}), d, sigla).fonte
    situacao = {x["elemento"]: x for x in relida["dado"]["sintaxe"]}
    situacao.update({x["texto"]: x for x in relida["dado"].get("regras_de_montagem", [])})
    linhas = []
    for r in gravados:
        sd = r["sondagem"]
        s = relida["sondagens"][sd]
        linhas += [
            f"Registrado no bloco de resultados de {relida['arquivos']['sondagens']}: "
            f"{b['id']}/{r['id']}.",
            f"Situação calculada dos elementos de {sd} (leitura {r['leitura']}, "
            f"{r['leitura_origem']}):"]
        for el in s["elementos"]:
            item = situacao[el]
            cit = f" ({item['citacao']})" if item.get("citacao") else ""
            linhas.append(f"  - {el!r}: {item['situacao']}{cit}")
        caps = {c: x for c, x in relida["capacidades"].items()
                if x["elemento"] in s["elementos"]}
        if caps:
            linhas.append("Estado calculado das capacidades que esses elementos sustentam:")
            for c, x in caps.items():
                linhas.append(f"  - {c}: {x['estado']}")
    linhas.append(f"O procedimento traz o resultado na §7: gerar com `python3 -m rsl buscas "
                  f"gerar --base {sigla} --gravar`.")
    detalhe(*linhas, emite=saida)


def registra(ctx, sigla, sd, retornos, leitura, data_hora, submetidos=(),
             observacao="", saida=print, mensagens=(), exportacao=None, conferido=False,
             gravar=True):
    d = ctx.protocolo()
    _base(d, sigla)
    if not data_hora:
        raise Uso("falta --data-hora: obrigatório, sem padrão, porque o registro costuma ser "
                  "posterior à sondagem")
    base = da_base(ctx, d, sigla, lastro=False)
    fonte, comp = base.fonte, base.comp
    # A base bloqueada por capacidade sem lastro também registra: o registro é o que a
    # desbloqueia.
    p = prepara(ctx, d, fonte, comp, sigla, sd, retornos, leitura, data_hora, submetidos,
                observacao, mensagens, exportacao, conferido)
    if not gravar:
        saida(f"Sem --gravar: a sondagem {sd} de {sigla} seria registrada com a leitura "
              f"{p['leitura']} ({p['leitura_origem']}); nada foi gravado.")
        registra_resumo(f"conferido: sondagem {sd} de {sigla}, leitura {p['leitura']} "
                        f"({p['leitura_origem']}); ensaio, nada foi gravado")
        return Saida.OK
    relata(ctx, d, sigla, grava(ctx, fonte, [p]), saida=saida)
    registra_resumo(f"gerado e gravado: resultado da sondagem {sd} de {sigla}, leitura "
                    f"{p['leitura']} ({p['leitura_origem']}), no bloco de resultados")
    return Saida.OK


def recusa_registro_sem_retorno(leitura=None, data_hora=None, submetidos=(), observacao=None,
                                mensagens=(), exportacao=None, conferido=False):
    """Sem `--retorno`, `buscas sondar` só imprime o roteiro: opção própria do registro sai
    com USO, nomeando cada uma, e nada se grava. Nomeada para que o autoteste a desligue e
    prove que o caso falharia."""
    dadas = [nome for nome, valor in (
        ("--leitura", leitura is not None), ("--data-hora", data_hora is not None),
        ("--conferido", bool(conferido)),
        ("--mensagem", bool(mensagens)), ("--submetido", bool(submetidos)),
        ("--exportacao", bool(exportacao)), ("--observacao", observacao is not None))
        if valor]
    if dadas:
        raise Uso(f"{', '.join(dadas)} sem --retorno: sem --retorno, `buscas sondar` só "
                  f"imprime o roteiro; para registrar, passe --retorno CONSULTA RETORNO uma "
                  f"vez por consulta declarada. Nada foi gravado")


# ------------------------------------------------------------ folha de sessão e lote
CAMPOS_DA_FOLHA = ("retorno", "mensagem", "submetido", "data_hora", "leitura", "conferido",
                   "exportacao", "observacao")


def _comentario(texto, recuo="# "):
    return [f"{recuo}{x}".rstrip() for x in str(texto).splitlines() or [""]]


def texto_da_folha(fonte, comp, sigla, sds, cfg):
    """A folha de sessão (TOML) das sondagens `sds`, na ordem dada: por sondagem, o texto de
    cada consulta, as leituras com `relacao` e `conferir`, e os campos a preencher."""
    lote = ("python3 -m rsl buscas sondar "
            f"--base {sigla} --lote {cfg.relativo(cfg.saida('folha_sondagens', base=sigla))}")
    L = [f"# Folha de sessão das sondagens de {sigla} ({fonte['bd']}), gravada por",
         f"# `python3 -m rsl buscas sondar --base {sigla} --folha`. Preencher durante a sessão e",
         f"# registrar ao fim com `{lote}`.",
         "# Sondagem sem `retorno` é ignorada. `consultas` é o texto a submeter: o registro grava",
         "# esse texto; o efetivamente submetido, quando difere, vai em `submetido` ({ 1 = \"…\" }).",
         "# `leitura` vazia: calculada pela `relacao`, quando o roteiro a declara; senão,",
         "# obrigatória. `mensagem` = { <k> = \"…\" }, mensagem da interface na consulta k.",
         f'base = "{sigla}"', ""]
    for sd in sds:
        s = fonte["sondagens"][sd]
        L += [f"# {'=' * 86}", f"# {sd} — {s['objetivo']}"]
        if s.get("depende_de"):
            L.append(f"# Depende de: {', '.join(s['depende_de'])}.")
        for k, c in enumerate(s["consultas"], 1):
            L.append(f"# Consulta {k} — {c['papel']}, em {c['onde']}.")
        for k, l in enumerate(s["leituras"], 1):
            L += _comentario(f"Leitura {k} ({l['estado']}): {l['resultado']}")
            if "relacao" in l:
                L.append(f"#   relacao: {l['relacao']}")
            if "conferir" in l:
                L += _comentario(f"  conferir: {l['conferir']}")
        L += ["[[sondagens]]", f'sondagem = "{sd}"',
              f"consultas = {_valor([r['texto'] for r in comp.sondagens[sd]])}",
              "retorno = []", "mensagem = {}", "submetido = {}", 'data_hora = ""',
              'leitura = ""', "conferido = false", 'exportacao = ""', 'observacao = ""', ""]
    return "\n".join(L)


def recusa_folha_existente(destino, substituir):
    """A folha existente, que pode estar preenchida, não se sobrescreve sem `--substituir`.
    Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    if destino.exists() and not substituir:
        raise Uso(f"a folha {relativo(destino)} já existe e pode estar preenchida: registre-a "
                  f"com --lote ou passe --substituir para gravar outra. Nada foi gravado")


def folha(ctx, sigla, sds=(), substituir=False, saida=print):
    """Grava a folha de sessão da base em `[saidas] folha_sondagens`: as sondagens pedidas,
    ou, sem elas, as sem resultado registrado, na ordem da §7. Não toca a pasta da base."""
    d = ctx.protocolo()
    _base(d, sigla)
    cfg = ctx.config
    destino = cfg.saida("folha_sondagens", base=sigla)
    recusa_folha_existente(destino, substituir)
    base = da_base(ctx, d, sigla, lastro=False)
    fonte, comp = base.fonte, base.comp
    sondagens = fonte["sondagens"]
    fora = [sd for sd in sds if sd not in sondagens]
    if fora:
        raise Uso(f"{fora}: o roteiro de {sigla} declara {sorted(sondagens)}")
    ordem = ordem_das_sondagens(sondagens,
                                prioridade=set(base.bloqueiam()))
    registradas = {r.get("sondagem") for r in fonte["resultados_registrados"]
                   if isinstance(r, dict)}
    escolhidas = [sd for sd in ordem if (sd in sds if sds else sd not in registradas)]
    if not escolhidas:
        saida(f"{sigla}: nenhuma sondagem sem resultado registrado; nada foi gravado.")
        registra_resumo(f"conferido: nenhuma sondagem sem resultado registrado em {sigla}; "
                        f"nada foi gravado")
        return Saida.OK
    if comp.indecidiveis and any("expressao" in c for sd in escolhidas
                                 for c in sondagens[sd]["consultas"]):
        raise Reprovado(
            f"{sigla}: flexão indecidível — o texto por referência não se "
            f"resolve; declarar a contagem em `{cfg.valor('protocolo.termos')}`",
            acao=achados.ORIENTACAO[achados.FLEXAO_INDECIDIVEL]([sigla], cfg))
    texto = texto_da_folha(fonte, comp, sigla, escolhidas, cfg)
    le_toml(texto)
    destino.parent.mkdir(parents=True, exist_ok=True)
    grava_arquivo(destino, texto)
    saida(f"Folha de sessão gravada em {cfg.relativo(destino)}: {', '.join(escolhidas)}.")
    saida(f"Registrar ao fim da sessão com `python3 -m rsl buscas sondar --base {sigla} --lote "
          f"{cfg.relativo(destino)}`.")
    registra_resumo(f"gerado e gravado: folha de sessão de {sigla} com "
                    f"{len(escolhidas)} sondagem(ns)")
    return Saida.OK


def _do_item(item, campo, tipo, padrao):
    v = item.get(campo, padrao)
    if not isinstance(v, tipo) or isinstance(v, bool) and tipo is not bool:
        raise Uso(f"`{campo}` = {v!r} fora da forma da folha")
    return v


def _pares(tabela, campo):
    if not isinstance(tabela, dict) or not all(isinstance(x, str) for x in tabela.values()):
        raise Uso(f"`{campo}` = {tabela!r}: tabela {{ <k> = \"texto\" }}")
    return list(tabela.items())


def _argumentos_do_item(item):
    """Os argumentos do registro individual de uma sondagem da folha."""
    desconhecidos = sorted(set(item) - {"sondagem", "consultas", *CAMPOS_DA_FOLHA})
    if desconhecidos:
        raise Uso(f"campo(s) {desconhecidos} fora da folha (admitidos: "
                  f"{['sondagem', 'consultas', *CAMPOS_DA_FOLHA]})")
    retornos = _do_item(item, "retorno", list, [])
    if not all(isinstance(x, int) and not isinstance(x, bool) for x in retornos):
        raise Uso(f"`retorno` = {retornos!r}: um inteiro por consulta")
    leitura = item.get("leitura", "")
    if leitura == "":
        leitura = None
    elif not isinstance(leitura, int) or isinstance(leitura, bool):
        raise Uso(f"`leitura` = {leitura!r}: número da leitura, ou vazia")
    consultas = _do_item(item, "consultas", list, [])
    submetidos = [(str(k), t) for k, t in enumerate(consultas, 1) if isinstance(t, str)]
    submetidos += _pares(item.get("submetido", {}), "submetido")
    return dict(retornos=retornos, leitura=leitura,
                data_hora=_do_item(item, "data_hora", str, "") or None,
                submetidos=submetidos,
                observacao=_do_item(item, "observacao", str, ""),
                mensagens=_pares(item.get("mensagem", {}), "mensagem"),
                exportacao=_do_item(item, "exportacao", str, "") or None,
                conferido=_do_item(item, "conferido", bool, False))


def lote(ctx, sigla, arquivo, saida=print, gravar=True):
    """Registra as sondagens preenchidas da folha pelas regras do registro individual. Uma
    recusa impede todas: lista as recusas e sai com a mais grave. Sem recusa, uma só escrita
    atômica do bloco. Sem `--gravar`, confere e mostra o plano, sem gravar."""
    d = ctx.protocolo()
    _base(d, sigla)
    arq = caminho_do_manifesto(ctx.config.raiz, arquivo)
    try:
        folha_ = le_toml(arq.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise DadosInvalidos(f"--lote {arquivo!r} não existe") from None
    except TOMLDecodeError as e:
        raise DadosInvalidos(f"--lote {arquivo!r} não é TOML válido ({e})") from None
    if folha_.get("base") != sigla:
        raise Uso(f"--lote {arquivo!r} é a folha de {folha_.get('base')!r}, não de {sigla!r}")
    itens = folha_.get("sondagens", [])
    if not isinstance(itens, list) or not all(isinstance(x, dict) for x in itens):
        raise DadosInvalidos(f"--lote {arquivo!r}: `[[sondagens]]` fora da forma")
    base = da_base(ctx, d, sigla, lastro=False)
    fonte, comp = base.fonte, base.comp
    preparados, recusas, ignoradas, vistas = [], [], [], set()
    for i, item in enumerate(itens, 1):
        sd = item.get("sondagem")
        rotulo = sd if isinstance(sd, str) else f"sondagens[{i}]"
        if not item.get("retorno"):
            ignoradas.append(rotulo)
            continue
        try:
            if rotulo in vistas:
                raise Uso(f"{rotulo} repetida na folha")
            vistas.add(rotulo)
            preparados.append(prepara(ctx, d, fonte, comp, sigla, sd,
                                      **_argumentos_do_item(item)))
        except ErroRSL as e:
            recusas.append((rotulo, e))
    if ignoradas:
        saida(f"Ignoradas, sem retorno preenchido: {', '.join(ignoradas)}.")
    if recusas:
        registra_resumo(f"interrompido: {len(recusas)} sondagem(ns) recusada(s) em "
                        f"{arquivo}; nada foi gravado")
        raise Recusas(f"{len(recusas)} sondagem(ns) recusada(s) em {arquivo}; nenhuma foi "
                      f"gravada:", recusas)
    if not preparados:
        saida(f"Nenhuma sondagem preenchida em {arquivo}; nada foi gravado.")
        registra_resumo(f"conferido: nenhuma sondagem preenchida em {arquivo}; "
                        f"nada foi gravado")
        return Saida.OK
    if not gravar:
        saida(f"Sem --gravar: {len(preparados)} sondagem(ns) seriam registradas em {arquivo}; "
              f"nada foi gravado:")
        for p in preparados:
            saida(f"  {p['sondagem']}: leitura {p['leitura']} ({p['leitura_origem']}), "
                  f"{p['quando'].isoformat(timespec='minutes')}")
        registra_resumo(f"conferido: {len(preparados)} sondagem(ns) da folha de {sigla} "
                        f"seriam registradas; ensaio, nada foi gravado")
        return Saida.OK
    relata(ctx, d, sigla, grava(ctx, fonte, preparados), saida=saida)
    registra_resumo(f"gerado e gravado: {len(preparados)} sondagem(ns) da base {sigla} no "
                    f"bloco de resultados")
    return Saida.OK


def recusa_lote_com_individual(sd=None, retornos=(), leitura=None, data_hora=None,
                               submetidos=(), observacao=None, mensagens=(),
                               exportacao=None, conferido=False, folha=False):
    """`--lote` com id de sondagem, com `--folha` ou com opção do registro individual sai
    com USO, nomeando-as. Nomeada para que o autoteste a desligue e prove que o caso
    falharia."""
    dadas = [nome for nome, valor in (
        (f"{A.I_SD.prefixo}n", sd is not None), ("--folha", folha), ("--retorno", bool(retornos)),
        ("--leitura", leitura is not None), ("--data-hora", data_hora is not None),
        ("--conferido", bool(conferido)), ("--mensagem", bool(mensagens)),
        ("--submetido", bool(submetidos)), ("--exportacao", bool(exportacao)),
        ("--observacao", observacao is not None)) if valor]
    if dadas:
        raise Uso(f"--lote com {', '.join(dadas)}: o lote lê da folha cada sondagem e os "
                  f"seus campos. Nada foi gravado")


def sonda(ctx, sigla, sd=None, retornos=(), leitura=None, data_hora=None,
          submetidos=(), observacao=None, mensagens=(), exportacao=None, saida=print,
          conferido=False, folha_=None, lote_=None, substituir=False, gravar=True):
    """`buscas sondar`: com `--lote`, o registro da folha; com `--folha`, a folha de sessão;
    sem `retornos`, o roteiro com o resultado vigente, sem gravar; com eles, o registro.
    `folha_` é a lista de ids de sondagem de `--folha` (vazia: as sem resultado), ou None."""
    d = ctx.protocolo()
    _base(d, sigla)
    if lote_ is not None:
        recusa_lote_com_individual(sd, retornos, leitura, data_hora, submetidos, observacao,
                                   mensagens, exportacao, conferido, folha_ is not None)
        if substituir:
            raise Uso("--substituir só com --folha")
        return lote(ctx, sigla, lote_, saida=saida, gravar=gravar)
    if folha_ is not None:
        extras = ([sd] if sd else []) + list(folha_)
        if retornos:
            raise Uso("--folha com --retorno: a folha não registra; o registro é por --lote")
        recusa_registro_sem_retorno(leitura, data_hora, submetidos, observacao, mensagens,
                                    exportacao, conferido)
        return folha(ctx, sigla, extras, substituir, saida=saida)
    if substituir:
        raise Uso("--substituir só com --folha")
    if sd is None:
        forma = f"{A.I_SD.prefixo}n"
        raise Uso(f"falta {forma}: `buscas sondar --base <sigla> --sondagem <{forma}>` "
                  "imprime o roteiro ou registra; "
                  f"sem {forma}, passe --folha (folha de sessão) ou --lote <arquivo> "
                  "(registro da folha)")
    if not retornos:
        recusa_registro_sem_retorno(leitura, data_hora, submetidos, observacao, mensagens,
                                    exportacao, conferido)
        from .adaptadores import imprime_sondagem                 # noqa: PLC0415
        return imprime_sondagem(ctx, sigla, sd, saida=saida)
    return registra(ctx, sigla, sd, retornos, leitura, data_hora, submetidos,
                    observacao or "", saida=saida, mensagens=mensagens,
                    exportacao=exportacao, conferido=conferido, gravar=gravar)


def cmd_executar(ctx, a):
    return sonda(ctx, a.base, a.sondagem, a.retorno, a.leitura, a.data_hora,
                 a.submetido, a.observacao, a.mensagem, a.exportacao or None,
                 conferido=a.conferido, folha_=a.folha, lote_=a.lote,
                 substituir=a.substituir, gravar=a.gravar)
