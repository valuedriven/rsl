"""Gramática do protocolo, da fonte do procedimento de busca de cada base, do arquivo de
sementes, do arquivo de exceções de flexão, do resultado de sondagem e do arquivo de
avaliação: a única fonte dos literais de forma. Declara também o esqueleto e o texto fixo do
procedimento gerado.

Cada elemento declara o que o leitor exige de um documento — seção, tabela, coluna, rótulo
de linha, marcador, forma de identificador, frase-padrão de onde se lê um parâmetro, domínio
de valores. Os leitores recebem o elemento, não o literal, e a reprovação nomeia o elemento
com o mesmo rótulo que `python3 -m rsl gramatica mostrar` exibe.

A gramática descreve a FORMA. Valor do projeto — sigla de base, faceta existente, limiar,
idioma, composição — não entra aqui: vem do protocolo ou do `config.toml`.

Nível de exigência:
  exigido   ausente ou fora da forma, a leitura reprova com PROTOCOLO_ILEGIVEL;
  opcional  ausente, vale o padrão do config.toml ou a ausência é relatada pela conferência;
            presente e fora da forma, reprova com PROTOCOLO_ILEGIVEL.

O autoteste percorre os elementos exigidos e, para cada um, gera uma cópia sem ele ou com
ele deformado: elemento exigido sem gerador de defeito faz o autoteste falhar.
"""

import re

from .erros import ProtocoloInvalido
from .dominio.esquema import (A_DEFINIR, CAMPOS_DE_IDENTIFICACAO, CALCULADO,
                              ELEMENTOS, EXIGIDO, OPCIONAL, PROSA, CampoCalculado,
                              CampoFonte, CampoToml, Dominio, Elemento, FrasePadrao,
                              Identificador, Marcador, RotuloLinha, Secao, Tabela,
                              TabelaFonte, TabelaToml, TrechoRegra, rotulo_da_celula,
                              valida_esquema)

# Papéis da expressão: nome na chave e no JSON, e forma por extenso na ajuda e nos relatórios.
PAPEL_EXECUTADA = "executada"
PAPEL_CONTROLE = "controle"
EXPRESSAO_CONTROLE = "expressão de controle"

PROTOCOLO = "protocolo"
FONTE = "fonte do procedimento de busca"
SEMENTES = "arquivo de sementes"
TERMOS = "arquivo de termos"
CONSULTAS = "registro de consultas terminológicas"
SONDAGEM = "bloco de resultados do sondagens.toml"
AVALIACAO = "arquivo de avaliação"
DOCUMENTOS = (PROTOCOLO, FONTE, SEMENTES, TERMOS, CONSULTAS, SONDAGEM, AVALIACAO)
# O procedimento de busca de cada base é saída de geração: não tem grupo no contrato.
PROCEDIMENTO = "procedimento de busca"

# Categorias de `[[sintaxe]]` do adaptador: domínio também da escada de ajuste do protocolo.
CATEGORIAS = ("campos", "operadores", "frase", "truncamento", "lematizacao", "proximidade",
              "agrupamento", "limite_consulta", "limite_retorno", "limite_exportacao",
              "filtros", "vocabulario_controlado", "idioma_indexacao", "exportacao")

# ======================================================================== protocolo
P = PROTOCOLO

S_QUESTAO = Secao("questao", P, "Questão de revisão", 2)
S_QGR = Secao("questao_geral", P, "Questão geral de revisão", 3, pai=S_QUESTAO)
S_QER = Secao("questoes_especificas", P, "Questões específicas de revisão", 3, pai=S_QUESTAO)
I_QER = Identificador("qer", P, S_QER, "QER",
                      descricao="item `- QERn: <questão>`; fora da sequência, reprova")

S_FACETAS = Secao("facetas", P, "Facetas da questão de revisão", 2)
I_FCT = Identificador("fct", P, S_FACETAS, "FCT")
# Valor do documento, sem distinção de caixa → a faceta é âncora obrigatória.

S_INSTRUMENTOS = Secao("instrumentos", P, "Instrumentos para controle terminológico", 2)
# Marcador do Caminho trocado pelo código do idioma do termo: o endereço resolvido.
MARCADOR_IDIOMA = "{idioma}"
# Marcador do modelo de restrição a um DOI, trocado pelo DOI da semente em `recuperacao
# diagnosticar`. A forma da restrição difere entre as bases: nenhuma entra no código.
MARCADOR_DOI = "{doi}"
D_MODO = Dominio("modo", P, S_INSTRUMENTOS, "Modo",
                 {"Manual": "Manual", "Automático": "Automático"},
                 descricao="Automático: consultado pelo cliente TemaTres no endereço "
                           "resolvido do Caminho, qualquer que seja a sigla; Manual: linha "
                           "pendente de validação manual; fora do domínio reprova")
MODO_MANUAL, MODO_AUTOMATICO = D_MODO.valores

S_CONTROLE = Secao("controle", P, "Controle terminológico", 2)
# Cada tabela do controle terminológico (QT) fica sob um título de nível 3 que a liga a uma
# única faceta, com o mesmo número: `### QT2 (FCT2)`. O padrão casa todo título de nível 3
# da seção; a forma do texto do título é FORMA_TITULO_CT.
NIVEL_CT = 3
I_CT = Identificador("qt", P, S_CONTROLE, "QT", sequencia=False,
                     descricao="QTn tem o número da faceta FCTn do título; QT repetido "
                               "reprova")
