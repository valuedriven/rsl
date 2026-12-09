"""O registro das execuções em TOML: leitura e gravação por entrada.

A consulta (`texto`) vai em string literal, sem escape, e a gravação troca só o bloco da
entrada afetada: o resto do arquivo fica igual byte a byte. O que a troca por bloco não sabe
fazer (base nova sem cabeçalho, entrada retirada, campo de base alterado) grava o documento
inteiro na forma do escritor; em qualquer caso o texto gravado é relido e conferido contra o
dado antes de ir ao arquivo.
"""

import pathlib
import tomllib

from .. import toml_edicao as E
from .. import toml_texto as T
from ..erros import DadosInvalidos

EXTENSAO = ".toml"


def _com_literais(dado):
    """Cópia do registro com o `texto` de cada execução marcado para string literal."""
    saida = {k: v for k, v in dado.items() if k != "bases"}
    saida["bases"] = {}
    for bd, base in (dado.get("bases") or {}).items():
        base = dict(base)
        base["execucoes"] = [
            {k: (T.Literal(v) if k == "texto" and isinstance(v, str) else v)
             for k, v in e.items()} for e in base.get("execucoes") or []]
        saida["bases"][bd] = base
    return saida


def texto_do_registro(dado):
    """O registro inteiro como texto TOML."""
    return T.documento(_com_literais(dado))


def le(caminho):
    """(dado, erro): o registro lido; erro None quando legível."""
    caminho = pathlib.Path(caminho)
    from ..config import relativo                                   # noqa: PLC0415
    if not caminho.exists():
        return None, f"{relativo(caminho)} ausente"
    try:
        return tomllib.loads(caminho.read_text(encoding="utf-8")), None
    except tomllib.TOMLDecodeError as e:
        return None, f"{relativo(caminho)} ilegível: {e}"


def _fim_do_bloco(cabecalhos, i, texto):
    """Início do primeiro cabeçalho depois do `i`-ésimo que não é filho dele (ou o fim)."""
    caminho = cabecalhos[i][0]
    for outro, ini in cabecalhos[i + 1:]:
        if outro[:len(caminho)] != caminho:
            return ini
    return len(texto)


def _bloco(entrada, bd):
    return T.tabela(f"bases.{bd}.execucoes", entrada, multipla=True)


def _por_bloco(antigo, dado, novo):
    """O texto antigo com as entradas diferentes trocadas e as novas acrescentadas ao fim
    da sua base; None se a mudança não é só de entradas."""
    velho = tomllib.loads(antigo)
    if set(dado.get("bases") or {}) != set(velho.get("bases") or {}):
        return None
    texto = antigo
    for bd, base in (novo.get("bases") or {}).items():
        antes = velho["bases"][bd]
        if {k: v for k, v in base.items() if k != "execucoes"} != \
                {k: v for k, v in antes.items() if k != "execucoes"}:
            return None
        if len(base.get("execucoes") or []) < len(antes.get("execucoes") or []):
            return None
    trocas = []
    for bd, base in (novo.get("bases") or {}).items():
        antes = velho["bases"][bd].get("execucoes") or []
        heads = E.cabecalhos(antigo)
        indices = {c: n for n, (c, _) in enumerate(heads)}
        acrescentar = []
        for k, entrada in enumerate(base.get("execucoes") or []):
            if k < len(antes):
                if entrada == antes[k]:
                    continue
                n = indices[("bases", bd, "execucoes", k)]
                ini, fim = heads[n][1], _fim_do_bloco(heads, n, antigo)
                branco = "\n" if antigo[ini:fim].endswith("\n\n") else ""
                trocas.append((ini, fim, _bloco(entrada, bd) + branco))
            else:
                acrescentar.append(_bloco(entrada, bd))
        if acrescentar:
            if not antes:               # a base sem entrada traz `execucoes = []`
                return None
            n = indices[("bases", bd, "execucoes", len(antes) - 1)]
            pos = _fim_do_bloco(heads, n, antigo)
            fim_do_arquivo = pos >= len(antigo)
            trocas.append((pos, pos, ("\n" if fim_do_arquivo else "")
                           + "\n".join(acrescentar) + ("" if fim_do_arquivo else "\n")))
    # De trás para frente, para que a posição de um trecho não mude a dos anteriores.
    for ini, fim, novo_texto in sorted(trocas, key=lambda x: (x[0], x[1]), reverse=True):
        texto = texto[:ini] + novo_texto + texto[fim:]
    return texto


def grava(caminho, dado):
    """Grava o registro. Arquivo existente: só os blocos das entradas que mudaram. A releitura
    do texto precisa devolver `dado`; senão, DadosInvalidos e nada é gravado."""
    from ..geracao import grava_atomico                              # noqa: PLC0415
    caminho = pathlib.Path(caminho)
    novo = _com_literais(dado)
    texto = None
    if caminho.exists():
        antigo = caminho.read_text(encoding="utf-8")
        try:
            texto = _por_bloco(antigo, dado, novo)
        except (E.EdicaoImpossivel, tomllib.TOMLDecodeError, KeyError):
            texto = None
        if texto is not None and not E.confere(texto, dado):
            texto = None
    if texto is None:
        texto = T.documento(novo)
    if not E.confere(texto, dado):
        raise DadosInvalidos(f"{caminho.name}: o texto TOML gravado não devolve o registro; "
                             f"nada foi gravado")
    caminho.parent.mkdir(parents=True, exist_ok=True)
    grava_atomico(caminho, texto)


def escreve(caminho, dado):
    """Grava o registro inteiro, sem a troca por bloco (arquivo novo ou de ensaio)."""
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto_do_registro(dado), encoding="utf-8")
