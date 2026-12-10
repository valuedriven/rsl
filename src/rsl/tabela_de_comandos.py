"""Tabela declarativa dos subcomandos e registro único das opções.

A tabela é o único lugar que declara componente, verbo, ajuda, posicionais, opções e a
função que executa cada subcomando. O ponto de entrada monta o argparse a partir dela; o
catálogo e a atualização das dependências a leem sem importar o ponto de entrada.

As opções são declaradas no registro `DECLARACOES`, pelo nome e por uma chave de uso, e os
comandos as citam pela chave (`op("gravar", ...)`). Formas diferentes da mesma opção — que a
change `06-comandos-por-entidade` vai unificar na D4 — são chaves diferentes, e por isso a
conferência de construção reprova uma declaração nova que divirja sem estar na dívida
declarada em `DIVERGENCIAS_CONHECIDAS`.
"""

import argparse
import dataclasses
import importlib

NAO_DECLARADO = object()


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
    oculta: bool = False
    grava: bool = False

    @property
    def assinatura(self):
        """O que tem de ser idêntico em todo uso da opção (a ajuda pode variar por comando)."""
        return (self.metavar, self.nargs, self.tipo, self.acao, self.padrao, self.escolhas,
                self.oculta, self.grava)


# Registro único: chave de uso → declaração. Duas chaves podem exibir o mesmo nome quando a
# forma difere; a conferência de construção cobra a unificação (D4).
DECLARACOES = {
    "copia": Declaracao(
        "--copia", acao="store_true",
        ajuda="lê o instantâneo de `[temporarios] zotero` em vez da coleção viva do Zotero, "
              "sem acesso à rede; o instantâneo é gravado só por `sementes sincronizar "
              "--gravar`"),
    "gravar": Declaracao(
        "--gravar", acao="store_true", grava=True,
        ajuda="grava o resultado; sem ela, nada é gravado"),
    "json": Declaracao("--json", acao="store_true", ajuda="emite a saída em JSON"),
    "force": Declaracao(
        "--force", acao="store_true",
        ajuda="baixa de novo as cópias de execução que o comando usa"),
    "detalhado": Declaracao("--detalhado", acao="store_true", ajuda=""),
    "mapa": Declaracao("--mapa", acao="store_true", ajuda=""),
    "etapas": Declaracao("--etapas", acao="store_true", ajuda=""),
    "fluxo": Declaracao("--fluxo", acao="store_true", ajuda=""),
    "resumo": Declaracao("--resumo", acao="store_true", ajuda=""),
    "falhas": Declaracao("--falhas", acao="store_true", ajuda=""),
    "listar": Declaracao("--listar", acao="store_true", ajuda=""),
    "substituir": Declaracao("--substituir", acao="store_true", ajuda=""),
    "conferido": Declaracao("--conferido", acao="store_true", ajuda=""),
    "sem-filtro": Declaracao("--sem-filtro", acao="store_true", ajuda=""),
    "instantaneo": Declaracao("--instantaneo", acao="store_true", ajuda=""),
    "secao": Declaracao("--secao", metavar="ID", ajuda=""),
    "grupo": Declaracao("--grupo", metavar="CHAVE", ajuda=""),
    "tempo": Declaracao("--tempo", acao="store_true", ajuda=""),
    "base": Declaracao("--base", metavar="BASE", ajuda=""),
    "expressao": Declaracao("--expressao", metavar="EXPRESSAO", ajuda=""),
    "arquivo": Declaracao("--arquivo", metavar="ARQUIVO", ajuda=""),
    "sigla": Declaracao("--base", metavar="BASE", ajuda=""),
    "componente": Declaracao("--componente", metavar="COMPONENTE", ajuda=""),
    "faceta": Declaracao("--faceta", metavar="FACETA", ajuda=""),
    "idioma": Declaracao("--idioma", metavar="IDIOMA", ajuda=""),
    "termo": Declaracao("--termo", metavar="TERMO", nargs="+", ajuda=""),
    "termo_faceta": Declaracao(
        "--termo", metavar=("FCTn", "TERMO"), nargs=2, acao="append", padrao=[], ajuda=""),
    "retorno": Declaracao("--retorno", metavar="RETORNO", tipo=int, padrao=None, ajuda=""),
    "retorno_ordem": Declaracao(
        "--retorno", metavar="RETORNO", tipo=int, acao="append", padrao=[], ajuda=""),
    "retorno_nivel": Declaracao(
        "--retorno", metavar=("NIVEL", "RETORNO"), nargs=2, tipo=int, acao="append", padrao=[],
        ajuda=""),
    "leitura": Declaracao("--leitura", metavar="LEITURA", tipo=int, ajuda=""),
    "folha": Declaracao("--folha", metavar="SDn", nargs="*", padrao=None, ajuda=""),
    "lote": Declaracao("--lote", metavar="MANIFESTO", ajuda=""),
    "lote_folha": Declaracao("--lote", metavar="ARQUIVO", ajuda=""),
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
    "exportacao": Declaracao("--exportacao", metavar="ARQUIVO", ajuda=""),
    "exportacao_nivel": Declaracao(
        "--exportacao", metavar=("NIVEL", "ARQUIVO"), nargs=2, acao="append", padrao=[], ajuda=""),
    "observacao": Declaracao("--observacao", metavar="TEXTO", padrao=None, ajuda=""),
    "de-validacao": Declaracao("--de-validacao", metavar="ARQUIVO", obrigatoria=True, ajuda=""),
    "de-flexoes": Declaracao("--de-flexoes", metavar="ARQUIVO", obrigatoria=True, ajuda=""),
    "sementes": Declaracao("--sementes", metavar="ARQUIVO", ajuda=""),
    "evidencia": Declaracao(
        "--evidencia", acao="append", padrao=[], oculta=True, ajuda=""),
}

