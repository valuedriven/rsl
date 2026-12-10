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
    "conferir": "documentos validar",
    "conferir-dados": "dados validar",
    "gramatica": "gramatica mostrar",
    "mostrar": "configuracao mostrar",
    "sementes planilha": "cobertura ensaiar",
    "aderencia planilhar": "cobertura ensaiar",
    "busca aderencia": "recuperacao medir",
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
    "busca fidelidade": "fidelidade medir",
    "busca sensibilidade": "sensibilidade medir",
}

# Tabela de renomeação da change padronizar-comandos (D4): {nome antigo: canônico}. O nome
# antigo de ação em opção é o grupo, a ação e a opção.
PADRONIZADOS = {
    "documentos conferir": "documentos validar",
    "documentos gramatica": "gramatica mostrar",
    "dados conferir": "dados validar",
    "projeto panorama": "projeto mostrar",
    "projeto pendencias": "pendencias mostrar",
    "projeto impacto": "dependencias mostrar",
    "projeto cascata": "dependencias validar",
    "projeto atualizar": "dependencias atualizar",
    "projeto autoteste": "autoteste executar",
    "termos buscar --sugerir": "termos sugerir",
    "termos buscar --versao": "versoes validar",
    "busca importar": "execucoes importar",
    "busca obter": "execucoes obter",
    "busca deduplicar": "registros deduplicar",
    "busca complementar": "registros complementar",
    "busca derivar": "expressoes derivar",
    "busca indicadores": "indicadores gerar",
    "conferencia fidelidade": "fidelidade medir",
    "conferencia sensibilidade": "sensibilidade medir",
    "conferencia simular": "sensibilidade diagnosticar",
    "conferencia simular --termo": "sensibilidade simular",
}

# Comandos da busca renomeados recusados (change superficie-da-busca) e grupo `aderencia`
# dividido (change sondagem-restrita-as-sementes).
BUSCA_RENOMEADOS = {
    "procedimentos iniciar": "base iniciar",
    "procedimentos gerar": "base gerar",
    "sondagens registrar": "sondagem executar",
    "busca sondar": "sondagem executar",
    "busca registrar": "execucoes importar",
    "aderencia ensaiar": "cobertura ensaiar",
    "aderencia medir": "recuperacao medir",
    "aderencia diagnosticar": "recuperacao diagnosticar",
    # Grupos renomeados pela change refatoracao-terminologica.
    "busca iniciar": "base iniciar",
    "busca gerar": "base gerar",
    "triagem derivar": "filtragem derivar",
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
    for antigo, canonico in sorted({**BUSCA_RENOMEADOS, **PADRONIZADOS}.items()):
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
