"""Conferência de construção da interface de comando: percorre o parser e reprova o que foge
da forma `<componente> <ação> [ALVO...] [--opção]`.

Reprova componente sem ação, ação fora da lista fechada de verbos, placeholder fora da lista
fechada de placeholders e opção que recebe valor sem placeholder declarado (o nome gerado do
destino, como `DATA_HORA` sem declaração, não conta como declarado). Opção oculta da ajuda
não é conferida. `confere_secoes` exige cada componente em exatamente uma seção da ajuda
do topo. As listas são as da spec `interface-de-comando`: verbo ou placeholder novo
exige incluí-lo nelas e aqui.
"""

import argparse

VERBOS = frozenset({
    "mostrar", "validar", "avaliar", "medir", "ensaiar", "diagnosticar", "simular", "gerar",
    "derivar", "contar", "iniciar", "sondar", "importar", "obter", "sincronizar", "buscar", "sugerir",
    "padronizar", "deduplicar", "complementar", "atualizar", "executar", "versoes",
    "expurgar", "migrar",
})

PLACEHOLDERS = frozenset({
    "BASE", "EXPRESSAO", "SDn", "FACETA", "FCTn", "IDIOMA", "TERMO", "COMPONENTE", "ID",
    "ARQUIVO", "MANIFESTO", "RETORNO", "NIVEL", "CONSULTA", "LEITURA", "DATA_HORA", "TEXTO",
    "CHAVE", "CAMPO=VALOR", "BIBLIOTECA", "CAMPOS",
})


def _subparsers(p):
    return next((a for a in p._actions if isinstance(a, argparse._SubParsersAction)), None)


def _recebe_valor(acao):
    return acao.nargs != 0 and not isinstance(
        acao, (argparse._StoreConstAction, argparse._CountAction, argparse._HelpAction,
               argparse._VersionAction, argparse._SubParsersAction))


def _placeholders(acao):
    m = acao.metavar
    return list(m) if isinstance(m, tuple) else [m]


def confere(ap, verbos=VERBOS, placeholders=PLACEHOLDERS):
    """[problema] do parser `ap`; vazio quando tudo segue as listas."""
    problemas = []
    topo = _subparsers(ap)
    for componente, g in (topo.choices.items() if topo else []):
        acoes = _subparsers(g)
        if acoes is None or not acoes.choices:
            problemas.append(f"componente sem ação: `{componente}`")
            continue
        for acao, p in acoes.choices.items():
            comando = f"{componente} {acao}"
            if acao not in verbos:
                problemas.append(f"ação fora da lista fechada: `{comando}` (`{acao}`)")
            for x in p._actions:
                if x.help == argparse.SUPPRESS or not _recebe_valor(x):
                    continue
                nome = x.option_strings[0] if x.option_strings else x.dest
                if x.metavar is None:
                    problemas.append(f"opção sem placeholder declarado: `{comando}` "
                                     f"`{nome}`")
                    continue
                for m in _placeholders(x):
                    if m not in placeholders:
                        problemas.append(f"placeholder fora da lista fechada: `{comando}` "
                                         f"`{nome}` ({m})")
    return problemas


def confere_secoes(ap, secoes):
    """[problema] das seções da ajuda do topo: todo componente em exatamente uma seção, e
    nenhuma seção com componente que o parser não tem."""
    topo = _subparsers(ap)
    componentes = set(topo.choices) if topo else set()
    vistos = {}
    for titulo, comps in secoes:
        for c in comps:
            vistos.setdefault(c, []).append(titulo)
    problemas = [f"componente sem seção na ajuda do topo: `{c}`"
                 for c in sorted(componentes - set(vistos))]
    problemas += [f"componente em mais de uma seção: `{c}` ({', '.join(t)})"
                  for c, t in sorted(vistos.items()) if len(t) > 1]
    problemas += [f"seção com componente inexistente: `{c}`"
                  for c in sorted(set(vistos) - componentes)]
    return problemas
