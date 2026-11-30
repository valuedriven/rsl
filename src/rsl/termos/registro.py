"""Os dois registros da validação terminológica: decisões do ReT e resultado técnico.

O registro é dividido pelo critério de quem o edita:

- **decisões** (`[dados] validacao`, TOML): uma tabela `[[decisoes]]` por termo, idioma e
  instrumento decidido, com as quatro chaves de identificação (`faceta`, `idioma`, `termo`,
  `instrumento`) e, quando houver, os campos de decisão `decisao_ReT`, `justificativa_ReT`
  e `data_decisao`. É o arquivo que o pesquisador edita à mão; a regravação normaliza o
  texto e descarta comentários escritos à mão, reemitindo o cabeçalho.
- **resultado técnico** (`[dados] consulta_terminologica`, JSON): um objeto por chave
  consultada (ou interrompida), com os dados da consulta, a resposta do instrumento e a
  evidência embutida. Ninguém o edita à mão: é escrito só pelo script.

A chave lógica dos dois é `(faceta, idioma, termo normalizado, instrumento)`. A ausência de
um objeto no resultado técnico significa "aguardando consulta"; linha de instrumento
`Manual` não é gravada, porque a pendência manual se deriva do protocolo.

A evidência é o campo `evidencia` da linha (`recuperado_em` e `payload`, a resposta bruta da
consulta vigente), e nenhum arquivo à parte a guarda. O resultado técnico tem só as chaves do
protocolo, sem histórico de consultas: a reconsulta substitui a evidência, a linha reaberta a
mantém até a reconsulta, e a linha de chave que sai do protocolo a leva junto. Linha com
`status_proposto` sem `evidencia` reprova, e a linha que ainda traga o campo retirado
`arquivo_evidencia` também.

Este módulo não decide: valida a forma, lê e escreve.
"""

import datetime
import json
import os
import pathlib
import re
import tomllib

from .. import gramatica as G
from ..erros import DadosInvalidos
from ..leitura import instrumentos_do_termo
from ..markdown import normaliza
from .planejamento import (OBS_AGUARDANDO, STATUS_NAO_LOCALIZADO,
                           STATUS_NAO_LOCALIZADO_ANTERIOR)

CAMPOS_ID = ("faceta", "idioma", "termo", "instrumento")
CAMPOS_DECISAO = ("decisao_ReT", "justificativa_ReT", "data_decisao")
CAMPOS_CONSULTA = ("consultado_em", "versao_instrumento", "url_consultada", "status_proposto")
CAMPOS_RESPOSTA = ("rotulo_autorizado", "forma_no_instrumento", "sugestao_similar",
                   "uri_conceito",
                   "equivalentes_USE_UP", "termos_genericos_TG", "termos_especificos_TE",
                   "termos_relacionados_TR", "nota_de_escopo")
CAMPO_EVIDENCIA = "evidencia"
# Campos do objeto `evidencia`: a resposta bruta e quando foi recuperada.
CAMPOS_EVIDENCIA = ("recuperado_em", "payload")
CAMPOS_TECNICOS = CAMPOS_CONSULTA + CAMPOS_RESPOSTA + ("observacao_tecnica", CAMPO_EVIDENCIA)
# Campo retirado: a evidência era um arquivo à parte, apontado pela linha.
RETIRADO_EVIDENCIA = "arquivo_evidencia"
# Ordem de gravação do objeto do resultado técnico; a evidência, longa, por último.
ORDEM_RESULTADO = CAMPOS_ID + ("consultado_em", "versao_instrumento", "url_consultada",
                               "status_proposto") + CAMPOS_RESPOSTA + (
                                   "observacao_tecnica", CAMPO_EVIDENCIA)

CABECALHO_DECISOES = (
    "# Decisões do ReT sobre o controle terminológico.\n"
    "# Editar só os campos decisao_ReT, justificativa_ReT e data_decisao.\n"
    "# A regravação normaliza o arquivo e descarta comentários escritos à mão.\n")

