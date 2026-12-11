"""Autoteste das mensagens de recusa de uso do parser e do literal do papel da expressão de
controle. Nome fora da lista de comandos termina com USO pela recusa do parser, sem teste
próprio por nome.
"""

import contextlib
import io
import pathlib
import tokenize

from .. import __main__ as M
from ..dominio import comum as C
from ..saida import Saida


def mensagens_de_uso(_ctx, g):
    """A recusa nomeia a forma nova: a opção retirada traz a sucessora, e o argumento
    posicional traz a opção nomeada que o substitui."""
    ap, _ = M._parser()

    def roda(argv):
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            try:
                ap.parse_args(argv)
            except SystemExit as x:
                return x.code, saida.getvalue() + erro.getvalue()
        return None, saida.getvalue() + erro.getvalue()

    for argv, sucessora in ((("indicadores", "gerar", "--force"), "--rebaixar"),
                            (("indicadores", "medir", "--recuperacao", "--force"),
                             "--rebaixar"),
                            (("corpus", "contar", "--instantaneo"), "--copia")):
        cod, texto = roda(argv)
        g.testa(f"`{' '.join(argv)}`: USO, e a mensagem indica `{sucessora}`",
                cod == int(Saida.USO) and sucessora in texto, f"{cod} {texto[-160:]!r}")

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


def papel_sem_literal(_ctx, g):
    """O nome por extenso do papel da expressão de controle está declarado no domínio e em
    nenhum outro literal de texto do código: ajuda, mensagem e relatório o importam. A
    conferência reprova um literal repetido (a prova é o trecho sintético)."""
    nome = C.EXPRESSAO_CONTROLE
    g.testa("conferência do literal do papel: um literal repetido é achado",
            literais_do_nome(f'x = "a {nome} do protocolo"\n', nome) == [1]
            and literais_do_nome(f'x = f"a {{y}} {nome}"\n', nome) == [1])
    g.testa("conferência do literal do papel: docstring e comentário não são achado",
            literais_do_nome(f'def f():\n    """A {nome}."""\n    # a {nome}\n', nome) == [])
    raiz = pathlib.Path(__file__).resolve().parents[1]
    fora = []
    for arq in sorted(raiz.rglob("*.py")):
        if "autoteste" in arq.parts:
            continue
        achados = literais_do_nome(arq.read_text(encoding="utf-8"), nome)
        if arq.parts[-2:] == ("dominio", "comum.py"):
            achados = achados[1:] if achados else achados        # a declaração
        fora += [f"{arq.name}:{n}" for n in achados]
    g.testa(f"o nome \"{nome}\" só consta, como literal de texto, da declaração do "
            f"domínio", not fora, f"{fora[:5]}")
