"""Achado tipado da conferência: o texto de um relato ou de um problema, com o `tipo` que diz
que ação ele pede. A tabela `ORIENTACAO` (tipo → orientação) é a única fonte do que se imprime
ao fim de cada bloco; o tipo fora da tabela e fora de `SEM_ACAO` é recusado na criação do
achado, de modo que um tipo novo não nasce sem decisão sobre a sua orientação.
"""

import textwrap

from .saida import Saida, largura, mais_grave, registra_acao, verboso

CLASSIFICACAO = "classificacao"
FLEXAO_ORFA = "flexao_orfa"
FORA_DA_LISTA = "fora_da_lista"
PROCEDIMENTO_DIFERENTE = "procedimento_diferente"
PROTOCOLO_LEGIVEL_DEFASADO = "protocolo_legivel_defasado"
SONDAGEM_SEM_ELEMENTO = "sondagem_sem_elemento"
SONDAGEM_SEM_RESULTADO = "sondagem_sem_resultado"
FLEXAO_INDECIDIVEL = "flexao_indecidivel"
QUADRO_DESATUALIZADO = "quadro_desatualizado"
FONTE_DA_BASE = "fonte_da_base"
CITACAO_DE_BASE = "citacao_de_base"
RESULTADO_DE_SONDAGEM = "resultado_de_sondagem"
REGISTRO_DE_EXECUCAO = "registro_de_execucao"
PASTA_FECHADA = "pasta_fechada"
RUBRICA = "rubrica"
STR_DIVERGENTE = "str_divergente"
ATRIBUICAO_UNICA = "atribuicao_unica"
EXPRESSOES = "expressoes"
SINCRONIA_DO_REGISTRO = "sincronia_do_registro"
EQUIVALE = "equivale"
REPETICAO_NO_QUADRO = "repeticao_no_quadro"
DUPLICATA_NO_QUADRO = "duplicata_no_quadro"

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
    from .adaptadores import I_SD                                      # noqa: PLC0415
    forma = f"{I_SD.prefixo}n"
    return (" e ".join(f"`{CMD} buscas sondar --base {s} --sondagem <{forma}>"
                       for s in siglas)
            or f"`{CMD} buscas sondar --base <sigla> --sondagem <{forma}>`")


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
    FLEXAO_INDECIDIVEL: lambda s, cfg: (
        "flexão indecidível: declarar a contagem do termo na tabela do termo em "
        f"`{cfg.valor('protocolo.termos')}` e executar {_gerar(s)}"),
    QUADRO_DESATUALIZADO: lambda s, cfg: (
        f"o quadro terminológico mudou desde a geração das bases: executar `{CMD} buscas gerar "
        f"--gravar` e depois `{CMD} buscas validar`"),
    FONTE_DA_BASE: lambda s, cfg: (
        "corrigir a fonte da base no ponto indicado ("
        + (", ".join(f"{cfg.fonte(x)}/" for x in s) or f"{cfg.fonte('<sigla>')}/")
        + f") e executar {_gerar(s)}"),
    CITACAO_DE_BASE: lambda s, cfg: (
        "citação sem lastro na fonte da base ("
        + (", ".join(f"{cfg.fonte(x)}/" for x in s) or f"{cfg.fonte('<sigla>')}/")
        + "): corrigir a citação (`BDn/<id>`) para a própria base e para execução ou resultado "
          "de sondagem existente no arquivo citado; conferir com "
          f"`{CMD} buscas validar`"),
    RESULTADO_DE_SONDAGEM: lambda s, cfg: (
        f"resultado registrado fora da forma em {_arquivo(cfg, s, 'sondagens.toml')}: "
        f"corrigir o campo indicado; o resultado se registra por {_sondar(s)}, e não se edita "
        f"à mão"),
    REGISTRO_DE_EXECUCAO: lambda s, cfg: (
        f"corrigir o registro das execuções em {_arquivo(cfg, s, 'execucoes.toml')} no ponto "
        f"indicado; a execução se registra por `{CMD} buscas importar` e se confere por "
        f"`{CMD} buscas validar`"),
    PASTA_FECHADA: lambda s, cfg: (
        f"as pastas das entidades são fechadas: retirar o arquivo ou a pasta que está fora das "
        f"chaves, ou acrescentar a chave correspondente no `{cfg.nome}` (a saída, o cache e a "
        f"exportação vão para `[temporarios] pasta`)"),
    RUBRICA: lambda s, cfg: (
        f"corrigir a rubrica ou o grafo de `{cfg.valor('gestao.avaliacao')}` no elemento "
        f"indicado e conferir com `{CMD} projeto validar --dependencias`"),
    STR_DIVERGENTE: lambda s, cfg: (
        f"a STR do protocolo (`{cfg.valor('protocolo.expressoes')}`) difere da gerada do "
        f"quadro: corrigir com `{CMD} termos validar --gravar` (detalhe da diferença em "
        f"`{CMD} expressoes gerar`)"),
    ATRIBUICAO_UNICA: lambda s, cfg: (
        "cada termo pertence a uma faceta só: retirar a forma repetida da faceta indevida no "
        f"quadro terminológico (`{cfg.valor('protocolo.controle_terminologico')}`) e executar "
        f"`{CMD} termos validar --gravar`"),
    EXPRESSOES: lambda s, cfg: (
        f"corrigir a composição das expressões em `{cfg.valor('protocolo.expressoes')}` no "
        f"ponto indicado e conferir com `{CMD} protocolo validar --expressoes`"),
    SINCRONIA_DO_REGISTRO: lambda s, cfg: (
        f"registro da validação dessincronizado com o quadro terminológico: sincronizar com "
        f"`{CMD} termos validar --gravar` (sem busca); a busca efetiva é "
        f"`{CMD} termos buscar --gravar`"),
    EQUIVALE: lambda s, cfg: (
        "`equivale` fora da forma ou apontando termo de outra faceta/idioma: corrigir a linha "
        f"no arquivo de termos (`{cfg.valor('protocolo.termos')}`) e executar "
        f"`{CMD} termos validar --gravar`"),
    REPETICAO_NO_QUADRO: lambda s, cfg: (
        f"termo repetido no quadro terminológico "
        f"(`{cfg.valor('protocolo.controle_terminologico')}`): corrigir com "
        f"`{CMD} termos padronizar --gravar`"),
    DUPLICATA_NO_QUADRO: lambda s, cfg: (
        f"forma duplicada no quadro terminológico "
        f"(`{cfg.valor('protocolo.controle_terminologico')}`): corrigir com "
        f"`{CMD} termos padronizar --gravar`"),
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
    """Texto do problema com o código de saída que ele impõe e, quando o problema não é de
    um tipo da `ORIENTACAO`, a `acao` corretiva própria."""

    def __new__(cls, texto, codigo=Saida.REPROVADO, tipo=None, sigla=None, acao=None):
        obj = super().__new__(cls, texto, tipo, sigla)
        obj.codigo = Saida(codigo)
        obj.acao = acao
        if obj.codigo == Saida.REPROVADO and not acao and (
                tipo is None or tipo in SEM_ACAO):
            raise ValueError("Problema com código REPROVADO exige tipo com orientação "
                             f"ou `acao`: {texto}")
        return obj

    def __getnewargs__(self):
        """Cópia e serialização refazem o problema com o código e a ação que ele tem."""
        return (str(self), self.codigo, self.tipo, self.sigla, self.acao)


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