_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def chave(faceta, idioma, termo, instrumento):
    """Chave lógica dos dois registros: faceta, idioma, termo normalizado e instrumento."""
    return (str(faceta), idioma, normaliza(termo), instrumento)


def _texto(valor, onde, campo):
    if not isinstance(valor, str) or not valor.strip():
        raise DadosInvalidos(f"{onde}: `{campo}` vazio ou de outro tipo")
    return valor.strip()


def _data(valor, onde, item):
    """Data de decisão em `AAAA-MM-DD`; aceita a data nativa do TOML e grava texto.

    A mensagem nomeia o termo e o instrumento: a tabela é editada à mão e o índice sozinho
    não diz qual decisão corrigir."""
    quem = f"{item['termo']!r} ({item['faceta']}, {item['idioma']}, {item['instrumento']})"
    if isinstance(valor, datetime.datetime):
        raise DadosInvalidos(f"{onde}: `data_decisao` de {quem} com hora; a forma admitida é "
                             f"AAAA-MM-DD")
    if isinstance(valor, datetime.date):
        return valor.isoformat()
    if isinstance(valor, str):
        valor = valor.strip()
        if _DATA.fullmatch(valor):
            try:
                return datetime.date.fromisoformat(valor).isoformat()
            except ValueError:
                pass
    raise DadosInvalidos(f"{onde}: `data_decisao` de {quem} {valor!r} fora da forma admitida "
                         f"AAAA-MM-DD")


# ------------------------------------------------------------------------ leitura TOML
def le_decisoes(texto, caminho):
    """Tabelas de decisão do TOML, na ordem do arquivo. DadosInvalidos se ilegível."""
    if texto is None:
        return []
    try:
        dado = tomllib.loads(texto)
    except tomllib.TOMLDecodeError as e:
        raise DadosInvalidos(f"{caminho}: arquivo de decisões ilegível ({e})") from None
    desconhecidas = sorted(set(dado) - {"decisoes"})
    if desconhecidas:
        raise DadosInvalidos(f"{caminho}: chave desconhecida {desconhecidas}; o único vetor "
                             f"de topo é `decisoes`")
    tabelas = dado.get("decisoes", [])
    if not isinstance(tabelas, list):
        raise DadosInvalidos(f"{caminho}: `decisoes` não é lista de tabelas")
    permitidos = set(CAMPOS_ID) | set(CAMPOS_DECISAO)
    saida, vistas = [], {}
    for i, t in enumerate(tabelas, 1):
        onde = f"{caminho}: decisoes[{i}]"
        if not isinstance(t, dict):
            raise DadosInvalidos(f"{onde}: não é tabela")
        fora = sorted(set(t) - permitidos)
        if fora:
            raise DadosInvalidos(f"{onde}: campo desconhecido {fora} (admitidos: "
                                 f"{sorted(permitidos)})")
        item = {}
        for campo in CAMPOS_ID:
            if campo not in t:
                raise DadosInvalidos(f"{onde}: falta a chave de identificação `{campo}`")
            item[campo] = _texto(t[campo], onde, campo)
        k = chave(item["faceta"], item["idioma"], item["termo"], item["instrumento"])
        if k in vistas:
            raise DadosInvalidos(f"{onde}: chave repetida ({item['faceta']}, {item['idioma']}, "
                                 f"{item['termo']!r}, {item['instrumento']})")
        vistas[k] = onde
        for campo in CAMPOS_DECISAO:
            if campo not in t:
                continue
            if campo == "data_decisao":
                valor = _data(t[campo], onde, item)
            else:
                valor = t[campo]
                if not isinstance(valor, str):
                    raise DadosInvalidos(f"{onde}: `{campo}` não é texto")
                valor = valor.strip()
            if valor:
                item[campo] = valor
        saida.append(item)
    return saida


