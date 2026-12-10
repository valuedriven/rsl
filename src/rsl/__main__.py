"""Ponto de entrada único: `python3 -m rsl <subcomando>`, a partir da raiz do projeto.

Com `src/` fora do caminho de importação: `PYTHONPATH=src python3 -m rsl <subcomando>`.

Este é o único módulo que encerra o processo. Os demais devolvem um código de saída ou
levantam uma exceção tipada (`erros.py`), que é convertida aqui no código correspondente.
"""

import argparse
import json
import sys

from . import erros
from .dominio import comum as C
from .dominio.esquema import AVALIACAO, CHAVES_PROTOCOLO, DOC, SEMENTES
from .saida import Saida, linha_final, tabela

AJUDA = f"""\
Códigos de saída (todos os subcomandos):
{tabela()}
Quando mais de uma condição ocorre, vale a mais grave: CONFIGURACAO, PROTOCOLO_ILEGIVEL,
DADOS, FONTE_EXTERNA, REPROVADO, PARCIAL. Toda saída diferente de OK termina com uma linha
que nomeia o código; com `--json`, essa linha vai para o stderr, e o stdout fica só com o
objeto legível por máquina.
"""


# Seções da ajuda do topo: cada componente em exatamente uma (conferido pelo autoteste).
SECOES = (
    ("Documentos e projeto", ("documentos", "protocolo", "gramatica", "dados", "projeto",
                              "pendencias", "dependencias", "autoteste", "configuracao",
                              "catalogo")),
    ("Vocabulário e strings", ("termos", "versoes", "strings")),
    ("Sementes", ("sementes",)),
    ("Preparação da busca na base", ("base", "sondagem")),
    ("Execuções e derivação", ("execucoes", "registros", "expressoes", "filtragem",
                               "corpus")),
    ("Medidas da busca", ("cobertura", "recuperacao", "fidelidade", "sensibilidade",
                          "indicadores")),
)


def _secoes():
    """Texto das seções da ajuda do topo."""
    linhas = ["Componentes por seção (`python3 -m rsl <componente> -h` lista as ações):"]
    linhas += [f"  {titulo}: {', '.join(comps)}" for titulo, comps in SECOES]
    return "\n".join(linhas) + "\n\n"


class _Parser(argparse.ArgumentParser):
    """Erro de argumento sai com USO, e a última linha nomeia o código."""

    def error(self, message):
        self.print_usage(sys.stdout)
        print(f"{self.prog}: erro: {message}")
        print(linha_final(Saida.USO))
        raise SystemExit(int(Saida.USO))


# Subcomandos com contexto que NÃO aceitam `--copia`: `sementes sincronizar` lê o Zotero vivo
# por definição e é quem grava o instantâneo; o autoteste injeta o documento em memória.
SEM_COPIA = frozenset({("sementes", "sincronizar"), ("autoteste", "executar"),
                       ("corpus", "contar")})


def _cmd(modulo, funcao, contexto=True):
    """Adia a importação do módulo do subcomando até ele ser executado."""
    def executa(ctx, a):
        import importlib                                            # noqa: PLC0415
        mod = importlib.import_module(f"rsl.{modulo}")
        return getattr(mod, funcao)(ctx, a)
    executa.contexto = contexto
    return executa


