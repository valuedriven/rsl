"""Autoteste dos nomes antigos recusados: cada nome de comando renomeado pela change
`namespace-de-comandos-e-skills`, cada subcomando de `termos` absorvido por `termos
validar`, cada subcomando de `sementes` absorvido por `sementes sincronizar`, cada comando da
busca levado ao grupo `busca` (change superficie-da-busca) e o grupo `aderencia`, dividido em
`cobertura ensaiar`, `recuperacao medir` e `recuperacao diagnosticar`, saem com USO no parser
real.

A lista abaixo é dado de teste, não do produto: o parser não guarda nome antigo. Como
contraprova, o canônico de cada nome antigo, consultado pelo mesmo detector, tem de ser
aceito; assim um parser que recusasse tudo não passaria. E, para os comandos da busca
renomeados, a recusa desligada (o nome antigo reintroduzido numa cópia do parser) tem de
fazer o caso falhar: o detector não aprova em silêncio. Nada é executado: o parser só é
consultado.
"""

import argparse
import contextlib
import io

from .. import __main__ as M
from ..saida import Saida

# {nome antigo: canônico}, como na change que os renomeou ou absorveu.
NOMES_ANTIGOS = {
    "conferir": "documentos conferir",
    "conferir-dados": "dados conferir",
    "gramatica": "documentos gramatica",
    "autoteste": "projeto autoteste",
    "mostrar": "configuracao mostrar",
    "pendencias": "projeto pendencias",
    "sementes planilha": "cobertura ensaiar",
    "aderencia planilhar": "cobertura ensaiar",
    "busca aderencia": "recuperacao medir",
    "termos sonda": "termos validar",
    # Absorvidos por `termos validar` (change controle-terminologico-em-comando-unico).
    "termos sondar": "termos validar",
    "termos exportar": "termos validar",
    "termos importar": "termos validar",
    "termos recomendar": "termos validar",
    # Absorvidos por `sementes sincronizar` (change sincronizacao-das-sementes-com-o-zotero).
    "sementes copiar": "sementes sincronizar",
    "sementes metadados": "sementes sincronizar",
    "sementes completar": "sementes sincronizar",
    "busca fidelidade": "conferencia fidelidade",
    "busca sensibilidade": "conferencia sensibilidade",
}

# Comandos da busca renomeados recusados (change superficie-da-busca) e grupo `aderencia`
# dividido (change sondagem-restrita-as-sementes).
BUSCA_RENOMEADOS = {
    "procedimentos iniciar": "busca iniciar",
    "procedimentos gerar": "busca gerar",
    "sondagens registrar": "busca sondar",
    "busca registrar": "busca importar",
    "aderencia ensaiar": "cobertura ensaiar",
    "aderencia medir": "recuperacao medir",
    "aderencia diagnosticar": "recuperacao diagnosticar",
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
    p = _folha(ap, caminho)
    extra = [] if p is None else [
        "autoteste" for x in p._actions
        if not x.option_strings and x.required and x.dest != "help"
        and x.nargs not in ("?", "*")]
    if p is not None:
        for x in p._actions:
            if x.option_strings and x.required:
                extra += [x.option_strings[0], "1"]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            a = ap.parse_known_args(list(caminho) + extra)[0]
        except SystemExit as x:
            return x.code
    return None if getattr(a, "executa", None) is not None else int(Saida.USO)


def _reintroduz(caminho):
    """Uma cópia do parser com o nome antigo `caminho` (grupo ação) reintroduzido: o grupo é
    criado quando não existe, e a ação recebe uma operação. É a recusa desligada."""
    ap, _ = M._parser()
    grupo, acao = caminho
    subs = next(a for a in ap._actions if isinstance(a, argparse._SubParsersAction))
    g = subs.choices.get(grupo) or subs.add_parser(grupo)
    acoes = next((a for a in g._actions if isinstance(a, argparse._SubParsersAction)), None)
    if acoes is None:
        acoes = g.add_subparsers()
    acoes.add_parser(acao).set_defaults(executa=lambda *_: None)
    return ap


def casos(_ctx, g):
    ap, _ = M._parser()
    for antigo, canonico in sorted(BUSCA_RENOMEADOS.items()):
        cod = _codigo(ap, antigo.split())
        g.testa(f"comando da busca renomeado: `{antigo}` sai com USO",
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