def escreve_decisoes(tabelas):
    """Texto TOML determinístico: as tabelas na ordem recebida, sem campo de decisão vazio."""
    partes = [CABECALHO_DECISOES.rstrip()]
    for t in tabelas:
        if not any((t.get(c) or "").strip() for c in CAMPOS_DECISAO):
            continue
        linhas = ["[[decisoes]]"]
        for campo in CAMPOS_ID:
            linhas.append(f"{campo} = {_string(t.get(campo, ''))}")
        for campo in CAMPOS_DECISAO:
            valor = (t.get(campo) or "").strip()
            if valor:
                linhas.append(f"{campo} = {_string(valor)}")
        partes.append("\n".join(linhas))
    return "\n\n".join(partes) + "\n"


def _string(valor):
    """String básica TOML: os escapes do JSON são válidos em TOML e evitam um escape próprio."""
    return json.dumps(str(valor), ensure_ascii=False)


# ------------------------------------------------------------------------ leitura JSON
def le_resultado(texto, caminho):
    """Objetos do resultado técnico, na ordem do arquivo. DadosInvalidos se ilegível."""
    if texto is None:
        return []
    try:
        dado = json.loads(texto)
    except json.JSONDecodeError as e:
        raise DadosInvalidos(f"{caminho}: resultado técnico ilegível ({e})") from None
    if not isinstance(dado, dict):
        raise DadosInvalidos(f"{caminho}: resultado técnico não é um objeto")
    desconhecidas = sorted(set(dado) - {"linhas"})
    if desconhecidas:
        raise DadosInvalidos(f"{caminho}: chave desconhecida {desconhecidas}; a única chave de "
                             f"topo é `linhas`")
    linhas = dado.get("linhas")
    if not isinstance(linhas, list):
        raise DadosInvalidos(f"{caminho}: falta o vetor `linhas`")
    permitidos = set(CAMPOS_ID) | set(CAMPOS_TECNICOS)
    saida, vistas = [], {}
    for i, t in enumerate(linhas, 1):
        onde = f"{caminho}: linhas[{i}]"
        if not isinstance(t, dict):
            raise DadosInvalidos(f"{onde}: não é objeto")
        if RETIRADO_EVIDENCIA in t:
            raise DadosInvalidos(
                f"{onde} ({t.get('termo')!r}, {t.get('instrumento')}): campo retirado "
                f"`{RETIRADO_EVIDENCIA}` — a evidência é o campo `{CAMPO_EVIDENCIA}` da "
                f"linha, sem arquivo à parte; migrar o resultado técnico")
        fora = sorted(set(t) - permitidos)
        if fora:
            raise DadosInvalidos(f"{onde}: campo desconhecido {fora} (admitidos: "
                                 f"{sorted(permitidos)})")
        item = {}
        for campo in CAMPOS_ID:
            if campo not in t:
                raise DadosInvalidos(f"{onde}: falta a chave de identificação `{campo}`")
            item[campo] = _texto(t[campo], onde, campo)
        k = chave(item["faceta"], item["idioma"], item["termo"], item["instrumento"])
        if k in vistas:
            raise DadosInvalidos(f"{onde}: chave repetida ({item['faceta']}, {item['idioma']}, "
                                 f"{item['termo']!r}, {item['instrumento']})")
        vistas[k] = onde
        for campo in CAMPOS_TECNICOS:
            if campo not in t:
                continue
            valor = t[campo]
            if campo == CAMPO_EVIDENCIA:
                item[campo] = _evidencia(valor, onde)
                continue
            if not isinstance(valor, str):
                raise DadosInvalidos(f"{onde}: `{campo}` não é texto")
            valor = valor.strip()
            if campo == "status_proposto" and valor == STATUS_NAO_LOCALIZADO_ANTERIOR:
                # Migração do nome anterior do estatuto, sem reconsulta: o valor descrevia
                # a consulta como "termo livre", que é decisão do ReT e não estatuto.
                valor = STATUS_NAO_LOCALIZADO
            if valor:
                item[campo] = valor
        saida.append(item)
    confere_evidencia(saida, caminho)
    return saida


