"""Tabela declarativa dos subcomandos e registro único das opções.

A tabela é o único lugar que declara componente, verbo, ajuda, posicionais, opções e a
função que executa cada subcomando. O ponto de entrada monta o argparse a partir dela; o
catálogo e a atualização das dependências a leem sem importar o ponto de entrada.

As opções são declaradas no registro `DECLARACOES`, pelo nome e por uma chave de uso, e os
comandos as citam pela chave (`op("gravar", ...)`). Formas diferentes da mesma opção são
chaves diferentes, e por isso a conferência de construção reprova uma declaração nova que divirja sem estar na dívida
declarada em `DIVERGENCIAS_CONHECIDAS`.
"""

import argparse
import dataclasses
import importlib
import textwrap

from .adaptadores import I_EX, I_SD
from .dominio.controle_terminologico import I_CT
from .dominio.expressoes import I_FCT, I_STR
from .saida import largura


class FormataAjuda(argparse.RawDescriptionHelpFormatter):
    """Formata a ajuda na largura em uso (80 antes da carga da configuração), sem partir
    palavra nem hífen."""

    def __init__(self, prog, **kwargs):
        kwargs.setdefault("width", largura())
        super().__init__(prog, **kwargs)

    def _split_lines(self, text, width):
        return (textwrap.wrap(" ".join(text.split()), width,
                              break_long_words=False, break_on_hyphens=False) or [""])

    def _fill_text(self, text, width, indent):
        linhas = []
        for linha in text.splitlines():
            if not linha.strip():
                linhas.append("")
                continue
            recuo = linha[:len(linha) - len(linha.lstrip())]
            inicio = indent + recuo
            linhas.extend(textwrap.wrap(
                linha.strip(), width=width, initial_indent=inicio,
                subsequent_indent=inicio + "  ",
                break_long_words=False, break_on_hyphens=False) or [inicio.rstrip()])
        return "\n".join(linhas)

NAO_DECLARADO = object()


def _nivel_ou_x(texto):
    """Tipo de `--retorno NIVEL RETORNO`: o nível é inteiro ou `X` (a exclusão); o retorno,
    inteiro."""
    if texto == "X":
        return texto
    try:
        return int(texto)
    except (TypeError, ValueError):
        raise argparse.ArgumentTypeError(
            f"{texto!r}: informe um número inteiro ou X") from None


@dataclasses.dataclass(frozen=True)
class Declaracao:
    """Regra de uma opção: nome exibido, forma de consumo, ajuda base e se grava."""

    nome: str
    metavar: object = None
    nargs: object = None
    tipo: object = None
    acao: str = "store"
    obrigatoria: bool = False
    padrao: object = NAO_DECLARADO
    escolhas: tuple = ()
    ajuda: str = ""
    grava: bool = False

    @property
    def assinatura(self):
        """O que tem de ser idêntico em todo uso da opção (a ajuda pode variar por comando)."""
        return (self.metavar, self.nargs, self.tipo, self.acao, self.padrao, self.escolhas,
                self.grava)


# Registro único: chave de uso → declaração. Uma opção tem uma declaração só, salvo as formas
# declaradas em `FORMAS_POR_NOME` (a aridade acompanha o contexto do comando, como `--retorno`
# por consulta na sondagem e sozinho na importação); a conferência de construção cobra que
# toda forma usada esteja declarada para o nome.
DECLARACOES = {
    "copia": Declaracao(
        "--copia", acao="store_true",
        ajuda="lê o instantâneo da fonte externa que o comando usa, sem acesso à rede; a "
              "chave do `config.toml` do instantâneo está na ajuda do comando"),
    "gravar": Declaracao(
        "--gravar", acao="store_true", grava=True,
        ajuda="grava o resultado; sem ela, nada é gravado"),
    "json": Declaracao("--json", acao="store_true", ajuda="emite a saída em JSON"),
    "rebaixar": Declaracao(
        "--rebaixar", acao="store_true",
        ajuda="baixa de novo as cópias de execução que o comando usa"),
    "detalhado": Declaracao("--detalhado", acao="store_true", ajuda=""),
    "verbose": Declaracao(
        "--verbose", acao="store_true",
        ajuda="acrescenta à saída as medidas, os itens aprovados, as tabelas de conferência e "
              "os caminhos de fonte; no autoteste, lista as falhas, os casos não executados "
              "e o resumo por grupo, com a contagem de cada um"),
    "mapa": Declaracao("--mapa", acao="store_true", ajuda=""),
    "etapas": Declaracao("--etapas", acao="store_true", ajuda=""),
    "fluxo": Declaracao("--fluxo", acao="store_true", ajuda=""),
    "resumo": Declaracao("--resumo", acao="store_true", ajuda=""),
    "falhas": Declaracao("--falhas", acao="store_true", ajuda=""),
    "listar": Declaracao("--listar", acao="store_true", ajuda=""),
    "substituir": Declaracao("--substituir", acao="store_true", ajuda=""),
    "conferido": Declaracao("--conferido", acao="store_true", ajuda=""),
    "sem-filtro": Declaracao("--sem-filtro", acao="store_true", ajuda=""),
    "sem_consulta": Declaracao(
        "--sem-consulta", acao="store_true",
        ajuda="lista as células pendentes de idioma sem consultar os instrumentos; cada uma "
              "continua pendente, com a remissão a `termos sugerir`"),
    "secao": Declaracao("--secao", metavar="ID", ajuda=""),
    "grupo": Declaracao("--grupo", metavar="CHAVE", ajuda=""),
    "tempo": Declaracao("--tempo", acao="store_true", ajuda=""),
    "base": Declaracao("--base", metavar="BASE", ajuda=""),
    "expressao": Declaracao("--expressao", metavar="EXPRESSAO", ajuda=""),
    "arquivo": Declaracao("--arquivo", metavar="ARQUIVO", ajuda=""),
    "componente": Declaracao("--componente", metavar="COMPONENTE", ajuda=""),
    "faceta": Declaracao("--faceta", metavar="FACETA", ajuda=""),
    "idioma": Declaracao("--idioma", metavar="IDIOMA", ajuda=""),
    "termo": Declaracao("--termo", metavar="TERMO", nargs="+", ajuda=""),
    "termo_faceta": Declaracao(
        "--termo", metavar=("FCTn", "TERMO"), nargs=2, acao="append", padrao=[], ajuda=""),
    "retorno": Declaracao("--retorno", metavar="RETORNO", tipo=int, padrao=None, ajuda=""),
    "retorno_consulta": Declaracao(
        "--retorno", metavar=("CONSULTA", "RETORNO"), nargs=2, tipo=int, acao="append",
        padrao=[], ajuda=""),
    "retorno_nivel": Declaracao(
        "--retorno", metavar=("NIVEL", "RETORNO"), nargs=2, tipo=_nivel_ou_x, acao="append",
        padrao=[], ajuda=""),
    "leitura": Declaracao("--leitura", metavar="LEITURA", tipo=int, ajuda=""),
    "sondagem": Declaracao("--sondagem", metavar=f"{I_SD.prefixo}n", ajuda=""),
    "folha": Declaracao("--folha", metavar=f"{I_SD.prefixo}n", nargs="*", padrao=None,
                        ajuda=""),
    "lote": Declaracao("--lote", metavar="MANIFESTO", ajuda=""),
    "data-hora": Declaracao("--data-hora", metavar="DATA_HORA", ajuda=""),
    "texto": Declaracao("--texto", metavar="TEXTO", ajuda=""),
    "filtro": Declaracao("--filtro", metavar="CAMPO=VALOR", acao="append", padrao=[], ajuda=""),
    "justificar": Declaracao("--justificar", metavar="TEXTO", padrao="", ajuda=""),
    "execucao": Declaracao("--execucao", metavar="ID", ajuda=""),
    "colecao": Declaracao("--colecao", metavar="CHAVE", ajuda=""),
    "item": Declaracao("--item", metavar="CHAVE", ajuda=""),
    "biblioteca": Declaracao("--biblioteca", metavar="BIBLIOTECA", ajuda=""),
    "campos": Declaracao("--campos", metavar="CAMPOS", ajuda=""),
    "mensagem": Declaracao(
        "--mensagem", metavar=("CONSULTA", "TEXTO"), nargs=2, acao="append", padrao=[], ajuda=""),
    "submetido": Declaracao(
        "--submetido", metavar=("CONSULTA", "TEXTO"), nargs=2, acao="append", padrao=[], ajuda=""),
    "exportacao": Declaracao("--exportacao", metavar="ARQUIVO", padrao=None, ajuda=""),
    "exportacao_nivel": Declaracao(
        "--exportacao", metavar=("NIVEL", "ARQUIVO"), nargs=2, acao="append", padrao=[], ajuda=""),
    "observacao": Declaracao("--observacao", metavar="TEXTO", padrao=None, ajuda=""),
    "de-validacao": Declaracao("--de-validacao", metavar="ARQUIVO", obrigatoria=True, ajuda=""),
    "de-flexoes": Declaracao("--de-flexoes", metavar="ARQUIVO", obrigatoria=True, ajuda=""),
    # Atributos: opção sem valor que escolhe outro objeto dentro do componente.
    "configuracao": Declaracao("--configuracao", acao="store_true", ajuda=""),
    "gramatica": Declaracao("--gramatica", acao="store_true", ajuda=""),
    "pendencias": Declaracao("--pendencias", acao="store_true", ajuda=""),
    "dependencias": Declaracao("--dependencias", acao="store_true", ajuda=""),
    "catalogo": Declaracao("--catalogo", acao="store_true", ajuda=""),
    "plano": Declaracao("--plano", acao="store_true", ajuda=""),
    "autoteste": Declaracao("--autoteste", acao="store_true", ajuda=""),
    "tudo": Declaracao("--tudo", acao="store_true", ajuda=""),
    "sem_autoteste": Declaracao(
        "--sem-autoteste", acao="store_true",
        ajuda="com `--tudo`, pula a linha `projeto validar --autoteste`; sem reprovação, "
              "termina PARCIAL"),
    "versao": Declaracao("--versao", acao="store_true", ajuda=""),
    "recuperacao": Declaracao("--recuperacao", acao="store_true", ajuda=""),
    "fidelidade": Declaracao("--fidelidade", acao="store_true", ajuda=""),
    "sensibilidade": Declaracao("--sensibilidade", acao="store_true", ajuda=""),
    "termos_atributo": Declaracao("--termos", acao="store_true", ajuda=""),
    "expressoes_atributo": Declaracao("--expressoes", acao="store_true", ajuda=""),
    "criterios": Declaracao("--criterios", acao="store_true", ajuda=""),
    "fontes": Declaracao("--fontes", acao="store_true", ajuda=""),
    "questoes": Declaracao("--questoes", acao="store_true", ajuda=""),
    "sementes_atributo": Declaracao("--sementes", acao="store_true", ajuda=""),
}