# Primeira célula do cabeçalho de cada QT: a coluna dos rótulos de linha.
CAB_QUADRO = "Termo"
T_QUADRO = Tabela(
    "quadro", P, S_CONTROLE, (CAB_QUADRO, "<idioma>", "…"), modo="por_nome",
    linhas="uma linha por rótulo; termos separados por vírgula; célula vazia admitida",
    descricao="uma tabela por faceta, logo abaixo do seu título QT; a primeira célula do "
              f"cabeçalho é `{CAB_QUADRO}` (sem ênfase nem espaços nas pontas), e outra "
              "primeira célula, inclusive a do cabeçalho antigo `| FCTn | … |`, reprova; as "
              "demais células nomeiam os idiomas, os mesmos em todas as tabelas, em qualquer "
              "ordem; rótulo de linha desconhecido e célula com o separador antigo `\\- ` "
              "reprovam")
# Forma antiga da lista de termos (`\- termo \- termo`): reprova, em vez de virar um termo só.
# As linhas classificam o termo pela natureza dele, e a linha de cada termo resulta da
# recomendação e do aceite do ReT no registro da validação (`termos/decisao.py`).
R_LIVRE = RotuloLinha("livre", P, T_QUADRO, "Termo livre", "livre",
                      descricao="linha ausente ou repetida reprova")
R_DESCRITORES = RotuloLinha("descritores", P, T_QUADRO, "Descritores correspondentes",
                            "descritores", descricao=R_LIVRE.descricao)
R_RELACIONADOS = RotuloLinha("relacionados", P, T_QUADRO,
                             "Termos sinônimos ou relacionados", "relacionados",
                             descricao="linha ausente ou repetida reprova")
# As três linhas do quadro, na ordem da tabela: são as linhas que compõem a STR da faceta.
LINHAS_CT = (R_LIVRE, R_DESCRITORES, R_RELACIONADOS)


class MarcadorCelula(Elemento):
    """Conteúdo inteiro de uma célula que não é termo: lido à parte das listas de termos."""

    tipo = "marcador de célula"

    def __init__(self, nome, documento, tabela, texto, significado, onde,
                 exigencia=OPCIONAL, descricao="", alternativas=()):
        self.tabela = tabela
        self.texto = texto
        self.alternativas = tuple(alternativas)
        self.textos = (texto,) + self.alternativas
        self.significado = significado
        self.onde = onde
        super().__init__(nome, documento, exigencia, descricao, secao=tabela.secao)

    @property
    def rotulo(self):
        return f"marcador '{self.significado}' ({self._lista()}) da {self.tabela.rotulo}"

    def _lista(self):
        return " ou ".join(f"`{x}`" for x in self.textos)

    def forma(self):
        return f"{self._lista()} sozinho na célula   ({self.onde}; não é termo)"


# Decisão do ReT de que a célula de um idioma não tem versão do termo nativo. A língua nativa é
# o primeiro idioma do primeiro quadro. O marcador fica fora das listas de termos: não entra na
# STR, no registro da validação nem na padronização.
SEM_EQUIVALENTE = "—"
# Grafia alternativa do marcador, aceita por decisão do pesquisador (2026-12-01): o hífen,
# mais fácil de digitar. Só vale sozinho na célula; o hífen dentro de termo
# ("ensino-aprendizagem") é termo.
SEM_EQUIVALENTE_ALTERNATIVOS = ("-",)
MARCADORES_SEM_EQUIVALENTE = (SEM_EQUIVALENTE,) + SEM_EQUIVALENTE_ALTERNATIVOS
# Célula só com traços (hífen, traços tipográficos, sinal de menos): o que não é o marcador
# reprova, para que um traço digitado à mão não vire termo nem libere a célula sem querer.
SO_TRACOS = r"[-‐‑‒–—―−]+"
M_SEM_EQUIVALENTE = MarcadorCelula(
    "sem_equivalente", P, T_QUADRO, SEM_EQUIVALENTE, "sem equivalente",
    "admitido em célula de idioma que não é o nativo, em qualquer das três linhas",
    descricao="marcador ao lado de termo, marcador na coluna da língua nativa e célula só "
              "com outro traço", alternativas=SEM_EQUIVALENTE_ALTERNATIVOS)

S_STRINGS = Secao("strings", P, "Strings de busca por faceta", 2)
I_STR = Identificador("str", P, S_STRINGS, "STR", sequencia=False,
                      descricao="STRn tem de ser da faceta FCTn; uma string por faceta")
F_STRING = FrasePadrao("string", P, S_STRINGS, '("termo" OR "termo" OR …)',
                       r'"([^"]+)"',
                       descricao="termos entre aspas ligados por OR; resíduo fora desse "
                                 "padrão reprova")

S_EXPRESSOES = Secao("expressoes", P, "Expressões de busca", 2)
T_EXPRESSOES = Tabela(
    "expressoes", P, S_EXPRESSOES,
    ("ID", "Expressão", "Finalidade", "Modo de execução", "Uso dos resultados"),
    modo="exato",
    descricao="cabeçalho diferente reprova: as colunas são lidas pela posição. A composição "
              "está na coluna 'Expressão'; as demais são texto livre, de que nada se lê. "
              f"Executada e {EXPRESSAO_CONTROLE} são identificadas pela composição: nenhuma ou mais de uma "
              "candidata reprova")
I_EB = Identificador("eb", P, S_EXPRESSOES, "EB")
F_COMPOSICAO = FrasePadrao(
    "composicao", P, S_EXPRESSOES, "STRn AND STRn AND (STRn OR STRn)", r"STR\d+",
    descricao="AND em maiúsculas é a única conjunção; OR só entre parênteses, sem "
              "aninhamento; `+`, operador em minúscula ou OR fora de parênteses reprovam")
