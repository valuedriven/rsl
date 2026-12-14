"""Achado tipado da conferência: o texto de um relato ou de um problema, com o `tipo` que diz
que ação ele pede. A tabela `ORIENTACAO` (tipo → orientação) é a única fonte do que se imprime
ao fim de cada bloco; o tipo fora da tabela e fora de `SEM_ACAO` é recusado na criação do
achado, de modo que um tipo novo não nasce sem decisão sobre a sua orientação.
"""

import textwrap

from .saida import Saida, mais_grave

CLASSIFICACAO = "classificacao"
FLEXAO_ORFA = "flexao_orfa"
FORA_DA_LISTA = "fora_da_lista"
PROCEDIMENTO_DIFERENTE = "procedimento_diferente"
PROTOCOLO_LEGIVEL_DEFASADO = "protocolo_legivel_defasado"
SONDAGEM_SEM_ELEMENTO = "sondagem_sem_elemento"
SONDAGEM_SEM_RESULTADO = "sondagem_sem_resultado"

# Tipos de medida: não pedem ação, e o bloco só deles não traz orientação.
ESTRUTURA = "estrutura"
SUBSUMIDO = "subsumido"
TETO = "teto"
COBERTURA = "cobertura"
# A contagem de termo igual à da palavra principal, e a palavra que sustentaria contagem comum
# às locuções: o texto do relato já diz a decisão do pesquisador, e nenhum comando a executa.
CONTAGEM_REDUNDANTE = "contagem_redundante"
PALAVRA_CANDIDATA = "palavra_candidata"
SEM_ACAO = frozenset({ESTRUTURA, SUBSUMIDO, TETO, COBERTURA, CONTAGEM_REDUNDANTE,
                      PALAVRA_CANDIDATA})

CMD = "python3 -m rsl"


def _gerar(siglas):
    return " e ".join(f"`{CMD} buscas gerar --base {s} --gravar`" for s in siglas) \
        or f"`{CMD} buscas gerar --base <sigla> --gravar`"


def _sondar(siglas):
    return (" e ".join(f"`{CMD} buscas sondar --base {s} --sondagem <SDn>`" for s in siglas)
            or f"`{CMD} buscas sondar --base <sigla> --sondagem <SDn>`")


def _arquivo(cfg, siglas, nome):
    """Arquivo de nome fixo da pasta de cada base, com a pasta da configuração do chamador
    (`[execucao] buscas`): o caminho se escreve só no `config.toml`."""
    return (", ".join(f"{cfg.busca(s)}/{nome}" for s in siglas)
            or f"{cfg.busca('<sigla>')}/{nome}")


def _estrategia(cfg, siglas):
    return _arquivo(cfg, siglas, "estrategia.toml")


# tipo → função(siglas das ocorrências, configuração) → texto da orientação
ORIENTACAO = {
    CLASSIFICACAO: lambda s, cfg: (
        "classificação: ajustar a linha do termo no quadro do protocolo ou registrar a "
        f"decisão do ReT no registro; depois `{CMD} termos validar --gravar`"),
    FLEXAO_ORFA: lambda s, cfg: (
        "exceção de flexão órfã: retirar a tabela do termo do arquivo de termos (`[protocolo] termos`) ou devolver o termo "
        "a uma STR ou a uma lista de base"),
    FORA_DA_LISTA: lambda s, cfg: (
        f"termo da STR fora das strings da base: na tabela do termo, em "
        f"`{cfg.valor('protocolo.termos')}`, incluir a base e a seleção em `subconjuntos` ou "
        f"declarar a base em `reducao`; depois {_gerar(s)}"),
    PROCEDIMENTO_DIFERENTE: lambda s, cfg: (
        f"procedimento diferente da geração: corrigir a fonte da base ({_estrategia(cfg, s)}) e "
        f"executar {_gerar(s)}"),
    PROTOCOLO_LEGIVEL_DEFASADO: lambda s, cfg: (
        "protocolo legível defasado: ele é saída, e não se edita; corrigir o arquivo de "
        f"`[protocolo]` e executar `{CMD} protocolo gerar --gravar`"),
    SONDAGEM_SEM_ELEMENTO: lambda s, cfg: (
        f"sondagem sem elemento: em {_arquivo(cfg, s, 'sondagens.toml')}, listar em `elementos` "
        f"os elementos de `[[sintaxe]]` ou as regras de montagem que a sondagem apura, ou "
        f"declarar `apura = \"retorno\"` se ela mede volume (skill `sondar-base`); depois "
        f"`{CMD} buscas validar`"),
    SONDAGEM_SEM_RESULTADO: lambda s, cfg: (
        f"sondagem sem resultado registrado: executar o roteiro com {_sondar(s)} e registrar "
        f"o resultado por `--retorno` ou pela folha de sessão (`--folha`, `--lote`)"),
}

TIPOS = frozenset(ORIENTACAO) | SEM_ACAO


def tipo_valido(tipo):
    """Recusa, nomeando-o, o tipo sem entrada de orientação e sem declaração de medida."""
    if tipo is not None and tipo not in TIPOS:
        raise ValueError(f"tipo de achado {tipo!r} sem orientação e fora de SEM_ACAO")
    return tipo


class Achado(str):
    """Texto do achado, com `tipo` e, quando o achado é de uma base, a `sigla`."""

    def __new__(cls, texto, tipo=None, sigla=None):
        obj = super().__new__(cls, texto)
        obj.tipo = tipo_valido(tipo)
        obj.sigla = sigla
        return obj