# Formas declaradas de uma mesma opção: a aridade e o placeholder acompanham o contexto do
# comando (uma ou várias consultas, uma ou várias facetas), mas o nome e o significado são
# um só. As chaves listadas são as da família declarada.
FORMAS_POR_NOME = {
    "--retorno": ("retorno", "retorno_consulta", "retorno_nivel"),
    "--exportacao": ("exportacao", "exportacao_nivel"),
    "--termo": ("termo", "termo_faceta"),
}

# Chaves de `DECLARACOES` que podem aparecer mais de uma vez na tabela, como forma declarada.
# As demais aparecem uma vez só; a conferência de construção reprova a repetição.
FORMAS_DECLARADAS = frozenset(k for chaves in FORMAS_POR_NOME.values() for k in chaves)

# Dívida declarada: nomes que a tabela ainda declara com mais de uma forma sem
# `FORMAS_POR_NOME`. Vazia, toda divergência nova reprova.
DIVERGENCIAS_CONHECIDAS = frozenset()

# Dívida declarada: comandos que gravam em fonte do projeto ou no Zotero sem `--gravar`.
# Enquanto estiverem aqui, a conferência de construção os aprova; o comando que sai da lista
# passa a reprovar.
ESCRITA_SEM_GRAVAR = frozenset()



@dataclasses.dataclass(frozen=True)
class Opcao:
    """Uso de uma opção num comando: a declaração citada e o que só a apresentação muda."""

    declaracao: Declaracao
    chave: str = ""
    ajuda: str | None = None
    obrigatoria: bool | None = None
    padrao: object = NAO_DECLARADO
    atributo: bool = False

    @property
    def nome(self):
        return self.declaracao.nome


def op(chave, ajuda=None, obrigatoria=None, padrao=NAO_DECLARADO, atributo=False):
    """O uso da opção `chave` do registro, com a ajuda (ou a obrigatoriedade) deste comando."""
    return Opcao(DECLARACOES[chave], chave=chave, ajuda=ajuda, obrigatoria=obrigatoria,
                 padrao=padrao, atributo=atributo)


@dataclasses.dataclass(frozen=True)
class Posicional:
    nome: str
    metavar: str
    ajuda: str
    nargs: object = None
    tipo: object = None
    padrao: object = NAO_DECLARADO


@dataclasses.dataclass(frozen=True)
class Comando:
    componente: str
    verbo: str
    ajuda: str
    modulo: str
    funcao: str
    contexto: bool = True
    posicionais: tuple = ()
    opcoes: tuple = ()
    exclusivos: tuple = ()
    grava: bool = False
    regenera: bool = False
    requer_atributo: bool = False
    # Opções cujo uso depende do atributo (ou da ausência dele): chave → conjunto de
    # atributos em que é aceita, com None para "sem atributo". Opção ausente daqui é comum a
    # todos os atributos do comando.
    restritas: tuple = ()
    # Despacho por atributo escolhido: `(chave, modulo, funcao, contexto)`; vazio vale o
    # `modulo`/`funcao`/`contexto` do comando. Só o atributo escolhido decide o destino.
    despacho: tuple = ()

    @property
    def caminho(self):
        return f"{self.componente} {self.verbo}"



@dataclasses.dataclass(frozen=True)
class Componente:
    nome: str
    ajuda: str
    entidade: str


COMPONENTES = {
    "projeto": Componente(
        "projeto", "visão geral e dossiê de consistência do projeto, e a infraestrutura dele: "
        "configuração, gramática, grafo de dependências, pendências, catálogo e autoteste",
        entidade="projeto"),
    "protocolo": Componente(
        "protocolo", "protocolo consolidado legível, gerado dos arquivos de `[protocolo]` e "
        "do modelo de `[gestao] modelo_protocolo`, e a sua conferência", entidade="protocolo"),
    "termos": Componente(
        "termos", "controle terminológico: consistência do quadro, padronização, busca "
        "nos instrumentos, registro por termo, versão de termo e cobertura lexical", entidade="protocolo"),
    "expressoes": Componente(
        "expressoes", "strings de busca por faceta geradas do quadro e contagens das "
        "expressões derivadas das execuções", entidade="protocolo"),
    "sementes": Componente(
        "sementes", "dados das sementes: o arquivo de sementes sincronizado com a coleção do "
        "Zotero (alinhamento, cópia, metadados e complemento)", entidade="protocolo"),
    "buscas": Componente(
        "buscas", "operação da busca na base: pasta da base, procedimento, sondagem, "
        "importação da exportação, reobtenção do cache, versões das execuções e conferência",
        entidade="execucao"),
    "indicadores": Componente(
        "indicadores", lambda: f"indicadores de qualidade da busca: recuperação das sementes, "
        "fidelidade, perda da " + _perda_da_restricao() + " e relatório que os reúne",
        entidade="execucao"),
    "corpus": Componente(
        "corpus", "corpus de registros das execuções: deduplicação, complemento dos campos "
        "vazios, derivação com facetas, expressões, marca de duplicata e ordem, filtragem, "
        "contagens do fluxograma PRISMA e conferência", entidade="execucao"),
}


def _perda_da_restricao():
    from .dominio import comum as C                                  # noqa: PLC0415
    return C.PERDA_DA_RESTRICAO


# Hierarquia revisão → entidade → componente. A raiz da
# revisão é `projeto`; depois vêm as entidades versionadas. A seção da ajuda do topo é a
# entidade do componente, na ordem desta tupla.
ENTIDADES = (("projeto", "Projeto"), ("protocolo", "Protocolo"),
             ("execucao", "Execução"))