# Dívida da D4: opções que hoje têm mais de uma forma e que o bloco 2 unifica. Enquanto uma
# opção estiver aqui, a conferência de construção não a reprova por divergência de forma; a
# lista se esvazia em 2.2, e aí a divergência passa a reprovar.
DIVERGENCIAS_CONHECIDAS = frozenset({"--retorno", "--exportacao", "--lote"})

# Dívida da task 2.3: comandos que gravam em fonte do projeto ou no Zotero sem `--gravar`.
# Enquanto estiverem aqui, a conferência de construção os aprova; a lista se esvazia em 2.3,
# e aí o caso passa a reprovar.
ESCRITA_SEM_GRAVAR = frozenset({"sondagem executar", "execucoes importar", "base iniciar"})


@dataclasses.dataclass(frozen=True)
class Opcao:
    """Uso de uma opção num comando: a declaração citada e o que só a apresentação muda."""

    declaracao: Declaracao
    ajuda: str | None = None
    obrigatoria: bool | None = None
    padrao: object = NAO_DECLARADO
    atributo: bool = False

    @property
    def nome(self):
        return self.declaracao.nome


def op(chave, ajuda=None, obrigatoria=None, padrao=NAO_DECLARADO, atributo=False):
    """O uso da opção `chave` do registro, com a ajuda (ou a obrigatoriedade) deste comando."""
    return Opcao(DECLARACOES[chave], ajuda=ajuda, obrigatoria=obrigatoria, padrao=padrao,
                 atributo=atributo)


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

    @property
    def caminho(self):
        return f"{self.componente} {self.verbo}"


@dataclasses.dataclass(frozen=True)
class Componente:
    nome: str
    ajuda: str
    entidade: str


COMPONENTES = {
    "documentos": Componente(
        "documentos", "protocolo, fontes dos procedimentos de busca, sementes e guia de "
        "procedimentos: conferência de coerência", entidade="protocolo"),
    "protocolo": Componente(
        "protocolo", "protocolo de busca legível, gerado dos arquivos de `[protocolo]`", entidade="protocolo"),
    "gramatica": Componente("gramatica", "contrato de forma que o leitor exige dos documentos", entidade="projeto"),
    "dados": Componente("dados", "arquivos alimentados pela execução", entidade="execucao"),
    "projeto": Componente("projeto", "visão geral e dossiê de consistência do projeto", entidade="projeto"),
    "pendencias": Componente("pendencias", "pendências registradas dos artefatos", entidade="projeto"),
    "dependencias": Componente(
        "dependencias", "grafo de dependências entre os artefatos: impacto, estado das "
        "arestas e regeneração do defasado", entidade="projeto"),
    "autoteste": Componente("autoteste", "bateria de provas das conferências", entidade="projeto"),
    "configuracao": Componente("configuracao", "parâmetros em uso e a sua origem", entidade="projeto"),
    "termos": Componente(
        "termos", "controle terminológico: consistência do quadro, padronização, busca "
        "nos instrumentos, registro por termo e sugestão para célula pendente de idioma", entidade="protocolo"),
    "versoes": Componente("versoes", "versão de um termo nativo nos demais idiomas do quadro", entidade="protocolo"),
    "strings": Componente("strings", "strings de busca por faceta geradas do quadro", entidade="protocolo"),
    "catalogo": Componente(
        "catalogo", "catálogo de apoio: skills e comandos por passo do guia de "
        "procedimentos", entidade="projeto"),
    "sementes": Componente(
        "sementes", "dados das sementes: o arquivo de sementes sincronizado com a coleção do "
        "Zotero (alinhamento, cópia, metadados e complemento)", entidade="protocolo"),
    "cobertura": Componente("cobertura", "cobertura lexical (dry run) das sementes", entidade="protocolo"),
    "recuperacao": Componente(
        "recuperacao", "recuperação das sementes: medição contra o limiar e "
        "diagnóstico da perda", entidade="execucao"),
    "fidelidade": Componente("fidelidade", "conjunto derivado contra a execução direta", entidade="execucao"),
    "sensibilidade": Componente(
        "sensibilidade", lambda: f"perda da {_expressao_controle()} para a executada, análise da "
        "perda e simulação da executada ampliada", entidade="execucao"),
    "indicadores": Componente("indicadores", "relatório dos indicadores de qualidade", entidade="execucao"),
    "base": Componente(
        "base", "preparação da busca na base: pasta da base e procedimento de busca", entidade="execucao"),
    "sondagem": Componente("sondagem", "sondagem de sintaxe: roteiro, registro, folha de sessão e lote", entidade="execucao"),
    "execucoes": Componente("execucoes", "execuções da busca: importação da exportação e reobtenção do cache", entidade="execucao"),
    "registros": Componente(
        "registros", "registros das execuções: deduplicação, complemento dos campos vazios "
        "e derivação com facetas, expressões, marca de duplicata e ordem", entidade="execucao"),
    "expressoes": Componente("expressoes", "contagens das expressões de busca derivadas das execuções", entidade="protocolo"),
    "filtragem": Componente("filtragem", "ordem de leitura da 1ª filtragem", entidade="execucao"),
    "corpus": Componente(
        "corpus", "contagens do fluxograma PRISMA: a identificação vem do registro das "
        "execuções, e as etapas seguintes do mapeamento das coleções e etiquetas do Zotero", entidade="execucao"),
}


