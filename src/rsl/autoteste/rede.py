"""Autoteste da garantia por construção do acesso à rede.

Só `rsl/integracoes/` importa biblioteca de rede (`urllib.request`, `http.client`, `socket`).
A conferência percorre a árvore do pacote e reprova o import fora dessa pasta, nomeando o
arquivo; reprova também o alcance pelo atributo (`urllib.request.urlopen` depois de
`import urllib.parse`, `http.client` depois de `import http`), que funciona sem import próprio
quando outro módulo já carregou o submódulo. Prova de que reprova: um módulo sintético com o import, injetado no conjunto
conferido, é acusado; sem ele, e com o mesmo import dentro de `integracoes/`, não é.
"""

import ast
import pathlib

from .sintaxe import nos

PROIBIDOS = ("urllib.request", "http.client", "socket")
RAIZ = pathlib.Path(__file__).resolve().parent.parent


def _importa(fonte):
    """Os módulos proibidos que o texto de um módulo Python importa ou alcança pelo atributo
    do pacote (`urllib.request`, `http.client`)."""
    achados = set()
    for no in nos(fonte):
        if isinstance(no, ast.Attribute) and isinstance(no.value, ast.Name):
            nome = f"{no.value.id}.{no.attr}"
            if nome in PROIBIDOS:
                achados.add(nome)
            continue
        if isinstance(no, ast.Import):
            nomes = [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom) and no.level == 0 and no.module:
            nomes = [no.module] + [f"{no.module}.{a.name}" for a in no.names]
        else:
            continue
        achados.update(p for n in nomes for p in PROIBIDOS
                       if n == p or n.startswith(p + "."))
    return achados


def fora_da_integracao(modulos):
    """`modulos`: {caminho relativo ao pacote: texto}. Devolve {caminho: proibidos} dos que
    estão fora de `integracoes/` e importam biblioteca de rede."""
    achados = {}
    for caminho, fonte in modulos.items():
        if pathlib.PurePosixPath(caminho).parts[0] == "integracoes":
            continue
        encontrados = _importa(fonte)
        if encontrados:
            achados[caminho] = sorted(encontrados)
    return achados


def _arvore():
    return {p.relative_to(RAIZ).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(RAIZ.rglob("*.py"))}


def casos(_ctx, g):
    """O pacote real aprova; o módulo sintético fora da pasta reprova; o mesmo import dentro
    de `integracoes/` é permitido."""
    arvore = _arvore()
    g.testa("a árvore do pacote tem módulos conferidos, e os da integração a importam",
            len(arvore) > 50 and any(c.startswith("integracoes/") and _importa(t)
                                     for c, t in arvore.items()), f"{len(arvore)}")
    real = fora_da_integracao(arvore)
    g.testa("nenhum módulo fora de `integracoes/` importa urllib.request, http.client ou "
            "socket", not real, f"{real}")
    for imp in ("import urllib.request", "from urllib import request as r",
                "from urllib.request import urlopen", "import http.client",
                "from http import client", "import socket", "from socket import socket"):
        texto = f"{imp}\n"
        sintetico = {**arvore, "sintetico.py": texto}
        achado = fora_da_integracao(sintetico)
        g.testa(f"módulo sintético com `{imp}` fora da integração: a conferência reprova, "
                "nomeando-o", set(achado) == {"sintetico.py"}, f"{achado}")
        dentro = fora_da_integracao({"integracoes/sintetico.py": texto})
        g.testa(f"o mesmo `{imp}` dentro de `integracoes/` é permitido (o controle)",
                not dentro, f"{dentro}")
    for uso in ("import urllib.parse\nurllib.request.urlopen('x')\n",
                "import http\nhttp.client.HTTPConnection('x')\n"):
        achado = fora_da_integracao({"sintetico.py": uso})
        g.testa(f"alcance pelo atributo sem import próprio ({uso.splitlines()[1]}): a "
                "conferência reprova", set(achado) == {"sintetico.py"}, f"{achado}")
    controle = fora_da_integracao(
        {"sintetico.py": "import urllib.parse\nurllib.parse.quote('x')\n"})
    g.testa("`urllib.parse` pelo atributo não é rede: aprova (o controle)", not controle,
            f"{controle}")
    tardio = fora_da_integracao({"x/y.py": "def f():\n    import socket\n    return socket\n"})
    g.testa("import tardio, dentro de função, também é acusado", set(tardio) == {"x/y.py"},
            f"{tardio}")