def secoes(componentes=COMPONENTES):
    """[(título da entidade, componentes)] da ajuda do topo, na ordem da hierarquia."""
    saida = []
    for entidade, titulo in ENTIDADES:
        nomes = tuple(n for n, c in componentes.items() if c.entidade == entidade)
        if nomes:
            saida.append((titulo, nomes))
    return tuple(saida)


def texto_secoes(componentes=COMPONENTES):
    """Texto das seções da ajuda do topo."""
    linhas = ["Componentes por seção (`python3 -m rsl <componente> -h` lista as ações):"]
    linhas += [f"  {titulo}: {', '.join(comps)}" for titulo, comps in secoes(componentes)]
    return "\n".join(linhas) + "\n\n"


COMANDOS = (
    Comando("projeto", "mostrar",
            "imprime numa só execução o estado do projeto: etapa "
            "inferida com a evidência, artefatos, execuções, métricas, pendências e próximo "
            "passo; sem atributo, mostra o panorama e não grava arquivo, e lê as sementes do "
            "Zotero vivo, ou do instantâneo com --copia; no modo cache, usa o instantâneo e o "
            "confere com o Zotero; sem resposta, usa-o e o relata não verificado "
            "(chave `[temporarios] zotero`)",
            "avaliacao.comandos", "cmd_mostrar",
            opcoes=(
                op("mapa", "mostra o encadeamento fonte → saída do grafo, com o estado de "
                   "cada componente; sem a rubrica, o mapa mínimo não inventa arestas"),
                op("etapas", "mostra os módulos e as etapas com a evidência de cada uma"),
                op("fluxo", "mostra as contagens disponíveis do fluxo de identificação e "
                   "triagem, marcando o que não é registrado neste repositório"),
                op("resumo", "mostra as seções da visão geral com os artefatos agrupados por "
                   "chave e estado, numa linha por grupo; o artefato ausente que não é saída "
                   "regenerável sai um por um"),
                op("falhas", "mostra só o que exige ação: artefato ausente que não é saída "
                   "regenerável, métrica defasada, conferência reprovada, pendências e próximo "
                   "passo"),
                op("json", "emite a saída em JSON"),
                op("configuracao", atributo=True,
                   ajuda="mostra o que foi lido e os parâmetros em uso, com a origem"),
                op("gramatica", atributo=True,
                   ajuda="mostra o contrato de forma que o leitor exige dos documentos"),
                op("pendencias", atributo=True,
                   ajuda="relata as pendências dos artefatos, sem escrever"),
                op("dependencias", atributo=True,
                   ajuda="imprime o fecho transitivo dos dependentes do `--componente`, em "
                         "ordem topológica, com o tipo de cada aresta e a ação exigida"),
                op("componente", f"id do componente no grafo (ex.: {I_CT.prefixo}n, "
                   f"{I_STR.prefixo}n, ENG), com --dependencias"),
            ),
            exclusivos=(("mapa", "etapas", "fluxo", "resumo", "falhas", "configuracao",
                         "gramatica", "pendencias", "dependencias"),),
            restritas=(("componente", frozenset({"dependencias"})),)),
    Comando("projeto", "avaliar",
            "imprime o dossiê de consistência pela rubrica, com "
            "índice, cobertura, achados propostos e o que não foi medido; sem --gravar, não "
            "grava arquivo. Com --gravar, grava em `[relato] avaliacao` o retrato datado do "
            "dossiê detalhado, de forma atômica, e devolve o código do dossiê",
            "avaliacao.comandos", "cmd_avaliar",
            opcoes=(
                op("detalhado", "acrescenta critério, estado, evidência, métricas e impacto por "
                   "seção"),
                op("json", "emite o dossiê em JSON"),
                op("secao", "restringe a exibição a uma seção; o índice global não muda"),
                op("gravar", "grava o retrato datado em `[relato] avaliacao`, de forma atômica; "
                   "exclusivo com --json e --secao e recusado com a rubrica reprovada"),
            ),
            grava=True),
    Comando("projeto", "validar",
            "confere a infraestrutura do projeto: com --configuracao, a correspondência "
            "entre o `config.toml` e os arquivos; com --dependencias, a semântica da rubrica e "
            "do grafo; com --autoteste, injeta defeitos em cópias e exige que cada conferência "
            "os reprove com o código esperado; com --tudo, executa em sequência as citações "
            "do guia marcadas `conferência` ou `leitura` e relata o resultado orientado ao "
            "conserto",
            "avaliacao.comandos", "cmd_validar",
            opcoes=(
                op("json", "emite a saída em JSON"),
                op("configuracao", atributo=True,
                   ajuda="correspondência entre o `config.toml` e os arquivos versionados: "
                         "chave com arquivo ausente, caminho literal, pasta de entidade fechada, "
                         "pasta das bases e limiar da recuperação das sementes"),
                op("dependencias", atributo=True,
                   ajuda="estado de cada aresta do grafo e semântica da rubrica"),
                op("autoteste", atributo=True,
                   ajuda="injeta defeitos em cópias e exige que cada conferência os reprove "
                         "com o código esperado; por padrão, traz uma linha por grupo, com o "
                         "resultado, as falhas sob o grupo e a conclusão"),
                op("tudo", atributo=True,
                   ajuda="executa, uma por vez e na ordem do guia, as citações das linhas "
                         "marcadas `conferência` ou `leitura` na coluna `Na validação "
                         "agregada`, sem gravar arquivo; com --copia e --json, repassa-os às "
                         "citações que os aceitam; termina com o código mais grave"),
                op("sem_autoteste", "com --tudo, pula a linha `projeto validar --autoteste`; "
                   "sem reprovação, termina PARCIAL"),
                op("detalhado", "com --autoteste, implica --verbose e lista também cada caso "
                   "aprovado"),
                op("grupo", "com --autoteste, executa só os grupos da chave de área CHAVE; "
                   "sem falha, termina PARCIAL informando quantos grupos ficaram fora; chave "
                   "inexistente termina USO"),
                op("tempo", "com --autoteste, relata o tempo de cada grupo e o total"),
            ),
            exclusivos=(("configuracao", "dependencias", "autoteste", "tudo"),),
            requer_atributo=True,
            restritas=(("detalhado", frozenset({"autoteste"})),
                       ("grupo", frozenset({"autoteste"})),
                       ("tempo", frozenset({"autoteste"})),
                       ("sem_autoteste", frozenset({"tudo"})))),
    Comando("projeto", "gerar",
            "gera uma saída derivada do projeto: com --catalogo, deriva do guia de "
            "procedimentos o catálogo de skills e comandos por passo, imprime-o e confere as "
            "citações, a cobertura, a contagem de passos e o arquivo gerado do catálogo; com "
            "--plano, monta o plano legível dos arquivos de `[gestao.plano]` e do modelo de "
            "`[gestao] modelo_plano`; sem --gravar, mostra a diferença e nada é gravado",
            "catalogo", "cmd_gerar", contexto=False,
            opcoes=(
                op("catalogo", atributo=True, ajuda="gera o catálogo de skills e comandos por "
                   "passo do guia de procedimentos"),
                op("plano", atributo=True, ajuda="gera o plano legível dos arquivos de "
                   "`[gestao.plano]` e do modelo de `[gestao] modelo_plano`"),
                op("gravar", "grava o arquivo gerado, de forma atômica (o do catálogo ou o "
                   "de `[relato] plano`); recusado se alguma conferência reprovar"),
                op("json", "emite o catálogo e os problemas em JSON"),
            ),
            exclusivos=(("catalogo", "plano"),),
            requer_atributo=True, grava=True, regenera=True,
            restritas=(("json", frozenset({"catalogo"})),),
            despacho=(("plano", "plano_legivel", "cmd_gerar", True),)),
    Comando("projeto", "atualizar",
            "lista, em ordem topológica, as arestas de "
            "construção com ação `regenerar` que `projeto validar --dependencias` relata "
            "defasadas, com o comando declarado de cada uma ou `regenerar à mão`; sem "
            "--gravar, nada é gravado. Com --gravar, executa na ordem o comando de cada aresta "
            "com --gravar e a confere de novo, parando no primeiro comando que falha, na "
            "primeira aresta que continua defasada ou na primeira sem comando. Só as ações "
            "`regenerar` com comando declarado são executadas: `remedir` e `revisar` ficam "
            "listadas como pendentes",
            "avaliacao.comandos", "cmd_atualizar",
            opcoes=(op("gravar", "executa os comandos de regeneração; sem ela, nada é gravado"),),
            grava=True),
    Comando("protocolo", "validar",
            "confere o protocolo de busca: sem atributo, todas as conferências do protocolo e "
            "o relatório descritivo; com `--termos`, `--expressoes`, `--criterios`, `--fontes`, "
            "`--questoes` ou `--sementes`, só as do componente",
            "coerencia", "cmd_validar_protocolo",
            opcoes=(
                op("json", "emite os problemas e os relatos em JSON"),
                op("termos_atributo", atributo=True,
                   ajuda="consultas e consistência do quadro terminológico, com os relatos da "
                         "classificação"),
                op("expressoes_atributo", atributo=True,
                   ajuda="termos da STR, forma da STR, atribuição, âncoras e relações entre "
                         "expressões"),
                op("criterios", atributo=True,
                   ajuda="critério sem justificativa e dimensão não declarada"),
                op("fontes", atributo=True, ajuda="ordem de execução contra a numeração das bases"),
                op("questoes", atributo=True, ajuda="questão geral vazia"),
                op("sementes_atributo", atributo=True,
                   ajuda="título ilegível e referência curta contra o item do Zotero"),
            ),
            exclusivos=(("termos_atributo", "expressoes_atributo", "criterios", "fontes",
                         "questoes", "sementes_atributo"),)),
    Comando("protocolo", "gerar",
            "monta o protocolo consolidado legível (`[relato] protocolo`) "
            "dos arquivos de `[protocolo]` e do modelo de `[gestao] modelo_protocolo`, "
            "na ordem dos marcadores do modelo, e exibe a "
            "diferença para o gravado; sem --gravar, nada é gravado. O gerado é saída: "
            "editam-se os arquivos de `[protocolo]` e o modelo, nunca o gerado", "protocolo_legivel",
            "cmd_gerar",
            opcoes=(op("gravar", "substitui o protocolo legível inteiro, de forma atômica, "
                       "depois de reler os arquivos; recusado se um arquivo mudou durante a "
                       "execução"),),
            grava=True),
    Comando("termos", "validar",
            "etapa 1 do controle terminológico: consistência do quadro "
            "e do registro, padronização da forma (a forma base e a caixa baixa) e completude "
            "de idiomas (célula vazia de idioma que não é o nativo, numa linha com termo na "
            "língua nativa, é pendência até ter a versão ou o marcador sem equivalente). "
            "Consulta os instrumentos só para as células pendentes de idioma, a partir dos "
            "termos nativos da linha, e imprime os candidatos no idioma da célula. A listagem "
            "das pendências é por bloco de verificação (consistência do quadro, sincronia do "
            "registro, validação nos instrumentos), QT e termo, cada ocorrência com a "
            "sugestão (o que reprova, inclusive a duplicata da mesma forma no QT, a "
            "dessincronia do registro, a célula pendente de idioma, o aceite a dar, o termo "
            "aguardando consulta e a ação sobre o quadro; o plural é derivado por base); "
            "depois dos blocos, a seção das STRs relata, por faceta, a diferença entre a STR "
            "do protocolo e a gerada do quadro, sem reprovar (o detalhe é de `expressoes "
            "gerar`); e a seção do relato da classificação, sempre presente, traz as mesmas "
            "divergências de `protocolo validar --termos` (o termo aceito sem recomendação "
            "não é relatado), sem reprovar, com a orientação ao fim. Com --sem-consulta, não "
            "consulta os instrumentos: cada célula pendente de idioma continua pendente, sem "
            "candidatos, com a indicação de que os instrumentos não foram consultados e a "
            "remissão a `termos sugerir`; não se combina com --gravar nem com --versao. Com "
            "--versao, confere candidatos a versão de um termo nativo nos instrumentos "
            "Automático da faceta no idioma, sem gravar. Sem --gravar, nada é gravado e "
            "nenhum arquivo é alterado",
            "termos.validacao", "cmd_validar",
            opcoes=(
                op("json", "emite a saída em JSON"),
                op("gravar", "sincroniza o registro com o quadro (inclui o termo novo, aguardando "
                   "consulta, e retira a tabela sem termo no quadro), adota o termo "
                   "recomendado com `aceite_ReT = true`, inclui na célula pendente o "
                   "candidato mais próximo que não recrie duplicata, retira as duplicatas "
                   "do quadro, aplica ao protocolo a substituição pelo termo adotado (em "
                   "caixa baixa) e a mudança para a linha esperada, regenera as STRs "
                   "divergentes mesmo sem ação sobre o quadro e lista as pendências ao fim"),
                op("listar", "só lista as pendências, sem gravar (o mesmo que sem opção)"),
                op("sem_consulta", "lista as células pendentes de idioma sem consultar os "
                   "instrumentos; cada uma continua pendente, com a remissão a `termos "
                   "sugerir`; não se combina com `--gravar` nem com `--versao`"),
                op("versao", atributo=True,
                   ajuda="confere candidatos a versão de um termo nativo nos instrumentos "
                         "Automático da faceta no idioma; nada é gravado (nem o registro nem "
                         "o protocolo) e não depende da etapa 1"),
                op("faceta", f"faceta da tabela de facetas (ex.: {I_FCT.prefixo}n), "
                   "com --versao"),
                op("idioma", "idioma do cabeçalho do quadro, diferente do nativo (ex.: en), "
                   "com --versao"),
                op("termo", "candidato a versão; um ou mais, com --versao"),
            ),
            grava=True,
            restritas=(("gravar", frozenset({None})), ("listar", frozenset({None})),
                       ("sem_consulta", frozenset({None})),
                       ("faceta", frozenset({"versao"})), ("idioma", frozenset({"versao"})),
                       ("termo", frozenset({"versao"})))),
    Comando("termos", "padronizar",
            "aplica ao quadro as propostas de padronização com "
            "resposta única: retira o termo repetido na célula e a duplicata pela precedência "
            "e troca o termo pela forma base (o singular) e pela caixa baixa, preservando "
            "sigla e palavra com maiúscula interna. Não aplica a troca do termo com "
            "`recusa_padronizacao` nem a que resultaria em forma já constante do mesmo QT e "
            "idioma (a listagem diz que fica a decidir à mão); hífen, forma igual entre "
            "idiomas, célula pendente de idioma e atribuição única não são aplicados. Sem "
            "--gravar, imprime as trocas e retiradas que faria e não altera arquivo. Com "
            "--gravar, edita o quadro, regenera as STRs divergentes e sincroniza o registro "
            "(a troca só de caixa conserva a tabela; a de número põe a forma base aguardando "
            "consulta), sem adotar termo, gravar aceite nem consultar instrumento; termina "
            "com a listagem de `termos validar`. Nenhuma requisição é feita",
            "termos.validacao", "cmd_padronizar",
            opcoes=(op("gravar", "edita o quadro, regenera as STRs divergentes e sincroniza o "
                       "registro; sem ela, nada é gravado e nenhuma requisição é feita"),),
            grava=True),
    Comando("termos", "buscar",
            "etapa 2 do controle terminológico: busca de descritor e "
            "sinônimo nos instrumentos Automático (na ordem da tabela, parando no primeiro "
            "descritor) e termos em outros idiomas, inclusive sinônimos do termo livre da "
            "língua nativa. Com --gravar, a ocorrência do Bloco 1.1 da listagem de `termos "
            "validar` (consistência do quadro) ou do Bloco 2 (dessincronia do registro) trava "
            "toda a busca: termina com REPROVADO sem requisição e sem gravar, nomeando cada "
            "uma com o comando que a corrige. A dos Blocos 1.2 (célula vazia de idioma que não "
            "é o nativo, numa linha com termo na língua nativa), 1.3 (singular e plural) e 1.4 "
            "(caixa, hífen, forma entre idiomas) pula só os termos dela (na célula, os termos "
            "nativos da linha), que ficam aguardando consulta e são nomeados; os demais são "
            "consultados. Sem opção, imprime o plano do --gravar (o que trava, os termos que "
            "seriam consultados, com os instrumentos, e os pulados), sem rede, sem gravar e sem "
            "a listagem de `termos validar`; com --gravar, grava só o registro. Termo já "
            "consultado fica congelado; o registro não guarda o endereço "
            "consultado nem os instrumentos planejados na consulta, de modo que a mudança de "
            "Caminho e o acréscimo de instrumento a uma faceta não reabrem termo (para "
            "reconsultar, apagar os campos do script da tabela). Incluir e retirar termo "
            "continuam com o pesquisador. A sugestão para célula pendente é de "
            "`termos sugerir`, e a conferência de uma versão, de `termos validar --versao`",
            "termos.validacao", "cmd_buscar",
            opcoes=(op("gravar", "consulta os termos aguardando consulta, uma requisição por vez, e "
                       "grava o registro; não edita o protocolo nem imprime a listagem (para "
                       "elas, `termos validar` e `termos validar --gravar`)"),),
            grava=True),
    Comando("termos", "sugerir",
            "para cada célula pendente de idioma, consulta os instrumentos "
            "a partir dos termos nativos da linha e imprime os candidatos no idioma da célula, "
            "uma requisição por vez; nada é gravado (nem o registro nem o protocolo) e não "
            "depende da etapa 1", "termos.validacao", "cmd_sugerir"),
    Comando("termos", "ensaiar",
            lambda: "cobertura lexical (dry run) das sementes: "
            "imprime os termos de cada faceta no título, nas palavras-chave e no resumo de "
            "cada semente, com o campo onde apareceram, e as composições das facetas "
            "âncora, da geral e da restrição às complementares; as da geral e da restrição "
            "aplicam a exclusão declarada em `[excluidos]`; é dry run, não a recuperação das "
            "sementes de `indicadores medir --recuperacao`, a única que se compara ao limiar; "
            "não grava arquivo",
            "sementes", "cmd_ensaiar"),
    Comando("expressoes", "gerar",
            "calcula cada STR a partir do quadro terminológico e "
            "exibe a diferença para a tabela do protocolo; sem --gravar, nada é gravado",
            "geracao", "cmd_gerar",
            opcoes=(op("gravar", "substitui só as células de string da tabela do protocolo, de "
                       "forma atômica; recusado se o quadro tiver termo em duas facetas"),),
            grava=True, regenera=True),
    Comando("expressoes", "contar",
            "grava as contagens das expressões não executadas "
            "(`contagens_busca.csv`, em `[saidas] contagens`); os registros são de "
            "`corpus derivar` e a ordem de filtragem é de `corpus filtrar`",
            "busca.derivacao", "cmd_derivar",
            opcoes=(op("rebaixar"),)),
    Comando("sementes", "sincronizar",
            "o arquivo de sementes comanda a coleção de "
            "sementes do Zotero: compara os dois e imprime o plano por semente e por item — "
            "acrescentar à coleção o item da biblioteca com o DOI, criar o item pelo registro "
            "do DOI (Crossref ou, na falta, OpenAlex), retirar da coleção (nunca da "
            "biblioteca) o item fora do arquivo, ou pendência. Sem --gravar, nada é gravado "
            "no Zotero nem na cópia, e nenhuma etapa encadeada roda. Com --gravar, alinha a "
            "coleção e encadeia, em ordem e parando na primeira falha: cópia da coleção em "
            "[temporarios] zotero → metadados pela OpenAlex → complemento do resumo pelo Crossref "
            "→ complemento do Zotero (resumo onde está vazio e palavras-chave como etiquetas "
            "automáticas novas, só no item sem nenhuma etiqueta)",
            "sincronizacao_sementes", "cmd_sincronizar",
            opcoes=(
                op("gravar", "guarda o ponto de restauração, grava item a item (acrescentar → "
                   "criar → retirar), com controle de versão, e roda as etapas encadeadas; "
                   "conflito, limite ou pedido de espera interrompem sem nova tentativa"),
                op("arquivo", "arquivo de sementes desta execução, no lugar do de [protocolo] "
                   "sementes, usado em todas as etapas encadeadas; dentro da raiz do projeto. "
                   "Outro arquivo que não o configurado gera um aviso: os demais comandos leem "
                   "o configurado e podem reprovar com DADOS"),
            ),
            grava=True),
    Comando("buscas", "iniciar",
            "cria a pasta de uma base já registrada no protocolo, com "
            "adaptador.toml, sondagens.toml e estrategia.toml, o derivável preenchido e os "
            "campos não deriváveis marcados PENDENTE; não cria o procedimento.md e não "
            "sobrescreve pasta existente; sem --gravar, lista os arquivos que seriam criados",
            "adaptadores", "cmd_iniciar",
            opcoes=(
                op("base", "sigla da tabela de bases do protocolo"),
                op("gravar", "cria a pasta e os arquivos; sem ela, nada é criado"),
            ),
            grava=True),
    Comando("buscas", "gerar",
            "gera o procedimento de busca da base do `--base` (sem ele, de "
            "todas as bases da tabela do protocolo) e exibe a diferença para o gravado, por "
            "seção, com as variantes do engine, as formas de número e a origem; sem "
            "--gravar, nada é gravado. O "
            "procedimento (`procedimento.md` da pasta da base, `[execucao] buscas`) é "
            "saída: editam-se adaptador.toml, sondagens.toml e estrategia.toml, nunca o "
            "procedimento", "adaptadores", "cmd_gerar",
            opcoes=(
                op("base", "sigla da base; sem ela, todas as bases"),
                op("gravar", "substitui o procedimento inteiro, de forma atômica, depois de reler "
                   "as fontes; recusado com leitura reprovada, flexão indecidível ou "
                   "fonte alterada durante a execução"),
            ),
            grava=True, regenera=True),
    Comando("buscas", "sondar",
            "sem --retorno, imprime o roteiro completo da sondagem "
            "do `--sondagem` na base do `--base`, com o resultado registrado vigente, e nada "
            "grava; com --retorno CONSULTA RETORNO, grava o resultado, com selo, no bloco de "
            "resultados do `sondagens.toml` da pasta da base (só o bloco; o roteiro fica "
            "intacto), substituindo o resultado anterior da mesma sondagem e com o texto de "
            "cada consulta como está no roteiro (a consulta por referência a uma expressão, "
            "já resolvida), e exibe a citação e a situação e o estado calculados dos elementos "
            "e capacidades da sondagem. O resultado registrado é a evidência da sondagem: "
            "não há arquivo de transcrição, e não há mudança a levar à fonte — regenerar o "
            "procedimento. Opção de registro sem --retorno sai com USO. Quando toda leitura "
            "não inconclusiva declara `relacao`, a leitura é calculada pelos retornos e "
            "--leitura é dispensado. Sem `--sondagem`, exige --folha (grava a folha de sessão "
            "em [saidas] folha_sondagens, sem tocar a pasta da base) ou --lote MANIFESTO "
            "(registra as sondagens preenchidas da folha, tudo ou nada, numa só gravação)",
            "sondagens", "cmd_executar",
            opcoes=(
                op("base", "sigla da tabela de bases"),
                op("sondagem", f"{I_SD.prefixo}n da sondagem no roteiro da base; sem ele, "
                   "--folha ou --lote"),
                op("retorno_consulta", "retorno RETORNO exibido pela consulta CONSULTA "
                   "submetida; uma vez por consulta declarada, com ele o comando registra"),
                op("leitura", "número da leitura observada (1, 2, …); dispensado quando a leitura é "
                   "calculada; diferente da calculada, só a inconclusiva, com --observacao"),
                op("conferido", "a conferência qualitativa (`conferir`) da leitura calculada foi "
                   "feita e se confirmou"),
                op("folha", "grava a folha de sessão das sondagens dadas ou, sem elas, das sem "
                   "resultado registrado, na ordem da §7, com o texto de cada consulta, o "
                   "`conferir` de cada leitura e os campos a preencher; não sobrescreve sem "
                   "--substituir"),
                op("substituir", "com --folha, sobrescreve a folha existente"),
                op("lote", "registra as sondagens preenchidas do manifesto ARQUIVO (a folha "
                   "preenchida) pelas regras do registro individual, numa só gravação do bloco; "
                   "uma recusa impede todas, e a saída as lista com o código mais grave; a "
                   "sondagem sem retorno é ignorada e listada"),
                op("data-hora", "data e hora da sondagem, ISO 8601; obrigatória no registro, sem "
                   "padrão: o registro costuma ser posterior à sondagem"),
                op("mensagem", "mensagem exibida pela interface na consulta CONSULTA (número da "
                   "consulta; ex.: \"No results matched your query.\"); repetível"),
                op("exportacao", "exportação ARQUIVO usada na sondagem, dentro de "
                   "[temporarios] pasta; o comando grava o nome, o SHA-256 e as contagens "
                   "calculadas dela"),
                op("submetido", "texto efetivamente submetido na consulta CONSULTA, quando difere do "
                   "declarado"),
                op("observacao", "observação livre"),
                op("gravar", "grava o resultado no bloco de resultados; sem ela, mostra o que "
                   "gravaria e nada é gravado"),
            ),
            grava=True),
    Comando("buscas", "importar",
            "importa a exportação de uma execução para a coleção da "
            "execução no Zotero, grava o cache e registra a execução; confere o retorno "
            "declarado contra o arquivo. Sem `--arquivo`, registra a execução de retorno zero "
            "(--retorno 0) com `registros_lidos` zero, sem coleção e sem cache; sem `--arquivo` "
            "e com retorno diferente de zero, a saída é USO. Com --lote MANIFESTO, importa "
            "as execuções declaradas no manifesto (TOML, uma [[execucoes]] por exportação, "
            "com base, expressao, retorno, data_hora e filtros obrigatórios, arquivo "
            "obrigatório salvo na entrada de retorno zero, em que é dispensado, e texto, "
            "justificar e sem_filtro opcionais; com sem_filtro = true, filtros fica vazio), "
            "uma por vez: confere todas antes de acessar o Zotero (uma recusa impede "
            "todas), pula a já registrada e para, sem nova tentativa, na primeira falha de "
            "fonte externa, listando as que faltam; repetir o manifesto retoma. O manifesto é "
            "resolvido a partir da raiz do projeto, como a folha de `buscas sondar`",
            "busca.execucao", "cmd_importar",
            opcoes=(
                op("base", "sigla da tabela de bases"),
                op("expressao", "identificador da expressão no protocolo"),
                op("arquivo", "exportação da consulta; dispensável só com --retorno 0, quando a "
                   "consulta não retornou registro"),
                op("lote", "manifesto TOML das execuções; exclui as opções da importação "
                   "individual"),
                op("retorno", "retorno que a base exibiu; obrigatório sem --lote, e zero dispensa "
                   "o --arquivo"),
                op("data-hora", "data e hora da consulta, ISO 8601; obrigatória, sem padrão"),
                op("texto", "texto completo submetido, quando difere do vigente na fonte da base"),
                op("filtro", "filtro aplicado (ano, idioma, tipo documental…), repetível; "
                   "exige --sem-filtro quando a execução não aplica nenhum"),
                op("sem-filtro", "declara a execução sem filtro aplicado; grava `filtros` vazio. "
                   "Exclui --filtro"),
                op("justificar", "motivo aceito para retorno declarado divergente do arquivo"),
                op("gravar", "importa e grava no Zotero e no registro; sem ela, mostra o que "
                   "seria gravado e nada muda"),
            ),
            grava=True),
    Comando("buscas", "obter",
            "recompõe o cache da execução a partir da coleção viva e "
            "dos itens que a deduplicação moveu, exigindo os `registros_lidos` do registro; "
            "a exportação é reobtida da coleção da execução e gravada no cache",
            "busca.execucao", "cmd_obter",
            opcoes=(
                op("base", "sigla da base"),
                op("expressao", "identificador da expressão no protocolo"),
                op("execucao", "id da execução, quando há mais de uma da expressão"),
            )),
    Comando("buscas", "versionar",
            "calcula a versão ativa por base e expressão e lista as "
            "execuções ativas, vencidas e expurgadas, com data e identificador, e as "
            "divergências entre o estado gravado e o calculado; sem --gravar, nada é gravado "
            "no registro nem no Zotero", "busca.execucao", "cmd_versoes",
            opcoes=(
                op("base", "sigla da tabela de bases; sem ela, todas"),
                op("expressao", "identificador da expressão no protocolo; sem ela, todas"),
                op("gravar", "grava `estado` de cada execução e move as coleções vencidas para "
                   "`obsoletas`; sem a opção, só mostra o plano"),
            ),
            grava=True),
    Comando("buscas", "expurgar",
            "planeja e, com --gravar, apaga os itens exclusivos e as "
            "coleções das execuções vencidas do escopo, preservando item compartilhado, de "
            "`duplicatas` e de sementes; sem --gravar, nada é apagado", "busca.execucao",
            "cmd_expurgar",
            opcoes=(
                op("base", "sigla da tabela de bases; sem ela, todas"),
                op("expressao", "identificador da expressão no protocolo; sem ela, todas"),
                op("gravar", "apaga os itens e as coleções e grava `estado` `expurgada`; sem a "
                   "opção, só mostra o plano"),
            ),
            grava=True),
    Comando("buscas", "validar",
            "confere a operação da busca: fonte ilegível e procedimento gravado contra a "
            "geração, pasta de cada base fechada, registro das execuções (campos, cache, "
            "coleção, versão, os lotes de uma consulta), citações de execução e de sondagem "
            "sem lastro, e os resultados registrados das sondagens; relata, sem reprovar, os "
            "subsumidos, o teto de "
            "caracteres, a cobertura por faceta, a sondagem sem elemento e a sondagem sem "
            "resultado registrado. Com `--base`, "
            "restringe à base; a conferência das bases segue a regra mais estrita",
            "coerencia", "cmd_validar_buscas",
            opcoes=(
                op("json", "emite os problemas e os relatos em JSON"),
                op("base", "sigla da base; sem ela, todas"),
            )),
    Comando("indicadores", "gerar",
            "calcula os indicadores de qualidade da busca "
            "(recuperação das sementes, calibração, sensibilidade, fração elegível, "
            "fidelidade, fração cega e integridade), com numerador, denominador, limiar e "
            "origem, imprime e grava o relatório regenerável em `[saidas] indicadores`; sem "
            "`--base`, cobre todas as bases da tabela e a união. Confere com o Zotero cada "
            "cópia de execução de que precisa antes de calcular, sem "
            "consultar a OpenAlex nem o Crossref; com --rebaixar, baixa de novo",
            "busca.indicadores", "cmd_indicadores",
            opcoes=(
                op("base", "sigla da base; sem ela, todas as bases e a união"),
                op("rebaixar"),
                op("json", "emite os registros dos indicadores em JSON no stdout; o relatório "
                   "Markdown continua sendo gravado em `[saidas] indicadores`"),
            )),
    Comando("indicadores", "medir",
            lambda: "mede um indicador de qualidade da busca: com --recuperacao, a recuperação das "
            "sementes do conjunto-semente, pelo título e pelo DOI, na execução mais recente de "
            "cada base; com --fidelidade, o conjunto derivado contra a execução direta; com "
            "--sensibilidade, a perda da " + _perda_da_restricao() + " para a geral. Exige "
            "exatamente um atributo",
            "busca.indicadores", "cmd_medir",
            opcoes=(
                op("rebaixar"),
                op("recuperacao", atributo=True,
                   ajuda=lambda: "mede a recuperação das sementes na execução mais recente "
                   "de cada base, com a geral contra o limiar do protocolo e a " +
                   _perda_da_restricao() + " à parte, informativa"),
                op("fidelidade", atributo=True,
                   ajuda="compara o conjunto derivado com a execução direta"),
                op("sensibilidade", atributo=True,
                   ajuda=lambda: "mede a perda da " + _perda_da_restricao() +
                   " para a geral e grava a amostra a classificar em `[execucao] "
                   "sensibilidade`"),
                op("base", "sigla da base; com --fidelidade e --sensibilidade"),
                op("expressao", "identificador da expressão no protocolo, com --fidelidade"),
                op("arquivo", "exportação da execução direta, com --fidelidade (padrão: a "
                   "registrada da expressão na base)"),
            ),
            exclusivos=(("recuperacao", "fidelidade", "sensibilidade"),),
            requer_atributo=True,
            restritas=(("base", frozenset({"fidelidade", "sensibilidade"})),
                       ("expressao", frozenset({"fidelidade"})),
                       ("arquivo", frozenset({"fidelidade"})))),
    Comando("indicadores", "diagnosticar",
            "explica a causa de um resultado medido: com --recuperacao, monta as consultas "
            "por nível com o DOI das sementes não recuperadas (sem --retorno, imprime o "
            "roteiro e não grava; com --retorno, --exportacao e --data-hora, confere, atribui "
            "a causa e grava as saídas); com --sensibilidade, analisa a perda da sensibilidade "
            "(facetas reconhecidas, termos candidatos e palavras-chave excluídas). Exige "
            "exatamente um atributo",
            "busca.indicadores", "cmd_diagnosticar",
            opcoes=(
                op("rebaixar"),
                op("recuperacao", atributo=True,
                   ajuda="anatomia da perda: monta as consultas por nível com o DOI das "
                         "sementes não recuperadas"),
                op("sensibilidade", atributo=True,
                   ajuda="facetas reconhecidas na amostra classificada, termos candidatos "
                         "(gravados em `[saidas] candidatos`) e palavras-chave excluídas"),
                op("base", "sigla da base"),
                op("retorno_nivel", "retorno RETORNO exibido pelo nível NIVEL submetido; um por "
                   "nível, com --recuperacao"),
                op("exportacao_nivel", "exportação do nível NIVEL, quando o retorno é maior que "
                   "zero, com --recuperacao"),
                op("data-hora", "data e hora da submissão, ISO 8601; obrigatória com resultado, "
                   "sem padrão"),
            ),
            exclusivos=(("recuperacao", "sensibilidade"),),
            requer_atributo=True,
            restritas=(("retorno_nivel", frozenset({"recuperacao"})),
                       ("exportacao_nivel", frozenset({"recuperacao"})),
                       ("data-hora", frozenset({"recuperacao"})))),
    Comando("indicadores", "simular",
            "simula a restrição ampliada pelos termos de --termo sobre os registros da perda e "
            "relata, para o conjunto e para cada termo, os elegíveis e não elegíveis da amostra "
            "recuperados e o acréscimo; exige ao menos um --termo e não grava arquivo",
            "busca.simulacao", "cmd_simular",
            opcoes=(
                op("rebaixar"),
                op("sensibilidade", atributo=True,
                   ajuda="simula a restrição ampliada pelos termos de --termo"),
                op("base", "sigla da base"),
                op("termo_faceta", "termo a acrescentar à faceta não âncora FCTn na simulação; "
                   "repetível e obrigatório"),
            ),
            exclusivos=(("sensibilidade",),),
            requer_atributo=True,
            restritas=(("base", frozenset({"sensibilidade"})),
                       ("termo_faceta", frozenset({"sensibilidade"})))),
    Comando("corpus", "deduplicar",
            "planeja a deduplicação por DOI ou título "
            "normalizado das coleções de execução; sem --gravar, nada é movido nem gravado",
            "busca.deduplicacao", "cmd_deduplicar",
            opcoes=(op("gravar", "move as duplicatas para a subcoleção `duplicatas` e grava as "
                       "contagens"),),
            grava=True),
    Comando("corpus", "complementar",
            "planeja e, com --gravar, preenche no item do "
            "Zotero o resumo, as palavras-chave e o idioma vazios, a partir da OpenAlex "
            "(resumo, palavras-chave e idioma) e do Crossref (resumo), consultando só o campo "
            "vazio de cada DOI e gravando com proveniência no `Extra`; sem --gravar, nada "
            "consulta nem grava", "busca.complemento", "cmd_complementar",
            opcoes=(
                op("base", "sigla da base; o alvo são as coleções das execuções válidas dela"),
                op("expressao", "restringe as execuções à expressão, com o alvo da base"),
                op("execucao", f"restringe a uma execução registrada da base "
                   f"(ex.: {I_EX.prefixo}n)"),
                op("colecao", "alvo: os itens de topo da coleção do Zotero"),
                op("item", "alvo: um único item do Zotero"),
                op("biblioteca", "biblioteca do alvo (padrão: a das buscas)"),
                op("campos", "campos a completar, separados por vírgula (padrão: [metadados] "
                   "campos): resumo, palavras_chave, idioma"),
                op("gravar", "consulta as fontes para os DOIs sem resultado e grava no Zotero, "
                   "com ponto de restauração e controle de versão"),
            ),
            grava=True),
    Comando("corpus", "derivar",
            "grava os registros (`registros.csv`, em `[saidas] "
            "registros`), com as facetas, as expressões, a marca `duplicata_de` da primeira "
            "passagem e a ordem; as contagens são de `expressoes contar` e a ordem de "
            "filtragem é de `corpus filtrar`", "busca.derivacao", "cmd_registros_derivar",
            opcoes=(op("rebaixar"),)),
    Comando("corpus", "filtrar",
            "grava a ordem de leitura da 1ª filtragem "
            "(`ordem_filtragem.csv`, em `[saidas] ordem_filtragem`); as contagens são de "
            "`expressoes contar` e os registros são de `corpus derivar`",
            "busca.derivacao", "cmd_filtragem_derivar",
            opcoes=(op("rebaixar"),)),
    Comando("corpus", "contar",
            "exibe os registros identificados por base e as duplicatas "
            "removidas (do registro das execuções ativas), os triados, os excluídos na "
            "triagem, os avaliados em texto completo, os excluídos no texto completo e os "
            "incluídos (das etapas mapeadas em `[execucao] mapeamento_zotero`); confere a "
            "inclusão de cada etapa na anterior e a triagem contra a identificação "
            "depurada, e sai REPROVADO sem corrigir nem gravar quando diverge; sem etapa "
            "mapeada, não acessa o Zotero. Com --copia, calcula as contagens do registro e "
            "do instantâneo gravado em `[execucao] instantaneo_prisma`, sem acessar o Zotero",
            "auditoria_corpus.contagem", "cmd_contar",
            opcoes=(
                op("json", "emite as contagens e a origem de cada uma em JSON no stdout"),
                op("gravar", "grava em `[execucao] instantaneo_prisma` a origem e as chaves "
                   "ordenadas de cada etapa mapeada, com a data e hora; com divergência, "
                   "nada é gravado"),
            ),
            grava=True),
    Comando("corpus", "validar",
            "confere o mapeamento das etapas e o instantâneo das chaves do corpus "
            "(`[execucao] mapeamento_zotero` e `[execucao] instantaneo_prisma`); os dois arquivos "
            "podem faltar",
            "dados", "cmd_validar_corpus",
            opcoes=(op("json", "emite os problemas em JSON"),)),
)