class Relato(Achado):
    """Achado que não reprova; `dados` guarda os números do relato, fora do texto."""

    def __new__(cls, texto, tipo=None, sigla=None, dados=None):
        obj = super().__new__(cls, texto, tipo, sigla)
        obj.dados = dados
        return obj


class Problema(Achado):
    """Texto do problema com o código de saída que ele impõe."""

    def __new__(cls, texto, codigo=Saida.REPROVADO, tipo=None, sigla=None):
        obj = super().__new__(cls, texto, tipo, sigla)
        obj.codigo = Saida(codigo)
        return obj


class Resultado(list):
    """Lista de problemas; vazia = documento coerente. `codigo`: o mais grave."""

    @property
    def codigo(self):
        return mais_grave(*(p.codigo for p in self)) if self else Saida.OK


def orientacao(achados, tabela=None, cfg=None):
    """[texto] da orientação de cada tipo com ação presente em `achados`, uma por tipo, na
    ordem em que os tipos aparecem. Medida e achado sem tipo não geram orientação. O tipo
    desconhecido levanta ValueError, nomeando-o."""
    tabela = ORIENTACAO if tabela is None else tabela
    por_tipo = {}
    for a in achados:
        tipo = getattr(a, "tipo", None)
        if tipo is None or tipo in SEM_ACAO:
            continue
        if tipo not in tabela:
            raise ValueError(f"tipo de achado {tipo!r} sem orientação")
        siglas = por_tipo.setdefault(tipo, [])
        s = getattr(a, "sigla", None)
        if s and s not in siglas:
            siglas.append(s)
    return [tabela[t](s, cfg) for t, s in por_tipo.items()]


def imprime_orientacao(achados, cfg=None, emite=print):
    for texto in orientacao(achados, cfg=cfg):
        emite(f"  → {texto}")


LARGURA_DO_BLOCO = 100


def _quebra(texto, prefixo, recuo):
    """Linhas de `texto` com `prefixo` na primeira e `recuo` nas seguintes, em até
    `LARGURA_DO_BLOCO` colunas, sem partir palavra nem hífen."""
    return textwrap.wrap(texto, width=LARGURA_DO_BLOCO, initial_indent=prefixo,
                         subsequent_indent=recuo, break_long_words=False,
                         break_on_hyphens=False) or [prefixo.rstrip()]


def _em_ordem_acao(achados):
    """Os achados que pedem ação antes dos que são só medida, preservando a ordem interna."""
    return sorted(achados,
                  key=lambda x: 0 if getattr(x, "tipo", None) in ORIENTACAO else 1)


def _cobertura_completa(dados):
    """A faceta tem todos os termos e todas as classes cobertos, sem termo descoberto."""
    if not dados or dados.get("descobertos", 0) != 0:
        return False
    if dados.get("cobertos") != dados.get("esperados"):
        return False
    return all(v.get("fora", 0) == 0 for v in dados.get("classes", {}).values())


def _resumo_cobertura(achados):
    """Linha única de uma base com todas as facetas cobertas: nomeia facetas e classes."""
    facetas = [a.dados["faceta"] for a in achados]
    classes = []
    for a in achados:
        for classe, v in a.dados.get("classes", {}).items():
            if v.get("esperados") and classe not in classes:
                classes.append(classe)
    return (f"cobertura completa — facetas {', '.join(facetas)}; "
            f"classes: {', '.join(classes)} (medida, não recall)")


def formata_bloco(titulo, achados, cfg=None):
    """Linhas do bloco de achados: os sem base, depois um grupo por sigla na ordem em que
    aparecem, ação antes de medida, o prefixo `"{sigla}: "` retirado, quebra em 100 colunas
    com recuo e a orientação ao fim. A cobertura completa de todas as facetas de uma base
    vira uma linha só. Achado de base sem o prefixo da sigla levanta ValueError."""
    achados = list(achados)
    if not achados:
        return []
    sem_base, grupos, ordem = [], {}, []
    for a in achados:
        s = getattr(a, "sigla", None)
        if s:
            if s not in grupos:
                grupos[s] = []
                ordem.append(s)
            grupos[s].append(a)
        else:
            sem_base.append(a)
    linhas = [titulo]
    mostrados = []
    for a in _em_ordem_acao(sem_base):
        mostrados.append(a)
        linhas += _quebra(str(a), "  - ", "    ")
    for s in ordem:
        prefixo = f"{s}: "
        for a in grupos[s]:
            if not str(a).startswith(prefixo):
                raise ValueError(f"achado de base {s!r} sem o prefixo {prefixo!r}: {str(a)!r}")
        linhas.append(f"  {s}:")
        itens = list(grupos[s])
        cobertura = [a for a in itens if getattr(a, "tipo", None) == COBERTURA]
        if cobertura and all(_cobertura_completa(getattr(a, "dados", None))
                             for a in cobertura):
            resumo = Relato(f"{s}: {_resumo_cobertura(cobertura)}", COBERTURA, s)
            ids = {id(a) for a in cobertura}
            trocados = []
            for a in itens:
                if id(a) in ids:
                    if not any(x is resumo for x in trocados):
                        trocados.append(resumo)
                else:
                    trocados.append(a)
            itens = trocados
        for a in _em_ordem_acao(itens):
            mostrados.append(a)
            linhas += _quebra(str(a)[len(prefixo):], "    - ", "      ")
    for texto in orientacao(mostrados, cfg=cfg):
        linhas += _quebra(f"→ {texto}", "  ", "    ")
    return linhas
