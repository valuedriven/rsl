"""Sincronia das listas da `estrategia.toml` com o quadro e com a STR (`buscas gerar`).

Os termos das listas escritas à mão (`[[radical]]`, `[[subconjuntos]]`, `[[reducao]]`) são
termos do quadro da faceta ou formas da base declaradas no `adaptador.toml`. O termo que
deixou de ser, por mudança do quadro ou da STR, sai da lista; o termo da STR que a forma radical
não traz nem alcança entra nela. A sincronia só reescreve os trechos afetados da
`estrategia.toml`, preservando comentários e o resto byte a byte, e nunca acrescenta termo a
subconjunto nem a forma curada: a seleção escrita à mão é decisão do pesquisador.

Regras (por faceta, nos idiomas que a base declara para ela):

1. sai de `[[radical]]` e `[[subconjuntos]]` o termo que não está na STR, não é subsumido por
   termo dela e não é forma da base declarada;
2. sai de `[[reducao]]` o termo que não está no quadro da faceta;
3. entra na `[[radical]]` da faceta o termo da STR que ela não traz, não alcança e não reduz.
"""

import json
import re

from .arquivos import TOMLDecodeError, le_toml
from .cobertura import _mesmo_termo, _radical_alcanca
from .geracao import idiomas_do_termo, subsume
from .dominio.controle_terminologico import LINHAS
from .markdown import normaliza_termo

LINHA_TERMOS = re.compile(r"^(termos\s*=\s*)\[(.*)\]\s*(#.*)?$")


def _decide(ctx, d, sigla, dado, formas_decl):
    """[(acao, lista, faceta, termo)] da sincronia, na ordem das regras."""
    cobertura = dado.get("cobertura", {}).get("idiomas", {})
    reducao = [(r["faceta"], r["termo"]) for r in dado.get("reducao", [])]
    acoes = []
    for f in d["tabelas"]:
        fid = f["id"]
        idiomas = cobertura.get(fid, [])
        quadro = {normaliza_termo(t) for i in idiomas for c in LINHAS
                  for t in f["linhas"][i][c]}
        idioma_de = idiomas_do_termo(d, fid)
        literais = [t for t in d["strings"][fid]["literais"]
                    if any(i in idiomas for i in idioma_de.get(t, []))]
        normais = {normaliza_termo(t) for t in literais}
        # Regra 1: listas à mão.
        for lista in ("radical", "subconjuntos"):
            for s in dado.get(lista, []):
                if s["faceta"] != fid:
                    continue
                for t in s["termos"]:
                    k = normaliza_termo(t)
                    if k in normais or any(subsume(x, t) for x in literais) \
                            or (fid, k) in formas_decl:
                        continue
                    acoes.append(("retirar", s["id"], fid, t))
        # Regra 2: redução.
        for rf, termo in reducao:
            if rf == fid and normaliza_termo(termo) not in quadro:
                acoes.append(("retirar", "reducao", fid, termo))
        # Regra 3: a forma radical traz o que a STR tem e ela não alcança.
        retirados = {(a[1], normaliza_termo(a[3])) for a in acoes if a[0] == "retirar"}
        reduzidos = {normaliza_termo(t) for rf, t in reducao
                     if rf == fid and ("reducao", normaliza_termo(t)) not in retirados}
        for s in dado.get("radical", []):
            if s["faceta"] != fid:
                continue
            raizes = [t for t in s["termos"] if (s["id"], normaliza_termo(t)) not in retirados]
            for x in literais:
                k = normaliza_termo(x)
                if k in reduzidos or any(normaliza_termo(r) == k or _mesmo_termo(x, r)
                                         or _radical_alcanca(x, r) for r in raizes):
                    continue
                if any(a[0] == "acrescentar" and a[1] == s["id"]
                       and normaliza_termo(a[3]) == k for a in acoes):
                    continue
                acoes.append(("acrescentar", s["id"], fid, x))
    return acoes