S_NOTAS = Secao("notas", P, "Notas operacionais", 3, exigencia=OPCIONAL, pai=S_EXPRESSOES,
                descricao="opcional e não lida; ausente não reprova: o conteúdo é texto "
                          "humano")

# Parâmetros de qualidade da busca: a tabela é a fonte dos limiares; sem ela, valem os
# padrões de `[padroes]`. As chaves são as do config.toml, para que `configuracao mostrar`
# ligue o valor do protocolo ao padrão sem tabela de correspondência.
S_PARAMETROS = Secao("parametros_qualidade", P, "Parâmetros de qualidade da busca", 3,
                     exigencia=OPCIONAL, pai=S_EXPRESSOES,
                     descricao="opcional; sem ela, valem os padrões de `[padroes]`")
PARAMETROS_QUALIDADE = {
    "limiar_recuperacao_sementes": "percentual",
    "sensibilidade": "dois percentuais (`5% a 15%`)",
    "divergencia_fidelidade": "percentual",
    "fracao_cega": "percentual",
    "capacidade_filtragem": "inteiro positivo de registros",
}
D_PARAMETRO = Dominio("parametro_qualidade", P, S_PARAMETROS, "Parâmetro",
                      {k: k for k in PARAMETROS_QUALIDADE}, exigencia=OPCIONAL,
                      formas=PARAMETROS_QUALIDADE,
                      descricao="chave de `[padroes]`; a forma do valor de cada uma está na "
                                "coluna Valor")
# Trechos que remetem à tabela: percentual neles reprova, porque seria segunda fonte. A
# coluna "Uso dos resultados" é a quinta da tabela de expressões (posição lida do cabeçalho).
COLUNA_USO = T_EXPRESSOES.colunas.index("Uso dos resultados")
TRECHO_USO_EB4 = TrechoRegra(
    "uso_eb4", P, S_EXPRESSOES, "coluna 'Uso dos resultados' da EB4",
    rf"^\|\s*{I_EB.prefixo}4\s*\|", coluna=COLUNA_USO, parametro="sensibilidade",
    descricao="a célula remete à tabela de parâmetros; percentual nela reprova")
TRECHO_USO_EB5 = TrechoRegra(
    "uso_eb5", P, S_EXPRESSOES, "coluna 'Uso dos resultados' da EB5",
    rf"^\|\s*{I_EB.prefixo}5\s*\|", coluna=COLUNA_USO, parametro="sensibilidade",
    descricao="a célula remete à tabela de parâmetros; percentual nela reprova")
TRECHO_NOTA_EB4 = TrechoRegra(
    "nota_eb4", P, S_NOTAS, "nota operacional da EB4",
    rf"^\|\s*{I_EB.prefixo}4\s*\|", coluna=1, parametro="sensibilidade",
    descricao="a nota remete à tabela de parâmetros; percentual nela reprova")

S_CRITERIOS = Secao("criterios", P, "Critérios de elegibilidade", 3)
# Nome da coluna de justificativa do critério, citado na reprovação da conferência.
COLUNA_JUSTIFICATIVA = "Justificativa"
I_CE = Identificador("ce", P, S_CRITERIOS, "CE")
# "Não aplicável": critério do modelo registrado só para documentação; não entra na seleção.
D_ACAO = Dominio("acao", P, S_CRITERIOS, "Ação",
                 {"Incluir": "Incluir", "Excluir": "Excluir", "Não aplicável": "Não aplicável"})
ACAO_INCLUIR, ACAO_EXCLUIR, ACAO_NAO_APLICAVEL = D_ACAO.valores
F_RECORTE = FrasePadrao(
    "recorte", P, S_CRITERIOS, "após o ano AAAA  (critério Incluir da dimensão do recorte)",
    r"após o ano\s+(\d{4})", exigencia=OPCIONAL,
    descricao="dimensão em `conferencia.dimensao_recorte`; sem o critério, vale "
              "`padroes.recorte_ano_min`; critério sem ano legível reprova")

S_FONTES = Secao("fontes", P, "Fontes de informação", 3)
# Orientação da busca: dimensões, orientação geral, escada de ajuste e regra de decisão.
# Opcional; quando existe, vem antes de "Bases de dados". A escada é a única fonte dos
# degraus que as variantes das bases citam.
# Títulos que o procedimento gerado e o protocolo legível citam como texto, e não como forma.
TITULO_OBJETIVOS = "Objetivos da pesquisa e nível de revocação"
TITULO_ACERVOS = "Acervos especiais"
TITULO_SEMENTES = "Conjunto-semente"
S_OBJETIVOS = Secao(
    "objetivos_revocacao", P, TITULO_OBJETIVOS, 4,
    exigencia=OPCIONAL, pai=S_FONTES,
    descricao="opcional; anterior a 'Bases de dados'; depois dela ou em outro nível reprova; "
              "sem ela, toda variante de revocação ou de precisão reprova por degrau sem escada")
D_DIMENSAO = Dominio("dimensao", P, S_OBJETIVOS, "Dimensão", {x: x for x in "ABCDE"},
                     exigencia=OPCIONAL)
D_ORIENTACAO = Dominio("orientacao", P, S_OBJETIVOS, "Orientação",
                       {"Revocação": "revocacao", "Precisão": "precisao",
                        "Equilíbrio": "equilibrio"}, exigencia=OPCIONAL)
