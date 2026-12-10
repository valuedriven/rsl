"""Edição estrutural de cópias em memória: a partir da localização devolvida pelos leitores
(índice de linha em `texto.split("\\n")`), nunca de literais do documento vigente."""

import re

FORA_DA_FORMA = "fora-da-forma"


def linhas(t):
    return t.split("\n")


def junta(ls):
    return "\n".join(ls)


def sub_na_linha(t, idx, padrao, novo, grupo=0):
    """Troca o primeiro casamento de `padrao` (ou o seu grupo) na linha `idx`."""
    ls = linhas(t)
    m = re.search(padrao, ls[idx])
    if not m:
        return t
    ls[idx] = ls[idx][:m.start(grupo)] + novo + ls[idx][m.end(grupo):]
    return junta(ls)


def linhas_do_trecho(t, elemento):
    """(índice, linha) das linhas da seção `elemento` (do documento inteiro, se None)."""
    from ..markdown import documento, linhas as linhas_md, secao
    return linhas_md(secao(t, elemento) if elemento is not None else documento(t))


# ------------------------------------------------------------- arquivo de sementes (TOML)
def itens_toml(texto, chave):
    """Os itens de `[[chave]]` do texto TOML, como cópia editável."""
    import tomllib
    return [dict(x) for x in tomllib.loads(texto)[chave]]


def _valor_toml(v):
    import json
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return "[" + ", ".join(_valor_toml(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{json.dumps(k, ensure_ascii=False)} = {_valor_toml(x)}"
                                for k, x in v.items()) + " }" if v else "{}"
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def toml_de(itens, chave):
    """Texto TOML de uma lista de itens `[[chave]]` (textos, listas de textos, números,
    booleanos e tabelas embutidas)."""
    blocos = []
    for item in itens:
        blocos.append(f"[[{chave}]]\n" +
                      "".join(f"{k} = {_valor_toml(v)}\n" for k, v in item.items()))
    return "\n".join(blocos)