def com_verbose(comandos):
    """Acrescenta `--verbose` a todo comando que ainda não o declara (decisão 5 do design).

    O comando o recebe como opção comum, aceita com qualquer atributo e com a ajuda única do
    registro, e não depende de o declarar nas suas opções."""
    return tuple(
        c if any(o.chave == "verbose" for o in c.opcoes)
        else dataclasses.replace(c, opcoes=c.opcoes + (op("verbose"),))
        for c in comandos)


COMANDOS = com_verbose(COMANDOS)


# Subcomandos com contexto que NÃO aceitam `--copia`: `sementes sincronizar` lê o Zotero vivo
# por definição e é quem grava o instantâneo; o autoteste injeta o documento em memória.
SEM_COPIA = frozenset({("sementes", "sincronizar")})


def regeneracao(comandos=COMANDOS):
    """Os caminhos dos comandos marcados como regeneração segura de saída de geração."""
    return tuple(c.caminho for c in comandos if c.regenera)


def partes_de_comando(texto):
    """(caminho base, opções) de um comando escrito em arquivo.

    O caminho base são as duas primeiras palavras (`componente verbo`); as opções são os
    tokens seguintes que começam por `--`, sem o `=valor`. O valor solto de uma opção
    (`--base wos`) não é opção.
    """
    palavras = str(texto).split()
    base = " ".join(palavras[:2])
    opcoes = tuple(p.split("=", 1)[0] for p in palavras[2:] if p.startswith("--"))
    return base, opcoes


