"""Autoteste dos nomes antigos recusados: cada nome de comando renomeado pela change
`namespace-de-comandos-e-skills`, cada subcomando de `termos` absorvido por `termos
validar`, cada subcomando de `sementes` absorvido por `sementes sincronizar`, cada comando da
busca levado ao grupo `busca` (change superficie-da-busca) e o grupo `aderencia`, dividido em
`cobertura ensaiar`, `recuperacao medir` e `recuperacao diagnosticar`, e cada nome da tabela
de renomeação da change `padronizar-comandos`, inclusive as ações que eram opção
(`termos buscar --sugerir`, `termos buscar --versao`), saem com USO no parser real.

A lista abaixo é dado de teste, não do produto: o parser não guarda nome antigo. Como
contraprova, o canônico de cada nome antigo, consultado pelo mesmo detector, tem de ser
aceito; assim um parser que recusasse tudo não passaria. E, para os comandos da busca
renomeados e para os da padronização, a recusa desligada (o nome antigo reintroduzido numa
cópia do parser) tem de
fazer o caso falhar: o detector não aprova em silêncio. Nada é executado: o parser só é
consultado.
"""

import argparse
import contextlib
import io
import pathlib
import tokenize

from .. import __main__ as M
from ..dominio import comum as C
from ..saida import Saida

# {nome antigo: canônico}, como na change que os renomeou ou absorveu.
NOMES_ANTIGOS = {
    "conferir": "protocolo validar",
    "conferir-dados": "corpus validar",
    "gramatica": "projeto mostrar --gramatica",
    "mostrar": "projeto mostrar --configuracao",
    "sementes planilha": "termos ensaiar",
    "aderencia planilhar": "termos ensaiar",
    "busca aderencia": "indicadores medir --recuperacao",
    "termos controle": "termos validar",
    # Absorvidos por `termos validar` (change controle-terminologico-em-comando-unico).
    "termos sondar": "termos validar",
    "termos exportar": "termos validar",
    "termos importar": "termos validar",
    "termos recomendar": "termos validar",
    # Absorvidos por `sementes sincronizar` (change sincronizacao-das-sementes-com-o-zotero).
    "sementes copiar": "sementes sincronizar",
    "sementes metadados": "sementes sincronizar",
    "sementes completar": "sementes sincronizar",
    "busca fidelidade": "indicadores medir --fidelidade",
    "busca sensibilidade": "indicadores medir --sensibilidade",
}

# Tabela de renomeação da change padronizar-comandos (D4): {nome antigo: canônico}. O nome
# antigo de ação em opção é o grupo, a ação e a opção.
PADRONIZADOS = {
    "documentos conferir": "protocolo validar",
    "documentos gramatica": "projeto mostrar --gramatica",
    "dados conferir": "corpus validar",
    "projeto panorama": "projeto mostrar",
    "projeto pendencias": "projeto mostrar --pendencias",
    "projeto impacto": "projeto mostrar --dependencias",
    "projeto cascata": "projeto validar --dependencias",
    "projeto autoteste": "projeto validar --autoteste",
    "termos buscar --sugerir": "termos sugerir",
    "termos buscar --versao": "termos validar --versao",
    "busca importar": "buscas importar",
    "busca obter": "buscas obter",
    "busca deduplicar": "corpus deduplicar",
    "busca complementar": "corpus complementar",
    "busca derivar": "expressoes contar",
    "busca indicadores": "indicadores gerar",
    "conferencia fidelidade": "indicadores medir --fidelidade",
    "conferencia sensibilidade": "indicadores medir --sensibilidade",
    "conferencia simular": "indicadores diagnosticar --sensibilidade",
    "conferencia simular --termo": "indicadores simular --sensibilidade",
}

# Comandos da busca renomeados recusados (change superficie-da-busca) e grupo `aderencia`
# dividido (change sondagem-restrita-as-sementes).
BUSCA_RENOMEADOS = {
    "procedimentos iniciar": "buscas iniciar",
    "procedimentos gerar": "buscas gerar",
    "sondagens registrar": "buscas sondar",
    "busca sondar": "buscas sondar",
    "busca registrar": "buscas importar",
    "aderencia ensaiar": "termos ensaiar",
    "aderencia medir": "indicadores medir --recuperacao",
    "aderencia diagnosticar": "indicadores diagnosticar --recuperacao",
    # Grupos renomeados pela change refatoracao-terminologica.
    "busca iniciar": "buscas iniciar",
    "busca gerar": "buscas gerar",
    "triagem derivar": "corpus filtrar",
}

