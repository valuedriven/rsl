"""Roteiro e registro do resultado de uma sondagem do roteiro de uma base.

`busca sondar <sigla> <SDn>`, sem `--retorno`, imprime o roteiro completo da sondagem, com o
resultado vigente, e nada grava; opção de registro sem `--retorno` sai com USO, para que um
registro incompleto nunca vire impressão silenciosa. Com `--retorno`, grava o resultado no bloco de resultados do
`sondagens.toml` da pasta da base, delimitado pelos marcadores da gramática, de forma
atômica, com no máximo um resultado por sondagem: a sondagem refeita substitui a anterior.
Só o bloco se reescreve: o roteiro, antes do marcador de início, se preserva byte a byte
(a biblioteca padrão não escreve TOML, e reescrever o arquivo perderia os comentários). Cada
resultado leva o selo (SHA-256 da forma canônica dos demais campos), e o bloco com selo
divergente — resultado editado à mão — recusa o registro com DADOS. A situação dos elementos
e o estado das capacidades são calculados na leitura da fonte: o comando os exibe, e não há
mudança a levar à fonte.

A data e a hora são obrigatórias, sem padrão "agora": a sondagem costuma ser registrada
depois de feita, e a data presumida seria falsa. O resultado registrado é a evidência da
sondagem: consultas, retornos, mensagem da interface (`--mensagem K TEXTO`), data e hora,
leitura e observação, sem arquivo de transcrição. A exportação usada na sondagem, quando há,
fica em `[dados] temporarios`, fora do controle de versão: `--exportacao ARQUIVO` grava o
nome, o SHA-256 e as contagens calculadas do arquivo pelo leitor das análises. A opção
retirada `--evidencia` é recusada, para que um roteiro antigo não pareça ter registrado
evidência.

O texto submetido de cada consulta é o literal resolvido pela composição corrente da base
(`Composicao.sondagens`): o `texto` declarado, ou, na consulta por referência (`expressao`),
o texto da expressão com a transformação declarada, nunca a referência. Assim o registro
guarda o que foi à base naquela data, ainda que as strings mudem depois. `--submetido K
TEXTO` substitui o texto da consulta K, depois da resolução.
"""

import datetime
import hashlib
import pathlib
import re
import tomllib

from . import gramatica as G
from .config import RAIZ
from .erros import BlocoInvalido, DadosInvalidos, ProtocoloInvalido, Reprovado, Uso
from .fonte import le_bloco, le_fonte, selo_de
from .geracao import grava_atomico
from .procedimentos import Composicao
from .saida import Saida


def _data(texto):
    try:
        return datetime.datetime.fromisoformat(texto)
    except (TypeError, ValueError):
        raise Uso(f"--data-hora {texto!r} não é ISO 8601 (AAAA-MM-DDTHH:MM)") from None


def recusa_evidencia(evidencias):
    """Recusa a opção retirada `--evidencia`: o resultado registrado é a evidência. Nomeada
    para que o autoteste a desligue e prove que o caso falharia."""
    if evidencias:
        raise Uso("--evidencia foi retirada: o resultado registrado (consultas, retornos, "
                  "mensagem, data e hora, leitura e observação) é a evidência da sondagem, "
                  "sem arquivo de transcrição; a mensagem da interface vai em --mensagem K "
                  "TEXTO, e a exportação, se houver, vai em --exportacao, dentro de "
                  "`[dados] temporarios`")