def _expressao_controle():
    from .dominio import comum as C                                  # noqa: PLC0415
    return C.EXPRESSAO_CONTROLE


# Hierarquia revisão → entidade → componente da `organizacao-por-entidades`. A raiz da
# revisão é `projeto`; depois vêm as entidades versionadas. A seção da ajuda do topo é a
# entidade do componente, na ordem desta tupla.
ENTIDADES = (("projeto", "Projeto"), ("protocolo", "Protocolo"), ("gestao", "Gestão"),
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
    Comando("documentos", "validar",
            "lê o protocolo e a fonte de cada procedimento de busca, "
            "confere o procedimento gravado contra a geração e relata problemas de coerência",
            "coerencia", "cmd_conferir"),
    Comando("protocolo", "gerar",
            "monta o protocolo de busca legível (`[relato] protocolo`) "
            "só dos arquivos TOML de `[protocolo]`, na ordem da gramática, e exibe a "
            "diferença para o gravado; sem --gravar, nada é gravado. O gerado é saída: "
            "edita-se o arquivo de `[protocolo]`, nunca o gerado", "protocolo_legivel",
            "cmd_gerar",
            opcoes=(op("gravar", "substitui o protocolo legível inteiro, de forma atômica, "
                       "depois de reler os arquivos; recusado se um arquivo mudou durante a "
                       "execução"),),
            grava=True),
    Comando("gramatica", "mostrar",
            "exibe o contrato de forma que o leitor exige do "
            "protocolo, da fonte dos procedimentos de busca, do arquivo de sementes, do arquivo "
            "de exceções de flexão, do resultado de sondagem e do arquivo de avaliação",
            "relatorio", "cmd_gramatica", contexto=False),
    Comando("dados", "validar", "confere os arquivos alimentados contra o protocolo",
            "dados", "cmd_conferir_dados"),
    Comando("projeto", "mostrar",
            "imprime numa só execução o estado do projeto: etapa "
            "inferida com a evidência, artefatos, execuções, métricas, pendências e próximo "
            "passo; não grava arquivo e lê as sementes do Zotero vivo, ou do instantâneo "
            "com --copia",
            "avaliacao.comandos", "cmd_panorama",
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
                op("json", "emite o estado completo em JSON"),
            ),
            exclusivos=(("mapa", "etapas", "fluxo", "resumo", "falhas"),)),
    Comando("projeto", "avaliar",
            "imprime o dossiê de consistência pela rubrica, com "
            "índice, cobertura, achados propostos e o que não foi medido; não grava arquivo",
            "avaliacao.comandos", "cmd_avaliar",
            opcoes=(
                op("detalhado", "acrescenta critério, estado, evidência, métricas e impacto por "
                   "seção"),
                op("json", "emite o dossiê em JSON"),
                op("secao", "restringe a exibição a uma seção; o índice global não muda"),
            )),
    Comando("pendencias", "mostrar", "relata as pendências dos artefatos, sem escrever",
            "dados", "cmd_pendencias"),
    Comando("dependencias", "mostrar",
            "imprime o fecho transitivo dos dependentes do "
            "componente, em ordem topológica, com o tipo de cada aresta e a ação exigida",
            "avaliacao.comandos", "cmd_impacto",
            posicionais=(Posicional("componente", "COMPONENTE",
                                    "id do componente no grafo (ex.: QT3, STR3, ENG)"),),
            opcoes=(op("json", "emite o impacto em JSON"),)),
    Comando("dependencias", "validar",
            "relata o estado corrente de cada aresta do grafo, "
            "reusando as conferências existentes; aresta manual é declarada não detectável "
            "e componente de código é provado pelo autoteste, não executado por padrão",
            "avaliacao.comandos", "cmd_cascata",
            opcoes=(op("json", "emite o estado das arestas em JSON"),)),
    Comando("dependencias", "atualizar",
            "lista, em ordem topológica, as arestas de "
            "construção com ação `regenerar` que `dependencias validar` relata defasadas, com "
            "o comando declarado de cada uma ou `regenerar à mão`; sem --gravar, nada é "
            "gravado. Com --gravar, executa na ordem o comando de cada aresta com --gravar e "
            "a confere de novo, parando no primeiro comando que falha, na primeira aresta que "
            "continua defasada ou na primeira sem comando. Só as ações `regenerar` com "
            "comando declarado são executadas: `remedir` e `revisar` ficam listadas como "
            "pendentes",
            "avaliacao.comandos", "cmd_atualizar",
            opcoes=(op("gravar", "executa os comandos de regeneração; sem ela, nada é gravado"),),
            grava=True),
    Comando("autoteste", "executar",
            "injeta defeitos em cópias e exige que cada conferência "
            "os reprove com o código esperado; por padrão, lista só as falhas, os casos não "
            "executados e o resumo por grupo",
            "autoteste", "cmd_autoteste",
            opcoes=(
                op("detalhado", "lista também cada caso aprovado"),
                op("grupo", "executa só os grupos da chave de área CHAVE, depois do portão de "
                   "coerência; sem falha, termina PARCIAL informando quantos grupos ficaram "
                   "fora; chave inexistente termina USO"),
                op("tempo", "relata o tempo de cada grupo e o total, sem alterar o resultado"),
            )),
    Comando("configuracao", "mostrar",
            "resume o que foi lido e os parâmetros em uso, com a origem",
            "relatorio", "cmd_mostrar"),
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
            "do protocolo e a gerada do quadro, sem reprovar (o detalhe é de `strings "
            "gerar`); e a seção do relato da classificação, sempre presente, traz as mesmas "
            "divergências de `documentos validar` (o termo aceito sem recomendação não é "
            "relatado), sem reprovar, com a orientação ao fim. Sem --gravar, nada é gravado e nenhum arquivo é alterado",
            "termos.validacao", "cmd_validar",
            opcoes=(
                op("gravar", "sincroniza o registro com o quadro (inclui o termo novo, aguardando "
                   "consulta, e retira a tabela sem termo no quadro), adota o termo "
                   "recomendado com `aceite_ReT = true`, inclui na célula pendente o "
                   "candidato mais próximo que não recrie duplicata, retira as duplicatas "
                   "do quadro, aplica ao protocolo a substituição pelo termo adotado (em "
                   "caixa baixa) e a mudança para a linha esperada, regenera as STRs "
                   "divergentes mesmo sem ação sobre o quadro e lista as pendências ao fim"),
                op("listar", "só lista as pendências, sem gravar (o mesmo que sem opção)"),
            ),
            grava=True),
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
    Comando("termos", "migrar",
            "conversão única dos arquivos anteriores (registro da "
            "validação e arquivo de exceções de flexão) para o registro de consultas "
            "(`[execucao] consultas`) e o arquivo de termos (`[protocolo] termos`): os campos "
            "do script vão ao registro de consultas; os do pesquisador e as exceções, ao "
            "arquivo de termos; a forma fora do quadro das listas da `estrategia.toml` vai a "
            "`[[formas_da_base]]` do `adaptador.toml`. Preserva todo valor; lista a exceção "
            "de termo fora do quadro e não a migra; recusa se o destino já existe e nunca "
            "apaga os arquivos anteriores. Sem --gravar, só exibe. Ao fim, lista as palavras "
            "candidatas. Nenhuma requisição é feita",
            "termos.migracao", "cmd_migrar",
            opcoes=(
                op("de-validacao", "registro da validação anterior (TOML)"),
                op("de-flexoes", "arquivo de exceções de flexão anterior (TOML)"),
                op("gravar", "grava os arquivos novos, tudo ou nada; sem ela, só exibe a conversão"),
            ),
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
            "`termos sugerir`, e a conferência de uma versão, de `versoes validar`",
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
    Comando("versoes", "validar",
            "confere candidatos a versão de um termo nativo nos "
            "instrumentos Automático da faceta FACETA no idioma IDIOMA (que não é o nativo), "
            "com as regras da busca, e imprime o instrumento, o termo encontrado, a linha "
            "sugerida, a forma base e a caixa baixa; nada é gravado (nem o registro nem o "
            "protocolo) e não depende da etapa 1", "termos.validacao", "cmd_versoes",
            posicionais=(
                Posicional("faceta", "FACETA", "faceta da tabela de facetas (ex.: FCT3)"),
                Posicional("idioma", "IDIOMA",
                           "idioma do cabeçalho do quadro, diferente do nativo (ex.: en)"),
                Posicional("termo", "TERMO", "candidato a versão; um ou mais", nargs="+"),
            )),
    Comando("strings", "gerar",
            "calcula cada STR a partir do quadro terminológico e "
            "exibe a diferença para a tabela do protocolo; sem --gravar, nada é gravado",
            "geracao", "cmd_gerar",
            opcoes=(op("gravar", "substitui só as células de string da tabela do protocolo, de "
                       "forma atômica; recusado se o quadro tiver termo em duas facetas"),),
            grava=True, regenera=True),
    Comando("catalogo", "gerar",
            "deriva do guia de procedimentos o catálogo de skills e "
            "comandos por passo, imprime-o e confere as citações, a cobertura, a contagem "
            "de passos e o bloco gerado do guia; sem --gravar, nada é gravado",
            "catalogo", "cmd_gerar", contexto=False,
            opcoes=(
                op("gravar", "regrava o bloco gerado do guia de procedimentos, de forma atômica; "
                   "recusado se alguma conferência reprovar"),
                op("json", "emite o catálogo e os problemas em JSON"),
            ),
            grava=True, regenera=True),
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
                op("sementes", "arquivo de sementes desta execução, no lugar do de [protocolo] "
                   "sementes, usado em todas as etapas encadeadas; dentro da raiz do projeto. "
                   "Outro arquivo que não o configurado gera um aviso: os demais comandos leem "
                   "o configurado e podem reprovar com DADOS"),
            ),
            grava=True),
    Comando("cobertura", "ensaiar",
            lambda: "cobertura lexical (dry run) das sementes: "
            "imprime os termos de cada faceta no título, nas palavras-chave e no resumo de "
            "cada semente, com o campo onde apareceram, e as composições das facetas "
            f"âncora, da executada e da {_expressao_controle()}; é dry run, não a recuperação das sementes de "
            "`recuperacao medir`, a única que se compara ao limiar; não grava arquivo",
            "sementes", "cmd_ensaiar"),
    Comando("recuperacao", "medir",
            lambda: "mede a recuperação das sementes do conjunto-semente, "
            "pelo título e pelo DOI, na execução mais recente de cada base: a da executada "
            f"contra o limiar do protocolo, que decide a passagem, e a da {_expressao_controle()} à parte, "
            "informativa", "busca.recuperacao", "cmd_recuperacao",
            opcoes=(op("force"),)),
    Comando("recuperacao", "diagnosticar",
            "anatomia da perda: monta as consultas por nível "
            "com o DOI das sementes não recuperadas; sem --retorno, imprime o roteiro e não "
            "grava; com --retorno, --exportacao e --data-hora, confere, atribui a causa e "
            "grava as saídas", "busca.anatomia", "cmd_diagnosticar",
            posicionais=(Posicional("base", "BASE", ""),),
            opcoes=(
                op("retorno_nivel", "retorno RETORNO exibido pelo nível NIVEL submetido; um por nível"),
                op("exportacao_nivel", "exportação do nível NIVEL, quando o retorno é maior que zero"),
                op("data-hora", "data e hora da submissão, ISO 8601; obrigatória com resultado, "
                   "sem padrão"),
                op("force"),
            )),
    Comando("fidelidade", "medir", "compara o conjunto derivado com a execução direta",
            "busca.fidelidade", "cmd_fidelidade",
            posicionais=(
                Posicional("base", "BASE", ""),
                Posicional("expressao", "EXPRESSAO", ""),
                Posicional("arquivo", "ARQUIVO",
                           "exportação da execução direta (padrão: a registrada da expressão "
                           "na base)", nargs="?", padrao=None),
            ),
            opcoes=(op("force"),)),
    Comando("sensibilidade", "medir",
            lambda: f"mede a perda da {_expressao_controle()} para a executada e "
            "grava a amostra a classificar. A amostra fica em `[execucao] sensibilidade`, "
            "com `elegivel` vazio, `yes` ou `no`; o `resumo` é o link para a visão de "
            "leitura em temporários e permanece em toda entrada, inclusive classificada",
            "busca.sensibilidade", "cmd_sensibilidade",
            posicionais=(
                Posicional("base", "BASE", "sigla da base; sem ela, todas as bases", nargs="?",
                           padrao=None),
            ),
            opcoes=(op("force"),)),
    Comando("sensibilidade", "diagnosticar",
            "analisa a perda da sensibilidade: facetas "
            "reconhecidas na amostra classificada, termos candidatos (gravados em "
            "`[saidas] candidatos`) e palavras-chave excluídas; não altera string, protocolo "
            "nem fonte. A simulação de termos é de `sensibilidade simular`",
            "busca.simulacao", "cmd_diagnosticar",
            posicionais=(Posicional("base", "BASE", ""),),
            opcoes=(op("force"),)),
    Comando("sensibilidade", "simular",
            "simula a executada ampliada pelos termos de "
            "--termo sobre os registros da perda e relata, para o conjunto e para cada termo, "
            "os elegíveis e não elegíveis da amostra recuperados e o acréscimo; exige ao "
            "menos um --termo e não grava arquivo. A análise da perda é de "
            "`sensibilidade diagnosticar`", "busca.simulacao", "cmd_simular",
            posicionais=(Posicional("base", "BASE", ""),),
            opcoes=(
                op("termo_faceta", "termo a acrescentar à faceta não âncora FCTn na simulação; "
                   "repetível e obrigatório"),
                op("force"),
            )),
    Comando("indicadores", "gerar",
            "calcula os indicadores de qualidade da busca "
            "(recuperação das sementes, calibração, sensibilidade, fração elegível, "
            "fidelidade, fração cega e integridade), com numerador, denominador, limiar e "
            "origem, imprime e grava o relatório regenerável em `[saidas] indicadores`; sem "
            "BASE, cobre todas as bases da tabela e a união. Confere com o Zotero cada "
            "cópia de execução de que precisa antes de calcular, sem "
            "consultar a OpenAlex nem o Crossref; com --force, baixa de novo",
            "busca.indicadores", "cmd_indicadores",
            posicionais=(
                Posicional("sigla", "BASE",
                           "sigla da base; sem ela, todas as bases e a união", nargs="?",
                           padrao=None),
            ),
            opcoes=(
                op("force"),
                op("json", "emite os registros dos indicadores em JSON no stdout; o relatório "
                   "Markdown continua sendo gravado em `[saidas] indicadores`"),
            )),
    Comando("base", "iniciar",
            "cria a pasta de uma base já registrada no protocolo, com "
            "adaptador.toml, sondagens.toml e estrategia.toml, o derivável preenchido e os "
            "campos não deriváveis marcados PENDENTE; não cria o procedimento.md e não "
            "sobrescreve pasta existente", "adaptadores", "cmd_iniciar",
            posicionais=(Posicional("sigla", "BASE", ""),), grava=True),
    Comando("sondagem", "executar",
            "sem --retorno, imprime o roteiro completo da sondagem "
            "SDn da base BASE, com o resultado registrado vigente, e nada grava; com "
            "--retorno, grava o resultado, com selo, no bloco de resultados do "
            "sondagens.toml da pasta da base (só o bloco; o roteiro fica intacto), "
            "substituindo o resultado anterior da mesma sondagem e com o texto de cada "
            "consulta como está no roteiro (a consulta por referência a uma expressão, já "
            "resolvida), e exibe a citação e a situação e o estado calculados dos elementos "
            "e capacidades da sondagem. O resultado registrado é a evidência da sondagem: "
            "não há arquivo de transcrição, e não há mudança a levar à fonte — regenerar o "
            "procedimento. Opção de registro sem --retorno sai com USO. Quando toda leitura "
            "não inconclusiva declara `relacao`, a leitura é calculada pelos retornos e "
            "--leitura é dispensado. Sem SDn, exige --folha (grava a folha de sessão em "
            "[saidas] folha_sondagens, sem tocar a pasta da base) ou --lote ARQUIVO "
            "(registra as sondagens preenchidas da folha, tudo ou nada, numa só gravação)",
            "sondagens", "cmd_executar",
            posicionais=(
                Posicional("sigla", "BASE", ""),
                Posicional("sondagem", "SDn", "", nargs="?", padrao=None),
            ),
            opcoes=(
                op("retorno_ordem", "retorno exibido, uma vez por consulta declarada, na ordem; "
                   "com ele, o comando registra"),
                op("leitura", "número da leitura observada (1, 2, …); dispensado quando a leitura é "
                   "calculada; diferente da calculada, só a inconclusiva, com --observacao"),
                op("conferido", "a conferência qualitativa (`conferir`) da leitura calculada foi "
                   "feita e se confirmou"),
                op("folha", "grava a folha de sessão das sondagens dadas ou, sem elas, das sem "
                   "resultado registrado, na ordem da §7, com o texto de cada consulta, o "
                   "`conferir` de cada leitura e os campos a preencher; não sobrescreve sem "
                   "--substituir"),
                op("substituir", "com --folha, sobrescreve a folha existente"),
                op("lote_folha", "registra as sondagens preenchidas da folha ARQUIVO pelas regras do "
                   "registro individual, numa só gravação do bloco; uma recusa impede todas, e "
                   "a saída as lista com o código mais grave; a sondagem sem retorno é "
                   "ignorada e listada"),
                op("data-hora", "data e hora da sondagem, ISO 8601; obrigatório no registro, sem "
                   "padrão: o registro costuma ser posterior à sondagem"),
                op("evidencia"),
                op("mensagem", "mensagem exibida pela interface na consulta CONSULTA (número da "
                   "consulta; ex.: \"No results matched your query.\"); repetível"),
                op("exportacao", "exportação usada na sondagem, dentro de [temporarios] pasta; o "
                   "comando grava o nome, o SHA-256 e as contagens calculadas dela"),
                op("submetido", "texto efetivamente submetido na consulta CONSULTA, quando difere do "
                   "declarado"),
                op("observacao", "observação livre"),
            ),
            grava=True),
    Comando("base", "gerar",
            "gera o procedimento de busca da base BASE (sem BASE, de "
            "todas as bases da tabela do protocolo) e exibe a diferença para o gravado, por "
            "seção, com as variantes do engine, as formas de número e a origem; sem "
            "--gravar, nada é gravado. O "
            "procedimento (`procedimento.md` da pasta da base, `[execucao] buscas`) é "
            "saída: editam-se adaptador.toml, sondagens.toml e estrategia.toml, nunca o "
            "procedimento", "adaptadores", "cmd_gerar",
            posicionais=(
                Posicional("sigla", "BASE", "sigla da base; sem ela, todas as bases", nargs="?",
                           padrao=None),
            ),
            opcoes=(
                op("gravar", "substitui o procedimento inteiro, de forma atômica, depois de reler "
                   "as fontes; recusado com leitura reprovada, flexão indecidível ou "
                   "fonte alterada durante a execução"),
            ),
            grava=True, regenera=True),
    Comando("execucoes", "importar",
            "importa a exportação de uma execução para a coleção da "
            "execução no Zotero, grava o cache e registra a execução; confere o retorno "
            "declarado contra o arquivo. Sem ARQUIVO, registra a execução de retorno zero "
            "(--retorno 0) com `registros_lidos` zero, sem coleção e sem cache; sem ARQUIVO "
            "e com retorno diferente de zero, a saída é USO. Com --lote MANIFESTO, importa "
            "as execuções declaradas no manifesto (TOML, uma [[execucoes]] por exportação, "
            "com base, expressao, retorno, data_hora e filtros obrigatórios, arquivo "
            "obrigatório salvo na entrada de retorno zero, em que é dispensado, e texto, "
            "justificar e sem_filtro opcionais; com sem_filtro = true, filtros fica vazio), "
            "uma por vez: confere todas antes de acessar o Zotero (uma recusa impede "
            "todas), pula a já registrada e para, sem nova tentativa, na primeira falha de "
            "fonte externa, listando as que faltam; repetir o manifesto retoma",
            "busca.execucao", "cmd_importar",
            posicionais=(
                Posicional("base", "BASE", "sigla da tabela de bases", nargs="?", padrao=None),
                Posicional("expressao", "EXPRESSAO",
                           "identificador da expressão no protocolo", nargs="?", padrao=None),
                Posicional("arquivo", "ARQUIVO",
                           "exportação da consulta; dispensável só com --retorno 0, quando a "
                           "consulta não retornou registro", nargs="?", padrao=None),
            ),
            opcoes=(
                op("lote", "manifesto TOML das execuções; exclui os argumentos e as opções da "
                   "importação individual"),
                op("retorno", "retorno que a base exibiu; obrigatório sem --lote, e zero dispensa "
                   "ARQUIVO"),
                op("data-hora", "data e hora da consulta, ISO 8601 (padrão: agora)"),
                op("texto", "texto completo submetido, quando difere do vigente na fonte da base"),
                op("filtro", "filtro aplicado (ano, idioma, tipo documental…), repetível; "
                   "exige --sem-filtro quando a execução não aplica nenhum"),
                op("sem-filtro", "declara a execução sem filtro aplicado; grava `filtros` vazio. "
                   "Exclui --filtro"),
                op("justificar", "motivo aceito para retorno declarado divergente do arquivo"),
            ),
            grava=True),
    Comando("execucoes", "obter",
            "recompõe o cache da execução a partir da coleção viva e "
            "dos itens que a deduplicação moveu, exigindo os `registros_lidos` do registro; "
            "a exportação é reobtida da coleção da execução e gravada no cache",
            "busca.execucao", "cmd_obter",
            posicionais=(
                Posicional("base", "BASE", "sigla da base"),
                Posicional("expressao", "EXPRESSAO", "identificador da expressão no protocolo"),
            ),
            opcoes=(
                op("execucao", "id da execução, quando há mais de uma da expressão"),
            )),
    Comando("execucoes", "versoes",
            "calcula a versão ativa por base e expressão e lista as "
            "execuções ativas, vencidas e expurgadas, com data e identificador, e as "
            "divergências entre o estado gravado e o calculado; sem --gravar, nada é gravado "
            "no registro nem no Zotero", "busca.execucao", "cmd_versoes",
            posicionais=(
                Posicional("base", "BASE", "sigla da tabela de bases", nargs="?", padrao=None),
                Posicional("expressao", "EXPRESSAO",
                           "identificador da expressão no protocolo", nargs="?", padrao=None),
            ),
            opcoes=(op("gravar", "grava `estado` de cada execução e move as coleções vencidas para "
                       "`obsoletas`; sem a opção, só mostra o plano"),),
            grava=True),
    Comando("execucoes", "expurgar",
            "planeja e, com --gravar, apaga os itens exclusivos e as "
            "coleções das execuções vencidas do escopo, preservando item compartilhado, de "
            "`duplicatas` e de sementes; sem --gravar, nada é apagado", "busca.execucao",
            "cmd_expurgar",
            posicionais=(
                Posicional("base", "BASE", "sigla da tabela de bases", nargs="?", padrao=None),
                Posicional("expressao", "EXPRESSAO",
                           "identificador da expressão no protocolo", nargs="?", padrao=None),
            ),
            opcoes=(op("gravar", "apaga os itens e as coleções e grava `estado` `expurgada`; sem a "
                       "opção, só mostra o plano"),),
            grava=True),
    Comando("registros", "deduplicar",
            "planeja a deduplicação por DOI ou título "
            "normalizado das coleções de execução; sem --gravar, nada é movido nem gravado",
            "busca.deduplicacao", "cmd_deduplicar",
            opcoes=(op("gravar", "move as duplicatas para a subcoleção `duplicatas` e grava as "
                       "contagens"),),
            grava=True),
    Comando("registros", "complementar",
            "planeja e, com --gravar, preenche no item do "
            "Zotero o resumo, as palavras-chave e o idioma vazios, a partir da OpenAlex "
            "(resumo, palavras-chave e idioma) e do Crossref (resumo), consultando só o campo "
            "vazio de cada DOI e gravando com proveniência no `Extra`; sem --gravar, nada "
            "consulta nem grava", "busca.complemento", "cmd_complementar",
            posicionais=(
                Posicional("base", "BASE",
                           "sigla da base; o alvo são as coleções das execuções válidas dela",
                           nargs="?", padrao=None),
                Posicional("expressao", "EXPRESSAO",
                           "restringe as execuções à expressão, com o alvo BASE", nargs="?",
                           padrao=None),
            ),
            opcoes=(
                op("execucao", "restringe a uma execução registrada da base (ex.: EX3)"),
                op("colecao", "alvo: os itens de topo da coleção do Zotero"),
                op("item", "alvo: um único item do Zotero"),
                op("biblioteca", "biblioteca do alvo (padrão: a das buscas)"),
                op("campos", "campos a completar, separados por vírgula (padrão: [metadados] "
                   "campos): resumo, palavras_chave, idioma"),
                op("gravar", "consulta as fontes para os DOIs sem resultado e grava no Zotero, "
                   "com ponto de restauração e controle de versão"),
            ),
            grava=True),
    Comando("registros", "derivar",
            "grava os registros (`registros.csv`, em `[saidas] "
            "registros`), com as facetas, as expressões, a marca `duplicata_de` da primeira "
            "passagem e a ordem; as contagens são de `expressoes derivar` e a ordem de "
            "filtragem é de `filtragem derivar`", "busca.derivacao", "cmd_registros_derivar",
            opcoes=(op("force"),)),
    Comando("expressoes", "derivar",
            "grava as contagens das expressões não executadas "
            "(`contagens_busca.csv`, em `[saidas] contagens`); os registros são de "
            "`registros derivar` e a ordem de filtragem é de `filtragem derivar`",
            "busca.derivacao", "cmd_derivar",
            opcoes=(op("force"),)),
    Comando("filtragem", "derivar",
            "grava a ordem de leitura da 1ª filtragem "
            "(`ordem_filtragem.csv`, em `[saidas] ordem_filtragem`); as contagens são de "
            "`expressoes derivar` e os registros são de `registros derivar`",
            "busca.derivacao", "cmd_filtragem_derivar",
            opcoes=(op("force"),)),
    Comando("corpus", "contar",
            "exibe os registros identificados por base e as duplicatas "
            "removidas (do registro das execuções ativas), os triados, os excluídos na "
            "triagem, os avaliados em texto completo, os excluídos no texto completo e os "
            "incluídos (das etapas mapeadas em `[execucao] mapeamento_zotero`); confere a "
            "inclusão de cada etapa na anterior e a triagem contra a identificação "
            "depurada, e sai REPROVADO sem corrigir nem gravar quando diverge; sem etapa "
            "mapeada, não acessa o Zotero", "auditoria_corpus.contagem", "cmd_contar",
            opcoes=(
                op("json", "emite as contagens e a origem de cada uma em JSON no stdout"),
                op("gravar", "grava em `[execucao] instantaneo_prisma` a origem e as chaves "
                   "ordenadas de cada etapa mapeada, com a data e hora; com divergência, "
                   "nada é gravado"),
                op("instantaneo", "calcula as contagens do registro e do instantâneo gravado, sem "
                   "acessar o Zotero; exclui --gravar"),
            ),
            grava=True),
)