S_ESCADA = Secao("escada", P, "Escada de ajuste", 5, exigencia=OPCIONAL, pai=S_OBJETIVOS,
                 descricao="opcional; filha da subseção da orientação")
I_DEGRAU_R = Identificador("degrau_revocacao", P, S_ESCADA, "R", exigencia=OPCIONAL,
                           descricao="degrau da classe `revocação`")
I_DEGRAU_P = Identificador("degrau_precisao", P, S_ESCADA, "P", exigencia=OPCIONAL,
                           descricao="degrau da classe `precisão`")
D_CLASSE_DEGRAU = Dominio("classe_degrau", P, S_ESCADA, "Classe",
                          {"revocação": "revocacao", "precisão": "precisao"},
                          exigencia=OPCIONAL)
D_CATEGORIA_DEGRAU = Dominio("categoria_degrau", P, S_ESCADA, "Categoria de sintaxe",
                             {c: c for c in CATEGORIAS}, exigencia=OPCIONAL,
                             descricao="categoria de `[[sintaxe]]` do adaptador, com ou sem "
                                       "crase; fora do domínio reprova")
PREFIXO_DA_CLASSE = {"revocacao": I_DEGRAU_R, "precisao": I_DEGRAU_P}
# Parâmetros que a regra de decisão cita pelo nome: sem o nome, a regra não remete à tabela.
# Nome antigo recusado → nome vigente: o leitor reprova nomeando o novo, sem alias.
PARAMETRO_RENOMEADO = {"capacidade_triagem": "capacidade_filtragem"}
PARAMETROS_DA_REGRA = ("limiar_recuperacao_sementes", "capacidade_filtragem")
TRECHO_ESCADA = TrechoRegra(
    "regra_escada", P, S_ESCADA, "Regra de decisão da escada", r"^Regra de decisão:",
    parametro="limiar_recuperacao_sementes", parametro_numero="capacidade_filtragem",
    descricao="exigida quando a escada existe; sem `limiar_recuperacao_sementes` ou "
              "`capacidade_filtragem` pelo nome, ou com percentual ou número de registros, "
              "reprova")
S_BASES = Secao("bases", P, "Bases de dados", 4, pai=S_FONTES)
I_BD = Identificador("bd", P, S_BASES, "BD")
F_ORDEM = FrasePadrao(
    "ordem_execucao", P, S_BASES, "Ordem de execução: <base>, <base> e <base>, nesta "
    "sequência.", r"Ordem de execução:\s*(.+?),?\s*nesta sequência\.?\s*",
    descricao="cada nome identifica uma só base pelo início do nome; ausente ou incompleta "
              "reprova")
MARCA_ORDEM = "Ordem de execução"
# O que fecha a frase da ordem, que o arquivo `fontes` guarda sem o rótulo nem o fecho.
SUFIXO_ORDEM = ", nesta sequência."
S_ACERVOS = Secao("acervos", P, TITULO_ACERVOS, 4, pai=S_FONTES)
S_SEMENTES = Secao("sementes", P, TITULO_SEMENTES, 4, pai=S_FONTES)
# A regra de ajuste remete à tabela de parâmetros; o valor não se repete nela.
TRECHO_REGRA = TrechoRegra(
    "regra_ajuste", P, S_SEMENTES, "Regra de ajuste do conjunto-semente",
    r"^-\s*(?:\*\*)?Regra de ajuste", parametro="limiar_recuperacao_sementes",
    descricao="a regra remete à tabela de parâmetros; percentual nela reprova")

# ============================================================== arquivo de sementes
# O caminho do arquivo vem do config.toml (`[protocolo] sementes`), não da gramática.
A = SEMENTES

TT_SEMENTES = TabelaToml(
    "sementes", A, "sementes",
    descricao="TOML inválido, tabela ausente ou vazia e campo desconhecido reprovam, "
              "nomeando a semente e o campo")


def _campo(chave, tipo_valor, descricao, exigencia=EXIGIDO):
    return CampoToml(f"sementes.{chave}", A, TT_SEMENTES, chave, tipo_valor,
                     exigencia=exigencia, descricao=descricao)


_OPC = "campo opcional: ausente equivale a vazio; presente e de outro tipo, reprova"
# Esquema mínimo: o controle e o juízo do pesquisador. Os dados bibliográficos, o resumo e as
# palavras-chave vêm do item da cópia da coleção do Zotero (`[temporarios] zotero`), ligado pelo
# DOI; os campos bibliográficos, `facetas` e `veiculo_conferido` reprovam como desconhecidos.
C_ID = _campo("id", "texto", "ausente, de outro tipo, fora da forma SEn, repetido ou fora "
                             "da sequência a partir de SE1, sem lacuna, reprova")
C_DOI = _campo("doi", "texto", "liga a semente ao item da cópia da coleção do Zotero "
                               "(`[temporarios] zotero`); ausente, vazio, fora da forma 10.x/… ou "
                               "repetido (sem distinção de caixa) reprova")
C_REFERENCIA_CURTA = _campo(
    "referencia_curta", "texto",
    "identificação legível, `<sobrenome do primeiro autor> <ano>: <início do título>`, conferida "
    "contra o item do Zotero por `documentos validar`; ausente reprova a leitura")
# Aferição.
C_BASES = _campo("bases", "lista de textos",
                 "siglas das bases que indexam a semente (indexação, não recuperação); "
                 "lista vazia, base que não é sigla da tabela de bases do protocolo (grafia "
                 "exata) e base repetida reprovam")