def _parser():
    """(parser, {grupo: parser do grupo})."""
    ap = _Parser(prog="python3 -m rsl", description=__doc__, epilog=_secoes() + AJUDA,
                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(title="subcomandos", metavar="<subcomando>")
    grupos = {}          # nome do grupo → parser do grupo (para a ajuda do grupo)
    acoes = {}           # nome do grupo → subparsers do grupo

    def grupo(nome, ajuda=None):
        """O grupo `nome`, criado na primeira chamada (com a ajuda) e reusado nas demais."""
        if nome not in acoes:
            kw = {"help": ajuda} if ajuda else {}
            g = sub.add_parser(nome, description=ajuda, **kw)
            grupos[nome] = g
            acoes[nome] = g.add_subparsers(title="subcomandos", metavar="<subcomando>")
        return acoes[nome]

    def novo(nome_grupo, nome, ajuda, modulo, funcao, contexto=True):
        p = grupo(nome_grupo).add_parser(
            nome, help=ajuda, description=ajuda, epilog=AJUDA,
            formatter_class=argparse.RawDescriptionHelpFormatter)
        p.set_defaults(executa=_cmd(modulo, funcao, contexto))
        if contexto and (nome_grupo, nome) not in SEM_COPIA:
            p.add_argument(
                "--copia", action="store_true",
                help="lê o instantâneo de `[temporarios] zotero` em vez da coleção viva do "
                     "Zotero, sem acesso à rede; o instantâneo é gravado só por "
                     "`sementes sincronizar --gravar`")
        return p

    grupo("documentos", "protocolo, fontes dos procedimentos de busca, sementes e guia de "
          "procedimentos: conferência de coerência")
    novo("documentos", "validar", "lê o protocolo e a fonte de cada procedimento de busca, "
         "confere o procedimento gravado contra a geração e relata problemas de coerência",
         "coerencia", "cmd_conferir")

    grupo("protocolo", "protocolo de busca legível, gerado dos arquivos de `[protocolo]`")
    p = novo("protocolo", "gerar", "monta o protocolo de busca legível (`[relato] protocolo`) "
             "só dos arquivos TOML de `[protocolo]`, na ordem da gramática, e exibe a "
             "diferença para o gravado; sem --gravar, nada é gravado. O gerado é saída: "
             "edita-se o arquivo de `[protocolo]`, nunca o gerado", "protocolo_legivel",
             "cmd_gerar")
    p.add_argument("--gravar", action="store_true",
                   help="substitui o protocolo legível inteiro, de forma atômica, depois de "
                        "reler os arquivos; recusado se um arquivo mudou durante a execução")

    grupo("gramatica", "contrato de forma que o leitor exige dos documentos")
    novo("gramatica", "mostrar", "exibe o contrato de forma que o leitor exige do "
         "protocolo, da fonte dos procedimentos de busca, do arquivo de sementes, do arquivo "
         "de exceções de flexão, do resultado de sondagem e do arquivo de avaliação",
         "relatorio", "cmd_gramatica", contexto=False)

    grupo("dados", "arquivos alimentados pela execução")
    novo("dados", "validar", "confere os arquivos alimentados contra o protocolo",
         "dados", "cmd_conferir_dados")

    grupo("projeto", "visão geral e dossiê de consistência do projeto")
    p = novo("projeto", "mostrar", "imprime numa só execução o estado do projeto: etapa "
             "inferida com a evidência, artefatos, execuções, métricas, pendências e próximo "
             "passo; não grava arquivo e lê as sementes do Zotero vivo, ou do instantâneo "
             "com --copia",
             "avaliacao.comandos", "cmd_panorama")
    visoes = p.add_mutually_exclusive_group()
    visoes.add_argument("--mapa", action="store_true",
                        help="mostra o encadeamento fonte → saída do grafo, com o estado de "
                             "cada componente; sem a rubrica, o mapa mínimo não inventa "
                             "arestas")
    visoes.add_argument("--etapas", action="store_true",
                        help="mostra os módulos e as etapas com a evidência de cada uma")
    visoes.add_argument("--fluxo", action="store_true",
                        help="mostra as contagens disponíveis do fluxo de identificação e "
                             "triagem, marcando o que não é registrado neste repositório")
    visoes.add_argument("--resumo", action="store_true",
                        help="mostra as seções da visão geral com os artefatos agrupados por "
                             "chave e estado, numa linha por grupo; o artefato ausente que não "
                             "é saída regenerável sai um por um")
    visoes.add_argument("--falhas", action="store_true",
                        help="mostra só o que exige ação: artefato ausente que não é saída "
                             "regenerável, métrica defasada, conferência reprovada, "
                             "pendências e próximo passo")
    p.add_argument("--json", action="store_true",
                   help="emite o estado completo em JSON")
    p = novo("projeto", "avaliar", "imprime o dossiê de consistência pela rubrica, com "
             "índice, cobertura, achados propostos e o que não foi medido; não grava arquivo",
             "avaliacao.comandos", "cmd_avaliar")
    p.add_argument("--detalhado", action="store_true",
                   help="acrescenta critério, estado, evidência, métricas e impacto por seção")
    p.add_argument("--json", action="store_true",
                   help="emite o dossiê em JSON")
    p.add_argument("--secao", metavar="ID",
                   help="restringe a exibição a uma seção; o índice global não muda")

    grupo("pendencias", "pendências registradas dos artefatos")
    novo("pendencias", "mostrar", "relata as pendências dos artefatos, sem escrever",
         "dados", "cmd_pendencias")

    grupo("dependencias", "grafo de dependências entre os artefatos: impacto, estado das "
          "arestas e regeneração do defasado")
    p = novo("dependencias", "mostrar", "imprime o fecho transitivo dos dependentes do "
             "componente, em ordem topológica, com o tipo de cada aresta e a ação exigida",
             "avaliacao.comandos", "cmd_impacto")
    p.add_argument("componente", metavar="COMPONENTE",
                   help="id do componente no grafo (ex.: QT3, STR3, ENG)")
    p.add_argument("--json", action="store_true", help="emite o impacto em JSON")
    p = novo("dependencias", "validar", "relata o estado corrente de cada aresta do grafo, "
             "reusando as conferências existentes; aresta manual é declarada não detectável "
             "e componente de código é provado pelo autoteste, não executado por padrão",
             "avaliacao.comandos", "cmd_cascata")
    p.add_argument("--json", action="store_true", help="emite o estado das arestas em JSON")
    p = novo("dependencias", "atualizar", "lista, em ordem topológica, as arestas de "
             "construção com ação `regenerar` que `dependencias validar` relata defasadas, com "
             "o comando declarado de cada uma ou `regenerar à mão`; sem --gravar, nada é "
             "gravado. Com --gravar, executa na ordem o comando de cada aresta com --gravar e "
             "a confere de novo, parando no primeiro comando que falha, na primeira aresta que "
             "continua defasada ou na primeira sem comando. Só as ações `regenerar` com "
             "comando declarado são executadas: `remedir` e `revisar` ficam listadas como "
             "pendentes", "avaliacao.comandos", "cmd_atualizar")
    p.add_argument("--gravar", action="store_true",
                   help="executa os comandos de regeneração; sem ela, nada é gravado")

    grupo("autoteste", "bateria de provas das conferências")
    p = novo("autoteste", "executar", "injeta defeitos em cópias e exige que cada conferência "
             "os reprove com o código esperado; por padrão, lista só as falhas, os casos não "
             "executados e o resumo por grupo",
             "autoteste", "cmd_autoteste")
    p.add_argument("--detalhado", action="store_true",
                   help="lista também cada caso aprovado")
    p.add_argument("--grupo", metavar="CHAVE",
                   help="executa só os grupos da chave de área CHAVE, depois do portão de "
                        "coerência; sem falha, termina PARCIAL informando quantos grupos "
                        "ficaram fora; chave inexistente termina USO")
    p.add_argument("--tempo", action="store_true",
                   help="relata o tempo de cada grupo e o total, sem alterar o resultado")

    grupo("configuracao", "parâmetros em uso e a sua origem")
    novo("configuracao", "mostrar", "resume o que foi lido e os parâmetros em uso, com a "
         "origem", "relatorio", "cmd_mostrar")

    grupo("termos", "controle terminológico: consistência do quadro, padronização, busca "
          "nos instrumentos, registro por termo e sugestão para célula pendente de idioma")
    p = novo("termos", "validar", "etapa 1 do controle terminológico: consistência do quadro "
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
             "termos.validacao", "cmd_validar")
    p.add_argument("--gravar", action="store_true",
                   help="sincroniza o registro com o quadro (inclui o termo novo, aguardando "
                        "consulta, e retira a tabela sem termo no quadro), adota o termo "
                        "recomendado com `aceite_ReT = true`, inclui na célula pendente o "
                        "candidato mais próximo que não recrie duplicata, retira as duplicatas "
                        "do quadro, aplica ao protocolo a substituição pelo termo adotado (em "
                        "caixa baixa) e a mudança para a linha esperada, regenera as STRs "
                        "divergentes mesmo sem ação sobre o quadro e lista as pendências ao fim")
    p.add_argument("--listar", action="store_true",
                   help="só lista as pendências, sem gravar (o mesmo que sem opção)")
    p = novo("termos", "padronizar", "aplica ao quadro as propostas de padronização com "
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
             "termos.validacao", "cmd_padronizar")
    p.add_argument("--gravar", action="store_true",
                   help="edita o quadro, regenera as STRs divergentes e sincroniza o registro; "
                        "sem ela, nada é gravado e nenhuma requisição é feita")
    p = novo("termos", "migrar", "conversão única dos arquivos anteriores (registro da "
             "validação e arquivo de exceções de flexão) para o registro de consultas "
             "(`[execucao] consultas`) e o arquivo de termos (`[protocolo] termos`): os campos "
             "do script vão ao registro de consultas; os do pesquisador e as exceções, ao "
             "arquivo de termos; a forma fora do quadro das listas da `estrategia.toml` vai a "
             "`[[formas_da_base]]` do `adaptador.toml`. Preserva todo valor; lista a exceção "
             "de termo fora do quadro e não a migra; recusa se o destino já existe e nunca "
             "apaga os arquivos anteriores. Sem --gravar, só exibe. Ao fim, lista as palavras "
             "candidatas. Nenhuma requisição é feita",
             "termos.migracao", "cmd_migrar")
    p.add_argument("--de-validacao", metavar="ARQUIVO", required=True,
                   help="registro da validação anterior (TOML)")
    p.add_argument("--de-flexoes", metavar="ARQUIVO", required=True,
                   help="arquivo de exceções de flexão anterior (TOML)")
    p.add_argument("--gravar", action="store_true",
                   help="grava os arquivos novos, tudo ou nada; sem ela, só exibe a conversão")
    p = novo("termos", "buscar", "etapa 2 do controle terminológico: busca de descritor e "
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
             "termos.validacao", "cmd_buscar")
    p.add_argument("--gravar", action="store_true",
                   help="consulta os termos aguardando consulta, uma requisição por vez, e "
                        "grava o registro; não edita o protocolo nem imprime a listagem (para "
                        "elas, `termos validar` e `termos validar --gravar`)")
    novo("termos", "sugerir", "para cada célula pendente de idioma, consulta os instrumentos "
         "a partir dos termos nativos da linha e imprime os candidatos no idioma da célula, "
         "uma requisição por vez; nada é gravado (nem o registro nem o protocolo) e não "
         "depende da etapa 1", "termos.validacao", "cmd_sugerir")

    grupo("versoes", "versão de um termo nativo nos demais idiomas do quadro")
    p = novo("versoes", "validar", "confere candidatos a versão de um termo nativo nos "
             "instrumentos Automático da faceta FACETA no idioma IDIOMA (que não é o nativo), "
             "com as regras da busca, e imprime o instrumento, o termo encontrado, a linha "
             "sugerida, a forma base e a caixa baixa; nada é gravado (nem o registro nem o "
             "protocolo) e não depende da etapa 1", "termos.validacao", "cmd_versoes")
    p.add_argument("faceta", metavar="FACETA", help="faceta da tabela de facetas (ex.: FCT3)")
    p.add_argument("idioma", metavar="IDIOMA",
                   help="idioma do cabeçalho do quadro, diferente do nativo (ex.: en)")
    p.add_argument("termo", metavar="TERMO", nargs="+", help="candidato a versão; um ou mais")

    grupo("strings", "strings de busca por faceta geradas do quadro")
    p = novo("strings", "gerar", "calcula cada STR a partir do quadro terminológico e "
             "exibe a diferença para a tabela do protocolo; sem --gravar, nada é gravado",
             "geracao", "cmd_gerar")
    p.add_argument("--gravar", action="store_true",
                   help="substitui só as células de string da tabela do protocolo, de "
                        "forma atômica; recusado se o quadro tiver termo em duas facetas")

    grupo("catalogo", "catálogo de apoio: skills e comandos por passo do guia de "
          "procedimentos")
    p = novo("catalogo", "gerar", "deriva do guia de procedimentos o catálogo de skills e "
             "comandos por passo, imprime-o e confere as citações, a cobertura, a contagem "
             "de passos e o bloco gerado do guia; sem --gravar, nada é gravado",
             "catalogo", "cmd_gerar", contexto=False)
    p.add_argument("--gravar", action="store_true",
                   help="regrava o bloco gerado do guia de procedimentos, de forma atômica; "
                        "recusado se alguma conferência reprovar")
    p.add_argument("--json", action="store_true",
                   help="emite o catálogo e os problemas em JSON")

    grupo("sementes", "dados das sementes: o arquivo de sementes sincronizado com a coleção do "
          "Zotero (alinhamento, cópia, metadados e complemento)")
    p = novo("sementes", "sincronizar", "o arquivo de sementes comanda a coleção de "
             "sementes do Zotero: compara os dois e imprime o plano por semente e por item — "
             "acrescentar à coleção o item da biblioteca com o DOI, criar o item pelo registro "
             "do DOI (Crossref ou, na falta, OpenAlex), retirar da coleção (nunca da "
             "biblioteca) o item fora do arquivo, ou pendência. Sem --gravar, nada é gravado "
             "no Zotero nem na cópia, e nenhuma etapa encadeada roda. Com --gravar, alinha a "
             "coleção e encadeia, em ordem e parando na primeira falha: cópia da coleção em "
             "[temporarios] zotero → metadados pela OpenAlex → complemento do resumo pelo Crossref "
             "→ complemento do Zotero (resumo onde está vazio e palavras-chave como etiquetas "
             "automáticas novas, só no item sem nenhuma etiqueta)", "sincronizacao_sementes", "cmd_sincronizar")
    p.add_argument("--gravar", action="store_true",
                   help="guarda o ponto de restauração, grava item a item (acrescentar → "
                        "criar → retirar), com controle de versão, e roda as etapas "
                        "encadeadas; conflito, limite ou pedido de espera interrompem sem nova "
                        "tentativa")
    p.add_argument("--sementes", metavar="ARQUIVO",
                   help="arquivo de sementes desta execução, no lugar do de [protocolo] "
                        "sementes, usado em todas as etapas encadeadas; dentro da raiz do "
                        "projeto. Outro arquivo que não o configurado gera um aviso: os demais "
                        "comandos leem o configurado e podem reprovar com DADOS")

    grupo("cobertura", "cobertura lexical (dry run) das sementes")
    p = novo("cobertura", "ensaiar", "cobertura lexical (dry run) das sementes: "
             "imprime os termos de cada faceta no título, nas palavras-chave e no resumo de "
             "cada semente, com o campo onde apareceram, e as composições das facetas "
             f"âncora, da executada e da {C.EXPRESSAO_CONTROLE}; é dry run, não a recuperação das sementes de "
             "`recuperacao medir`, a única que se compara ao limiar; não grava arquivo",
             "sementes", "cmd_ensaiar")
    grupo("recuperacao", "recuperação das sementes: medição contra o limiar e "
          "diagnóstico da perda")
    p = novo("recuperacao", "medir", "mede a recuperação das sementes do conjunto-semente, "
             "pelo título e pelo DOI, na execução mais recente de cada base: a da executada "
             f"contra o limiar do protocolo, que decide a passagem, e a da {C.EXPRESSAO_CONTROLE} à parte, "
             "informativa", "busca.recuperacao", "cmd_recuperacao")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")
    p = novo("recuperacao", "diagnosticar", "anatomia da perda: monta as consultas por nível "
             "com o DOI das sementes não recuperadas; sem --retorno, imprime o roteiro e não "
             "grava; com --retorno, --exportacao e --data-hora, confere, atribui a causa e "
             "grava as saídas", "busca.anatomia", "cmd_diagnosticar")
    p.add_argument("base", metavar="BASE")
    p.add_argument("--retorno", nargs=2, action="append", default=[],
                   metavar=("NIVEL", "RETORNO"), type=int,
                   help="retorno RETORNO exibido pelo nível NIVEL submetido; um por nível")
    p.add_argument("--exportacao", nargs=2, action="append", default=[],
                   metavar=("NIVEL", "ARQUIVO"),
                   help="exportação do nível NIVEL, quando o retorno é maior que zero")
    p.add_argument("--data-hora", metavar="DATA_HORA",
                   help="data e hora da submissão, ISO 8601; obrigatória com resultado, sem "
                        "padrão")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")
    grupo("fidelidade", "conjunto derivado contra a execução direta")
    p = novo("fidelidade", "medir", "compara o conjunto derivado com a execução direta",
             "busca.fidelidade", "cmd_fidelidade")
    p.add_argument("base", metavar="BASE")
    p.add_argument("expressao", metavar="EXPRESSAO")
    p.add_argument("arquivo", metavar="ARQUIVO", nargs="?", default=None,
                   help="exportação da execução direta (padrão: a registrada da expressão "
                        "na base)")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")
    grupo("sensibilidade", f"perda da {C.EXPRESSAO_CONTROLE} para a executada, análise da "
          "perda e simulação da executada ampliada")
    p = novo("sensibilidade", "medir", f"mede a perda da {C.EXPRESSAO_CONTROLE} para a executada e "
             "grava a amostra a classificar. A amostra fica em `[execucao] sensibilidade`, "
             "com `elegivel` vazio, `yes` ou `no`; o `resumo` é o link para a visão de "
             "leitura em temporários e permanece em toda entrada, inclusive classificada",
             "busca.sensibilidade", "cmd_sensibilidade")
    p.add_argument("base", metavar="BASE", nargs="?", default=None,
                   help="sigla da base; sem ela, todas as bases")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")
    p = novo("sensibilidade", "diagnosticar", "analisa a perda da sensibilidade: facetas "
             "reconhecidas na amostra classificada, termos candidatos (gravados em "
             "`[saidas] candidatos`) e palavras-chave excluídas; não altera string, protocolo "
             "nem fonte. A simulação de termos é de `sensibilidade simular`",
             "busca.simulacao", "cmd_diagnosticar")
    p.add_argument("base", metavar="BASE")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")
    p = novo("sensibilidade", "simular", "simula a executada ampliada pelos termos de "
             "--termo sobre os registros da perda e relata, para o conjunto e para cada termo, "
             "os elegíveis e não elegíveis da amostra recuperados e o acréscimo; exige ao "
             "menos um --termo e não grava arquivo. A análise da perda é de "
             "`sensibilidade diagnosticar`", "busca.simulacao", "cmd_simular")
    p.add_argument("base", metavar="BASE")
    p.add_argument("--termo", nargs=2, action="append", default=[],
                   metavar=("FCTn", "TERMO"),
                   help="termo a acrescentar à faceta não âncora FCTn na simulação; repetível "
                        "e obrigatório")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")
    grupo("indicadores", "relatório dos indicadores de qualidade")
    p = novo("indicadores", "gerar", "calcula os indicadores de qualidade da busca "
             "(recuperação das sementes, calibração, sensibilidade, fração elegível, "
             "fidelidade, fração cega e integridade), com numerador, denominador, limiar e "
             "origem, imprime e grava o relatório regenerável em `[saidas] indicadores`; sem "
             "BASE, cobre todas as bases da tabela e a união. Confere com o Zotero cada "
             "cópia de execução de que precisa antes de calcular, sem "
             "consultar a OpenAlex nem o Crossref; com --force, baixa de novo",
             "busca.indicadores", "cmd_indicadores")
    p.add_argument("sigla", metavar="BASE", nargs="?", default=None,
                   help="sigla da base; sem ela, todas as bases e a união")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")
    p.add_argument("--json", action="store_true",
                   help="emite os registros dos indicadores em JSON no stdout; o relatório "
                        "Markdown continua sendo gravado em `[saidas] indicadores`")

    grupo("base", "preparação da busca na base: pasta da base e procedimento de busca")
    p = novo("base", "iniciar", "cria a pasta de uma base já registrada no protocolo, com "
             "adaptador.toml, sondagens.toml e estrategia.toml, o derivável preenchido e os "
             "campos não deriváveis marcados PENDENTE; não cria o procedimento.md e não "
             "sobrescreve pasta existente", "adaptadores", "cmd_iniciar")
    p.add_argument("sigla", metavar="BASE")
    grupo("sondagem", "sondagem de sintaxe: roteiro, registro, folha de sessão e lote")
    p = novo("sondagem", "executar", "sem --retorno, imprime o roteiro completo da sondagem "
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
             "sondagens", "cmd_executar")
    p.add_argument("sigla", metavar="BASE")
    p.add_argument("sondagem", metavar="SDn", nargs="?", default=None)
    p.add_argument("--retorno", action="append", type=int, default=[], metavar="RETORNO",
                   help="retorno exibido, uma vez por consulta declarada, na ordem; com ele, "
                        "o comando registra")
    p.add_argument("--leitura", type=int, metavar="LEITURA",
                   help="número da leitura observada (1, 2, …); dispensado quando a leitura é "
                        "calculada; diferente da calculada, só a inconclusiva, com "
                        "--observacao")
    p.add_argument("--conferido", action="store_true",
                   help="a conferência qualitativa (`conferir`) da leitura calculada foi "
                        "feita e se confirmou")
    p.add_argument("--folha", nargs="*", metavar="SDn", default=None,
                   help="grava a folha de sessão das sondagens dadas ou, sem elas, das sem "
                        "resultado registrado, na ordem da §7, com o texto de cada consulta, "
                        "o `conferir` de cada leitura e os campos a preencher; não "
                        "sobrescreve sem --substituir")
    p.add_argument("--substituir", action="store_true",
                   help="com --folha, sobrescreve a folha existente")
    p.add_argument("--lote", metavar="ARQUIVO",
                   help="registra as sondagens preenchidas da folha ARQUIVO pelas regras do "
                        "registro individual, numa só gravação do bloco; uma recusa impede "
                        "todas, e a saída as lista com o código mais grave; a sondagem sem "
                        "retorno é ignorada e listada")
    p.add_argument("--data-hora", metavar="DATA_HORA",
                   help="data e hora da sondagem, ISO 8601; obrigatório no registro, sem "
                        "padrão: o registro costuma ser posterior à sondagem")
    # Opção retirada: aceita pelo parser só para ser recusada com USO e a mensagem que
    # remete ao resultado como evidência; não aparece na ajuda.
    p.add_argument("--evidencia", action="append", default=[], help=argparse.SUPPRESS)
    p.add_argument("--mensagem", nargs=2, action="append", default=[],
                   metavar=("CONSULTA", "TEXTO"),
                   help="mensagem exibida pela interface na consulta CONSULTA (número da "
                        "consulta; ex.: \"No results matched your query.\"); repetível")
    p.add_argument("--exportacao", metavar="ARQUIVO",
                   help="exportação usada na sondagem, dentro de [temporarios] pasta; o "
                        "comando grava o nome, o SHA-256 e as contagens calculadas dela")
    p.add_argument("--submetido", nargs=2, action="append", default=[],
                   metavar=("CONSULTA", "TEXTO"),
                   help="texto efetivamente submetido na consulta CONSULTA, quando difere do "
                        "declarado")
    p.add_argument("--observacao", default=None, metavar="TEXTO", help="observação livre")
    p = novo("base", "gerar", "gera o procedimento de busca da base BASE (sem BASE, de "
             "todas as bases da tabela do protocolo) e exibe a diferença para o gravado, por "
             "seção, com as variantes do engine, as formas de número e a origem; sem "
             "--gravar, nada é gravado. O "
             "procedimento (`procedimento.md` da pasta da base, `[execucao] buscas`) é "
             "saída: editam-se adaptador.toml, sondagens.toml e estrategia.toml, nunca o "
             "procedimento", "adaptadores", "cmd_gerar")
    p.add_argument("sigla", metavar="BASE", nargs="?", default=None,
                   help="sigla da base; sem ela, todas as bases")
    p.add_argument("--gravar", action="store_true",
                   help="substitui o procedimento inteiro, de forma atômica, depois de reler "
                        "as fontes; recusado com leitura reprovada, flexão indecidível ou "
                        "fonte alterada durante a execução")

    grupo("execucoes", "execuções da busca: importação da exportação e reobtenção do cache")
    p = novo("execucoes", "importar", "importa a exportação de uma execução para a coleção da "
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
             "busca.execucao", "cmd_importar")
    p.add_argument("base", metavar="BASE", nargs="?", default=None,
                   help="sigla da tabela de bases")
    p.add_argument("expressao", metavar="EXPRESSAO", nargs="?", default=None,
                   help="identificador da expressão no protocolo")
    p.add_argument("arquivo", metavar="ARQUIVO", nargs="?", default=None,
                   help="exportação da consulta; dispensável só com --retorno 0, quando a "
                        "consulta não retornou registro")
    p.add_argument("--lote", metavar="MANIFESTO",
                   help="manifesto TOML das execuções; exclui os argumentos e as opções da "
                        "importação individual")
    p.add_argument("--retorno", type=int, default=None, metavar="RETORNO",
                   help="retorno que a base exibiu; obrigatório sem --lote, e zero dispensa "
                        "ARQUIVO")
    p.add_argument("--data-hora", metavar="DATA_HORA",
                   help="data e hora da consulta, ISO 8601 (padrão: agora)")
    p.add_argument("--texto", metavar="TEXTO",
                   help="texto completo submetido, quando difere do vigente na fonte da base")
    p.add_argument("--filtro", action="append", default=[], metavar="CAMPO=VALOR",
                   help="filtro aplicado (ano, idioma, tipo documental…), repetível; "
                        "exige --sem-filtro quando a execução não aplica nenhum")
    p.add_argument("--sem-filtro", action="store_true",
                   help="declara a execução sem filtro aplicado; grava `filtros` vazio. "
                        "Exclui --filtro")
    p.add_argument("--justificar", default="", metavar="TEXTO",
                   help="motivo aceito para retorno declarado divergente do arquivo")
    p = novo("execucoes", "obter", "recompõe o cache da execução a partir da coleção viva e "
             "dos itens que a deduplicação moveu, exigindo os `registros_lidos` do registro; "
             "a exportação é reobtida da coleção da execução e gravada no cache",
             "busca.execucao", "cmd_obter")
    p.add_argument("base", metavar="BASE", help="sigla da base")
    p.add_argument("expressao", metavar="EXPRESSAO",
                   help="identificador da expressão no protocolo")
    p.add_argument("--execucao", metavar="ID",
                   help="id da execução, quando há mais de uma da expressão")
    p = novo("execucoes", "versoes", "calcula a versão ativa por base e expressão e lista as "
             "execuções ativas, vencidas e expurgadas, com data e identificador, e as "
             "divergências entre o estado gravado e o calculado; sem --gravar, nada é gravado "
             "no registro nem no Zotero", "busca.execucao", "cmd_versoes")
    p.add_argument("base", metavar="BASE", nargs="?", default=None,
                   help="sigla da tabela de bases")
    p.add_argument("expressao", metavar="EXPRESSAO", nargs="?", default=None,
                   help="identificador da expressão no protocolo")
    p.add_argument("--gravar", action="store_true",
                   help="grava `estado` de cada execução e move as coleções vencidas para "
                        "`obsoletas`; sem a opção, só mostra o plano")
    p = novo("execucoes", "expurgar", "planeja e, com --gravar, apaga os itens exclusivos e as "
             "coleções das execuções vencidas do escopo, preservando item compartilhado, de "
             "`duplicatas` e de sementes; sem --gravar, nada é apagado", "busca.execucao",
             "cmd_expurgar")
    p.add_argument("base", metavar="BASE", nargs="?", default=None,
                   help="sigla da tabela de bases")
    p.add_argument("expressao", metavar="EXPRESSAO", nargs="?", default=None,
                   help="identificador da expressão no protocolo")
    p.add_argument("--gravar", action="store_true",
                   help="apaga os itens e as coleções e grava `estado` `expurgada`; sem a "
                        "opção, só mostra o plano")

    grupo("registros", "registros das execuções: deduplicação, complemento dos campos vazios "
          "e derivação com facetas, expressões, marca de duplicata e ordem")
    p = novo("registros", "deduplicar", "planeja a deduplicação por DOI ou título "
             "normalizado das coleções de execução; sem --gravar, nada é movido nem gravado",
             "busca.deduplicacao", "cmd_deduplicar")
    p.add_argument("--gravar", action="store_true",
                   help="move as duplicatas para a subcoleção `duplicatas` e grava as "
                        "contagens")
    p = novo("registros", "complementar", "planeja e, com --gravar, preenche no item do "
             "Zotero o resumo, as palavras-chave e o idioma vazios, a partir da OpenAlex "
             "(resumo, palavras-chave e idioma) e do Crossref (resumo), consultando só o campo "
             "vazio de cada DOI e gravando com proveniência no `Extra`; sem --gravar, nada "
             "consulta nem grava", "busca.complemento", "cmd_complementar")
    p.add_argument("base", metavar="BASE", nargs="?", default=None,
                   help="sigla da base; o alvo são as coleções das execuções válidas dela")
    p.add_argument("expressao", metavar="EXPRESSAO", nargs="?", default=None,
                   help="restringe as execuções à expressão, com o alvo BASE")
    p.add_argument("--execucao", metavar="ID", default=None,
                   help="restringe a uma execução registrada da base (ex.: EX3)")
    p.add_argument("--colecao", metavar="CHAVE", default=None,
                   help="alvo: os itens de topo da coleção do Zotero")
    p.add_argument("--item", metavar="CHAVE", default=None,
                   help="alvo: um único item do Zotero")
    p.add_argument("--biblioteca", metavar="BIBLIOTECA", default=None,
                   help="biblioteca do alvo (padrão: a das buscas)")
    p.add_argument("--campos", metavar="CAMPOS", default=None,
                   help="campos a completar, separados por vírgula (padrão: [metadados] "
                        "campos): resumo, palavras_chave, idioma")
    p.add_argument("--gravar", action="store_true",
                   help="consulta as fontes para os DOIs sem resultado e grava no Zotero, "
                        "com ponto de restauração e controle de versão")
    p = novo("registros", "derivar", "grava os registros (`registros.csv`, em `[saidas] "
             "registros`), com as facetas, as expressões, a marca `duplicata_de` da primeira "
             "passagem e a ordem; as contagens são de `expressoes derivar` e a ordem de "
             "filtragem é de `filtragem derivar`", "busca.derivacao", "cmd_registros_derivar")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")

    grupo("expressoes", "contagens das expressões de busca derivadas das execuções")
    p = novo("expressoes", "derivar", "grava as contagens das expressões não executadas "
             "(`contagens_busca.csv`, em `[saidas] contagens`); os registros são de "
             "`registros derivar` e a ordem de filtragem é de `filtragem derivar`",
             "busca.derivacao", "cmd_derivar")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")

    grupo("filtragem", "ordem de leitura da 1ª filtragem")
    p = novo("filtragem", "derivar", "grava a ordem de leitura da 1ª filtragem "
             "(`ordem_filtragem.csv`, em `[saidas] ordem_filtragem`); as contagens são de "
             "`expressoes derivar` e os registros são de `registros derivar`",
             "busca.derivacao", "cmd_filtragem_derivar")
    p.add_argument("--force", action="store_true",
                   help="baixa de novo as cópias de execução que o comando usa")

    grupo("corpus", "contagens do fluxograma PRISMA: a identificação vem do registro das "
          "execuções, e as etapas seguintes do mapeamento das coleções e etiquetas do Zotero")
    p = novo("corpus", "contar", "exibe os registros identificados por base e as duplicatas "
             "removidas (do registro das execuções ativas), os triados, os excluídos na "
             "triagem, os avaliados em texto completo, os excluídos no texto completo e os "
             "incluídos (das etapas mapeadas em `[execucao] mapeamento_zotero`); confere a "
             "inclusão de cada etapa na anterior e a triagem contra a identificação "
             "depurada, e sai REPROVADO sem corrigir nem gravar quando diverge; sem etapa "
             "mapeada, não acessa o Zotero", "auditoria_corpus.contagem", "cmd_contar")
    p.add_argument("--json", action="store_true",
                   help="emite as contagens e a origem de cada uma em JSON no stdout")
    p.add_argument("--gravar", action="store_true",
                   help="grava em `[execucao] instantaneo_prisma` a origem e as chaves "
                        "ordenadas de cada etapa mapeada, com a data e hora; com divergência, "
                        "nada é gravado")
    p.add_argument("--instantaneo", action="store_true",
                   help="calcula as contagens do registro e do instantâneo gravado, sem "
                        "acessar o Zotero; exclui --gravar")

    return ap, grupos


def _mensagem(e, ctx):
    if isinstance(e, erros.ConfiguracaoInvalida):
        return f"Configuração inválida — {e}"
    if isinstance(e, erros.ProtocoloInvalido):
        if ctx is None:
            onde = ""
        elif e.documento == SEMENTES:
            onde = f" ({ctx.caminho_sementes})"
        elif e.documento == AVALIACAO:
            onde = f" ({ctx.caminho_avaliacao})"
        else:
            chave = next((c for c in CHAVES_PROTOCOLO if DOC[c] == e.documento), None)
            onde = f" ({ctx.caminhos_do_protocolo[chave]})" if chave else ""
        return f"Protocolo ilegível{onde} — {e}"
    if isinstance(e, erros.DadosInvalidos):
        return f"Dados ausentes ou ilegíveis — {e}"
    if isinstance(e, erros.FonteExterna):
        return f"Fonte externa interrompida — {e}"
    return str(e)


def _fecha(codigo, como_json=False):
    """Imprime a linha final no destino que não corrompe o JSON.

    O código de saída já é o canal de status. Com `--json`, o stdout é reservado ao objeto
    legível por máquina; a linha que nomeia o código vai para o stderr.
    """
    if codigo == Saida.OK:
        return
    print(linha_final(codigo), file=sys.stderr if como_json else sys.stdout)


def main(argv=None):
    ap, grupos = _parser()
    a = ap.parse_args(argv)
    executa = getattr(a, "executa", None)
    if executa is None:
        argv = sys.argv[1:] if argv is None else argv
        grupo = grupos.get(argv[0]) if argv else None
        (grupo or ap).print_help(sys.stdout)
        print(linha_final(Saida.USO))
        return int(Saida.USO)
    from .contexto import Contexto                                  # noqa: PLC0415
    ctx = None
    como_json = bool(getattr(a, "json", False))
    try:
        if executa.contexto:
            ctx = Contexto.carrega(
                copia=bool(getattr(a, "copia", False)),
                saida=(lambda linha: print(linha, file=sys.stderr)) if como_json else print)
        codigo = Saida(executa(ctx, a))
    except erros.ErroRSL as e:
        mensagem = _mensagem(e, ctx)
        if como_json:
            print(json.dumps({"erro": mensagem, "codigo": int(e.codigo)},
                             ensure_ascii=False, indent=2))
        else:
            print(mensagem)
        codigo = e.codigo
    _fecha(codigo, como_json)
    return int(codigo)


if __name__ == "__main__":
    sys.exit(main())