# Subcomandos com contexto que NÃO aceitam `--copia`: `sementes sincronizar` lê o Zotero vivo
# por definição e é quem grava o instantâneo; o autoteste injeta o documento em memória.
SEM_COPIA = frozenset({("sementes", "sincronizar"), ("autoteste", "executar"),
                       ("corpus", "contar")})


def regeneracao(comandos=COMANDOS):
    """Os caminhos dos comandos marcados como regeneração segura de saída de geração."""
    return tuple(c.caminho for c in comandos if c.regenera)


def executa(modulo, funcao, contexto=True):
    """Adia a importação do módulo do subcomando até ele ser executado."""
    def chama(ctx, a):
        mod = importlib.import_module(f"rsl.{modulo}")
        return getattr(mod, funcao)(ctx, a)
    chama.contexto = contexto
    return chama


def _argumentos(p, o):
    """kwargs de `add_argument` da opção `o`."""
    kw = {"help": argparse.SUPPRESS if o.declaracao.oculta else
          (o.ajuda if o.ajuda is not None else o.declaracao.ajuda)}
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
    """A ajuda de `x`, resolvida no momento da montagem (o papel da expressão de controle pode
    estar trocado pelo autoteste)."""
    return x() if callable(x) else x


def parser(descricao="", epilog="", epilog_comando=""):
    """O parser montado da tabela, com o argparse comum (catálogo e dependências)."""
    return monta(argparse.ArgumentParser, descricao, epilog, epilog_comando)