# Juízo e conferência do pesquisador.
C_ALINHAMENTO = _campo(
    "alinhamento_facetas", "tabela de textos",
    "tabela embutida { FCTn = \"frase\" }: por que a semente se alinha a cada faceta, juízo "
    "do pesquisador; chave fora da tabela de facetas ou frase vazia reprova; ausente ou vazia "
    "vira pendência", OPCIONAL)
C_VERIFICACAO = _campo("verificacao", "booleano",
                       "true: o pesquisador declara conferidos os dados bibliográficos do item "
                       "no Zotero; false ou ausente: conferência pendente (`pendencias "
                       "mostrar`); texto ou outro tipo reprova", OPCIONAL)
# `nota`: só informação relativa à revisão sistemática (limitação da semente para o teste ou
# pendência específica dela); não guarda dado bibliográfico, que fica no Zotero, nem o
# conteúdo do estudo, que vai ao alinhamento, nem registro de conferência ou de decisão.
C_NOTA = _campo("nota", "texto", _OPC, OPCIONAL)
# Campos bibliográficos retirados (fase 2): lidos do item do Zotero.
BIBLIOGRAFICOS = ("autores", "ano", "titulo", "veiculo", "volume", "numero", "paginas")

I_SE = Identificador("se", A, None, "SE", descricao="id fora da sequência reprova")
F_DOI = FrasePadrao("doi", A, None, "10.<prefixo>/<sufixo>  (no campo doi, sem `DOI:` nem "
                                    "URL)",
                    r"^10\.\d{4,9}/\S+$", exigencia=OPCIONAL,
                    descricao="doi presente fora da forma reprova")


# ============================================ arquivos do protocolo de busca (TOML)
# Um arquivo por entidade da revisão, cada um com o esquema fechado declarado aqui: tabelas,
# campos, tipo, exigência e domínio. O caminho vem de `[protocolo] <chave>`, e o documento de
# cada elemento é o rótulo da chave, que as mensagens nomeiam. Cada tabela leva o nome de
# exibição da tabela Markdown de que veio (decisão 1 da change `decomposicao-do-protocolo`):
# as mensagens, os requisitos e o protocolo legível o usam. Os campos que guardam texto humano
# (prosa) são marcados como tal; o leitor não extrai parâmetro deles.
CHAVES_PROTOCOLO = ("questoes", "controle_terminologico", "expressoes", "criterios",
                    "revocacao", "fontes", "procedimentos", "instrumentos")
DOC = {c: f"[protocolo] {c}" for c in CHAVES_PROTOCOLO}
# O que o protocolo ainda não decidiu, declarado em vez de omitido: campo exigido, sem lacuna
# silenciosa. Vale, sozinho, nas listas `registro` e `ferramenta`.

# Formas de identificador dos arquivos novos (`QERn`, `FCTn`, `STRn`, `EBn`, `CEn` e `BDn`
# são as declaradas acima); numeração em sequência a partir de 1, sem lacuna.
I_PROC = Identificador("procedimento", DOC["procedimentos"], None, "P")
I_INSTR = Identificador("instrumento", DOC["instrumentos"], None, "I")
I_FERR = Identificador("ferramenta", DOC["instrumentos"], None, "F")


# Campos que identificam o item de uma tabela de lista, na ordem em que a mensagem os escolhe.


def _tabela(chave_doc, chave, exibicao, exigencia=EXIGIDO, descricao="", minimo=1):
    return TabelaFonte(f"{chave_doc}.{chave}", DOC[chave_doc], chave, multipla=True,
                       exigencia=exigencia, descricao=descricao, minimo=minimo,
                       exibicao=exibicao)


def _raiz(chave_doc):
    return TabelaFonte(f"{chave_doc}.raiz", DOC[chave_doc], "",
                       descricao="campos do nível do arquivo")


# ---- [protocolo] questoes
T_Q_RAIZ = _raiz("questoes")
CampoFonte(T_Q_RAIZ, "questao_geral", "texto",
           descricao="a questão geral de revisão (QGR); vazia reprova")
CampoFonte(T_Q_RAIZ, "estrutura", "texto",
           descricao=f"{PROSA}; a explicação da estrutura da questão (PCC); vazia reprova")
T_Q_ESPECIFICAS = _tabela("questoes", "especificas", "Questões específicas de revisão",
                          descricao="ao menos uma; identificador fora de QERn ou da "
                                    "sequência e texto vazio reprovam")
CampoFonte(T_Q_ESPECIFICAS, "id", "texto", descricao=I_QER.forma())
CampoFonte(T_Q_ESPECIFICAS, "texto", "texto")
T_Q_FACETAS = _tabela("questoes", "facetas", "Facetas da questão de revisão",
                      descricao="nome vazio, identificador fora de FCTn ou da sequência e "
                                "nenhuma faceta âncora reprovam")
CampoFonte(T_Q_FACETAS, "id", "texto", descricao=I_FCT.forma())
CampoFonte(T_Q_FACETAS, "nome", "texto", descricao="o texto inteiro; hífen pertence ao nome")
CampoFonte(T_Q_FACETAS, "ancora", "booleano",
           descricao="true: a faceta é âncora obrigatória; texto ou outro tipo reprova")

# ---- [protocolo] controle_terminologico
T_CT_RAIZ = _raiz("controle_terminologico")
T_CT_QUADROS = _tabela(
    "controle_terminologico", "quadros", "Controle terminológico",
    descricao="um por faceta da tabela de facetas; quadro ausente, repetido ou de faceta "
              "inexistente, linha ausente, idioma divergente entre facetas e campo de "
              "decisão sobre termo (pertence a `[protocolo] termos`) reprovam")