def _blocos(linhas):
    """[(inicio, fim)] de cada tabela `[[...]]` ou `[...]` do texto, em linhas."""
    cab = [i for i, l in enumerate(linhas) if re.match(r"\s*\[", l)]
    return [(i, cab[n + 1] if n + 1 < len(cab) else len(linhas)) for n, i in enumerate(cab)]


def _aplica(texto, acoes):
    """O texto com as ações aplicadas, só nos trechos afetados."""
    linhas = texto.splitlines(keepends=True)
    retirar_reducao = {(a[2], normaliza_termo(a[3])) for a in acoes
                       if a[0] == "retirar" and a[1] == "reducao"}
    mudar = {}
    for a in acoes:
        if a[1] != "reducao":
            mudar.setdefault(a[1], []).append(a)
    saida, descartar = list(linhas), set()
    for ini, fim in _blocos(linhas):
        bloco = "".join(linhas[ini:fim])
        if linhas[ini].strip() == "[[reducao]]":
            try:
                r = le_toml(bloco)["reducao"][0]
            except (TOMLDecodeError, KeyError, IndexError):
                continue
            if (r.get("faceta"), normaliza_termo(r.get("termo", ""))) in retirar_reducao:
                descartar.update(range(ini, fim))
            continue
        ident = re.search(r'^id\s*=\s*"([^"]+)"', bloco, re.M)
        if not ident or ident.group(1) not in mudar:
            continue
        for k in range(ini, fim):
            m = LINHA_TERMOS.match(linhas[k].rstrip("\n"))
            if not m:
                continue
            termos = le_toml(f"t = [{m.group(2)}]")["t"]
            for a in mudar[ident.group(1)]:
                if a[0] == "retirar":
                    termos = [t for t in termos
                              if normaliza_termo(t) != normaliza_termo(a[3])]
                elif normaliza_termo(a[3]) not in {normaliza_termo(t) for t in termos}:
                    termos.append(a[3])
            novo = m.group(1) + "[" + ", ".join(json.dumps(t, ensure_ascii=False)
                                                for t in termos) + "]"
            saida[k] = novo + ((" " + m.group(3)) if m.group(3) else "") + "\n"
    return "".join(x for i, x in enumerate(saida) if i not in descartar)


def plano_da_base(ctx, d, sigla):
    """(texto novo da `estrategia.toml` ou None, [ação]): a sincronia da base com o quadro e a
    STR. None quando nada muda ou quando a fonte não se lê (a leitura reprova a base)."""
    pasta = ctx.config.fonte(sigla)
    bruta = ctx.fonte_bruta(sigla, pasta)
    if bruta is None:
        return None, []
    arquivos = bruta["arquivos"]
    est, adp = arquivos.get("estrategia"), arquivos.get("adaptador")
    if not isinstance(est, str):
        return None, []
    try:
        dado = le_toml(est)
        formas = {(x["faceta"], normaliza_termo(x["forma"]))
                  for x in (le_toml(adp) if isinstance(adp, str) else {}).get(
                      "formas_da_base", [])}
        acoes = _decide(ctx, d, sigla, dado, formas)
    except (TOMLDecodeError, KeyError, TypeError):
        return None, []
    if not acoes:
        return None, []
    novo = _aplica(est, acoes)
    return (novo if novo != est else None), acoes


def com_estrategia(ctx, sigla, texto):
    """Cópia do contexto com a `estrategia.toml` da base em memória."""
    pasta = ctx.config.fonte(sigla)
    bruta = ctx.fonte_bruta(sigla, pasta)
    arquivos = dict(bruta["arquivos"])
    arquivos["estrategia"] = texto
    return ctx.com_fontes({sigla: {"arquivos": arquivos, "estranhos": bruta["estranhos"]}})


def linha(acao, sigla):
    """A ação como linha da saída: base, faceta, lista e termo."""
    verbo, lista, faceta, termo = acao
    return (f"  sincronia {sigla} {faceta} {lista}: "
            f"{'retira' if verbo == 'retirar' else 'acrescenta'} {termo!r}")