def opcoes_de(caminho):
    """As opções declaradas do comando de `caminho`; None se ele não está na tabela."""
    c = next((c for c in COMANDOS if c.caminho == caminho), None)
    return None if c is None else frozenset(o.nome for o in c.opcoes)


def executa(modulo, funcao, contexto=True, despacho=()):
    """Adia a importação do módulo do subcomando até ele ser executado. `despacho` escolhe,
    pelo atributo informado, `(modulo, funcao, contexto)` em vez do destino padrão."""
    def escolhe(a):
        for chave, mod, fn, ctx in despacho:
            if getattr(a, chave, False):
                return mod, fn, ctx
        return modulo, funcao, contexto

    def chama(ctx, a):
        mod, fn, _ = escolhe(a)
        alvo = importlib.import_module(f"rsl.{mod}")
        return getattr(alvo, fn)(ctx, a)
    chama.contexto = contexto
    chama.contexto_de = lambda a: escolhe(a)[2]
    return chama


def _argumentos(p, o):
    """kwargs de `add_argument` da opção `o`."""
    kw = {"help": _texto(o.ajuda if o.ajuda is not None else o.declaracao.ajuda)}
    if o.declaracao.acao != "store":
        kw["action"] = o.declaracao.acao
    if o.declaracao.tipo is not None:
        kw["type"] = o.declaracao.tipo
    if o.declaracao.nargs is not None:
        kw["nargs"] = o.declaracao.nargs
    if o.declaracao.metavar is not None:
        kw["metavar"] = o.declaracao.metavar
    obrigatoria = (o.declaracao.obrigatoria if o.obrigatoria is None else o.obrigatoria)
    if obrigatoria:
        kw["required"] = True
    padrao = (o.declaracao.padrao if o.padrao is NAO_DECLARADO else o.padrao)
    if padrao is not NAO_DECLARADO:
        kw["default"] = padrao
    if o.declaracao.escolhas:
        kw["choices"] = o.declaracao.escolhas
    return kw


