"""Manifesto da consulta manual: o roteiro das requisições que a falha de fonte externa
interrompeu.

O `termos buscar --gravar` o grava em `[temporarios] pasta`, com data e hora no nome
(`consulta_manual_termos_AAAAMMDD-HHMMSS.md`), antes de terminar com FONTE_EXTERNA. É
passivo: o manifesto não faz requisição, não tenta de novo nem abre navegador. A URL de
cada requisição vem de `tematres.url`, calculada do plano, e a interrompida, do histórico
da rede. Só o `termos buscar --gravar` o grava.

O cabeçalho nomeia o comando, a data e hora, a causa, o termo e o instrumento
interrompidos e as contagens; quando a causa é HTTP 403, HTTP 429 ou captcha, avisa que a
execução manual só ocorre depois de cessada a restrição. As tabelas trazem termo, faceta,
idioma, instrumento, tarefa e URL: a requisição interrompida primeiro, as demais na ordem
do quadro e da tabela de instrumentos, e a consulta por prefixo (`suggestDetails`) como
alternativa para o termo sem casamento exato. Termo já consultado não consta do arquivo.
"""

import datetime
import pathlib

from ..arquivos import grava as _grava
from ..integracoes import tematres
from .planejamento import automaticos

NOME = "consulta_manual_termos_{marca}.md"
RESTRICOES = ("403", "429", "captcha")
CABECALHO_DAS_TABELAS = ("| termo | faceta | idioma | instrumento | tarefa | URL |\n"
                         "| --- | --- | --- | --- | --- | --- |")


def marca(momento=None):
    """O carimbo `AAAAMMDD-HHMMSS` do nome do arquivo."""
    return (momento or datetime.datetime.now()).strftime("%Y%m%d-%H%M%S")


def _celula(texto):
    """O texto como célula de tabela Markdown, sem quebra de linha nem barra vertical."""
    return " ".join(str(texto).split()).replace("|", "\\|")


def _instrumento(d, tabela, endereco):
    """A sigla do instrumento `Automático` do termo no endereço; `?` quando não se identifica."""
    return next((i["sigla"] for i in automaticos(d, tabela["faceta"], tabela["idioma"])
                 if i["endereco"] == endereco), "?")


def _linha(termo, faceta, idioma, instrumento, task, url):
    return (f"| {_celula(termo)} | {_celula(faceta)} | {_celula(idioma)} | "
            f"{_celula(instrumento)} | `{task}` | {url} |")


def _instrumento_interrompido(d, tabela, historico):
    """A sigla do instrumento da última requisição, que foi a que falhou; `não registrado`
    sem histórico."""
    if not historico:
        return "não registrado"
    return _instrumento(d, tabela, historico[-1][0])


def _interrompida(d, tabela, historico):
    """A linha da última requisição feita, que foi a que falhou; None sem histórico."""
    if not historico:
        return None
    endereco, task, arg = historico[-1]
    return _linha(tabela["termo_informado"], tabela["faceta"], tabela["idioma"],
                  _instrumento(d, tabela, endereco), task,
                  tematres.url(endereco, task, arg))


def _restantes(d, restantes, task):
    """As linhas de `task` para cada termo/instrumento restante, na ordem do quadro e da
    tabela de instrumentos."""
    return [_linha(t["termo_informado"], t["faceta"], t["idioma"], i["sigla"], task,
                   tematres.url(i["endereco"], task, t["termo_informado"]))
            for t in restantes for i in automaticos(d, t["faceta"], t["idioma"])]


def texto(d, interrompido, restantes, erro, historico, gravados, momento=None, registro=""):
    """O manifesto em Markdown. `interrompido`: a tabela do termo em que a falha ocorreu;
    `restantes`: as tabelas ainda não consultadas depois dela; `erro`: a FONTE_EXTERNA;
    `historico`: as requisições já feitas, na ordem; `gravados`: quantos termos foram
    consultados e gravados nesta execução. `registro`: o caminho do registro, para a
    instrução de preenchimento manual."""
    momento = momento or datetime.datetime.now().astimezone()
    causa = str(erro)
    sem_consulta = 1 + len(restantes)
    partes = [
        "# Manifesto da consulta manual de termos",
        "",
        "- Comando: `python3 -m rsl termos buscar --gravar`",
        f"- Data e hora: {momento.isoformat(timespec='seconds')}",
        f"- Causa: {causa}",
        f"- Termo e instrumento interrompidos: {interrompido['termo_informado']!r} "
        f"({interrompido['faceta']}, {interrompido['idioma']}) — "
        f"{_instrumento_interrompido(d, interrompido, historico)}",
        f"- Termos consultados e gravados nesta execução: {gravados}",
        f"- Termos sem consulta: {sem_consulta} (o interrompido e os seguintes)",
        "",
        "Este arquivo é passivo: o comando não fez nenhuma requisição nova, nenhuma nova "
        "tentativa e não abriu navegador. As consultas abaixo são para execução manual.",
        "",
    ]
    if any(r in causa.lower() for r in RESTRICOES):
        partes += [
            "> A causa indica restrição de acesso (HTTP 403, HTTP 429 ou captcha). A execução "
            "manual das consultas abaixo só deve ocorrer depois de cessada a restrição.",
            "",
        ]
    partes += ["## Requisição interrompida", ""]
    linha = _interrompida(d, interrompido, historico)
    if linha:
        partes += [CABECALHO_DAS_TABELAS, linha, ""]
    else:
        partes += ["Nenhuma requisição foi registrada antes da falha.", ""]
    partes += ["## Requisições restantes", ""]
    linhas = _restantes(d, restantes, "search")
    if linhas:
        partes += [CABECALHO_DAS_TABELAS, *linhas, ""]
    else:
        partes += ["Nenhuma requisição restante: a falha ocorreu no último termo "
                   "aguardando consulta.", ""]
    alternativas = _restantes(d, restantes, "suggestDetails")
    if alternativas:
        partes += [
            "### Alternativa por prefixo",
            "",
            "A consulta por prefixo (`suggestDetails`) é a alternativa para o termo e o "
            "instrumento sem casamento exato; ela não substitui a consulta principal.",
            "",
            CABECALHO_DAS_TABELAS, *alternativas, "",
        ]
    partes += [
        "## Depois da consulta",
        "",
        "Preencher na tabela do termo"
        + (f" de `{registro}`" if registro else "")
        + " os campos do script (`consultado_em`, `termos_localizados`, "
        "`termo_recomendado` e `classificacao_recomendada`) com o resultado da consulta manual, "
        "respeitando os mesmos domínios e as mesmas regras de cálculo da consulta "
        "automática, e gravar `origem_da_consulta = \"manual\"`. O termo com "
        "`consultado_em` fica congelado e não é reconsultado; para reconsultar, apagar os "
        "campos do script, inclusive `origem_da_consulta`.",
        "",
    ]
    return "\n".join(partes)


def grava(d, pasta, interrompido, restantes, erro, historico, gravados, registro="",
          momento=None):
    """Grava o manifesto em `pasta`, com o nome que leva data e hora; devolve o caminho.
    `OSError` quando a pasta ou o arquivo não podem ser gravados: quem chama é que mantém a
    FONTE_EXTERNA original."""
    momento = momento or datetime.datetime.now().astimezone()
    pasta = pathlib.Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / NOME.format(marca=marca(momento))
    _grava(caminho, texto(d, interrompido, restantes, erro, historico, gravados,
                          momento=momento, registro=registro))
    return caminho
