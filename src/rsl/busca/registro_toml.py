"""O registro das execuções em TOML: leitura e gravação de um `execucoes.toml`.

O arquivo de uma base tem a raiz `[[execucoes]]`: a pasta identifica a base, e o arquivo não
repete o nível `bases.BDn` nem o campo `base`. A consulta (`texto`) vai em string literal,
sem escape, e a gravação troca só o trecho que mudou: o resto do arquivo fica igual byte a
byte. Só a reordenação de entradas já gravadas grava o documento inteiro na forma do
escritor; em qualquer caso o texto gravado é relido e conferido contra o dado antes de ir ao
arquivo.
"""

import pathlib

from .. import arquivos as A
from ..erros import DadosInvalidos


def _com_literais(execucoes):
    """Cópia das execuções com o `texto` de cada uma marcado para string literal."""
    return [{k: (A.Literal(v) if k == "texto" and isinstance(v, str) else v)
             for k, v in e.items()} for e in execucoes]


def texto_do_registro(execucoes):
    """O registro de uma base como texto TOML, na raiz `[[execucoes]]`."""
    return A.documento({"execucoes": _com_literais(execucoes)})


def le(caminho):
    """(dado, erro): o registro lido; erro None quando legível."""
    caminho = pathlib.Path(caminho)
    from ..config import relativo                                   # noqa: PLC0415
    if not caminho.exists():
        return None, f"{relativo(caminho)} ausente"
    try:
        return A.le_toml(caminho.read_text(encoding="utf-8")), None
    except (OSError, A.TOMLDecodeError) as e:
        return None, f"{relativo(caminho)} ilegível: {e}"


def _fim_do_bloco(cabecalhos, i, texto):
    """Início do primeiro cabeçalho depois do `i`-ésimo que não é filho dele (ou o fim)."""
    caminho = cabecalhos[i][0]
    for outro, ini in cabecalhos[i + 1:]:
        if outro[:len(caminho)] != caminho:
            return ini
    return len(texto)


def _bloco(entrada):
    return A.tabela("execucoes", entrada, multipla=True)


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
    """O texto antigo com só os trechos que mudaram trocados: bloco de entrada alterada,
    entrada retirada e entradas novas ao fim do arquivo. None se a mudança reordena entradas
    já gravadas (nenhum comando faz isso): aí se grava o documento inteiro."""
    velho = A.le_toml(antigo).get("execucoes") or []
    heads = A.cabecalhos(antigo)
    indices = {c: n for n, (c, _) in enumerate(heads)}
    valores = A.localiza(antigo)
    trocas = []                                  # (início, fim, texto novo)

    def bloco_de(caminho):
        n = indices[caminho]
        return heads[n][1], _fim_do_bloco(heads, n, antigo)

    ids_v, ids_n = _chaves(velho), _chaves(novo)
    if ids_v is None or ids_n is None:
        return None
    ficam = [i for i in ids_n if i in ids_v]
    if ficam != [i for i in ids_v if i in ids_n] or \
            ids_n[:len(ficam)] != ficam:     # reordenação, ou nova no meio
        return None
    pos_v = {i: k for k, i in enumerate(ids_v)}
    for i in ids_v:
        if i not in ids_n:
            trocas.append((*bloco_de(("execucoes", pos_v[i])), ""))
    for e in novo[:len(ficam)]:
        k = pos_v[e["id"]]
        if e != velho[k]:
            ini, fim = bloco_de(("execucoes", k))
            branco = "\n" if antigo[ini:fim].endswith("\n\n") else ""
            trocas.append((ini, fim, _bloco(e) + branco))
    acrescentar = [_bloco(e) for e in novo[len(ficam):]]
    if acrescentar:
        if velho:
            pos = bloco_de(("execucoes", len(velho) - 1))[1]
        else:
            # O arquivo sem entrada traz `execucoes = []`: a linha sai, e as tabelas entram
            # no fim do arquivo.
            if ("execucoes",) in valores:
                trocas.append((*_linha_do_valor(antigo, *valores[("execucoes",)]), ""))
            pos = len(antigo)
        trocas.append(_insercao(antigo, pos, acrescentar))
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
        if not texto:
            return (pos, pos, "\n".join(blocos))
        return (pos, pos, ("\n" if texto.endswith("\n") else "\n\n") + "\n".join(blocos))
    return (pos, pos, "\n".join(blocos) + "\n")


def grava(caminho, execucoes):
    """Grava o registro de uma base. Arquivo existente: só os trechos que mudaram. A
    releitura do texto precisa devolver `execucoes`; senão, DadosInvalidos e nada é
    gravado."""
    caminho = pathlib.Path(caminho)
    novo = _com_literais(execucoes)
    esperado = {"execucoes": execucoes}
    texto = None
    if caminho.exists():
        antigo = caminho.read_text(encoding="utf-8")
        try:
            texto = _por_bloco(antigo, novo)
        except (A.EdicaoImpossivel, A.TOMLDecodeError, KeyError):
            texto = None
        if texto is not None and not A.confere(texto, esperado):
            texto = None
    if texto is None:
        texto = A.documento({"execucoes": novo})
    if not A.confere(texto, esperado):
        raise DadosInvalidos(f"{caminho.name}: o texto TOML gravado não devolve o registro; "
                             f"nada foi gravado")
    caminho.parent.mkdir(parents=True, exist_ok=True)
    A.grava(caminho, texto)


def escreve(caminho, execucoes):
    """Grava o registro de uma base inteiro, sem a troca por bloco (arquivo novo ou de
    ensaio)."""
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    A.grava(caminho, texto_do_registro(execucoes), encoding="utf-8")
