"""Conferência de construção da tabela de comandos: percorre a tabela e reprova o que foge
da forma `<componente> <ação> [opções]`.

Reprova componente fora da lista fechada, componente sem ação, ação fora da lista fechada de
verbos, placeholder fora da lista fechada de placeholders, opção que recebe valor sem
placeholder declarado (o nome gerado do destino, como `DATA_HORA` sem declaração, não conta
como declarado), atributo sem exclusividade, mesma opção declarada com duas formas e comando
que grava sem `--gravar`. `confere_secoes` exige cada
componente em exatamente uma seção da ajuda do topo. As listas são as da spec
`interface-de-comando`: verbo, placeholder ou componente novo exige incluí-lo nelas e aqui.
"""

from . import tabela_de_comandos as T

# Lista fechada de componentes e ações da interface.
COMPONENTES = frozenset({
    "projeto", "protocolo", "termos", "expressoes", "sementes", "buscas", "indicadores",
    "corpus",
})

VERBOS = frozenset({
    "mostrar", "validar", "avaliar", "medir", "ensaiar", "diagnosticar", "simular", "gerar",
    "derivar", "contar", "filtrar", "iniciar", "sondar", "importar", "obter", "versionar",
    "expurgar", "sincronizar", "buscar", "sugerir", "padronizar", "deduplicar",
    "complementar", "atualizar",
})

PLACEHOLDERS = frozenset({
    "BASE", "EXPRESSAO", "SDn", "FACETA", "FCTn", "IDIOMA", "TERMO", "COMPONENTE", "ID",
    "ARQUIVO", "MANIFESTO", "RETORNO", "NIVEL", "CONSULTA", "LEITURA", "DATA_HORA", "TEXTO",
    "CHAVE", "CAMPO=VALOR", "BIBLIOTECA", "CAMPOS",
})


def _recebe_valor(declaracao):
    return declaracao.acao != "store_true"


def _placeholders(declaracao):
    m = declaracao.metavar
    return list(m) if isinstance(m, tuple) else [m]


def confere(componentes=None, comandos=None, componentes_permitidos=COMPONENTES,
            verbos=VERBOS, placeholders=PLACEHOLDERS, divergencias=None,
            escrita_sem_gravar=None):
    """[problema] da tabela (componentes, comandos); vazio quando tudo segue as listas.

    `componentes`: {nome: Componente}; `comandos`: tupla de Comando. Componente ou verbo fora
    da lista, atributo sem exclusividade, opção que recebe valor sem placeholder, mesma opção
    com duas formas e comando que grava sem `--gravar` reprovam. As duas últimas dívidas
    (`DIVERGENCIAS_CONHECIDAS` e `ESCRITA_SEM_GRAVAR`) são declaradas na própria tabela.
    """
    componentes = T.COMPONENTES if componentes is None else componentes
    comandos = T.COMANDOS if comandos is None else comandos
    divergencias = T.DIVERGENCIAS_CONHECIDAS if divergencias is None else divergencias
    escrita_sem_gravar = (T.ESCRITA_SEM_GRAVAR if escrita_sem_gravar is None
                          else escrita_sem_gravar)

    problemas = []
    nomes = set(componentes)
    problemas += [f"componente fora da lista fechada: `{n}`"
                  for n in sorted(nomes - set(componentes_permitidos))]
    vistos, usos = set(), {}
    for c in comandos:
        vistos.add(c.componente)
        comando = c.caminho
        if c.componente not in nomes:
            problemas.append(f"componente sem declaração: `{comando}`")
        if c.verbo not in verbos:
            problemas.append(f"ação fora da lista fechada: `{comando}` (`{c.verbo}`)")
        grupos = [set(m) for m in c.exclusivos]
        atributos = [o for o in c.opcoes if o.atributo]
        if len(atributos) > 1:
            for o in atributos:
                if not any(o.chave in g for g in grupos):
                    problemas.append(f"atributo sem exclusividade: `{comando}` `{o.nome}`")
        for o in c.opcoes:
            d = o.declaracao
            usos.setdefault(d.nome, []).append((d.assinatura, o.chave, comando))
            if _recebe_valor(d) and d.metavar is None:
                problemas.append(f"opção sem placeholder declarado: `{comando}` "
                                 f"`{o.nome}`")
                continue
            for m in (_placeholders(d) if d.metavar is not None else []):
                if m not in placeholders:
                    problemas.append(f"placeholder fora da lista fechada: `{comando}` "
                                     f"`{o.nome}` ({m})")
        if c.grava and not any(o.declaracao.grava for o in c.opcoes) \
                and comando not in escrita_sem_gravar:
            problemas.append(f"comando que grava sem `--gravar`: `{comando}`")
    problemas += [f"componente sem ação: `{n}`" for n in sorted(nomes - vistos)]
    for nome, lista in sorted(usos.items()):
        formas = []
        for a, _, _ in lista:
            if a not in formas:
                formas.append(a)
        if len(formas) < 2:
            continue
        chaves = {k for _, k, _ in lista}
        familia = T.FORMAS_POR_NOME.get(nome, ())
        a1, k1, c1 = lista[0]
        a2, k2, c2 = next((a, k, c) for a, k, c in lista[1:] if a != a1)
        if nome in divergencias:
            continue
        if chaves <= set(familia):
            continue
        problemas.append(f"mesma opção com duas declarações: `{nome}` em `{c1}` e `{c2}`")
    return problemas


def confere_comandos_de_arquivo(caminhos, regeneracao=(), mapa=None):
    """[problema] dos nomes de comando gravados em arquivo: cada um tem de estar na tabela.

    `caminhos`: os `componente verbo` que a tabela declara; `regeneracao`: os comandos de
    `COMANDOS_DE_REGENERACAO`; `mapa`: id da verificação → comando, de `avaliacao.registro`.
    O valor pode vir na forma do caminho da tabela seguido das opções que aquele comando
    declara (`projeto gerar --catalogo`); o caminho base tem de estar em `caminhos` e cada
    opção, na declaração do comando.
    """
    def fora(cmd):
        base, opcoes = T.partes_de_comando(cmd)
        if base not in caminhos:
            return "caminho"
        declaradas = T.opcoes_de(base) or frozenset()
        return [o for o in opcoes if o not in declaradas] or None

    problemas = []
    for cmd in regeneracao:
        f = fora(cmd)
        if f == "caminho":
            problemas.append(f"comando de regeneração fora da tabela: `{cmd}`")
        elif f:
            problemas.append(f"opção fora da tabela no comando de regeneração `{cmd}`: "
                             f"{', '.join(f)}")
    for ident, cmd in sorted((mapa or {}).items()):
        f = fora(cmd)
        if f == "caminho":
            problemas.append(f"comando da verificação fora da tabela: `{ident}` → `{cmd}`")
        elif f:
            problemas.append(f"opção fora da tabela no comando da verificação `{ident}` "
                             f"(`{cmd}`): {', '.join(f)}")
    return problemas


def confere_secoes(ap, secoes):
    """[problema] das seções da ajuda do topo: todo componente em exatamente uma seção, e
    nenhuma seção com componente que o parser não tem."""
    import argparse                                                  # noqa: PLC0415
    topo = next((a for a in ap._actions if isinstance(a, argparse._SubParsersAction)), None)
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