def _destino(o):
    """O destino do argparse para a opção (o nome sem `--`, com `_`)."""
    return o.nome[2:].replace("-", "_")


def _informada(o, valor):
    """Se a opção `o` foi informada, distinguindo 0 e lista vazia do padrão."""
    if o.declaracao.acao == "store_true":
        return valor is True
    if isinstance(o.declaracao.padrao, list):
        return bool(valor)
    return valor is not None


def valida_atributos(a, comando=None):
    """Mensagem de USO quando o atributo ou a opção não correspondem à tabela; `None` se ok."""
    c = comando if comando is not None else getattr(a, "_comando", None)
    if c is None:
        return None
    escolhidos = [o for o in c.opcoes if o.atributo and getattr(a, _destino(o), False)]
    if c.requer_atributo and len(escolhidos) != 1:
        nomes = ", ".join(o.nome for o in c.opcoes if o.atributo)
        return f"`{c.caminho}` exige exatamente um atributo: {nomes}"
    escolhido = escolhidos[0].chave if escolhidos else None
    for chave, permitidos in c.restritas:
        o = next(o for o in c.opcoes if o.chave == chave)
        if not _informada(o, getattr(a, _destino(o), None)) or escolhido in permitidos:
            continue
        aceita = ", ".join(f"`--{p}`" for p in sorted(x for x in permitidos if x))
        return (f"`{o.nome}` não vale em `{c.caminho}` sem atributo"
                if not aceita else f"`{o.nome}` só vale com {aceita} em `{c.caminho}`")
    return None


