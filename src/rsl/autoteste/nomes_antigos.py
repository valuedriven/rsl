"""Autoteste das mensagens de recusa de uso do parser e da guarda dos nomes antigos (id de
expressão literal, papel que a classe substituiu). Nome fora da lista de comandos termina com USO pela recusa do parser, sem teste
próprio por nome.
"""

import contextlib
import io
import pathlib
import re
import shutil
import tempfile
import tokenize

from .. import __main__ as M
from ..dominio.expressoes import I_EB
from ..saida import Saida


def mensagens_de_uso(_ctx, g):
    """A opção fora da lista termina com USO pela recusa do parser; o argumento posicional
    traz a opção nomeada que o substitui."""
    ap, _ = M._parser()

    def roda(argv):
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            try:
                ap.parse_args(argv)
            except SystemExit as x:
                return x.code, saida.getvalue() + erro.getvalue()
        return None, saida.getvalue() + erro.getvalue()

    for argv in (("indicadores", "gerar", "--opcao-alheia"),
                 ("corpus", "contar", "--opcao-alheia")):
        cod, texto = roda(argv)
        g.testa(f"`{' '.join(argv)}`: USO, nomeando a opção",
                cod == int(Saida.USO) and "--opcao-alheia" in texto, f"{cod} {texto[-160:]!r}")

    cod, texto = roda(("buscas", "iniciar", "wos"))
    g.testa("`buscas iniciar wos`: USO, e a mensagem indica `--base`",
            cod == int(Saida.USO) and "--base" in texto, f"{cod} {texto[-160:]!r}")


def literais_do_nome(fonte, nome):
    """[linha] dos literais de texto de `fonte` (código Python) que contêm `nome`, sem
    distinção de caixa. Docstring e comentário não são saída e ficam de fora."""
    achados, anterior = [], tokenize.ENCODING
    for t in tokenize.generate_tokens(io.StringIO(fonte).readline):
        docstring = (t.type == tokenize.STRING and t.string.lstrip("rRbBuU")[:3] in
                     ('"""', "'''") and anterior in (tokenize.ENCODING, tokenize.NEWLINE,
                                                        tokenize.INDENT, tokenize.DEDENT))
        if t.type in (tokenize.STRING, tokenize.FSTRING_MIDDLE) and not docstring \
                and nome.lower() in t.string.lower():
            achados.append(t.start[0])
        if t.type not in (tokenize.NL, tokenize.COMMENT):
            anterior = t.type
    return achados


# O padrão do identificador vem da gramática; este arquivo não o grava por extenso.
_ID_EXPRESSAO = re.compile(rf"{I_EB.prefixo}\d")
# Nomes do papel que a classe declarada substituiu, procurados nos literais de texto (a
# saída): a forma por extenso, a chave e o nome interno.
_PAPEL_ANTIGO = ("expressão de " + "controle", "expressao de " + "controle",
                 "expressao_" + "controle", "expressoes_" + "controle")


def achados_de_nomes_antigos(raiz):
    """[`arquivo:linha: o quê`] do código sob `raiz`: identificador de expressão literal em
    qualquer parte do texto (inclusive comentário e docstring, que ficariam errados com a
    troca de id) e o nome do papel antigo em literal de texto."""
    achados = []
    for arq in sorted(raiz.rglob("*.py")):
        fonte = arq.read_text(encoding="utf-8")
        rel = arq.relative_to(raiz)
        for n, linha in enumerate(fonte.splitlines(), 1):
            if _ID_EXPRESSAO.search(linha):
                achados.append(f"{rel}:{n}: identificador de expressão literal")
        for nome in _PAPEL_ANTIGO:
            achados += [f"{rel}:{n}: papel antigo {nome!r}"
                        for n in literais_do_nome(fonte, nome)]
    return achados


def achados_em_texto(fonte):
    """Os achados de um trecho de código isolado, pela mesma conferência dos arquivos."""
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        (raiz / "trecho.py").write_text(fonte, encoding="utf-8")
        return achados_de_nomes_antigos(raiz)


def sem_nome_antigo(_ctx, g):
    """Nenhum identificador de expressão literal nem nome do papel antigo em `src/rsl`. A
    conferência reprova o literal plantado: a prova é uma cópia do código com o literal."""
    raiz = pathlib.Path(__file__).resolve().parents[1]
    pre, antigo = I_EB.prefixo, _PAPEL_ANTIGO[0]
    g.testa("conferência: literal de identificador em texto de saída é achado",
            bool(achados_em_texto(f'x = "{pre}4"\n')))
    g.testa("conferência: literal de identificador em comentário é achado",
            bool(achados_em_texto(f"# a {pre}2 executada\n")))
    g.testa("conferência: o prefixo sem número não é achado",
            not achados_em_texto(f'x = "{pre}"\n'))
    g.testa("conferência: nome do papel antigo em texto de saída é achado",
            bool(achados_em_texto(f'x = "a {antigo} do protocolo"\n')))
    g.testa("conferência: nome do papel antigo em docstring e comentário não é achado",
            not achados_em_texto(f'def f():\n    """A {antigo}."""\n    # a {antigo}\n'))
    reais = achados_de_nomes_antigos(raiz)
    g.testa("o código de `src/rsl` não tem identificador de expressão nem nome do papel antigo",
            not reais, f"{reais[:5]}")
    with tempfile.TemporaryDirectory() as tmp:
        copia = pathlib.Path(tmp) / "rsl"
        shutil.copytree(raiz, copia, ignore=shutil.ignore_patterns("__pycache__"))
        limpa = achados_de_nomes_antigos(copia)
        (copia / "dominio" / "plantado.py").write_text(
            f'MSG = "{pre}4 executada"\nPAPEL = "{antigo}"\n', encoding="utf-8")
        com = achados_de_nomes_antigos(copia)
    g.testa("a cópia sem alteração aprova e a cópia com os dois literais plantados reprova",
            not limpa and len(com) == 2 and all("plantado.py" in a for a in com),
            f"limpa={limpa[:2]} com={com[:3]}")
