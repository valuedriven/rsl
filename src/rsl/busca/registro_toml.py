"""O registro das execuções em TOML: leitura e gravação por entrada.

A consulta (`texto`) vai em string literal, sem escape, e a gravação troca só o trecho que
mudou: o resto do arquivo fica igual byte a byte. Só a reordenação de entradas já gravadas ou
a mudança de chave de campo da base (que nenhum comando faz) grava o documento inteiro na
forma do escritor; em qualquer caso o texto gravado é relido e conferido contra o dado antes
de ir ao arquivo.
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
    except (OSError, tomllib.TOMLDecodeError) as e:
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


def _linha_do_valor(texto, ini, fim):
    """(início, fim) da linha inteira do valor em [ini, fim), quebra incluída."""
    comeco = texto.rfind("\n", 0, ini) + 1
    termino = texto.find("\n", fim)
    return comeco, len(texto) if termino < 0 else termino + 1


def _chaves(execucoes):
    """Os `id` das entradas, se únicos e presentes em todas; senão, None."""
    ids = [e.get("id") if isinstance(e, dict) else None for e in execucoes]
    return ids if None not in ids and len(set(ids)) == len(ids) else None


def _por_bloco(antigo, novo):
    """O texto antigo com só os trechos que mudaram trocados: valor de campo da base, bloco
    de entrada alterada, entrada retirada, entradas novas ao fim da sua base e base nova ao
    fim do arquivo. None se a mudança reordena entradas já gravadas ou mexe em chave de
    campo da base (nenhum comando faz isso): aí se grava o documento inteiro."""
    velho = tomllib.loads(antigo)
    heads = E.cabecalhos(antigo)
    indices = {c: n for n, (c, _) in enumerate(heads)}
    valores = E.localiza(antigo)
    trocas = []                                  # (início, fim, texto novo)

    def bloco_de(caminho):
        n = indices[caminho]
        return heads[n][1], _fim_do_bloco(heads, n, antigo)

    bases_velhas = velho.get("bases") or {}
    bases_novas = novo.get("bases") or {}
    for bd in bases_velhas:
        if bd not in bases_novas:
            trocas.append((*bloco_de(("bases", bd)), ""))
    anexos_fim = []
    for bd, base in bases_novas.items():
        if bd not in bases_velhas:
            anexos_fim.append(T.tabela(f"bases.{bd}", base))
            continue
        antes = bases_velhas[bd]
        campos = {k for k in base if k != "execucoes"}
        if campos != {k for k in antes if k != "execucoes"}:
            return None
        for k in campos:
            if base[k] != antes[k]:
                ini, fim = valores[("bases", bd, k)]
                trocas.append((ini, fim, T.valor(base[k])))
        velhas = antes.get("execucoes") or []
        novas = base.get("execucoes") or []
        ids_v, ids_n = _chaves(velhas), _chaves(novas)
        if ids_v is None or ids_n is None:
            return None
        ficam = [i for i in ids_n if i in ids_v]
        if ficam != [i for i in ids_v if i in ids_n] or \
                ids_n[:len(ficam)] != ficam:     # reordenação, ou nova no meio
            return None
        pos_v = {i: k for k, i in enumerate(ids_v)}
        for i in ids_v:
            if i not in ids_n:
                trocas.append((*bloco_de(("bases", bd, "execucoes", pos_v[i])), ""))
        for e in novas[:len(ficam)]:
            k = pos_v[e["id"]]
            if e != velhas[k]:
                ini, fim = bloco_de(("bases", bd, "execucoes", k))
                branco = "\n" if antigo[ini:fim].endswith("\n\n") else ""
                trocas.append((ini, fim, _bloco(e, bd) + branco))
        acrescentar = [_bloco(e, bd) for e in novas[len(ficam):]]
        if not acrescentar:
            continue
        if velhas:
            pos = bloco_de(("bases", bd, "execucoes", len(velhas) - 1))[1]
        else:
            # A base sem entrada traz `execucoes = []`: a linha sai, e as tabelas entram no
            # fim do bloco da base.
            if ("bases", bd, "execucoes") in valores:
                trocas.append((*_linha_do_valor(antigo, *valores[("bases", bd, "execucoes")]),
                               ""))
            pos = bloco_de(("bases", bd))[1]
        trocas.append(_insercao(antigo, pos, acrescentar))
    if anexos_fim:
        trocas.append(_insercao(antigo, len(antigo), anexos_fim))
    texto = antigo
    # De trás para frente, para que a posição de um trecho não mude a dos anteriores; no
    # mesmo ponto, a inserção (fim == início) entra depois da troca que começa ali.
    for ini, fim, novo_texto in sorted(trocas, key=lambda x: (x[0], x[1]), reverse=True):
        texto = texto[:ini] + novo_texto + texto[fim:]
    return texto


def _insercao(texto, pos, blocos):
    """A inserção dos blocos em `pos`, separados por uma linha em branco do que vem antes e
    do que vem depois."""
    if pos >= len(texto):
        return (pos, pos, ("\n" if texto.endswith("\n") else "\n\n") + "\n".join(blocos))
    return (pos, pos, "\n".join(blocos) + "\n")


def grava(caminho, dado):
    """Grava o registro. Arquivo existente: só os trechos que mudaram. A releitura do texto
    precisa devolver `dado`; senão, DadosInvalidos e nada é gravado."""
    from ..geracao import grava_atomico                              # noqa: PLC0415
    caminho = pathlib.Path(caminho)
    novo = _com_literais(dado)
    texto = None
    if caminho.exists():
        antigo = caminho.read_text(encoding="utf-8")
        try:
            texto = _por_bloco(antigo, novo)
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