def monta(parser_cls, descricao, epilog, epilog_comando, componentes=COMPONENTES,
          comandos=COMANDOS):
    """(parser, {componente: parser do componente}) montado da tabela."""
    ap = parser_cls(prog="python3 -m rsl", description=descricao, epilog=epilog,
                    formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(title="subcomandos", metavar="<subcomando>")
    grupos, acoes = {}, {}

    def grupo(nome):
        if nome not in acoes:
            ajuda = _texto(componentes[nome].ajuda)
            g = sub.add_parser(nome, description=ajuda, help=ajuda)
            grupos[nome] = g
            acoes[nome] = g.add_subparsers(title="subcomandos", metavar="<subcomando>")
        return acoes[nome]

    for c in comandos:
        ajuda = _texto(c.ajuda)
        p = grupo(c.componente).add_parser(
            c.verbo, help=ajuda, description=ajuda, epilog=epilog_comando,
            formatter_class=argparse.RawDescriptionHelpFormatter)
        p.set_defaults(executa=executa(c.modulo, c.funcao, c.contexto))
        if c.contexto and (c.componente, c.verbo) not in SEM_COPIA:
            p.add_argument("--copia", action="store_true", help=DECLARACOES["copia"].ajuda)
        for x in c.posicionais:
            _posicional(p, x)
        exclusivos = {}
        for membros in c.exclusivos:
            g = p.add_mutually_exclusive_group()
            for chave in membros:
                exclusivos[f"--{chave}"] = g
        for o in c.opcoes:
            alvo = exclusivos.get(o.nome, p)
            alvo.add_argument(o.nome, **_argumentos(p, o))
    return ap, grupos