def exportacao_nos_temporarios(cfg, arquivo):
    """O arquivo de `--exportacao`, resolvido, dentro de `[dados] temporarios`; fora dela,
    USO. Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    temporarios = cfg.caminho("dados.temporarios").resolve()
    arq = pathlib.Path(arquivo)
    arq = (arq if arq.is_absolute() else RAIZ / arq).resolve()
    if not arq.is_relative_to(temporarios):
        raise Uso(f"--exportacao {arquivo!r} fora de `[dados] temporarios` "
                  f"({cfg.valor('dados.temporarios')!r}): a exportação da sondagem fica na "
                  f"pasta de temporários, fora do controle de versão, identificada pelo "
                  f"SHA-256 no resultado")
    return arq, temporarios


def sha256(caminho):
    return hashlib.sha256(pathlib.Path(caminho).read_bytes()).hexdigest()


def descreve_exportacao(cfg, arquivo):
    """O campo `exportacao` do resultado: nome relativo a `[dados] temporarios`, SHA-256 e
    contagens calculadas pelo leitor das análises."""
    from .busca.leitores import le_arquivo                          # noqa: PLC0415
    arq, temporarios = exportacao_nos_temporarios(cfg, arquivo)
    if not arq.is_file():
        raise DadosInvalidos(f"--exportacao {arquivo!r} não existe")
    regs = le_arquivo(arq)
    tem = lambda campo: sum(1 for r in regs if str(r.get(campo) or "").strip())  # noqa: E731
    return {"arquivo": arq.relative_to(temporarios).as_posix(), "sha256": sha256(arq),
            "registros": len(regs), "com_titulo": tem("titulo"), "com_resumo": tem("resumo"),
            "com_palavras_chave": tem("palavras_chave"), "com_doi": tem("doi")}


def _consulta(k, n, opcao, sd):
    try:
        idx = int(k)
    except ValueError:
        raise Uso(f"{opcao} {k!r}: K é o número da consulta") from None
    if not 1 <= idx <= n:
        raise Uso(f"{opcao} {k}: {sd} tem as consultas 1 a {n}; a consulta {k} não existe")
    return idx


def id_do_registro(lista, sd, quando):
    """O id do resultado: o da entrada vigente da mesma sondagem quando a data é a mesma
    (a citação na fonte continua valendo), senão `sd<n>-<data>`."""
    novo = f"{sd.lower()}-{quando.date().isoformat()}"
    vigente = next((r for r in lista if isinstance(r, dict) and r.get("sondagem") == sd),
                   None)
    if vigente and G.e_id_de_sondagem(vigente.get("id")):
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
ORDEM = [c.chave for c in G.T_RES_SONDAGEM.campos]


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
    linhas = [f"[[{G.TABELA_RESULTADOS}]]"]
    for k in sorted(r, key=lambda x: ORDEM.index(x) if x in ORDEM else len(ORDEM)):
        linhas.append(f"{k} = {_valor(r[k])}")
    return "\n".join(linhas) + "\n"


def texto_do_bloco(resultados):
    """O bloco inteiro, com os marcadores: uma tabela por resultado, separadas por linha
    vazia."""
    corpo = "\n".join(texto_do_resultado(r) for r in resultados)
    return f"{G.BLOCO_RESULTADOS_INICIO}\n{corpo}{G.BLOCO_RESULTADOS_FIM}\n"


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
        tomllib.loads(novo)
    except tomllib.TOMLDecodeError as e:
        raise DadosInvalidos(f"{doc}: o arquivo com o bloco novo não é TOML válido ({e}); "
                             f"nada foi gravado") from None
    return novo


def registra(ctx, sigla, sd, retornos, leitura, data_hora, evidencias=(), submetidos=(),
             observacao="", saida=print, mensagens=(), exportacao=None):
    d = ctx.protocolo()
    b = next((x for x in d["bases"] if x["sigla"] == sigla), None)
    if b is None:
        raise Uso(f"base {sigla!r} não consta da tabela de bases do protocolo "
                  f"({[x['sigla'] for x in d['bases']]})")
    if not data_hora:
        raise Uso("falta --data-hora: obrigatório, sem padrão, porque o registro costuma ser "
                  "posterior à sondagem")
    recusa_evidencia(evidencias)
    quando = _data(data_hora)
    fonte = le_fonte(ctx, d, sigla)
    s = fonte["sondagens"].get(sd)
    if s is None:
        raise ProtocoloInvalido(G.T_SONDAGENS, f"o roteiro de {sigla} não declara a sondagem "
                                               f"{sd!r} ({sorted(fonte['sondagens'])})",
                                fonte["doc"])
    if len(retornos) != len(s["consultas"]):
        raise Uso(f"{sd} declara {len(s['consultas'])} consulta(s); vieram {len(retornos)} "
                  f"--retorno")
    if leitura is None or not 1 <= leitura <= len(s["leituras"]):
        raise Uso(f"--leitura {leitura!r}: {sd} declara as leituras 1 a {len(s['leituras'])}")
    n = len(s["consultas"])
    mensagens_ = {}
    for k, texto in mensagens:
        mensagens_[_consulta(k, n, "--mensagem", sd)] = texto
    exportado = descreve_exportacao(ctx.config, exportacao) if exportacao else None
    # A base bloqueada por capacidade sem lastro também registra: o registro é o que a
    # desbloqueia.
    comp = Composicao(ctx, d, fonte, lastro=False)
    if comp.indecidiveis and any("expressao" in c for c in s["consultas"]):
        raise Reprovado(f"{sigla}: flexão indecidível — o texto de {sd} por referência não "
                        f"se resolve; declarar a exceção em "
                        f"`{ctx.config.valor('dados.flexoes')}`")
    textos = [r["texto"] for r in comp.sondagens[sd]]
    for k, texto in submetidos:
        textos[_consulta(k, len(textos), "--submetido", sd) - 1] = texto

    caminho = RAIZ / fonte["arquivos"]["sondagens"]
    doc = f"{fonte['arquivos']['sondagens']}"
    texto_atual = caminho.read_text(encoding="utf-8")
    try:
        _, lista = le_bloco(texto_atual, doc)
    except BlocoInvalido as e:
        raise DadosInvalidos(f"{e}; nada foi gravado") from None
    adulterados = [r.get("id") if isinstance(r, dict) else r for r in lista
                   if selo_divergente(r)]
    if adulterados:
        raise DadosInvalidos(f"{doc}: resultado(s) {adulterados} com selo divergente — "
                             f"editado(s) à mão; o resultado se refaz por `busca "
                             f"sondar`, e não à mão. Nada foi gravado")
    # Um resultado por sondagem: a refeita substitui a anterior. Mesma data mantém o id do
    # vigente (inclusive o migrado com sufixo, que a fonte pode citar); data nova troca o id.
    rid = id_do_registro(lista, sd, quando)
    lista = [r for r in lista if r.get("sondagem") != sd]
    consultas = []
    for k, (t, r) in enumerate(zip(textos, retornos), 1):
        consultas.append({"texto": t, "retorno": r,
                          **({"mensagem": mensagens_[k]} if k in mensagens_ else {})})
    resultado = {"id": rid, "sondagem": sd, "data_hora": quando.isoformat(timespec="minutes"),
                 "consultas": consultas, "leitura": leitura}
    if exportado:
        resultado["exportacao"] = exportado
    resultado["observacao"] = observacao
    resultado["selo"] = selo_de(resultado)
    lista.append(resultado)
    novo = texto_com_bloco(texto_atual, lista, doc)
    grava_atomico(caminho, novo)
    citacao = f"{b['id']}/{rid}"
    saida(f"Registrado no bloco de resultados de {doc}: {citacao}.")
    # Situação e estado calculados da fonte relida: nada a levar à fonte.
    relida = le_fonte(ctx.com_fontes({}), d, sigla)
    situacao = {x["elemento"]: x for x in relida["dado"]["sintaxe"]}
    situacao.update({x["texto"]: x for x in relida["dado"].get("regras_de_montagem", [])})
    saida(f"Situação calculada dos elementos de {sd} (leitura {leitura}):")
    for el in s["elementos"]:
        item = situacao[el]
        cit = f" ({item['citacao']})" if item.get("citacao") else ""
        saida(f"  - {el!r}: {item['situacao']}{cit}")
    caps = {c: x for c, x in relida["capacidades"].items() if x["elemento"] in s["elementos"]}
    if caps:
        saida("Estado calculado das capacidades que esses elementos sustentam:")
        for c, x in caps.items():
            saida(f"  - {c}: {x['estado']}")
    saida(f"O procedimento traz o resultado na §7: gerar com `python3 -m rsl busca gerar "
          f"{sigla} --gravar`.")
    return Saida.OK


def recusa_registro_sem_retorno(leitura=None, data_hora=None, submetidos=(), observacao=None,
                                mensagens=(), exportacao=None):
    """Sem `--retorno`, `busca sondar` só imprime o roteiro: opção própria do registro sai
    com USO, nomeando cada uma, e nada se grava. Nomeada para que o autoteste a desligue e
    prove que o caso falharia."""
    dadas = [nome for nome, valor in (
        ("--leitura", leitura is not None), ("--data-hora", data_hora is not None),
        ("--mensagem", bool(mensagens)), ("--submetido", bool(submetidos)),
        ("--exportacao", exportacao is not None), ("--observacao", observacao is not None))
        if valor]
    if dadas:
        raise Uso(f"{', '.join(dadas)} sem --retorno: sem --retorno, `busca sondar` só "
                  f"imprime o roteiro; para registrar, passe --retorno uma vez por consulta "
                  f"declarada. Nada foi gravado")


def sonda(ctx, sigla, sd, retornos=(), leitura=None, data_hora=None, evidencias=(),
          submetidos=(), observacao=None, mensagens=(), exportacao=None, saida=print):
    """`busca sondar`: sem `retornos`, o roteiro com o resultado vigente, sem gravar; com
    eles, o registro."""
    d = ctx.protocolo()
    if not any(x["sigla"] == sigla for x in d["bases"]):
        raise Uso(f"base {sigla!r} não consta da tabela de bases do protocolo "
                  f"({[x['sigla'] for x in d['bases']]})")
    if not retornos:
        recusa_evidencia(evidencias)
        recusa_registro_sem_retorno(leitura, data_hora, submetidos, observacao, mensagens,
                                    exportacao)
        from .procedimentos import imprime_sondagem                 # noqa: PLC0415
        return imprime_sondagem(ctx, sigla, sd, saida=saida)
    return registra(ctx, sigla, sd, retornos, leitura, data_hora, evidencias, submetidos,
                    observacao or "", saida=saida, mensagens=mensagens,
                    exportacao=exportacao)


def cmd_sondar(ctx, a):
    return sonda(ctx, a.sigla, a.sondagem, a.retorno, a.leitura, a.data_hora, a.evidencia,
                 a.submetido, a.observacao, a.mensagem, a.exportacao)