def acoes_de(achados, cfg=None):
    """[texto] das ações corretivas de `achados`: a `acao` explícita de cada um e a orientação
    do seu tipo, uma vez por ação e por tipo, na ordem do primeiro aparecimento. As siglas de
    um mesmo tipo são reunidas na orientação. Achado sem `acao` nem tipo com orientação (ou
    de medida) não gera ação; tipo desconhecido levanta ValueError."""
    itens, indices = [], {}
    for a in achados:
        acao = getattr(a, "acao", None)
        if acao:
            texto = str(acao)
            if ("acao", texto) not in indices:
                indices[("acao", texto)] = len(itens)
                itens.append(("acao", texto))
            continue
        tipo = getattr(a, "tipo", None)
        if tipo is None or tipo in SEM_ACAO:
            continue
        if tipo not in ORIENTACAO:
            raise ValueError(f"tipo de achado {tipo!r} sem orientação")
        if ("tipo", tipo) not in indices:
            indices[("tipo", tipo)] = len(itens)
            itens.append(("tipo", tipo, []))
        siglas = itens[indices[("tipo", tipo)]][2]
        s = getattr(a, "sigla", None)
        if s and s not in siglas:
            siglas.append(s)
    saida, vistas = [], set()
    for item in itens:
        texto = item[1] if item[0] == "acao" else ORIENTACAO[item[1]](item[2], cfg)
        if texto not in vistas:
            vistas.add(texto)
            saida.append(texto)
    return saida


def registra_acoes(resultado, cfg=None):
    """Registra no coletor aberto as ações de `resultado` em qualquer código diferente de OK.

    Todo código diferente de OK imprime o bloco de ações corretivas; registrar as ações em
    todos eles mantém o JSON e o bloco textual coerentes."""
    codigo = getattr(resultado, "codigo", None)
    if codigo is not None and codigo != Saida.OK:
        registra_acao(*acoes_de(resultado, cfg))


def imprime_orientacao(achados, cfg=None, emite=print):
    for texto in orientacao(achados, cfg=cfg):
        emite(f"  → {texto}")


def __getattr__(nome):
    if nome == "LARGURA_DO_BLOCO":
        return largura()
    raise AttributeError(nome)


def _quebra(texto, prefixo, recuo):
    """Linhas de `texto` com `prefixo` na primeira e `recuo` nas seguintes, na largura em
    uso, sem partir palavra nem hífen."""
    return textwrap.wrap(texto, width=largura(), initial_indent=prefixo,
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


def formata_bloco(titulo, achados, cfg=None, com_orientacao=True):
    """Linhas do bloco de achados: os sem base, depois um grupo por sigla na ordem em que
    aparecem, ação antes de medida, o prefixo `"{sigla}: "` retirado, quebra na largura em
    uso com recuo e a orientação ao fim quando `com_orientacao`. O bloco PROBLEMAS não
    imprime a orientação: ela vai no bloco `AÇÕES CORRETIVAS` que o segue. Achado de tipo em
    `SEM_ACAO` só sai no modo verboso; o bloco que fica vazio não imprime cabeçalho. A
    cobertura completa de todas as facetas de uma base vira uma linha só. Achado de base sem
    o prefixo da sigla levanta ValueError."""
    achados = list(achados)
    if not verboso():
        achados = [a for a in achados if getattr(a, "tipo", None) not in SEM_ACAO]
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
    if com_orientacao:
        for texto in orientacao(mostrados, cfg=cfg):
            linhas += _quebra(f"→ {texto}", "  ", "    ")
    return linhas