# Nome da opção que substitui o primeiro argumento posicional de cada comando, na ordem em
# que os antigos posicionais apareciam. É só a dica da mensagem de USO.
DICAS_DE_POSICIONAL = (
    "--base", "--expressao", "--arquivo", "--sondagem", "--faceta", "--idioma", "--termo",
    "--componente", "--execucao", "--colecao", "--item", "--biblioteca", "--campos",
    "--data-hora", "--retorno",
)


def _dica_do_posicional(comando):
    """A opção que a mensagem nomeia para um argumento posicional recusado, ou None."""
    nomes = {o.nome for o in comando.opcoes}
    return next((n for n in DICAS_DE_POSICIONAL if n in nomes), None)


def _posicional(p, x):
    kw = {"help": x.ajuda}
    if x.nargs is not None:
        kw["nargs"] = x.nargs
    if x.tipo is not None:
        kw["type"] = x.tipo
    if x.padrao is not NAO_DECLARADO:
        kw["default"] = x.padrao
    p.add_argument(x.nome, metavar=x.metavar, **kw)


def _texto(x):
    """A ajuda de `x`, resolvida no momento da montagem (a classe das expressões pode
    estar trocada pelo autoteste)."""
    return x() if callable(x) else x


def parser(descricao="", epilog="", epilog_comando=""):
    """O parser montado da tabela, com o argparse comum (catálogo e dependências)."""
    return monta(argparse.ArgumentParser, descricao, epilog, epilog_comando)