CampoFonte(T_CT_QUADROS, "faceta", "texto", descricao="FCTn da tabela de facetas")
for _linha in LINHAS_CT:
    CampoFonte(T_CT_QUADROS, _linha.interno, "tabela de listas",
               descricao=f"{_linha.rotulo}: {{ idioma = [termos] }}; o mesmo conjunto de "
                         f"idiomas em todas as facetas; `{SEM_EQUIVALENTE}` é o único "
                         f"elemento da lista sem equivalente")
# A decisão do pesquisador sobre o termo não fica no quadro: fica em `[protocolo] termos`.
for _campo in ("aceite", "aceite_ReT", "recusa_padronizacao", "termo_adotado", "equivale",
               "nota_escopo", "contagem", "formas", "origem"):
    T_CT_QUADROS.retirados[_campo] = ("a decisão sobre o termo fica em `[protocolo] termos`, "
                                      "e não no quadro")
T_CT_INSTRUMENTOS = _tabela(
    "controle_terminologico", "instrumentos", "Instrumentos para controle terminológico",
    descricao="campo vazio, sigla repetida, caminho que não é URL http(s), marcador entre "
              f"chaves diferente de {MARCADOR_IDIOMA}, idioma fora do quadro, faceta "
              "inexistente e faceta sem instrumento reprovam")
CampoFonte(T_CT_INSTRUMENTOS, "sigla", "texto")
CampoFonte(T_CT_INSTRUMENTOS, "instrumento", "texto")
CampoFonte(T_CT_INSTRUMENTOS, "modo", "texto", dominio=D_MODO.valores)
CampoFonte(T_CT_INSTRUMENTOS, "caminho", "texto",
           descricao=f"endereço do serviço; admite o marcador {MARCADOR_IDIOMA}")
CampoFonte(T_CT_INSTRUMENTOS, "idiomas", "lista de textos")
CampoFonte(T_CT_INSTRUMENTOS, "facetas", "lista de textos")

# ---- [protocolo] expressoes
T_E_RAIZ = _raiz("expressoes")
T_E_STRINGS = _tabela("expressoes", "strings", "Strings de busca por faceta",
                      descricao="uma por faceta; identificador fora de STRn, faceta "
                                "inexistente e string fora da forma reprovam")
CampoFonte(T_E_STRINGS, "id", "texto", descricao=I_STR.forma())
CampoFonte(T_E_STRINGS, "faceta", "texto")
CampoFonte(T_E_STRINGS, "string", "texto", descricao=f"forma: {F_STRING.texto}")
T_E_EXPRESSOES = _tabela("expressoes", "expressoes", "Expressões de busca")
CampoFonte(T_E_EXPRESSOES, "id", "texto", descricao=I_EB.forma())
CampoFonte(T_E_EXPRESSOES, "composicao", "texto",
           descricao=f"composição por STR, `AND`, `OR` e parênteses; {F_COMPOSICAO.texto}")
CampoFonte(T_E_EXPRESSOES, "finalidade", "texto", descricao=PROSA)
CampoFonte(T_E_EXPRESSOES, "modo_execucao", "texto", descricao=PROSA)
CampoFonte(T_E_EXPRESSOES, "uso_resultados", "texto",
           descricao=f"{PROSA}; o da EB4 e o da EB5 citam o parâmetro `sensibilidade` pelo "
                     f"nome, sem repetir o valor")
T_E_NOTAS = _tabela("expressoes", "notas", "Notas operacionais", exigencia=OPCIONAL, minimo=0,
                    descricao="opcional; a nota da EB4 cita o parâmetro `sensibilidade` "
                              "pelo nome, sem repetir o valor")
CampoFonte(T_E_NOTAS, "item", "texto",
           descricao="a expressão ou a faixa de expressões a que a nota se refere")
CampoFonte(T_E_NOTAS, "regra", "texto", descricao=PROSA)
T_E_PARAMETROS = _tabela(
    "expressoes", "parametros", "Parâmetros de qualidade da busca", exigencia=OPCIONAL,
    minimo=0,
    descricao="opcional; chave fora das admitidas, valor ilegível, fora de 0–100% ou faixa "
              "invertida reprovam")
CampoFonte(T_E_PARAMETROS, "parametro", "texto", dominio=D_PARAMETRO.valores,
           descricao="chave de `[padroes]`; forma do valor: "
                     + "; ".join(f"{k}: {v}" for k, v in PARAMETROS_QUALIDADE.items()))
CampoFonte(T_E_PARAMETROS, "valor", "texto",
           descricao="o valor na forma do parâmetro (`80%`, `5% a 15%`, `2000`)")
CampoFonte(T_E_PARAMETROS, "uso", "texto", descricao=PROSA)

# ---- [protocolo] criterios
T_C_RAIZ = _raiz("criterios")
T_C_CRITERIOS = _tabela("criterios", "criterios", "Critérios de elegibilidade",
                        descricao="identificador fora de CEn ou da sequência e ação fora do "
                                  "domínio reprovam")
CampoFonte(T_C_CRITERIOS, "id", "texto", descricao=I_CE.forma())
CampoFonte(T_C_CRITERIOS, "dimensao", "texto",
           descricao="declarada em cada critério; valores admitidos em "
                     "`conferencia.dimensoes_criterio`")
CampoFonte(T_C_CRITERIOS, "acao", "texto", dominio=D_ACAO.valores)
CampoFonte(T_C_CRITERIOS, "criterio", "texto",
           descricao=f"o critério; o de recorte traz `{F_RECORTE.texto}`")
