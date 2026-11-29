"""Registro do resultado de uma sondagem do roteiro de uma base.

`sondagens registrar <sigla> <SDn>` grava o resultado em `bases.BDn.sondagens[]` do arquivo
de sondagens (`[dados] sondagens`), de forma atômica, com no máximo uma entrada por base e
sondagem: a sondagem refeita substitui a anterior. Exibe a citação `BDn/<id>` e, por elemento
da sondagem, a situação e a citação a aplicar na fonte. NÃO altera a fonte: a fonte se edita
pelo agente ou pelo pesquisador (a biblioteca padrão não escreve TOML preservando
comentários).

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
import json
import pathlib

from . import gramatica as G
from .config import RAIZ, relativo
from .erros import DadosInvalidos, ProtocoloInvalido, Reprovado, Uso
from .fonte import le_fonte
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


def registra(ctx, sigla, sd, retornos, leitura, data_hora, evidencias=(), submetidos=(),
             observacao="", caminho=None, saida=print, mensagens=(), exportacao=None):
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
        raise ProtocoloInvalido(G.T_SONDAGENS, f"a fonte de {sigla} não declara a sondagem "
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
    comp = Composicao(ctx, d, fonte)
    if comp.indecidiveis and any("expressao" in c for c in s["consultas"]):
        raise Reprovado(f"{sigla}: flexão indecidível — o texto de {sd} por referência não "
                        f"se resolve; declarar a exceção em "
                        f"`{ctx.config.valor('documentos.flexoes')}`")
    textos = [r["texto"] for r in comp.sondagens[sd]]
    for k, texto in submetidos:
        textos[_consulta(k, len(textos), "--submetido", sd) - 1] = texto

    caminho = pathlib.Path(caminho) if caminho else ctx.config.caminho("dados.sondagens")
    if caminho.exists():
        try:
            arquivo = json.loads(caminho.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise DadosInvalidos(f"{relativo(caminho)} ilegível: {e}") from None
        if not isinstance(arquivo, dict):
            raise DadosInvalidos(f"{relativo(caminho)} não é um objeto")
    else:
        # Arquivo novo: só a base registrada; base ausente é base sem resultado.
        arquivo = {"bases": {}}
    base = arquivo.setdefault("bases", {}).setdefault(
        b["id"], {"base": b["nome"], "sondagens": []})
    lista = base.setdefault("sondagens", [])
    if not isinstance(lista, list):
        raise DadosInvalidos(f"{relativo(caminho)}: `bases.{b['id']}.sondagens` não é lista")
    # Uma entrada por base e sondagem: a refeita substitui a anterior. Mesma data mantém o
    # id da entrada vigente (inclusive o migrado com sufixo, que a fonte cita); data nova
    # troca o id.
    rid = id_do_registro(lista, sd, quando)
    lista[:] = [r for r in lista
                if not (isinstance(r, dict) and r.get("sondagem") == sd)]
    escolhida = s["leituras"][leitura - 1]
    consultas = []
    for k, (t, r) in enumerate(zip(textos, retornos), 1):
        consultas.append({"texto": t, "retorno": r,
                          **({"mensagem": mensagens_[k]} if k in mensagens_ else {})})
    resultado = {
        "id": rid, "sondagem": sd, "data_hora": quando.isoformat(timespec="minutes"),
        "consultas": consultas, "leitura": leitura,
    }
    if exportado:
        resultado["exportacao"] = exportado
    resultado["observacao"] = observacao
    lista.append(resultado)
    os_texto = json.dumps(arquivo, ensure_ascii=False, indent=2) + "\n"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    grava_atomico(caminho, os_texto)
    citacao = f"{b['id']}/{rid}"
    saida(f"Registrado em {relativo(caminho)}: {citacao}.")
    saida(f"Mudança a aplicar na fonte {fonte['pasta']}/procedimento.toml (o comando não a "
          f"altera):")
    for el in s["elementos"]:
        extra = f', citacao = "{citacao}"' if escolhida["estado"] == G.SITUACAO_MEDICAO else ""
        saida(f"  - {el!r}: situacao = \"{escolhida['estado']}\"{extra}")
    saida(f"O roteiro do procedimento traz os resultados registrados: depois de aplicar a "
          f"mudança, gerar com `python3 -m rsl procedimentos gerar {sigla} --gravar`.")
    return Saida.OK


def cmd_registrar(ctx, a):
    return registra(ctx, a.sigla, a.sondagem, a.retorno, a.leitura, a.data_hora,
                    a.evidencia, a.submetido, a.observacao, mensagens=a.mensagem,
                    exportacao=a.exportacao)