def _evidencia(valor, onde):
    """O objeto `evidencia`: exatamente `recuperado_em` (texto) e `payload`."""
    if not isinstance(valor, dict) or set(valor) != set(CAMPOS_EVIDENCIA):
        raise DadosInvalidos(f"{onde}: `{CAMPO_EVIDENCIA}` não é objeto com "
                             f"{list(CAMPOS_EVIDENCIA)}")
    if not isinstance(valor["recuperado_em"], str) or not valor["recuperado_em"].strip():
        raise DadosInvalidos(f"{onde}: `{CAMPO_EVIDENCIA}.recuperado_em` vazio ou não é texto")
    return valor


def sem_evidencia(linha):
    """A linha consultada (com `status_proposto`) não traz a evidência. Nomeada para que o
    autoteste a desligue e prove que o caso falharia."""
    return bool(linha.get("status_proposto")) and not linha.get(CAMPO_EVIDENCIA)


def confere_evidencia(linhas, caminho="resultado técnico"):
    """Reprova com DADOS a primeira linha consultada sem `evidencia`, nomeando o termo e o
    instrumento. Vale na leitura e antes de cada gravação: a linha e a evidência nascem
    juntas na consulta."""
    for linha in linhas:
        if sem_evidencia(linha):
            raise DadosInvalidos(
                f"{caminho}: linha consultada de {linha.get('termo')!r} "
                f"({linha.get('faceta')}, {linha.get('idioma')}, {linha.get('instrumento')}) "
                f"com `status_proposto` e sem `{CAMPO_EVIDENCIA}`; nada foi gravado")


def escreve_resultado(linhas):
    """Texto JSON do resultado técnico, com campo vazio omitido."""
    objetos = []
    for linha in linhas:
        objeto = {}
        for campo in ORDEM_RESULTADO:
            valor = (linha.get(campo) or "").strip() if isinstance(linha.get(campo), str) \
                else linha.get(campo)
            if valor:
                objeto[campo] = valor
        objetos.append(objeto)
    return json.dumps({"linhas": objetos}, ensure_ascii=False, indent=2) + "\n"


# --------------------------------------------------------------------------- gravação
def _grava(caminho, texto):
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_name(caminho.name + ".tmp")
    temporario.write_text(texto, encoding="utf-8")
    os.replace(temporario, caminho)


def grava_decisoes(caminho, tabelas):
    _grava(caminho, escreve_decisoes(tabelas))


def grava_resultado(caminho, linhas):
    _grava(caminho, escreve_resultado(linhas))


# ----------------------------------------------------------------------------- chaves
def chaves_do_protocolo(d):
    """(faceta, idioma, termo, instrumento) de todas as chaves planejadas, na ordem do
    protocolo, inclusive as nunca consultadas e as de instrumento `Manual`."""
    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            for termo in f["termos"][idioma]:
                for i in instrumentos_do_termo(d, f["id"], idioma):
                    yield f["id"], idioma, termo, i


def tem_linha_tecnica(v, instrumento):
    """A linha vira objeto do resultado técnico? Só a chave consultada ou interrompida, e a
    reaberta, que mantém a evidência até a reconsulta; nunca a pendente de consulta sem
    evidência nem a de instrumento `Manual`."""
    if instrumento["modo"] == G.MODO_MANUAL:
        return False
    if v.get("status_proposto") or v.get(CAMPO_EVIDENCIA):
        return True
    if any(v.get(c) for c in CAMPOS_CONSULTA if c != "status_proposto"):
        return True
    if any(v.get(c) for c in CAMPOS_RESPOSTA):
        return True
    obs = (v.get("observacao_tecnica") or "").strip()
    return bool(obs) and obs != OBS_AGUARDANDO