def _exige_verbose(comandos):
    """Reprova, nomeando-o, o comando da tabela sem `--verbose`: a montagem o exige de todo
    comando (apresentacao-da-saida)."""
    faltam = [c.caminho for c in comandos
              if not any(o.nome == "--verbose" for o in c.opcoes)]
    if faltam:
        raise ValueError("comando(s) sem `--verbose`: "
                         + ", ".join(f"`{x}`" for x in faltam))


def monta(parser_cls, descricao, epilog, epilog_comando, componentes=COMPONENTES,
          comandos=COMANDOS):
    """(parser, {componente: parser do componente}) montado da tabela."""
    _exige_verbose(comandos)
    ap = parser_cls(prog="python3 -m rsl", description=descricao, epilog=epilog,
                    formatter_class=FormataAjuda)
    sub = ap.add_subparsers(title="subcomandos", metavar="<subcomando>")
    grupos, acoes = {}, {}

    def grupo(nome):
        if nome not in acoes:
            ajuda = _texto(componentes[nome].ajuda)
            g = sub.add_parser(nome, description=ajuda, help=ajuda,
                               formatter_class=FormataAjuda)
            grupos[nome] = g
            acoes[nome] = g.add_subparsers(title="subcomandos", metavar="<subcomando>")
        return acoes[nome]

    for c in comandos:
        ajuda = _texto(c.ajuda)
        p = grupo(c.componente).add_parser(
            c.verbo, help=ajuda, description=ajuda, epilog=epilog_comando,
            formatter_class=FormataAjuda)
        p.set_defaults(executa=executa(c.modulo, c.funcao, c.contexto, c.despacho), _comando=c)
        if c.contexto and (c.componente, c.verbo) not in SEM_COPIA:
            p.add_argument("--copia", action="store_true", help=DECLARACOES["copia"].ajuda)
        for x in c.posicionais:
            _posicional(p, x)
        exclusivos = {}
        for membros in c.exclusivos:
            g = p.add_mutually_exclusive_group()
            for chave in membros:
                exclusivos[chave] = g
        for o in c.opcoes:
            alvo = exclusivos.get(o.chave, p)
            alvo.add_argument(o.nome, **_argumentos(p, o))

    original = ap.parse_known_args

    def parse_known_args(args=None, namespace=None):
        ns, extras = original(args, namespace)
        c = getattr(ns, "_comando", None)
        alvo = (acoes[c.componente].choices.get(c.verbo)
                if c is not None and c.componente in acoes else None) or ap
        mensagem = valida_atributos(ns)
        if mensagem:
            alvo.error(mensagem)
        soltos = [x for x in extras if not x.startswith("-")]
        dica = _dica_do_posicional(c) if c is not None and soltos else None
        if dica:
            alvo.error(f"argumento posicional {soltos[0]!r} não é aceito; indique o valor "
                       f"com `{dica}`")
        return ns, extras

    def parse_args(args=None, namespace=None):
        ns, extras = parse_known_args(args, namespace)
        if extras:
            c = getattr(ns, "_comando", None)
            alvo = (acoes[c.componente].choices.get(c.verbo)
                    if c is not None and c.componente in acoes else None) or ap
            alvo.error(f"unrecognized arguments: {' '.join(extras)}")
        return ns

    ap.parse_known_args = parse_known_args
    ap.parse_args = parse_args
    return ap, grupos
