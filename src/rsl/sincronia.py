"""O que a geração muda na forma radical e nos subconjuntos, em relação ao procedimento gravado.

Os termos da forma radical (derivados da STR) e dos subconjuntos (declarados na tabela do termo,
no arquivo de termos) já não são listas da pasta da base: editar o quadro ou o arquivo de termos
muda o que a geração monta. O ensaio de `buscas gerar` lista cada termo que entra ou sai de cada
uma dessas listas em relação ao procedimento gravado, com base, faceta e lista, para o
pesquisador ver o efeito antes de gravar. Nada se reescreve na pasta da base.
"""

import re


def _bloco(texto, ident):
    """O conteúdo do bloco de código sob `### `ID``, ou None quando o procedimento não o traz."""
    linhas = (texto or "").splitlines()
    for i, l in enumerate(linhas):
        if l.startswith(f"### `{ident}`"):
            for k in range(i + 1, len(linhas)):
                if linhas[k].startswith("```"):
                    fim = next((j for j in range(k + 1, len(linhas))
                                if linhas[j].startswith("```")), None)
                    return " ".join(linhas[k + 1:fim]).strip() if fim else None
                if linhas[k].startswith("### "):
                    return None
    return None


def termos_do_bloco(texto, ident, campo):
    """Os termos do bloco `ident` do procedimento (sem o campo, sem as aspas), na ordem do
    texto; None quando o procedimento não traz o bloco."""
    b = _bloco(texto, ident)
    if b is None:
        return None
    if campo and b.startswith(campo + "(") and b.endswith(")"):
        b = b[len(campo) + 1:-1]
    elif b.startswith("(") and b.endswith(")"):
        b = b[1:-1]
    saida = []
    for parte in re.split(r"\s+OR\s+", b):
        parte = parte.strip()
        if campo and parte.startswith(campo):
            parte = parte[len(campo):]
        saida.append(parte.strip('"'))
    return saida


def diferenca_das_listas(sigla, comp, atual, novo):
    """[linha]: cada termo que entra ou sai da forma radical ou de um subconjunto, em relação
    ao procedimento gravado `atual`, com base, faceta e lista. Vazio sem diferença ou sem
    procedimento gravado."""
    if not atual:
        return []
    saida = []
    listas = [(s["id"], fid, s["campo"], "forma radical") for fid, s in comp.strings.items()
              if s.get("radical")]
    listas += [(s["id"], s["faceta"], s["campo"], "subconjunto")
               for s in comp.subconjuntos.values()]
    for ident, faceta, campo, nome in listas:
        antes = termos_do_bloco(atual, ident, campo)
        depois = termos_do_bloco(novo, ident, campo) or []
        antes = antes if antes is not None else []
        for t in depois:
            if t not in antes:
                saida.append(f"  lista {sigla} {faceta} {nome} {ident}: entra {t!r}")
        for t in antes:
            if t not in depois:
                saida.append(f"  lista {sigla} {faceta} {nome} {ident}: sai {t!r}")
    return saida