# Componentes e verbos retirados pela change 06-comandos-por-entidade, uma amostra de cada
# grupo: cada nome sai com USO, e o canônico da tabela é aceito.
RETIRADOS = {
    "configuracao mostrar": "projeto mostrar --configuracao",
    "gramatica mostrar": "projeto mostrar --gramatica",
    "pendencias mostrar": "projeto mostrar --pendencias",
    "dependencias mostrar": "projeto mostrar --dependencias",
    "dependencias validar": "projeto validar --dependencias",
    "dependencias atualizar": "projeto atualizar",
    "autoteste executar": "projeto validar --autoteste",
    "catalogo gerar": "projeto gerar --catalogo",
    "documentos validar": "protocolo validar",
    "dados validar": "corpus validar",
    "versoes validar": "termos validar --versao",
    "cobertura ensaiar": "termos ensaiar",
    "strings gerar": "expressoes gerar",
    "execucoes importar": "buscas importar",
    "execucoes obter": "buscas obter",
    "execucoes expurgar": "buscas expurgar",
    "execucoes versoes": "buscas versionar",
    "base iniciar": "buscas iniciar",
    "base gerar": "buscas gerar",
    "sondagem executar": "buscas sondar",
    "recuperacao medir": "indicadores medir --recuperacao",
    "recuperacao diagnosticar": "indicadores diagnosticar --recuperacao",
    "fidelidade medir": "indicadores medir --fidelidade",
    "sensibilidade medir": "indicadores medir --sensibilidade",
    "sensibilidade diagnosticar": "indicadores diagnosticar --sensibilidade",
    "sensibilidade simular": "indicadores simular --sensibilidade",
    "registros deduplicar": "corpus deduplicar",
    "registros complementar": "corpus complementar",
    "registros derivar": "corpus derivar",
    "filtragem derivar": "corpus filtrar",
    "expressoes derivar": "expressoes contar",
    "corpus contar --instantaneo": "corpus contar",
    "indicadores gerar --force": "indicadores gerar",
}


def _folha(ap, caminho):
    """O parser da folha `caminho` (lista de palavras), ou None."""
    p = ap
    for nome in caminho:
        subs = [a for a in p._actions if isinstance(a, argparse._SubParsersAction)]
        p = next((s.choices[nome] for s in subs if nome in s.choices), None)
        if p is None:
            return None
    return p


def _codigo(ap, caminho):
    """Código de saída do parser para `caminho`, com um valor fictício para cada posicional
    obrigatório da folha (e para cada opção obrigatória, que tornaria USO também o nome
    aceito); None quando o parser aceita e resolve uma operação."""
    p = _folha(ap, [x for x in caminho if not x.startswith("-")])
    extra = [] if p is None else [
        "autoteste" for x in p._actions
        if not x.option_strings and x.required and x.dest != "help"
        and x.nargs not in ("?", "*")]
    if p is not None:
        for x in p._actions:
            if x.option_strings and x.required:
                extra += [x.option_strings[0], "1"]
    # parse_args, e não parse_known_args: a opção antiga (`--sugerir`) tem de ser recusada,
    # e não deixada de lado.
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            a = ap.parse_args(list(caminho) + extra)
        except SystemExit as x:
            return x.code
    return None if getattr(a, "executa", None) is not None else int(Saida.USO)


def _reintroduz(caminho):
    """Uma cópia do parser com o nome antigo `caminho` reintroduzido: o grupo é criado quando
    não existe, a ação recebe uma operação, e a opção antiga (`--sugerir`), quando há, é
    acrescentada à ação. É a recusa desligada."""
    ap, _ = M._parser()
    grupo, acao, *opcoes = caminho
    subs = next(a for a in ap._actions if isinstance(a, argparse._SubParsersAction))
    g = subs.choices.get(grupo) or subs.add_parser(grupo)
    acoes = next((a for a in g._actions if isinstance(a, argparse._SubParsersAction)), None)
    if acoes is None:
        acoes = g.add_subparsers()
    p = acoes.choices.get(acao) or acoes.add_parser(acao)
    p.set_defaults(executa=lambda *_: None)
    for o in opcoes:
        if o not in p._option_string_actions:
            p.add_argument(o, action="store_true")
    return ap


def casos(_ctx, g):
    ap, _ = M._parser()
    for antigo, canonico in sorted({**BUSCA_RENOMEADOS, **PADRONIZADOS, **RETIRADOS}.items()):
        cod = _codigo(ap, antigo.split())
        g.testa(f"comando renomeado: `{antigo}` sai com USO",
                cod == int(Saida.USO), f"código {cod}")
        cod = _codigo(ap, canonico.split())
        g.testa(f"contraprova: `{canonico}` é aceito", cod is None, f"código {cod}")
        cod = _codigo(_reintroduz(antigo.split()), antigo.split())
        g.testa(f"com a recusa desligada (`{antigo}` reintroduzido no parser), o caso "
                f"falharia", cod != int(Saida.USO), f"código {cod}")
    for antigo, canonico in sorted(NOMES_ANTIGOS.items()):
        cod = _codigo(ap, antigo.split())
        g.testa(f"`{antigo}` sai com USO", cod == int(Saida.USO), f"código {cod}")
        cod = _codigo(ap, canonico.split())
        g.testa(f"contraprova: `{canonico}` é aceito", cod is None, f"código {cod}")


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