CampoFonte(T_C_CRITERIOS, "justificativa", "texto", descricao=PROSA)

# ---- [protocolo] revocacao
T_R_RAIZ = _raiz("revocacao")
CampoFonte(T_R_RAIZ, "orientacao_geral", "texto", dominio=D_ORIENTACAO.valores,
           descricao="fora do domínio ou vazia reprova")
CampoFonte(T_R_RAIZ, "escada_ordem", "texto", OPCIONAL,
           descricao=f"{PROSA}; a ordem dos degraus")
CampoFonte(T_R_RAIZ, "escada_regra", "texto", OPCIONAL,
           descricao=f"{PROSA}; a regra de decisão cita {', '.join(PARAMETROS_DA_REGRA)} "
                     f"pelo nome, sem repetir o valor")
T_R_DIMENSOES = _tabela("revocacao", "dimensoes", "Objetivos da pesquisa e nível de revocação",
                        descricao="dimensão ausente ou repetida (de A a E) e orientação "
                                  "fora do domínio reprovam")
CampoFonte(T_R_DIMENSOES, "id", "texto", dominio=D_DIMENSAO.valores)
CampoFonte(T_R_DIMENSOES, "situacao", "texto", descricao=PROSA)
CampoFonte(T_R_DIMENSOES, "orientacao", "texto", dominio=D_ORIENTACAO.valores)
CampoFonte(T_R_DIMENSOES, "onde", "texto", descricao=PROSA)
T_R_ESCADA = _tabela("revocacao", "escada", "Escada de ajuste", exigencia=OPCIONAL, minimo=0,
                     descricao="opcional; degrau repetido, prefixo incoerente com a classe, "
                               "lacuna na numeração e categoria fora do domínio reprovam")
CampoFonte(T_R_ESCADA, "degrau", "texto",
           descricao=f"{I_DEGRAU_R.forma()} (revocação) ou {I_DEGRAU_P.forma()} (precisão)")
CampoFonte(T_R_ESCADA, "classe", "texto", dominio=D_CLASSE_DEGRAU.valores)
CampoFonte(T_R_ESCADA, "ajuste", "texto", descricao=PROSA)
CampoFonte(T_R_ESCADA, "categoria", "texto", dominio=D_CATEGORIA_DEGRAU.valores)
CampoFonte(T_R_ESCADA, "efeito", "texto", descricao=PROSA)

# ---- [protocolo] fontes
T_F_RAIZ = _raiz("fontes")
CampoFonte(T_F_RAIZ, "ordem_execucao", "texto",
           descricao=f"{PROSA}; a ordem em que as bases se executam")
CampoFonte(T_F_RAIZ, "via_de_acesso", "texto", descricao=PROSA)
CampoFonte(T_F_RAIZ, "acervos_especiais", "texto", descricao=PROSA)
CampoFonte(T_F_RAIZ, "acervos_pessoais", "texto", OPCIONAL, descricao=PROSA)
CampoFonte(T_F_RAIZ, "conjunto_semente", "texto",
           descricao=f"{PROSA}; as regras da taxa de recuperação; o trecho que aplica o "
                     f"limiar cita o parâmetro `limiar_recuperacao_sementes` pelo nome")
T_F_BASES = _tabela("fontes", "bases", "Bases de dados",
                    descricao="identificador fora de BDn ou da sequência, sigla vazia ou "
                              "repetida reprovam")
CampoFonte(T_F_BASES, "id", "texto", descricao=I_BD.forma())
CampoFonte(T_F_BASES, "sigla", "texto")
CampoFonte(T_F_BASES, "nome", "texto")
CampoFonte(T_F_BASES, "justificativa", "texto", descricao=PROSA)

# ---- [protocolo] procedimentos
T_P_RAIZ = _raiz("procedimentos")
T_P_PROCEDIMENTOS = _tabela("procedimentos", "procedimentos", "Procedimentos",
                            descricao="identificador fora de Pn ou da sequência reprova")
CampoFonte(T_P_PROCEDIMENTOS, "id", "texto", descricao=I_PROC.forma())
CampoFonte(T_P_PROCEDIMENTOS, "etapa", "texto")
CampoFonte(T_P_PROCEDIMENTOS, "acao", "texto", descricao=PROSA)
# A alocação de pessoas não é do protocolo: fica no plano (arquivo de tarefas a criar;
# pendência PD47), por decisão do pesquisador (2026-12-09).
T_P_PROCEDIMENTOS.retirados["responsavel"] = ("a alocação de pessoas fica no plano "
                                              "(`[gestao.plano]`), e não no protocolo")
CampoFonte(T_P_PROCEDIMENTOS, "registro", "lista de textos",
           descricao=f"instrumentos ({I_INSTR.prefixo}n) do registro; id inexistente reprova; "
                     f"`{A_DEFINIR}` é o único elemento da lista que ainda não decidiu")
CampoFonte(T_P_PROCEDIMENTOS, "ferramenta", "lista de textos",
           descricao=f"ferramentas ({I_FERR.prefixo}n); id inexistente reprova; "
                     f"`{A_DEFINIR}` é o único elemento da lista que ainda não decidiu")

# ---- [protocolo] instrumentos
T_I_RAIZ = _raiz("instrumentos")
CampoFonte(T_I_RAIZ, "extracao", "texto",
           descricao=f"{PROSA}; a orientação de extração dos dados")
T_I_INSTRUMENTOS = _tabela("instrumentos", "instrumentos", "Instrumentos",
                           descricao="identificador fora de In ou da sequência reprova")
CampoFonte(T_I_INSTRUMENTOS, "id", "texto", descricao=I_INSTR.forma())
CampoFonte(T_I_INSTRUMENTOS, "instrumento", "texto")
CampoFonte(T_I_INSTRUMENTOS, "conteudo_minimo", "texto", descricao=PROSA)
T_I_FERRAMENTAS = _tabela("instrumentos", "ferramentas", "Ferramentas",
                          descricao="identificador fora de Fn ou da sequência reprova")
CampoFonte(T_I_FERRAMENTAS, "id", "texto", descricao=I_FERR.forma())
CampoFonte(T_I_FERRAMENTAS, "ferramenta", "texto")
CampoFonte(T_I_FERRAMENTAS, "uso_previsto", "texto", descricao=PROSA)
CampoFonte(T_I_FERRAMENTAS, "controle", "texto", descricao=PROSA)

# A raiz de cada arquivo, onde a chave fora do esquema reprova.
RAIZ_DO_PROTOCOLO = {"questoes": T_Q_RAIZ, "controle_terminologico": T_CT_RAIZ,
                     "expressoes": T_E_RAIZ, "criterios": T_C_RAIZ, "revocacao": T_R_RAIZ,
                     "fontes": T_F_RAIZ, "procedimentos": T_P_RAIZ,
                     "instrumentos": T_I_RAIZ}

# Onde cada trecho que aplica um parâmetro de qualidade mora nos arquivos: (tabela, campo e, para
# as tabelas de lista, o `id` ou `item` do registro). O trecho se confere no campo de prosa, que
# o leitor não lê para extrair valor; só se confere que cita o parâmetro pelo nome.
LOCAL_DOS_TRECHOS = {
    TRECHO_USO_EB4.nome: (T_E_EXPRESSOES, "id", "EB4", "uso_resultados"),
    TRECHO_USO_EB5.nome: (T_E_EXPRESSOES, "id", "EB5", "uso_resultados"),
    TRECHO_NOTA_EB4.nome: (T_E_NOTAS, "item", "EB4", "regra"),
    TRECHO_ESCADA.nome: (T_R_RAIZ, None, None, "escada_regra"),
    TRECHO_REGRA.nome: (T_F_RAIZ, None, None, "conjunto_semente"),
}

# O trecho que mora em linhas dentro de um campo de prosa maior, achado pelo padrão do trecho; os
# demais são o campo inteiro.
TRECHOS_POR_LINHA = {TRECHO_REGRA.nome}

TITULO_ACERVOS_PESSOAIS = "Acervos pessoais"

# Ordem e títulos do protocolo legível, gerado por `protocolo gerar`: (nível do título, título,
# arquivo do protocolo, tabela ou campo). A ordem é a do protocolo de busca antes da
# decomposição; o gerador e as mensagens usam estas declarações, sem repetir o título.
SECOES_LEGIVEIS = (
    (1, "Protocolo de busca", None, None),
    (2, "Questão de revisão", "questoes", None),
    (3, "Questão geral de revisão", "questoes", T_Q_RAIZ),
    (3, T_Q_ESPECIFICAS.exibicao, "questoes", T_Q_ESPECIFICAS),
    (2, T_Q_FACETAS.exibicao, "questoes", T_Q_FACETAS),
    (2, T_CT_QUADROS.exibicao, "controle_terminologico", T_CT_QUADROS),
    (2, T_CT_INSTRUMENTOS.exibicao, "controle_terminologico", T_CT_INSTRUMENTOS),
    (2, T_E_STRINGS.exibicao, "expressoes", T_E_STRINGS),
    (2, T_E_EXPRESSOES.exibicao, "expressoes", T_E_EXPRESSOES),
    (3, T_E_NOTAS.exibicao, "expressoes", T_E_NOTAS),
    (3, T_E_PARAMETROS.exibicao, "expressoes", T_E_PARAMETROS),
    (3, T_C_CRITERIOS.exibicao, "criterios", T_C_CRITERIOS),
    (3, S_FONTES.titulo, None, None),
    (4, T_R_DIMENSOES.exibicao, "revocacao", T_R_DIMENSOES),
    (5, T_R_ESCADA.exibicao, "revocacao", T_R_ESCADA),
    (4, T_F_BASES.exibicao, "fontes", T_F_BASES),
    (4, S_ACERVOS.titulo, "fontes", T_F_RAIZ),
    (4, TITULO_ACERVOS_PESSOAIS, "fontes", T_F_RAIZ),
    (4, S_SEMENTES.titulo, "fontes", T_F_RAIZ),
    (2, T_P_PROCEDIMENTOS.exibicao, "procedimentos", T_P_PROCEDIMENTOS),
    (2, T_I_INSTRUMENTOS.exibicao, "instrumentos", T_I_INSTRUMENTOS),
    (2, T_I_FERRAMENTAS.exibicao, "instrumentos", T_I_FERRAMENTAS),
    (2, "Extração dos dados", "instrumentos", T_I_RAIZ),
)


def tabelas_do_protocolo(chave):
    """As tabelas do arquivo `[protocolo] <chave>`, na ordem da declaração."""
    return [e for e in ELEMENTOS if isinstance(e, TabelaFonte) and e.documento == DOC[chave]]


def exigidos(documento=None):
    return [e for e in ELEMENTOS if e.exigido and (documento is None or
                                                    e.documento == documento)]


def trechos():
    """Trechos do protocolo que remetem à tabela de parâmetros de qualidade."""
    return [e for e in ELEMENTOS if isinstance(e, TrechoRegra)]
