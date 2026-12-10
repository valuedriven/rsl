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
# O guia de procedimentos é lido pelo catálogo (`catalogo.py`), e a sua forma é o contrato
# que o leitor usa; o guia não a repete em prosa.
GUIA = "guia de procedimentos"

TITULO_MODULO = re.compile(r"^## (M\d+) — (.+)$")
TITULO_ETAPA = re.compile(r"^### (E\d+) — (.+)$")
TITULO_PROSA = "#### "
SUBITEM_GUIA = re.compile(r"^  - (.*)$")      # nível do subitem: dois espaços
ITEM_GUIA = re.compile(r"^    - (.*)$")       # item aninhado sob rótulo: quatro espaços
ROTULOS_GUIA = ("Documento", "Documentos", "Script", "Scripts", "Skill", "Skills", "Apoio", "Ordem")
# O plural tem o mesmo significado do singular: o leitor normaliza antes de classificar.
SINGULAR_GUIA = {"Documentos": "Documento", "Scripts": "Script", "Skills": "Skill"}
MARCA_ADAPTACAO = "(adaptação do projeto)"
BLOCO_INICIO = "<!-- catalogo: gerado por catalogo gerar --gravar; não editar -->"
BLOCO_FIM = "<!-- catalogo: fim -->"

_FONTE = "documento e seção onde a decisão está; prevalece sobre o guia"
_SCRIPT = ("comando do passo; cada item ocupa uma só linha, sem continuação: o primeiro "
           "trecho em crase é o comando citado, com ou sem `python3 -m rsl`, só com o caminho "
           "e as opções `--longas` que distinguem o uso, sem sinopse; os demais trechos em "
           "crase do item são texto, e item sem crase é texto livre; a ajuda (`-h`) traz a "
           "sinopse e os parâmetros")
_SKILL = "skill que apoia o passo; cada trecho em crase do item é uma skill"
_DESCRICAO_ROTULO = {
    "Documento": _FONTE, "Documentos": _FONTE,
    "Script": _SCRIPT, "Scripts": _SCRIPT,
    "Skill": _SKILL, "Skills": _SKILL,
    "Apoio": "`manual — <razão>` ou `lacuna — <razão>`, só no passo sem skill nem script",
    "Ordem": "sequência de execução dos comandos do passo",
}


def forma_guia():
    """O contrato de forma do guia, gerado das mesmas declarações que o leitor usa."""
    linhas = [
        ("nível de título — módulo", "## M<n> — <título>",
         "outro título `## ` encerra a leitura dos passos"),
        ("nível de título — etapa", "### E<n> — <título>", "título de etapa dentro do módulo"),
        ("nível de título — prosa da etapa", "#### <título>",
         "abre trecho de prosa e tabela da etapa, sem passos, até o próximo `###` ou `##`"),
        ("passo", "- <passo>",
         "na coluna 0, dentro de uma etapa; a marca `(adaptação do projeto)` no fim declara o "
         "passo de adaptação; sem ela, o passo é do modelo"),
    ]
    linhas += [("rótulo de subitem", f"  - {r}: <valor>",
                _DESCRICAO_ROTULO.get(r, "rótulo de subitem do passo"))
               for r in ROTULOS_GUIA]
    linhas += [
        ("item aninhado sob rótulo", "    - <item>",
         "em quatro espaços, sob um rótulo; o valor na linha do rótulo, se houver, também é "
         "item; item sem rótulo acima ou indentação fora dos níveis do subitem e do item "
         "termina com DADOS; linha indentada que não começa por `-` continua o último item"),
        ("subpasso", "  - <subpasso>",
         "linha sem rótulo no nível do subitem; é rótulo o texto antes do primeiro `:` com "
         "até duas palavras e sem crase, e rótulo fora da lista termina com DADOS; o subpasso "
         "não conta como passo e cobre o passo"),
    ]
    linhas += [
        ("marcador — início do bloco gerado", BLOCO_INICIO,
         "o bloco gerado começa aqui; o leitor dos passos não o lê"),
        ("marcador — fim do bloco gerado", BLOCO_FIM,
         "encerra o bloco gerado; ausente, repetido ou fora de ordem termina com DADOS"),
    ]
    return linhas

EXIGIDO = "exigido"
OPCIONAL = "opcional"

ELEMENTOS = []


class Elemento:
    tipo = "elemento"

    def __init__(self, nome, documento, exigencia, descricao, secao=None):
        self.nome = nome
        self.documento = documento
        self.exigencia = exigencia
        self.descricao = descricao
        self.secao = secao
        ELEMENTOS.append(self)

    @property
    def rotulo(self):
        return f"{self.tipo} {self.nome}"

    @property
    def exigido(self):
        return self.exigencia == EXIGIDO

    def forma(self):
        return ""


class Secao(Elemento):
    """Cabeçalho Markdown `#…# titulo`, no nível declarado. O texto da seção vai até o
    próximo cabeçalho de nível igual ou maior."""

    tipo = "seção"

    def __init__(self, nome, documento, titulo, nivel, exigencia=EXIGIDO, pai=None,
                 descricao=""):
        self.titulo = titulo
        self.nivel = nivel
        self.pai = pai
        super().__init__(nome, documento, exigencia,
                         descricao or "cabeçalho ausente, ou em outro nível, reprova",
                         secao=pai)

    @property
    def rotulo(self):
        return f"seção '{self.titulo}'"

    def forma(self):
        caminho = f"{self.pai.titulo} › " if self.pai else ""
        return f"{'#' * self.nivel} {self.titulo}   ({caminho}{self.titulo}, nível {self.nivel})"


class Tabela(Elemento):
    """Tabela Markdown da seção. `por_nome`: colunas lidas pelo cabeçalho (coluna exigida
    ausente ou repetida reprova; coluna extra é ignorada). `exato`: cabeçalho exatamente
    igual, na ordem. `posicional`: colunas lidas pela posição; os nomes são descritivos."""

    tipo = "tabela"

    def __init__(self, nome, documento, secao, colunas, modo="por_nome",
                 exigencia=EXIGIDO, descricao="", linhas=""):
        self.colunas = tuple(colunas)
        self.modo = modo
        self.linhas = linhas
        super().__init__(nome, documento, exigencia, descricao, secao=secao)

    @property
    def rotulo(self):
        return f"tabela '{self.secao.titulo}'" if self.nome == self.secao.nome else \
            f"tabela '{self.secao.titulo}' ({self.nome})"

    def forma(self):
        modo = {"por_nome": "colunas exigidas, lidas pelo nome; extra é ignorada",
                "exato": "cabeçalho exatamente este, na ordem",
                "posicional": "colunas lidas pela posição"}[self.modo]
        cab = " | ".join(c or "(sem nome)" for c in self.colunas)
        extra = f"; linhas: {self.linhas}" if self.linhas else ""
        return f"| {cab} |   ({modo}{extra})"


class RotuloLinha(Elemento):
    """Rótulo da primeira célula de uma linha de tabela; comparado inteiro, sem a ênfase
    (`*`, `_`) e sem os espaços das pontas."""

    tipo = "rótulo de linha"

    def __init__(self, nome, documento, tabela, texto, interno, exigencia=EXIGIDO,
                 descricao=""):
        self.tabela = tabela
        self.texto = texto
        self.interno = interno
        super().__init__(nome, documento, exigencia, descricao, secao=tabela.secao)

    @property
    def rotulo(self):
        return f"rótulo de linha '{self.texto}' da {self.tabela.rotulo}"

    def forma(self):
        return f"| {self.texto} | …   (rótulo inteiro, com ou sem ênfase; lido como " \
               f"`{self.interno}`)"

    def casa(self, celula):
        return rotulo_da_celula(celula) == self.texto


def rotulo_da_celula(celula):
    """O rótulo de uma primeira célula, sem a ênfase e sem os espaços das pontas."""
    return re.sub(r"^[\s*_]+|[\s*_]+$", "", celula or "")


class Marcador(Elemento):
    """Marcador de linha ou de parágrafo de onde se lê um valor."""

    tipo = "marcador"

    def __init__(self, nome, documento, secao, texto, padrao, exigencia=EXIGIDO,
                 descricao=""):
        self.texto = texto
        self.padrao = re.compile(padrao, re.M)
        super().__init__(nome, documento, exigencia, descricao, secao=secao)

    @property
    def rotulo(self):
        return f"marcador '{self.texto}'"

    def forma(self):
        return self.texto


class Identificador(Elemento):
    """Forma de identificador: prefixo seguido de número, em sequência a partir de 1."""

    tipo = "identificador"

    def __init__(self, nome, documento, secao, prefixo, exigencia=EXIGIDO, descricao="",
                 sequencia=True):
        self.prefixo = prefixo
        self.sequencia = sequencia
        self.padrao = re.compile(rf"{prefixo}(\d+)")
        super().__init__(nome, documento, exigencia, descricao, secao=secao)

    @property
    def rotulo(self):
        return f"identificador {self.prefixo}n"

    def forma(self):
        seq = ", numerado em sequência a partir de 1, sem lacuna" if self.sequencia else ""
        return f"{self.prefixo}n{seq}"

    def casa(self, texto):
        return re.fullmatch(self.padrao, texto)


class FrasePadrao(Elemento):
    """Frase de onde se lê um parâmetro ou uma estrutura; `padrao` é a expressão regular."""

    tipo = "frase-padrão"

    def __init__(self, nome, documento, secao, texto, padrao, exigencia=EXIGIDO,
                 descricao="", flags=re.M):
        self.texto = texto
        self.padrao = re.compile(padrao, flags)
        super().__init__(nome, documento, exigencia, descricao, secao=secao)

    @property
    def rotulo(self):
        return f"frase-padrão '{self.texto}'"

    def forma(self):
        return self.texto


class TrechoRegra(Elemento):
    """Trecho do protocolo que aplica um parâmetro de qualidade e remete à tabela.

    `padrao` localiza a linha do trecho; com `coluna`, a célula daquela coluna é o trecho (a
    linha inteira, sem ela). Percentual no trecho reprova: seria uma segunda fonte do valor
    que a tabela declara.
    """

    tipo = "trecho"

    def __init__(self, nome, documento, secao, texto, padrao, coluna=None,
                 parametro=None, exigencia=OPCIONAL, descricao="", parametro_numero=None):
        self.texto = texto
        self.padrao = re.compile(padrao, re.M)
        self.coluna = coluna
        self.parametro = parametro
        # Parâmetro de valor inteiro: número solto no trecho reprova, como o percentual.
        self.parametro_numero = parametro_numero
        super().__init__(nome, documento, exigencia,
                         descricao or "percentual no trecho reprova: o valor está na tabela "
                                      "de parâmetros de qualidade", secao=secao)

    @property
    def rotulo(self):
        return f"trecho '{self.texto}'"

    def forma(self):
        return self.texto

    def texto_do_trecho(self, linha):
        """A linha inteira, ou a célula da coluna declarada."""
        if self.coluna is None:
            return linha
        cels = [c.strip() for c in linha.strip().strip("|").split("|")]
        return cels[self.coluna] if self.coluna < len(cels) else ""


class Dominio(Elemento):
    """Valores admitidos de um campo; `valores` leva o texto do documento ao valor interno."""

    tipo = "domínio"

    def __init__(self, nome, documento, secao, campo, valores, exigencia=EXIGIDO,
                 descricao="", formas=None):
        self.campo = campo
        self.valores = dict(valores)
        # Forma legível de cada valor, quando o valor admitido tem uma forma própria (a chave
        # de um parâmetro e o tipo do seu valor). Sem `formas`, exibe só os valores.
        self.formas = dict(formas or {})
        super().__init__(nome, documento, exigencia,
                         descricao or "valor fora do domínio, ou vazio, reprova", secao=secao)

    @property
    def rotulo(self):
        return f"domínio de '{self.campo}'"

    def forma(self):
        if self.formas:
            return " | ".join(f"{k} ({v})" for k, v in self.formas.items())
        return " | ".join(self.valores)


class TabelaToml(Elemento):
    """Tabela de tabelas TOML (`[[nome]]`), uma por item; o esquema dos campos é fechado."""

    tipo = "tabela TOML"

    def __init__(self, nome, documento, chave, exigencia=EXIGIDO, descricao=""):
        self.chave = chave
        self.campos = []
        super().__init__(nome, documento, exigencia, descricao)

    @property
    def rotulo(self):
        return f"tabela TOML [[{self.chave}]]"

    def forma(self):
        return f"[[{self.chave}]]   (campos: {', '.join(c.chave for c in self.campos)}; " \
               f"campo fora do esquema reprova)"


class CampoToml(Elemento):
    """Campo de um item de uma tabela TOML: nome, tipo e exigência."""

    tipo = "campo"
    TIPOS = {"texto": str, "lista de textos": list, "inteiro": int, "booleano": bool,
             "tabela de textos": dict}

    def __init__(self, nome, documento, tabela, chave, tipo_valor, exigencia=EXIGIDO,
                 descricao=""):
        self.tabela = tabela
        self.chave = chave
        self.tipo_valor = tipo_valor
        tabela.campos.append(self)
        super().__init__(nome, documento, exigencia, descricao)

    @property
    def rotulo(self):
        return f"campo '{self.chave}' de [[{self.tabela.chave}]]"

    def forma(self):
        return f"{self.chave} = <{self.tipo_valor}>"

    def aceita(self, valor):
        tipo = self.TIPOS[self.tipo_valor]
        if tipo is bool:
            return isinstance(valor, bool)
        # bool é subclasse de int no Python; no TOML, `true` não é número.
        if not isinstance(valor, tipo) or isinstance(valor, bool):
            return False
        if tipo is dict:
            return all(isinstance(k, str) and isinstance(v, str) for k, v in valor.items())
        return tipo is not list or all(isinstance(x, str) for x in valor)


# Categorias de `[[sintaxe]]` do adaptador: domínio também da escada de ajuste do protocolo.
CATEGORIAS = ("campos", "operadores", "frase", "truncamento", "lematizacao", "proximidade",
              "agrupamento", "limite_consulta", "limite_retorno", "limite_exportacao",
              "filtros", "vocabulario_controlado", "idioma_indexacao", "exportacao")

# ======================================================================== protocolo
P = PROTOCOLO

S_QUESTAO = Secao("questao", P, "Questão de revisão", 2)
S_QGR = Secao("questao_geral", P, "Questão geral de revisão", 3, pai=S_QUESTAO)
S_QER = Secao("questoes_especificas", P, "Questões específicas de revisão", 3, pai=S_QUESTAO)
M_QGR = Marcador("qgr", P, S_QGR, "- QGR: <questão geral>", r"^-\s*QGR:\s*(.+)$",
                 descricao="primeiro parágrafo da seção; sem o marcador, reprova")
M_ESTRUTURA = Marcador(
    "estrutura", P, S_QGR, "[A] estrutura da questão…  (sem distinção de caixa)",
    r"(?i)^(?:a\s+)?estrutura da questão",
    descricao="parágrafo iniciado pelo marcador, que declara a estrutura da questão; "
              "ausente, reprova")
I_QER = Identificador("qer", P, S_QER, "QER",
                      descricao="item `- QERn: <questão>`; fora da sequência, reprova")
F_QER = FrasePadrao("questao_especifica", P, S_QER, "- QERn: <questão>",
                    r"^-\s*(QER\d+):\s*(.+)$")

S_FACETAS = Secao("facetas", P, "Facetas da questão de revisão", 2)
T_FACETAS = Tabela(
    "facetas", P, S_FACETAS, ("Id faceta", "Faceta", "Âncora obrigatória"), modo="exato",
    linhas="uma por faceta: `| FCTn | <nome> | Sim/Não |`",
    descricao="cabeçalho diferente, nome vazio e tabela sem nenhuma âncora reprovam (sem "
              f"âncora, a {EXPRESSAO_CONTROLE} não seria identificável)")
I_FCT = Identificador("fct", P, S_FACETAS, "FCT")
# Valor do documento, sem distinção de caixa → a faceta é âncora obrigatória.
D_ANCORA = Dominio("ancora", P, S_FACETAS, "Âncora obrigatória", {"Sim": True, "Não": False},
                   descricao="Sim ou Não, sem distinção de caixa; vazio ou outro valor "
                             "reprova")

S_INSTRUMENTOS = Secao("instrumentos", P, "Instrumentos para controle terminológico", 2)
T_INSTRUMENTOS = Tabela(
    "instrumentos", P, S_INSTRUMENTOS,
    ("Sigla", "Instrumento", "Modo", "Caminho", "Idiomas", "FCTs"),
    descricao="Caminho é o endereço do serviço consultado; admite o marcador {idioma}, "
              "trocado por cada idioma da coluna Idiomas (sem ele, o mesmo endereço vale "
              "para todos os idiomas). Campo vazio, sigla repetida, Caminho que não é URL "
              "http(s), marcador entre chaves diferente de {idioma}, idioma fora do quadro, "
              "faceta inexistente e faceta sem instrumento reprovam")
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
F_TITULO_CT = FrasePadrao(
    "titulo_ct", P, S_CONTROLE, f"{'#' * NIVEL_CT} QTn (FCTn)",
    rf"^#{{{NIVEL_CT}}}[ \t]+(.*?)[ \t]*$",
    descricao="um título por tabela, de nível 3, com uma única faceta; tabela sem título, "
              "título fora da forma, faceta inexistente ou mais de uma faceta reprovam")
FORMA_TITULO_CT = re.compile(r"(\S+?)\s*\(\s*(.*?)\s*\)")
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
SEPARADOR_TERMOS = r"\s*,\s*"
# Forma antiga da lista de termos (`\- termo \- termo`): reprova, em vez de virar um termo só.
SEPARADOR_ANTIGO = r"(?:^|\s)\\-\s"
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
T_STRINGS = Tabela("strings", P, S_STRINGS, ("ID String", "Faceta", "String"),
                   modo="posicional", linhas="uma por faceta: `| STRn | FCTn | (…) |`")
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
T_PARAMETROS = Tabela(
    "parametros_qualidade", P, S_PARAMETROS, ("Parâmetro", "Valor", "Uso"),
    exigencia=OPCIONAL,
    linhas="uma por parâmetro; `Uso` é texto livre e a leitura da regra o repete",
    descricao="chave fora das admitidas, valor ilegível, fora de 0–100% ou faixa invertida "
              "reprovam")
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
T_CRITERIOS = Tabela(
    "criterios", P, S_CRITERIOS,
    ("ID critério", "Dimensão", "Ação", "Critério", "", "Justificativa"), modo="posicional",
    linhas="Dimensão vazia herda a da linha anterior")
COL_CRIT_ID, COL_CRIT_DIMENSAO, COL_CRIT_ACAO, COL_CRIT_CRITERIO, _, COL_CRIT_JUST = \
    range(6)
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
S_OBJETIVOS = Secao(
    "objetivos_revocacao", P, "Objetivos da pesquisa e nível de revocação", 4,
    exigencia=OPCIONAL, pai=S_FONTES,
    descricao="opcional; anterior a 'Bases de dados'; depois dela ou em outro nível reprova; "
              "sem ela, toda variante de revocação ou de precisão reprova por degrau sem escada")
T_DIMENSOES = Tabela(
    "dimensoes", P, S_OBJETIVOS,
    ("Dimensão", "Situação do projeto", "Orientação", "Onde se materializa"),
    exigencia=OPCIONAL, linhas="uma por dimensão, de A a E, cada uma uma vez",
    descricao="dimensão ausente ou repetida e orientação fora do domínio reprovam")
D_DIMENSAO = Dominio("dimensao", P, S_OBJETIVOS, "Dimensão", {x: x for x in "ABCDE"},
                     exigencia=OPCIONAL)
D_ORIENTACAO = Dominio("orientacao", P, S_OBJETIVOS, "Orientação",
                       {"Revocação": "revocacao", "Precisão": "precisao",
                        "Equilíbrio": "equilibrio"}, exigencia=OPCIONAL)
F_ORIENTACAO = FrasePadrao(
    "orientacao_geral", P, S_OBJETIVOS, "Orientação geral: <texto>.",
    r"^Orientação geral:[ \t]*(.*?)\.?[ \t]*$", exigencia=OPCIONAL,
    descricao="exigida quando a subseção existe; ausente ou vazia reprova")
S_ESCADA = Secao("escada", P, "Escada de ajuste", 5, exigencia=OPCIONAL, pai=S_OBJETIVOS,
                 descricao="opcional; filha da subseção da orientação")
T_ESCADA = Tabela(
    "escada", P, S_ESCADA,
    ("Degrau", "Classe", "Ajuste", "Categoria de sintaxe", "Efeito esperado"),
    exigencia=OPCIONAL,
    linhas="uma por degrau, em ordem crescente do custo esperado: ruído acrescentado, na "
           "revocação; recuperação arriscada, na precisão",
    descricao="degrau repetido, prefixo incoerente com a classe, lacuna na numeração e "
              "categoria fora do domínio reprovam")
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
T_BASES = Tabela("bases", P, S_BASES, ("ID Base", "Sigla", "Nome da base"),
                 descricao="campo vazio, sigla repetida e sigla com caractere fora de "
                           "[A-Za-z0-9_-] reprovam; sigla sem fonte do procedimento de busca "
                           "reprova só aquela base")
I_BD = Identificador("bd", P, S_BASES, "BD")
F_ORDEM = FrasePadrao(
    "ordem_execucao", P, S_BASES, "Ordem de execução: <base>, <base> e <base>, nesta "
    "sequência.", r"Ordem de execução:\s*(.+?),?\s*nesta sequência\.?\s*",
    descricao="cada nome identifica uma só base pelo início do nome; ausente ou incompleta "
              "reprova")
MARCA_ORDEM = "Ordem de execução"
# O que fecha a frase da ordem, que o arquivo `fontes` guarda sem o rótulo nem o fecho.
SUFIXO_ORDEM = ", nesta sequência."
S_ACERVOS = Secao("acervos", P, "Acervos especiais", 4, pai=S_FONTES)
S_SEMENTES = Secao("sementes", P, "Conjunto-semente", 4, pai=S_FONTES)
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


# ======================================================== fonte do procedimento de busca
# Cada base tem a sua pasta (`[execucao] buscas`, padrão com `{sigla}`), fechada, com
# quatro arquivos de nome fixo: três TOML de esquema fechado, que se editam e formam a fonte
# do procedimento de busca, cada um com uma natureza, e o procedimento, SAÍDA de
# `base gerar`, sem gramática de leitura. A prosa fica na tabela `[prosa]` de cada
# arquivo. Nenhum valor de base entra aqui: só a forma.
F = FONTE

# Arquivos da pasta da base: papel → (nome fixo, natureza). Os três primeiros se editam; o
# procedimento é saída de geração.
ARQUIVOS_DA_PASTA = {
    "adaptador": ("adaptador.toml", "o que a base faz: elementos de sintaxe, regras de "
                                    "montagem, capacidades e as notas de sintaxe"),
    "sondagens": ("sondagens.toml", "os roteiros das sondagens (editados) e, no bloco "
                                    "delimitado do fim, os resultados registrados (gravados "
                                    "só por `sondagem executar`)"),
    "estrategia": ("estrategia.toml", "o que se decide fazer na base: critérios, cobertura, "
                                      "redução, composição, consultas de campo, "
                                      "subconjuntos, radical, curadas, execução, sementes, "
                                      "ressalvas e a prosa de execução"),
    "procedimento": ("procedimento.md", "o procedimento de busca, saída de `busca "
                                        "gerar`; não se edita"),
}
ARQUIVOS_EDITAVEIS = ("adaptador", "sondagens", "estrategia")
NOMES_DA_PASTA = tuple(nome for nome, _ in ARQUIVOS_DA_PASTA.values())


def arquivo(papel):
    """O nome fixo do arquivo da pasta da base com o `papel` dado."""
    return ARQUIVOS_DA_PASTA[papel][0]


# Distribuição das tabelas da fonte pelos arquivos editáveis: chave de primeiro nível →
# papel do arquivo. `[prosa]` se reparte por campo (`PROSA_DO_ARQUIVO`).
ARQUIVO_DA_TABELA = {
    "sintaxe": "adaptador", "regras_de_montagem": "adaptador", "adaptador": "adaptador",
    "formas_da_base": "adaptador",
    "sondagens": "sondagens", "resultados": "sondagens",
    "ressalvas": "estrategia", "criterios": "estrategia", "cobertura": "estrategia",
    "reducao": "estrategia", "composicao": "estrategia", "consultas_de_campo": "estrategia",
    "subconjuntos": "estrategia", "radical": "estrategia", "execucao": "estrategia",
    "curadas": "estrategia", "sementes": "estrategia", "variantes": "estrategia",
}
# Bloco de resultados registrados no fim do `sondagens.toml`: só `sondagem executar` o
# grava, e o trecho anterior ao marcador de início (o roteiro) se preserva byte a byte.
BLOCO_RESULTADOS_INICIO = ("# >>> resultados registrados — gravado por `sondagem "
                           "executar`; não editar")
BLOCO_RESULTADOS_FIM = "# <<< fim dos resultados registrados"
TABELA_RESULTADOS = "resultados"


class TabelaFonte(Elemento):
    """Tabela de um arquivo TOML de esquema fechado: `[chave]` (única) ou `[[chave]]`
    (lista de tabelas). `pai` é a tabela que a contém (`[[sondagens.consultas]]`). A raiz
    do arquivo é a tabela de chave vazia. Campo fora do esquema reprova."""

    tipo = "tabela"

    def __init__(self, nome, documento, chave, multipla=False, exigencia=EXIGIDO,
                 descricao="", pai=None, minimo=1, exibicao=""):
        self.chave = chave
        # Nome de exibição da tabela nas mensagens e no protocolo legível ("Expressões de
        # busca"); vazio nas tabelas que não o têm.
        self.exibicao = exibicao
        self.multipla = multipla
        self.pai = pai
        self.minimo = minimo
        self.campos = []
        self.subtabelas = []
        # Campos retirados do esquema: {chave: motivo}. A presença reprova como campo
        # desconhecido, com a mensagem que diz que o campo foi retirado e por quê.
        self.retirados = {}
        # Campos calculados na leitura: {chave: como se calcula}. Declarar reprova.
        self.calculados = {}
        if pai is not None:
            pai.subtabelas.append(self)
        super().__init__(nome, documento, exigencia, descricao)

    @property
    def local(self):
        """Nome da tabela dentro da que a contém (`consultas` em `sondagens.consultas`)."""
        return self.chave.rsplit(".", 1)[-1]

    @property
    def rotulo(self):
        if not self.chave:
            return "raiz do arquivo"
        nome = f"tabela [[{self.chave}]]" if self.multipla else f"tabela [{self.chave}]"
        return f"{nome} «{self.exibicao}»" if self.exibicao else nome

    def forma(self):
        campos = ", ".join(f"{c.chave}{'' if c.exigido else '?'}" for c in self.campos)
        subs = ", ".join(s.rotulo for s in self.subtabelas)
        minimo = f"; ao menos {self.minimo} item(ns)" if self.multipla and self.minimo else ""
        return (f"campos: {campos or '—'}{'; contém ' + subs if subs else ''}{minimo}; "
                f"`?` = opcional; campo fora do esquema reprova")


class CampoFonte(Elemento):
    """Campo de uma tabela de esquema fechado: tipo, exigência e, quando há, domínio."""

    tipo = "campo"
    TIPOS = ("texto", "lista de textos", "inteiro", "numero", "booleano", "tabela de listas",
             "inteiro ou texto", "texto ou tabela", "tabela", "lista de tabelas")

    def __init__(self, tabela, chave, tipo_valor, exigencia=EXIGIDO, dominio=None,
                 descricao=""):
        assert tipo_valor in self.TIPOS, tipo_valor
        self.tabela = tabela
        self.chave = chave
        self.tipo_valor = tipo_valor
        self.dominio = tuple(dominio) if dominio else None
        tabela.campos.append(self)
        nome = f"{tabela.chave or 'raiz'}.{chave}"
        super().__init__(nome, tabela.documento, exigencia, descricao)

    @property
    def rotulo(self):
        return f"campo '{self.chave}' da {self.tabela.rotulo}"

    def forma(self):
        dom = f" em {{{', '.join(self.dominio)}}}" if self.dominio else ""
        return f"{self.chave} = <{self.tipo_valor}>{dom}"

    def aceita(self, valor):
        """O valor tem o tipo declarado (o domínio se confere à parte)."""
        def texto(v):
            return isinstance(v, str)

        def lista(v):
            return isinstance(v, list) and all(isinstance(x, str) for x in v)

        def inteiro(v):
            return isinstance(v, int) and not isinstance(v, bool)
        t = self.tipo_valor
        if t == "texto":
            return texto(valor)
        if t == "lista de textos":
            return lista(valor)
        if t == "inteiro":
            return inteiro(valor)
        if t == "numero":
            return (isinstance(valor, (int, float)) and not isinstance(valor, bool))
        if t == "booleano":
            return isinstance(valor, bool)
        if t == "tabela de listas":
            return isinstance(valor, dict) and all(lista(v) for v in valor.values())
        if t == "inteiro ou texto":
            return inteiro(valor) or texto(valor)
        if t == "texto ou tabela":
            return texto(valor) or isinstance(valor, dict)
        if t == "tabela":
            return isinstance(valor, dict)
        if t == "lista de tabelas":
            return isinstance(valor, list) and all(isinstance(x, dict) for x in valor)
        return False


CALCULADO = "calculado"


class CampoCalculado(Elemento):
    """Campo que a leitura calcula, e que não se declara: declará-lo reprova a base, com a
    mensagem de como se calcula. Aparece no contrato marcado como calculado."""

    tipo = "campo calculado"

    def __init__(self, tabela, chave, descricao):
        self.tabela = tabela
        self.chave = chave
        tabela.calculados[chave.split(" ")[0]] = descricao
        super().__init__(f"{tabela.chave or 'raiz'}.{chave}", tabela.documento, CALCULADO,
                         descricao)

    @property
    def rotulo(self):
        return f"campo calculado '{self.chave}' da {self.tabela.rotulo}"

    def forma(self):
        return f"{self.chave.split(' ')[0]}: calculado na leitura; não se declara"


# Marca do que ainda não foi apurado: valor de campo ou linha de campo de `[prosa]`.
PENDENTE = "PENDENTE"

# Situação de um elemento de sintaxe, de uma regra de montagem e estado de uma leitura de
# sondagem. A leitura de estado `nao_verificado` é a leitura inconclusiva.
SITUACOES = ("oficial", "secundaria", "medicao", "nao_verificado", "inexistente")
SITUACAO_MEDICAO, SITUACAO_NAO_VERIFICADO = "medicao", "nao_verificado"
# Situações declaradas que exigem `fonte`: a verificação documental e a ausência afirmada.
SITUACOES_COM_FONTE = ("oficial", "secundaria", "inexistente")
SITUACAO_TEXTO = {"oficial": "Verificado em fonte oficial",
                  "secundaria": "Verificado em fonte secundária",
                  "medicao": "Verificado por medição",
                  "nao_verificado": "**Não verificado**",
                  "inexistente": "**Não existe**"}
# Categorias mínimas: cada uma tem ao menos um elemento de sintaxe em toda base.
CATEGORIA_LEMATIZACAO = "lematizacao"
CATEGORIA_TRUNCAMENTO = "truncamento"
DESTINOS = ("consulta", "ancora", "interface", "local", "variante", "aproximado",
            "dispensado", "nao")
DESTINOS_COM_CLAUSULA = ("consulta", "variante")
# Operador booleano no início ou no fim de uma `clausula`: a composição põe o conector.
CONECTOR_NA_BORDA = re.compile(r"^\s*(AND|OR|NOT)\b|\b(AND|OR|NOT)\s*$", re.IGNORECASE)
DESTINO_CONSULTA = "consulta"
DESTINO_LOCAL = "local"
DESTINO_TEXTO = {"consulta": "**Sim**", "ancora": "**Sim**, por âncora",
                 "interface": "**No filtro da interface**",
                 "local": "**Localmente**, pelo ano do registro exportado",
                 "variante": "Em variante", "aproximado": "Aproximado",
                 "dispensado": "**Dispensado**", "nao": "**Não**"}
PAPEIS_CONSULTA = ("teste", "controle")
ESTATUTOS = (PAPEL_EXECUTADA, PAPEL_CONTROLE, "fidelidade", "derivada")
ESTATUTOS_COM_BLOCO = (PAPEL_EXECUTADA, PAPEL_CONTROLE, "fidelidade")

# A situação: declarada só no elemento sem sondagem; calculada no que aponta sondagem.
_DESCRICAO_SITUACAO = (
    "declarada só sem `sondagem`, em `oficial`, `secundaria`, `inexistente` ou "
    "`nao_verificado`; `medicao` declarada reprova (medição só existe por resultado "
    "registrado); com `sondagem`, declarar reprova, porque a situação é calculada; a falta "
    "de `sondagem` e de `situacao` reprova")
_DESCRICAO_SITUACAO_CALCULADA = (
    "com `sondagem`: sem resultado registrado, `nao_verificado`; com resultado, o `estado` "
    "da leitura observada, lido do roteiro no momento do cálculo")
_DESCRICAO_CITACAO_CALCULADA = (
    "`BDn/<id>` do resultado registrado da sondagem do elemento; não se declara — "
    "declarar reprova")
# Estado da capacidade, calculado da situação do elemento que a sustenta.
ESTADO_DA_SITUACAO = {"medicao": "medido", "oficial": "documentado",
                      "secundaria": "documentado", "nao_verificado": "nao_verificado",
                      "inexistente": "inexistente"}

T_RAIZ = TabelaFonte("fonte", F, "", descricao="TOML inválido ou chave fora do esquema "
                                                "reprova a base")
C_RESSALVAS = CampoFonte(T_RAIZ, "ressalvas", "lista de textos", OPCIONAL,
                         descricao="§6, uma ressalva por item")

T_SINTAXE = TabelaFonte("fonte.sintaxe", F, "sintaxe", multipla=True,
                        descricao="§1, uma linha por elemento; toda categoria mínima tem "
                                  "ao menos um elemento")
CampoFonte(T_SINTAXE, "elemento", "texto", descricao="nome repetido reprova")
D_CATEGORIA = CampoFonte(T_SINTAXE, "categoria", "texto", dominio=CATEGORIAS,
                         descricao="categoria sem elemento na base reprova")
CampoFonte(T_SINTAXE, "idioma", "texto", OPCIONAL,
           descricao="só na categoria `lematizacao`; idioma fora do quadro reprova")
D_SITUACAO = CampoFonte(T_SINTAXE, "situacao", "texto", OPCIONAL, dominio=SITUACOES,
                        descricao=_DESCRICAO_SITUACAO)
CampoFonte(T_SINTAXE, "fonte", "texto", OPCIONAL,
           descricao="fonte da verificação ou da ausência; exigida com `situacao` "
                     "declarada em `oficial`, `secundaria` ou `inexistente`")
CampoFonte(T_SINTAXE, "sondagem", "texto", OPCIONAL,
           descricao="`SDn` existente que lista o elemento; com ela, a situação e a "
                     "citação são calculadas do resultado registrado")
CampoFonte(T_SINTAXE, "sem_sondagem", "texto", OPCIONAL,
           descricao="motivo de não haver sondagem; exigido com `situacao = "
                     "\"nao_verificado\"` declarada")
CampoFonte(T_SINTAXE, "nota", "texto", OPCIONAL)
C_SITUACAO_CALCULADA = CampoCalculado(T_SINTAXE, "situacao (com sondagem)",
                                      _DESCRICAO_SITUACAO_CALCULADA)
C_CITACAO = CampoCalculado(T_SINTAXE, "citacao", _DESCRICAO_CITACAO_CALCULADA)

T_CRITERIOS_F = TabelaFonte("fonte.criterios", F, "criterios", multipla=True,
                            descricao="§2; o conjunto dos IDs tem de ser o do protocolo "
                                      "(conferência)")
CampoFonte(T_CRITERIOS_F, "ids", "lista de textos", descricao="CEn")
CampoFonte(T_CRITERIOS_F, "rotulo", "texto")
D_DESTINO = CampoFonte(T_CRITERIOS_F, "destino", "texto", dominio=DESTINOS,
                       descricao="`consulta` e `variante` exigem `clausula`")
CampoFonte(T_CRITERIOS_F, "como", "texto")
CampoFonte(T_CRITERIOS_F, "clausula", "texto", OPCIONAL,
           descricao="sintaxe literal do filtro, sem conector na borda (a composição "
                     "põe o AND); a de `consulta` é a única fonte dos filtros dos blocos")

T_COBERTURA = TabelaFonte("fonte.cobertura", F, "cobertura",
                          descricao="§3, declaração de cobertura")
CampoFonte(T_COBERTURA, "idiomas", "tabela de listas",
           descricao="FCTn = [idiomas]; faceta ou idioma desconhecido reprova")
PLURAL_EXPLICITO, PLURAL_LEMATIZACAO = "explícito", "pela lematização"
D_PLURAL_F = CampoFonte(T_COBERTURA, "plural", "texto ou tabela",
                        dominio=(PLURAL_EXPLICITO, PLURAL_LEMATIZACAO),
                        descricao="valor único, ou tabela por idioma cobrindo todos os "
                                  "idiomas da base; `pela lematização` exige elemento de "
                                  "`lematizacao` medido, com citação (conferir)")
TETO_NENHUM = "nenhum"
D_TETO_F = CampoFonte(T_COBERTURA, "teto", "inteiro ou texto", dominio=(TETO_NENHUM,),
                      descricao="inteiro positivo de caracteres ou `nenhum`")
DERIVACAO_MORFOLOGIA, DERIVACAO_RADICAL = "morfologia", "radical"
DERIVACAO_SINGULAR, DERIVACAO_PADRAO = "singular", "padrao"
D_DERIVACOES_F = CampoFonte(
    T_COBERTURA, "derivacoes", "lista de textos", OPCIONAL,
    dominio=(DERIVACAO_MORFOLOGIA, DERIVACAO_RADICAL, DERIVACAO_SINGULAR,
             DERIVACAO_PADRAO),
    descricao="classes que o adaptador usa; classe fora do domínio reprova")

# --------------------------------------------------------------- adaptador da base
# O `adaptador.toml` declara, em `[adaptador]`, as capacidades que a base usa. Cada capacidade
# aponta o elemento de `[[sintaxe]]` (ou de `[[regras_de_montagem]]`) que a sustenta, e o
# estado é calculado da situação dele (`ESTADO_DA_SITUACAO`): não se transcreve.
T_ADAPTADOR = TabelaFonte(
    "fonte.adaptador", F, "adaptador",
    descricao="capacidades que o adaptador aplica; capacidade com elemento inexistente "
              "reprova")
CAPACIDADES = ("campo", "frase", "truncamento", "numero", "vocabulario_controlado",
               "filtros", "execucao", "particao", "stemming")
ESTADOS_ADAPTADOR = ("medido", "documentado", "nao_verificado", "inexistente")
ESTADO_MEDIDO, ESTADO_DOCUMENTADO, ESTADO_NAO_VERIFICADO, ESTADO_INEXISTENTE = \
    ESTADOS_ADAPTADOR
# Estados que o adaptador aplica: a capacidade com outro estado não tem lastro.
ESTADOS_APLICAVEIS = (ESTADO_MEDIDO, ESTADO_DOCUMENTADO)
# O que, na estratégia, usa cada capacidade: o campo do `estrategia.toml` que a reprovação
# nomeia. A decisão de uso é do gerador (`Composicao._verifica_capacidades`).
USO_DA_CAPACIDADE = {
    "campo": "`[[composicao.facetas]] campo` (e o campo das consultas de campo, dos "
             "subconjuntos e da forma radical)",
    "frase": "`[composicao] aspas` ou termo composto entre aspas",
    "truncamento": "termo com `*` (subconjunto, forma radical ou `[[curadas]]`)",
    "numero": "`[cobertura] plural = \"explícito\"`",
    "vocabulario_controlado": "`[[composicao.facetas]] campo` de descritor",
    "filtros": "`[[criterios]] clausula` de destino `consulta`",
    "execucao": "`[[execucao.expressoes]]`",
    "particao": "`[execucao] forma = \"particionada\"` ou consulta acima do teto",
    "stemming": "—",
}
T_ADAPTADOR_CAPACIDADES = {}
for _cap in CAPACIDADES:
    _t = TabelaFonte(
        f"fonte.adaptador.{_cap}", F, f"adaptador.{_cap}", pai=T_ADAPTADOR,
        exigencia=OPCIONAL,
        descricao=f"capacidade `{_cap}`; o estado é calculado do elemento; usada pela "
                  f"estratégia sem estado medido ou documentado, reprova")
    CampoFonte(_t, "elemento", "texto",
               descricao="elemento de [[sintaxe]] ou de [[regras_de_montagem]] que sustenta "
                         "a capacidade; inexistente reprova")
    CampoFonte(_t, "nota", "texto", OPCIONAL,
               descricao="observação sobre o uso da capacidade")
    CampoCalculado(_t, "estado",
                   "calculado da situação do elemento: medicao → medido; oficial ou "
                   "secundaria → documentado; nao_verificado e inexistente, iguais; o "
                   "adaptador aplica só medido ou documentado; declarar reprova")
    _t.retirados["citacao"] = ("a evidência da capacidade é o elemento que a sustenta, cuja "
                               "citação é calculada do resultado registrado")
    T_ADAPTADOR_CAPACIDADES[_cap] = _t

T_REDUCAO = TabelaFonte("fonte.reducao", F, "reducao", multipla=True, exigencia=OPCIONAL,
                        minimo=0, descricao="§3, termo vigente fora dos blocos")
CampoFonte(T_REDUCAO, "faceta", "texto")
CampoFonte(T_REDUCAO, "termo", "texto")
CampoFonte(T_REDUCAO, "motivo", "texto",
           descricao="com `radical`, afirma alcance pela forma radical (conferido); com "
                     "`pendente`, lacuna em aberto")
MOTIVO_RADICAL = "radical"
MOTIVO_PENDENTE = "pendente"

T_COMPOSICAO = TabelaFonte("fonte.composicao", F, "composicao",
                           descricao="parâmetros de composição dos blocos")
D_ASPAS = CampoFonte(T_COMPOSICAO, "aspas", "texto", dominio=("todo_termo", "locucao"),
                     descricao="`locucao`: aspas só no termo com espaço ou hífen")
ASPAS_TODO_TERMO, ASPAS_LOCUCAO = D_ASPAS.dominio
D_PROXIMIDADE = CampoFonte(T_COMPOSICAO, "proximidade", "texto ou tabela",
                           dominio=("nenhum",),
                           descricao="`nenhum` ou {operador = \"NEAR\", distancia = 5}; "
                                     "com proximidade, as âncoras ficam no mesmo campo")
D_DISJUNCAO = CampoFonte(T_COMPOSICAO, "disjuncao", "texto",
                         dominio=("em_linha", "consultas_separadas"),
                         descricao="`consultas_separadas`: cada alternativa de um grupo "
                                   "com OR vira consulta própria")
DISJUNCAO_EM_LINHA, DISJUNCAO_SEPARADA = D_DISJUNCAO.dominio
# Modelo da restrição a um DOI (ex.: `DOI({doi})`), usado só pelo diagnóstico da perda.
C_DOI_MODELO = CampoFonte(
    T_COMPOSICAO, "doi", "texto", OPCIONAL,
    descricao=f"modelo da restrição a um DOI, com o marcador {MARCADOR_DOI}; sem o "
              f"marcador, reprova")
T_COMP_FACETAS = TabelaFonte("fonte.composicao.facetas", F, "composicao.facetas",
                             multipla=True, pai=T_COMPOSICAO,
                             descricao="uma por faceta do protocolo")
CampoFonte(T_COMP_FACETAS, "faceta", "texto")
CampoFonte(T_COMP_FACETAS, "campo", "texto",
           descricao="texto literal do campo, como a base o escreve; vazio = sem campo")
D_FORMA_CAMPO = CampoFonte(T_COMP_FACETAS, "forma", "texto", dominio=("envolve", "prefixa"),
                           descricao="`envolve`: campo(grupo); `prefixa`: campo em cada termo")
FORMA_ENVOLVE, FORMA_PREFIXA = D_FORMA_CAMPO.dominio
CampoFonte(T_COMP_FACETAS, "rotulo", "texto", OPCIONAL,
           descricao="nome curto da faceta no rótulo das consultas separadas")
CampoFonte(T_COMP_FACETAS, "cor", "texto", OPCIONAL, descricao="marca da faceta no texto")

T_CONSULTAS_CAMPO = TabelaFonte("fonte.consultas_de_campo", F, "consultas_de_campo",
                                multipla=True, exigencia=OPCIONAL, minimo=0,
                                descricao="cada expressão executada vira uma consulta por "
                                          "entrada, rotulada `<n><letra>`")
CampoFonte(T_CONSULTAS_CAMPO, "letra", "texto")
CampoFonte(T_CONSULTAS_CAMPO, "faceta", "texto")
CampoFonte(T_CONSULTAS_CAMPO, "string", "texto", descricao="STRn ou id de subconjunto")
CampoFonte(T_CONSULTAS_CAMPO, "campo", "texto")
CampoFonte(T_CONSULTAS_CAMPO, "rotulo", "texto")

T_SUBCONJUNTOS = TabelaFonte("fonte.subconjuntos", F, "subconjuntos", multipla=True,
                             exigencia=OPCIONAL, minimo=0,
                             descricao="termo fora da STR da faceta, e não subsumido por "
                                       "ela, reprova")
T_RADICAL = TabelaFonte("fonte.radical", F, "radical", multipla=True, exigencia=OPCIONAL,
                        minimo=0, descricao="forma radical que substitui a STR da faceta")
for _t in (T_SUBCONJUNTOS, T_RADICAL):
    CampoFonte(_t, "id", "texto", descricao="`STRn` ou `STRn<letra>`")
    CampoFonte(_t, "faceta", "texto")
    CampoFonte(_t, "campo", "texto")
    CampoFonte(_t, "termos", "lista de textos")
    CampoFonte(_t, "rotulo", "texto")

T_EXECUCAO = TabelaFonte("fonte.execucao", F, "execucao", descricao="§4")
FORMAS_EXECUCAO = ("unica", "particionada", "curada")
FORMA_EXECUCAO_TEXTO = {"unica": "única", "particionada": "particionada",
                        "curada": "curada"}
D_EXECUCAO_F = CampoFonte(T_EXECUCAO, "forma", "texto", dominio=FORMAS_EXECUCAO,
                          descricao="sem padrão; `unica` com partição necessária reprova")
T_EXPRESSOES_F = TabelaFonte("fonte.execucao.expressoes", F, "execucao.expressoes",
                             multipla=True, pai=T_EXECUCAO,
                             descricao="uma por expressão do protocolo")
CampoFonte(T_EXPRESSOES_F, "id", "texto", descricao="EBn do protocolo")
CampoFonte(T_EXPRESSOES_F, "titulo", "texto", descricao="vai a `### EBn (<titulo>)`")
CampoFonte(T_EXPRESSOES_F, "estatuto", "texto", OPCIONAL, dominio=ESTATUTOS,
           descricao="só quando difere do papel lido do protocolo")

T_REGRAS = TabelaFonte("fonte.regras_de_montagem", F, "regras_de_montagem", multipla=True,
                       exigencia=OPCIONAL, minimo=0,
                       descricao="§4, \"Como esta base exige a montagem\"")
CampoFonte(T_REGRAS, "texto", "texto")
CampoFonte(T_REGRAS, "situacao", "texto", OPCIONAL, dominio=SITUACOES,
           descricao="as mesmas exigências da situação de [[sintaxe]]")
CampoFonte(T_REGRAS, "fonte", "texto", OPCIONAL,
           descricao="as mesmas exigências da fonte de [[sintaxe]]")
CampoFonte(T_REGRAS, "sondagem", "texto", OPCIONAL)
CampoFonte(T_REGRAS, "sem_sondagem", "texto", OPCIONAL)
CampoCalculado(T_REGRAS, "situacao (com sondagem)", _DESCRICAO_SITUACAO_CALCULADA)
CampoCalculado(T_REGRAS, "citacao", _DESCRICAO_CITACAO_CALCULADA)

T_CURADAS = TabelaFonte("fonte.curadas", F, "curadas", multipla=True, exigencia=OPCIONAL,
                        minimo=0, descricao="exigida com `forma = \"curada\"`")
CampoFonte(T_CURADAS, "grupo", "texto")
CampoFonte(T_CURADAS, "consulta", "texto")
CampoFonte(T_CURADAS, "facetas", "lista de textos")

T_SEMENTES_F = TabelaFonte("fonte.sementes", F, "sementes", multipla=True,
                           exigencia=OPCIONAL, minimo=0,
                           descricao="observação por semente, citada pelo `doi`; DOI fora do "
                                     "arquivo de sementes ou de semente sem a base reprova")
CampoFonte(T_SEMENTES_F, "doi", "texto")
CampoFonte(T_SEMENTES_F, "observacao", "texto")
T_SEMENTES_F.retirados["id"] = ("a semente se cita pelo `doi`, que não muda quando o `id` "
                                "é renumerado")

T_SONDAGENS = TabelaFonte("fonte.sondagens", F, "sondagens", multipla=True,
                          exigencia=OPCIONAL, minimo=0,
                          descricao="roteiro executável; ciclo em `depende_de` reprova")
I_SD = Identificador("sd", F, None, "SD", descricao="SDn em sequência por base")
CampoFonte(T_SONDAGENS, "id", "texto", descricao="SDn")
CampoFonte(T_SONDAGENS, "elementos", "lista de textos",
           descricao="elementos de [[sintaxe]] ou textos de [[regras_de_montagem]]")
CampoFonte(T_SONDAGENS, "objetivo", "texto")
CampoFonte(T_SONDAGENS, "pre_requisitos", "lista de textos")
CampoFonte(T_SONDAGENS, "passos", "lista de textos")
CampoFonte(T_SONDAGENS, "observar", "lista de textos")
T_SONDAGENS.retirados["evidencia"] = (
    "o roteiro não pede evidência a guardar em arquivo: o que se registra é o resultado, por "
    "`sondagem executar`, e o que observar (mensagem visível, exportação) vai em `observar`")
CampoFonte(T_SONDAGENS, "depende_de", "lista de textos", OPCIONAL)
T_SOND_CONSULTAS = TabelaFonte("fonte.sondagens.consultas", F, "sondagens.consultas",
                               multipla=True, pai=T_SONDAGENS,
                               descricao="ao menos uma por sondagem")
D_PAPEL_CONSULTA = CampoFonte(T_SOND_CONSULTAS, "papel", "texto", dominio=PAPEIS_CONSULTA)
C_SOND_TEXTO = CampoFonte(
    T_SOND_CONSULTAS, "texto", "texto", OPCIONAL,
    descricao="consulta literal, exclusiva com `expressao` e com `sementes = true` (as duas "
              "formas juntas, ou nenhuma sem `sementes = true`, reprovam); marca de "
              "referência no texto reprova (frase-padrão de marca de referência)")
C_SOND_EXPRESSAO = CampoFonte(
    T_SOND_CONSULTAS, "expressao", "texto", OPCIONAL,
    descricao="EBn do protocolo, com bloco nesta base: o texto é o da consulta na composição "
              "corrente, o mesmo da §4; exclusiva com `texto`")
CONSULTA_MAIS_LONGA = "mais_longa"
C_SOND_CONSULTA = CampoFonte(
    T_SOND_CONSULTAS, "consulta", "texto", OPCIONAL,
    descricao=f"com `expressao`: o id de uma consulta da expressão ou `{CONSULTA_MAIS_LONGA}` "
              f"(empate: a primeira na ordem da §4); exigida quando a expressão tem várias "
              f"consultas; id inexistente reprova")
C_SOND_SEM_PROXIMIDADE = CampoFonte(
    T_SOND_CONSULTAS, "sem_proximidade", "booleano", OPCIONAL,
    descricao="com `expressao` de consulta única: as âncoras unidas por AND no lugar do "
              "operador de proximidade; reprova na base sem `[composicao] proximidade` e na "
              "expressão que não usa proximidade")
METADE_PARTES = (1, 2)
C_SOND_METADE = CampoFonte(
    T_SOND_CONSULTAS, "metade", "tabela", OPCIONAL,
    descricao="com `expressao` de consulta única: {faceta = \"FCTn\", parte = 1 | 2}; só a "
              "metade indicada dos termos da faceta, em ordem, entra (a parte 1 fica com o "
              "termo excedente); faceta fora da composição ou da expressão, e parte fora de "
              "{1, 2}, reprovam")
C_SOND_DISTANCIA = CampoFonte(
    T_SOND_CONSULTAS, "distancia", "inteiro", OPCIONAL,
    descricao="com `expressao` de consulta única: o operador de proximidade da base com esta "
              "distância (inteiro positivo) no lugar da declarada; reprova na base sem "
              "`[composicao] proximidade`, igual à distância da base e junto com "
              "`sem_proximidade`")
C_SOND_RESTRICAO = CampoFonte(
    T_SOND_CONSULTAS, "restricao", "tabela", OPCIONAL,
    descricao="com `expressao` de consulta única: {termos = [\"…\"]}; um grupo com os termos, "
              "em forma literal e fora do protocolo, unido por AND no campo das âncoras, antes "
              "das cláusulas de filtro; lista vazia reprova")
C_SOND_SEMENTES = CampoFonte(
    T_SOND_CONSULTAS, "sementes", "booleano", OPCIONAL,
    descricao="só `true`: restringe a consulta às sementes esperadas na base pelo modelo "
              "`[composicao] doi`, num grupo unido por AND ao texto da `expressao` antes das "
              "cláusulas de filtro; sem `texto` nem `expressao`, o grupo sozinho é o controle. "
              "Junto com `texto`, ou sem `[composicao] doi`, ou sem semente com DOI, reprova")
CampoFonte(T_SOND_CONSULTAS, "onde", "texto", descricao="caixa, campo ou filtro")
CampoFonte(T_SOND_CONSULTAS, "muda", "texto", OPCIONAL,
           descricao="o que muda em relação ao controle")
# Transformações da referência: conjunto fechado, aplicadas na composição.
TRANSFORMACOES = (C_SOND_SEM_PROXIMIDADE.chave, C_SOND_METADE.chave, C_SOND_DISTANCIA.chave,
                  C_SOND_RESTRICAO.chave)
# Marca, no roteiro, dos termos que uma transformação leva à consulta sem estarem no protocolo.
MARCA_FORA_DO_PROTOCOLO = "fora do protocolo"
# Marcas de referência a outro trecho do procedimento: lista fechada. Em `texto`, reprovam
# (a consulta seria prosa, não literal); a garantia é `expressao`, e a detecção impede que o
# defeito conhecido volte. A cor de cada faceta vem de `[composicao.facetas] cor` da fonte.
LOCUCAO_REFERENCIA = "procedimento gerado"
FR_MARCA_REFERENCIA = FrasePadrao(
    "fonte.marca_referencia", F, None,
    f"EBn, STRn, FCTn, a cor de uma faceta ou \"{LOCUCAO_REFERENCIA}\"  (em `texto` de "
    f"[[sondagens.consultas]])",
    rf"\b(?:{I_EB.prefixo}|{I_STR.prefixo}|{I_FCT.prefixo})\d+\b", exigencia=OPCIONAL,
    descricao="marca em `texto` reprova a base, nomeando a sondagem, a consulta e a marca; "
              "a consulta por referência se declara com `expressao`")
T_SOND_LEITURAS = TabelaFonte("fonte.sondagens.leituras", F, "sondagens.leituras",
                              multipla=True, pai=T_SONDAGENS, minimo=2,
                              descricao="ao menos duas; uma delas, a inconclusiva, com "
                                        "`estado = \"nao_verificado\"`")
CampoFonte(T_SOND_LEITURAS, "resultado", "texto", descricao="condição observável")
CampoFonte(T_SOND_LEITURAS, "conclusao", "texto")
CampoFonte(T_SOND_LEITURAS, "estado", "texto", dominio=SITUACOES,
           descricao="a situação que o elemento passa a ter")
# Leitura calculada: conjunção de comparações encadeadas, separadas por vírgula, só entre
# `R<k>` (retorno da consulta k da sondagem, na ordem) e inteiros não negativos. Sem
# aritmética nem disjunção: o que não cabe nisso fica como leitura declarada.
OPERADORES_RELACAO = ("<=", ">=", "!=", "<", ">", "=")
CampoFonte(T_SOND_LEITURAS, "relacao", "texto", OPCIONAL,
           descricao="conjunção de comparações entre os retornos (`R<k>`, k da consulta na "
                     "ordem) e inteiros não negativos, com os operadores "
                     f"{{{', '.join(OPERADORES_RELACAO)}}}, encadeadas e separadas por "
                     "vírgula (ex.: \"0 < R2 < R1 <= R3, 0 < R4 <= R3\"); com ela em toda "
                     "leitura não inconclusiva, `sondagem executar` calcula a leitura. Proibida na "
                     "leitura inconclusiva; consulta inexistente, operador fora do conjunto ou "
                     "texto ilegível reprova a base")
CampoFonte(T_SOND_LEITURAS, "conferir", "texto", OPCIONAL,
           descricao="verificação qualitativa que o retorno não decide; só com `relacao`. "
                     "Com ela, o registro da leitura calculada exige `--conferido`")

# Prosa da fonte: a tabela `[prosa]`, no próprio arquivo da fonte. Cada campo é texto em
# markdown, de várias linhas (string literal `'''`, sem escape); campo → posição no
# procedimento. Nenhum campo admite título: os títulos do procedimento são gerados.
PROSA = {
    "notas_sintaxe": "§1, depois da tabela de sintaxe",
    "estrategia_de_proximidade": "§4, subseção \"Estratégia de proximidade\"",
    "como_executar": "§6, subseção \"Como executar\" (obrigatório)",
    "notas_execucao": "§6, depois das linhas fixas de execução",
    "notas_sementes": "§5, depois do limiar",
}
# Arquivo de cada campo de `[prosa]`: as notas de sintaxe ficam com o que a base faz; o
# resto, com o que se decide fazer nela.
PROSA_DO_ARQUIVO = {nome: ("adaptador" if nome == "notas_sintaxe" else "estrategia")
                    for nome in PROSA}
PROSA_OBRIGATORIA = "como_executar"
LINHA_EXECUCAO = "- Execução:"
T_PROSA = TabelaFonte("fonte.prosa", F, "prosa",
                      descricao="campo de nome desconhecido ou falta de `como_executar` "
                                "reprova a base, nomeando o campo e os admitidos")
for _nome, _posicao in PROSA.items():
    CampoFonte(T_PROSA, _nome, "texto",
               EXIGIDO if _nome == PROSA_OBRIGATORIA else OPCIONAL,
               descricao=f"markdown de várias linhas; {_posicao}")
T_PROSA.retirados["variantes"] = ("as variantes se declaram em `[[variantes]]`, com classe, "
                                  "degrau, disparo e forma")
FR_PROSA = FrasePadrao(
    "fonte.prosa.forma", F, None,
    "markdown sem título de nenhum nível, em `[prosa]` e na `forma` de `[[variantes]]`; sem a "
    "linha `- Execução:`; a linha PENDENTE marca o que falta apurar",
    r"^(#{1,6})\s", exigencia=OPCIONAL,
    descricao="título de qualquer nível e a linha `- Execução:` reprovam a base, nomeando "
              "`[prosa].<campo>` ou a variante, e a linha dentro dele; fora de bloco de "
              "código cercado")

# Variantes previstas: cada uma com classe, degrau da escada do protocolo e disparo. A §6
# as ordena pela escada; a declaração não decide a ordem.
CLASSES_VARIANTE = ("contingencia", "revocacao", "precisao", "medicao")
CLASSES_COM_DEGRAU = ("revocacao", "precisao")
DISPAROS_DA_CLASSE = {
    "contingencia": ("recusa_interface", "teto_retorno"),
    "revocacao": ("recuperacao_sementes", "anatomia_da_perda"),
    "precisao": ("volume",),
    "medicao": ("medicao",),
}
DISPAROS = tuple(x for v in DISPAROS_DA_CLASSE.values() for x in v)
T_VARIANTES = TabelaFonte(
    "fonte.variantes", F, "variantes", multipla=True, exigencia=OPCIONAL,
    descricao="título repetido, degrau fora da escada do protocolo ou da classe, degrau em "
              "contingência ou medição, disparo incoerente com a classe e degrau cuja "
              "categoria de sintaxe não tem elemento com situação diferente de `inexistente` "
              "reprovam a base, nomeando a variante e o campo")
CampoFonte(T_VARIANTES, "titulo", "texto", descricao="único na base")
CampoFonte(T_VARIANTES, "classe", "texto", dominio=CLASSES_VARIANTE)
CampoFonte(T_VARIANTES, "degrau", "texto", OPCIONAL,
           descricao="exigido em `revocacao` e `precisao`, degrau da escada do protocolo da "
                     "mesma classe; proibido nas demais")
CampoFonte(T_VARIANTES, "disparo", "texto", dominio=DISPAROS,
           descricao="; ".join(f"`{c}`: {', '.join(v)}" for c, v in DISPAROS_DA_CLASSE.items()))
CampoFonte(T_VARIANTES, "nota_disparo", "texto", OPCIONAL,
           descricao="concretiza o disparo na base")
CampoFonte(T_VARIANTES, "forma", "texto",
           descricao="markdown de várias linhas, sem título; pode trazer bloco de código com "
                     "a consulta literal")
# Pasta da base fechada: só os quatro arquivos de nome fixo; e, quando o padrão termina na
# sigla, a pasta que contém as pastas das bases só tem pastas de base.
FR_PASTA_FECHADA = FrasePadrao(
    "fonte.pasta_fechada", F, None,
    f"na pasta da base, só {', '.join(NOMES_DA_PASTA)}; na pasta das bases, só uma pasta "
    f"por sigla da tabela de bases",
    r".*", exigencia=OPCIONAL,
    descricao="arquivo ou subpasta estranha na pasta da base reprova a base, e entrada da "
              "pasta das bases que não é sigla do protocolo reprova, nomeando o caminho "
              "(documentos validar)")
F_CITACAO = FrasePadrao(
    "fonte.citacao_execucao", F, None,
    "BDn/<id>  (no texto, `(BDn/<id>)`) em toda menção ao registro das execuções ou ao "
    f"{arquivo('sondagens')}",
    r"\b(BD\d+)/([A-Za-z0-9][\w.-]*)", exigencia=OPCIONAL,
    descricao="menção ao arquivo sem a citação, ou citação com BDn de outra base ou com id "
              "ausente do seu arquivo, reprova a base: id na forma de resultado de sondagem "
              f"resolve só no bloco de resultados do {arquivo('sondagens')} da base, e outro, "
              "só em `execucoes` do registro das execuções (python3 -m rsl dados validar)")

# Esqueleto e texto fixo do procedimento gerado (saída; não tem leitura).
ESQUELETO = {
    "titulo": "# Strings de busca — {nome}",
    "s1": "## 1. Estado de verificação da sintaxe e capacidades",
    "s1_colunas": ("Elemento", "Categoria", "Situação", "Fonte", "Sondagem"),
    "s1_capacidades": "### Capacidades do adaptador",
    "s1_capacidades_colunas": ("Capacidade", "Estado", "Elemento", "Sondagem"),
    "s2": "## 2. Critérios de elegibilidade e sua implementação",
    "s2_colunas": ("Critério", "ID", "Na consulta?", "Como"),
    "s3": "## 3. Strings por faceta e declaração de cobertura",
    "s3_declaracao": "### Declaração de cobertura",
    "s4": "## 4. Expressões e consultas operacionais",
    "s4_montagem": "### Como esta base exige a montagem",
    "s4_proximidade": "### Estratégia de proximidade",
    "s4_curadas": "### Forma curada",
    "s5": "## 5. Conjunto-semente e procedimento de recuperação das sementes",
    "s6": "## 6. Instruções de execução, exportação, registro, variantes e ressalvas",
    "s6_como": "### Como executar",
    "s6_variantes": "### Variantes previstas",
    # Grupo por classe e título de cada variante; o de revocação e precisão traz o degrau e
    # o ajuste da escada do protocolo.
    "s6_classe": "#### {classe}",
    "s6_variante": "##### {titulo}",
    "s6_variante_degrau": "##### {degrau} ({ajuste}): {titulo}",
    "s6_ressalvas": "### Ressalvas",
    "s7": "## 7. Sondagens pendentes e registradas",
    "s7_sondagens": "### Sondagens a executar",
    "s7_registradas": "### Sondagens registradas",
    "s7_registradas_colunas": ("Sondagem", "Objetivo", "Leitura", "Conclusão", "Estado",
                               "Citação"),
    "separador": "---",
}
# Variantes previstas: nome de cada classe, na ordem da §6; texto do disparo, com o parâmetro
# pelo nome e o comando que exibe o valor; regra fixa de cada classe.
CLASSE_TEXTO = {"contingencia": "Contingência", "revocacao": "Revocação",
                "precisao": "Precisão", "medicao": "Medição"}
_MOSTRAR = "`python3 -m rsl configuracao mostrar`"
DISPARO_TEXTO = {
    "recusa_interface": "a interface recusa a consulta.",
    "teto_retorno": "o retorno excede o teto de exibição ou de exportação da base (§1).",
    "recuperacao_sementes": f"recuperação das sementes da união abaixo de "
                            f"`limiar_recuperacao_sementes` ({_MOSTRAR}), com o volume da "
                            f"filtragem dentro de `capacidade_filtragem`.",
    "anatomia_da_perda": f"a anatomia da perda (`python3 -m rsl recuperacao diagnosticar`) "
                         f"atribui a perda de sementes ao que este degrau ajusta, com a "
                         f"recuperação abaixo de `limiar_recuperacao_sementes` ({_MOSTRAR}).",
    "volume": f"volume da filtragem acima de `capacidade_filtragem` ({_MOSTRAR}; indicador "
              f"`volume_filtragem` de `python3 -m rsl indicadores gerar`), com a recuperação "
              f"das sementes da união aprovada.",
    "medicao": "medição prevista no procedimento.",
}
_REGRA_DEGRAU = ("medir o degrau contra o conjunto-semente; degrau com recuperação das "
                 "sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige "
                 "emenda ao protocolo.")
REGRA_DA_CLASSE = {
    "contingencia": "a forma se registra como adaptação, e a união das partes é por "
                    "deduplicação.",
    "revocacao": _REGRA_DEGRAU,
    "precisao": _REGRA_DEGRAU,
    "medicao": "executada fora do corpus, nunca como forma de execução.",
}
# Degrau de negação: o ajuste da escada nomeia o operador NOT.
NEGACAO = re.compile(r"\bNOT\b")

# As sete seções de nível 2 do procedimento, na ordem.
SECOES_DO_PROCEDIMENTO = tuple(ESQUELETO[f"s{n}"] for n in range(1, 8))
TEXTO_FIXO = {
    "aviso": "<!-- Gerado por `python3 -m rsl base gerar {sigla} --gravar` a partir "
             "da pasta da base (`[execucao] buscas`: adaptador.toml, sondagens.toml e "
             "estrategia.toml), do protocolo "
             "e do arquivo de sementes. Não editar: a edição à mão reprova em `documentos "
             "validar`. -->",
    "s3_intro": "`STRn` é o identificador do protocolo e `#n` o número da string na "
                "composição. Mapa das facetas: {mapa}.",
    "s3_declaracao": "Declarada em `estrategia.toml` da pasta da base (`[execucao] buscas`), `[cobertura]`; conferida por `python3 -m "
                     "rsl documentos validar`.",
    "s3_reducao": "**Redução desta base.**",
    "s7_registradas": "Uma linha por sondagem com resultado registrado vigente, no bloco de "
                      "resultados de `sondagens.toml` da pasta da base (`[execucao] buscas`). O roteiro completo de uma delas, para "
                      "refazê-la, sai impresso, sem gravar, por `python3 -m rsl sondagem executar "
                      "{sigla} SDn`.",
    "s7_seguranca": "Uma consulta por vez, sem nova tentativa automática; parar diante de "
                    "captcha, aviso de atividade atípica ou bloqueio, e registrar com "
                    "`python3 -m rsl sondagem executar {sigla} SDn --retorno …`.",
    "s7_nenhuma": "Nenhuma sondagem declarada em `sondagens.toml` da pasta da base (`[execucao] buscas`).",
    "fidelidade": "- **Fidelidade:** divergência acima de `divergencia_fidelidade` "
                  "(`python3 -m rsl configuracao mostrar`) entre {expressoes} executadas e "
                  "derivadas reprova a derivação.",
    "sensibilidade": "- **Sensibilidade:** fração elegível de `{controle} \\ {executada}` abaixo "
                     "do limite inferior da faixa `sensibilidade` (`python3 -m rsl "
                     "configuracao mostrar`) mantém {executada}; acima do superior, leva à "
                     "reconsideração, com emenda.",
    "retorno_zero": "- **Retorno zero:** {executada} = 0 ou {controle} = 0 é defeito de "
                    "execução até prova em contrário; contagem derivada próxima de zero "
                    "exige execução direta antes do relato.",
    "s5_intro": "Esperadas nesta base, conforme o protocolo. Estado de conferência e "
                "indexação declarada (`bases`) no arquivo de sementes "
                "(`[protocolo] sementes`); recuperação medida por "
                "`python3 -m rsl recuperacao medir`.",
    "s5_procedimento": "**Procedimento.** *Etapa 1:* buscar o título entre aspas, sem "
                       "recorte temporal e sem as expressões; semente não indexada sai do "
                       "denominador e se registra no campo `bases` do arquivo de sementes. "
                       "*Etapa 2:* `recuperacao medir` procura a semente na exportação de "
                       "{executada} pelo DOI e pelo título, sem reexecutar a busca.",
    "s6_orientacao": "Orientação geral do protocolo: {geral}. Ordem pela escada de ajuste e "
                     "regra de decisão do protocolo (\"{subsecao}\"); a ordem de declaração "
                     "na fonte não a altera.",
    "s6_disparo": "- **Disparo:** {texto}",
    "s6_nota_disparo": " {nota}",
    "s6_regra": "- **Regra:** {texto}",
    "s6_negacao": "- **Inspeção:** antes da adoção, listar e inspecionar os registros que a "
                  "negação retira.",
    "s5_limiar": "**Limiar de recuperação das sementes** "
                 "(`limiar_recuperacao_sementes`, `python3 -m rsl configuracao mostrar`), "
                 "sobre a união das bases. A recuperação por base indica qual base e qual "
                 "faceta falharam.",
}
EXECUCAO_TEXTO = {PAPEL_EXECUTADA: "executar e exportar: é o corpus desta base",
                  PAPEL_CONTROLE: "executar uma única vez, na mesma data; não compõe o corpus",
                  "fidelidade": "executar só para o teste de fidelidade da derivação",
                  "derivada": "não executar; derivação local"}
ESTATUTO_FRASE = {PAPEL_EXECUTADA: "Executada e exportada nesta base.",
                  PAPEL_CONTROLE: f"{EXPRESSAO_CONTROLE.capitalize()} de sensibilidade — executada uma única vez; não compõe o "
                           "corpus.",
                  "fidelidade": "Derivada localmente — executar apenas no teste de "
                                "fidelidade.",
                  "derivada": "Derivada localmente — não executar."}
ESTATUTO_PAPEL = {PAPEL_EXECUTADA: "(executada)", PAPEL_CONTROLE: f"({EXPRESSAO_CONTROLE} de sensibilidade)"}

# Modelos textuais de `base iniciar`, um por arquivo editável da pasta: a biblioteca
# padrão lê TOML e não o escreve. `{...}` é preenchido com o derivável; o resto vem com a marca
# PENDENTE.
_CABECALHO_INICIO = '''# {natureza} de {nome} ({bd}): `{arquivo}` da pasta da base, criado por
# `python3 -m rsl base iniciar {sigla}`. Esquema: `python3 -m rsl gramatica mostrar`.
# Toda marca "{pendente}" é trabalho a fazer: a base fica reprovada até não restar nenhuma.
'''
MODELOS_INICIO = {
    "adaptador": _CABECALHO_INICIO + '''
{sintaxe}
# Capacidades do adaptador: cada uma aponta o elemento de [[sintaxe]] que a sustenta; o estado
# é calculado da situação dele, e o adaptador aplica só o medido ou o documentado.
[adaptador]
{capacidades}''',
    "sondagens": _CABECALHO_INICIO + '''
# Roteiro das sondagens: uma tabela [[sondagens]] por sondagem, com consultas e leituras. Os
# resultados registrados vêm, no fim, no bloco gravado só por `sondagem executar`.
''',
    "estrategia": _CABECALHO_INICIO + '''
ressalvas = []

{criterios}
[cobertura]
plural = "explícito"
teto = "{pendente}"
derivacoes = ["{pendente}"]

[cobertura.idiomas]
{idiomas}

[composicao]
aspas = "{pendente}"
proximidade = "{pendente}"
disjuncao = "{pendente}"
{composicao}
[execucao]
forma = "{pendente}"
{expressoes}
{sementes}
[prosa]
como_executar = "{pendente}"

# Variantes previstas (opcional): uma tabela [[variantes]] por variante, com `titulo`,
# `classe` (contingencia, revocacao, precisao, medicao), `degrau` da escada do protocolo (só
# em revocacao e precisao), `disparo` da classe, `nota_disparo` e `forma`, sem título. A §6
# as ordena pela escada; `python3 -m rsl gramatica mostrar` dá o contrato.
''',
}
NATUREZA_INICIO = {"adaptador": "Sintaxe e capacidades", "sondagens": "Sondagens",
                   "estrategia": "Estratégia"}


# ====================================================================== arquivo de termos
X = TERMOS
T_RAIZ_TERMOS = TabelaFonte("termos", X, "", exigencia=OPCIONAL,
                            descricao="arquivo ausente: nenhuma decisão nem contagem; TOML "
                                      "inválido ou chave fora do esquema reprova")
T_TERMOS = TabelaFonte("termos.termos", X, "termos", multipla=True, exigencia=OPCIONAL,
                       minimo=0,
                       descricao="uma tabela por termo do quadro, identificada por faceta, "
                                 "idioma e termo; chave repetida reprova; a tabela sem termo "
                                 "no quadro, ou o termo sem tabela, é dessincronia")
CampoFonte(T_TERMOS, "faceta", "texto", descricao="faceta do quadro (FCTn)")
CampoFonte(T_TERMOS, "idioma", "texto", descricao="idioma do quadro")
CampoFonte(T_TERMOS, "termo", "texto", descricao="o termo, na grafia do quadro")
CampoFonte(T_TERMOS, "recusa_padronizacao", "texto", OPCIONAL,
           descricao="o motivo da recusa da padronização pelo ReT")
CampoFonte(T_TERMOS, "termo_adotado", "texto", OPCIONAL,
           descricao="a forma aceita, quando diferente do termo do quadro")
CampoFonte(T_TERMOS, "aceite_ReT", "booleano", OPCIONAL,
           descricao="aceite do ReT; ausente é sem decisão")
D_CONTAGEM = CampoFonte(T_TERMOS, "contagem", "texto", OPCIONAL,
                        dominio=("irregular", "nao_contavel", "vetada"),
                        descricao="`irregular` e `vetada` exigem `formas`; `nao_contavel` não "
                                  "as admite; toda contagem exige `origem`")
EXC_IRREGULAR, EXC_NAO_CONTAVEL, EXC_VETADA = D_CONTAGEM.dominio
CampoFonte(T_TERMOS, "formas", "lista de textos", OPCIONAL,
           descricao="irregular: as formas de plural; vetada: a forma que não se usa")
CampoFonte(T_TERMOS, "origem", "texto", OPCIONAL,
           descricao="fonte ou decisão que sustenta a contagem; exigida com `contagem`")
CampoFonte(T_TERMOS, "equivale", "lista de textos", OPCIONAL,
           descricao="termos do quadro, da mesma faceta e de outro idioma, na forma "
                     "\"<termo> (<idioma>)\"; termo ausente do quadro reprova; a "
                     "equivalência não precisa ser recíproca")
CampoFonte(T_TERMOS, "nota_escopo", "texto", OPCIONAL,
           descricao="nota de escopo do termo")
_MOTIVO_DO_SCRIPT = ("campo do script, do registro de consultas (`[execucao] consultas`)")
for _c in ("consultado_em", "origem_da_consulta", "termos_localizados", "termo_recomendado",
           "recomendacao"):
    T_TERMOS.retirados[_c] = _MOTIVO_DO_SCRIPT
T_PALAVRAS = TabelaFonte("termos.palavras", X, "palavras", multipla=True, exigencia=OPCIONAL,
                         minimo=0,
                         descricao="contagem da palavra principal de uma locução (a última em "
                                   "`en`; a primeira em `pt` e `es`), nas mesmas regras de "
                                   "`[[termos]]`; palavra repetida no idioma reprova; não é "
                                   "sincronizada com o quadro")
CampoFonte(T_PALAVRAS, "forma", "texto", descricao="a palavra, na grafia do quadro")
CampoFonte(T_PALAVRAS, "idioma", "texto", descricao="idioma do quadro")
CampoFonte(T_PALAVRAS, "contagem", "texto", dominio=("irregular", "nao_contavel", "vetada"),
           descricao="`irregular` e `vetada` exigem `formas`; `nao_contavel` não as admite")
CampoFonte(T_PALAVRAS, "formas", "lista de textos", OPCIONAL,
           descricao="irregular: as formas de plural da palavra; vetada: a forma que não se "
                     "usa")
CampoFonte(T_PALAVRAS, "origem", "texto",
           descricao="fonte ou decisão que sustenta a contagem")

# ============================================================ registro de consultas
C = CONSULTAS
T_RAIZ_CONSULTAS = TabelaFonte("consultas", C, "", exigencia=OPCIONAL,
                               descricao="arquivo ausente: nenhum termo consultado; TOML "
                                         "inválido ou chave fora do esquema reprova")
T_CONSULTAS = TabelaFonte("consultas.termos", C, "termos", multipla=True,
                          exigencia=OPCIONAL, minimo=0,
                          descricao="uma tabela por termo do quadro, só com campos do "
                                    "script; campo de decisão (`aceite_ReT`, `termo_adotado`, "
                                    "`recusa_padronizacao`), campo desconhecido, campo "
                                    "retirado ou chave repetida reprova")
CampoFonte(T_CONSULTAS, "faceta", "texto", descricao="faceta do quadro (FCTn)")
CampoFonte(T_CONSULTAS, "idioma", "texto", descricao="idioma do quadro")
CampoFonte(T_CONSULTAS, "termo_informado", "texto", descricao="o termo, na grafia do quadro")
CampoFonte(T_CONSULTAS, "consultado_em", "texto", OPCIONAL,
           descricao="marcador de congelamento; ausente é termo aguardando consulta")
CampoFonte(T_CONSULTAS, "origem_da_consulta", "texto", OPCIONAL,
           dominio=("automática", "manual"),
           descricao="`manual` só no termo interrompido por fonte externa; exige "
                     "`consultado_em`")
CampoFonte(T_CONSULTAS, "termos_localizados", "lista de textos", OPCIONAL,
           descricao="termos devolvidos, cada um com o instrumento entre parênteses; sem "
                     "nada devolvido, `[\"sem sugestões\"]`")
CampoFonte(T_CONSULTAS, "termo_recomendado", "texto", OPCIONAL,
           descricao="o rótulo recomendado, na forma base e em caixa baixa")
CampoFonte(T_CONSULTAS, "recomendacao", "texto", OPCIONAL, dominio=("descritor", "sinônimo"),
           descricao="descritor ou sinônimo; ausente sem recomendação")
for _c, _m in (("aceite_ReT", "decisão do pesquisador, do arquivo de termos "
                              "(`[protocolo] termos`)"),
               ("termo_adotado", "decisão do pesquisador, do arquivo de termos "
                                 "(`[protocolo] termos`)"),
               ("recusa_padronizacao", "decisão do pesquisador, do arquivo de termos "
                                       "(`[protocolo] termos`)"),
               ("instrumento", "as respostas passaram ao campo `termos_localizados`"),
               ("termo_encontrado", "as respostas passaram ao campo `termos_localizados`"),
               ("encontrados", "as respostas passaram ao campo `termos_localizados`")):
    T_CONSULTAS.retirados[_c] = _m


# ======================================================= resultado de sondagem registrado
R = SONDAGEM
# Forma do `id` de resultado de sondagem: `sd<n>-<data>`. O sufixo `-<k>` só existe nos
# migrados do arquivo misto, enumerados e congelados: `sondagem executar` não o gera, e
# nenhum se acrescenta. Roteia a citação `BDn/<id>`: nessa forma, resolve só no bloco de
# resultados do `sondagens.toml` da base; fora dela, só no registro das execuções, cujo `id`
# não pode tê-la.
ID_RES_SONDAGEM = re.compile(r"sd\d+-\d{4}-\d{2}-\d{2}")
IDS_MIGRADOS_COM_SUFIXO = frozenset({"sd1-2026-11-25-2", "sd8-2026-11-26-2"})


def e_id_de_sondagem(ident):
    """O `id` tem a forma de resultado de sondagem (citação que resolve no bloco de
    resultados): `sd<n>-<data>`, ou um dos migrados com sufixo."""
    return isinstance(ident, str) and (ID_RES_SONDAGEM.fullmatch(ident) is not None
                                       or ident in IDS_MIGRADOS_COM_SUFIXO)


FORMA_ID_RES_SONDAGEM = (f"`sd<n>-<data>` ({ID_RES_SONDAGEM.pattern}); com sufixo, só os "
                         f"migrados {sorted(IDS_MIGRADOS_COM_SUFIXO)}")

M_BLOCO_INICIO = Marcador("bloco_resultados_inicio", R, None, BLOCO_RESULTADOS_INICIO,
                          rf"^{re.escape(BLOCO_RESULTADOS_INICIO)}$", exigencia=OPCIONAL,
                          descricao="linha própria, uma vez; ausente com [[resultados]] "
                                    "presente, repetido ou depois do fim reprova com DADOS")
M_BLOCO_FIM = Marcador("bloco_resultados_fim", R, None, BLOCO_RESULTADOS_FIM,
                       rf"^{re.escape(BLOCO_RESULTADOS_FIM)}$", exigencia=OPCIONAL,
                       descricao="linha própria, uma vez, depois do início; depois dele, só "
                                 "linhas vazias; fora disso reprova com DADOS")
T_RES_SONDAGEM = TabelaFonte(f"{arquivo('sondagens')}.resultados", R, TABELA_RESULTADOS,
                             multipla=True, minimo=0,
                             descricao="só entre os marcadores do bloco, gravado por "
                                       "`sondagem executar`; fora do bloco reprova com "
                                       "DADOS; uma por sondagem, e a repetida reprova")
CampoFonte(T_RES_SONDAGEM, "id", "texto",
           descricao=f"forma {FORMA_ID_RES_SONDAGEM}; fora dela reprova, e a citação nessa "
                     f"forma resolve só no bloco de resultados da base")
CampoFonte(T_RES_SONDAGEM, "sondagem", "texto", descricao="SDn existente no roteiro da base")
CampoFonte(T_RES_SONDAGEM, "data_hora", "texto", descricao="ISO 8601")
CampoFonte(T_RES_SONDAGEM, "consultas", "lista de tabelas",
           descricao="lista de {texto, retorno, mensagem}, na ordem das consultas declaradas; "
                     "`mensagem` (opcional) é a mensagem exibida pela interface naquela "
                     "consulta, gravada por `--mensagem CONSULTA TEXTO`")
CampoFonte(T_RES_SONDAGEM, "leitura", "inteiro",
           descricao="número de uma das leituras declaradas na sondagem do roteiro; o "
                     "resultado e o estado da leitura são lidos do roteiro, não copiados")
LEITURA_CALCULADA, LEITURA_DECLARADA = "calculada", "declarada"
CampoFonte(T_RES_SONDAGEM, "leitura_origem", "texto", OPCIONAL,
           dominio=(LEITURA_CALCULADA, LEITURA_DECLARADA),
           descricao="se a leitura foi calculada pela `relacao` das leituras do roteiro ou "
                     "declarada por `--leitura`; gravada por `sondagem executar` e coberta pelo "
                     "selo; ausente só nos resultados registrados antes do campo")
CampoFonte(T_RES_SONDAGEM, "exportacao", "tabela", OPCIONAL,
           descricao="exportação usada na sondagem, em `[temporarios] pasta`, fora do "
                     "controle de versão: {arquivo, sha256, registros, com_titulo, com_resumo, "
                     "com_palavras_chave, com_doi}, calculados por `sondagem executar "
                     "--exportacao`; com o arquivo presente e SHA-256 diferente, reprova")
T_RES_SONDAGEM.retirados["evidencia"] = (
    "o resultado registrado é a evidência da sondagem, sem arquivo de transcrição; a "
    "exportação, se houver, vai em `exportacao`")
CampoFonte(T_RES_SONDAGEM, "observacao", "texto",
           descricao="gravada por `sondagem executar`, vazia quando não há observação")
CampoFonte(T_RES_SONDAGEM, "selo", "texto",
           descricao="SHA-256 da serialização canônica (JSON com chaves ordenadas, sem "
                     "espaços, UTF-8) dos demais campos, calculado por `sondagem "
                     "executar`; ausente ou divergente (resultado editado à mão) reprova")


# ================================================================ arquivo de avaliação
# A rubrica e o grafo do projeto, localizados por `[gestao] avaliacao`. O arquivo é
# editado pelo pesquisador; nenhum subcomando o grava. A validação semântica (componente
# existente, verificação registrada, aresta imposta, grafo acíclico) é de `avaliacao.rubrica`;
# a gramática descreve só a forma.
V = AVALIACAO
T_RAIZ_AVAL = TabelaFonte("avaliacao", V, "",
                          descricao="TOML inválido ou chave fora do esquema reprova o "
                                    "arquivo")
CampoFonte(T_RAIZ_AVAL, "versao", "texto",
           descricao="versão da rubrica; estampada no dossiê")

T_FAIXAS = TabelaFonte("avaliacao.faixas", V, "faixas",
                       descricao="faixas do índice, com os nomes fixos pelo esquema e os "
                                 "mínimos declarados na rubrica, em ordem decrescente")
CampoFonte(T_FAIXAS, "excelente", "numero", descricao="mínimo do índice para a faixa")
CampoFonte(T_FAIXAS, "bom", "numero", descricao="mínimo do índice para a faixa")
CampoFonte(T_FAIXAS, "parcial", "numero", descricao="mínimo do índice para a faixa")
CampoFonte(T_FAIXAS, "insuficiente", "numero", descricao="mínimo do índice para a faixa")

T_COMPONENTES = TabelaFonte("avaliacao.componentes", V, "componentes", multipla=True,
                            descricao="um componente por item; id repetido reprova")
CampoFonte(T_COMPONENTES, "id", "texto", descricao="FCTn, QTn, STRn, EBn ou id de código "
                                                   "ou artefato")
CampoFonte(T_COMPONENTES, "nome", "texto")
D_FONTE_COMPONENTE = CampoFonte(
    T_COMPONENTES, "fonte", "texto", dominio=("protocolo", "codigo", "artefato"),
    descricao="protocolo: existe no protocolo; codigo: exige `modulo` existente; artefato: "
              "exige `chave`")
CampoFonte(T_COMPONENTES, "ancora", "texto", OPCIONAL,
           descricao="âncora no documento de origem, quando houver")
CampoFonte(T_COMPONENTES, "modulo", "texto", OPCIONAL,
           descricao="módulo do código, relativo a `src/`; exigido com `fonte = \"codigo\"`")
CampoFonte(T_COMPONENTES, "chave", "texto", OPCIONAL,
           descricao="chave de caminho do `config.toml`, como `execucao.registro`; exigida "
                     "com `fonte = \"artefato\"`; o caminho se escreve só no `config.toml`")
T_COMPONENTES.retirados["caminho"] = ("o caminho do artefato se escreve só no `config.toml`; "
                                      "o componente declara `chave`")
D_ESTADO_COMPONENTE = CampoFonte(
    T_COMPONENTES, "estado", "texto", OPCIONAL,
    dominio=("presenca", "procedimento", "execucao", "metricas"),
    descricao="como o estado do componente é apurado; padrão: presença do artefato")

T_ARESTAS = TabelaFonte("avaliacao.arestas", V, "arestas", multipla=True,
                        descricao="uma aresta por item; de/para citam componente declarado")
CampoFonte(T_ARESTAS, "de", "texto")
CampoFonte(T_ARESTAS, "para", "texto")
D_TIPO_ARESTA = CampoFonte(T_ARESTAS, "tipo", "texto",
                           dominio=("construcao", "conferencia", "manual"),
                           descricao="construcao: a saída é gerada da fonte e a verificação "
                                     "reprova a defasagem; conferencia: mede contra limiar; "
                                     "manual: não detectável automaticamente")
CampoFonte(T_ARESTAS, "verificacao", "texto",
           descricao="id do registro de verificações (construção e conferência) ou skill "
                     "que revisa a aresta manual")
D_ACAO_ARESTA = CampoFonte(T_ARESTAS, "acao", "texto",
                           dominio=("regenerar", "remedir", "revisar"))
# Conjunto fechado dos comandos de regeneração: subcomandos que gravam saída de geração só
# com `--gravar` (sem ele, ensaio) e não acessam rede. `termos validar --gravar` fica fora:
# aplica ao quadro decisão do pesquisador, não regenera.
COMANDOS_DE_REGENERACAO = ("strings gerar", "base gerar", "catalogo gerar")
C_COMANDO_ARESTA = CampoFonte(
    T_ARESTAS, "comando", "texto", OPCIONAL,
    descricao=f"só em aresta `construcao` com ação `regenerar`: o subcomando do rsl que "
              f"regenera o destino a partir da fonte, executado por `dependencias atualizar "
              f"--gravar` com `--gravar`; um de {{{', '.join(COMANDOS_DE_REGENERACAO)}}}. Fora "
              f"do conjunto, ou em outra aresta, reprova o grafo com PROTOCOLO_ILEGIVEL, "
              f"nomeando a aresta e o comando; sem ele, a aresta se regenera à mão")

T_SECOES = TabelaFonte("avaliacao.secoes", V, "secoes", multipla=True,
                       descricao="uma seção por item, na ordem da rubrica")
CampoFonte(T_SECOES, "id", "texto", descricao="id estável, usado por --secao")
CampoFonte(T_SECOES, "nome", "texto")
CampoFonte(T_SECOES, "peso", "numero", descricao="peso positivo; zero ou negativo reprova")
T_CRITERIOS_AVAL = TabelaFonte("avaliacao.secoes.criterios", V, "secoes.criterios",
                               multipla=True, pai=T_SECOES,
                               descricao="ao menos um critério por seção")
CampoFonte(T_CRITERIOS_AVAL, "id", "texto", descricao="id único no arquivo")
CampoFonte(T_CRITERIOS_AVAL, "nome", "texto")
CampoFonte(T_CRITERIOS_AVAL, "componente", "texto",
           descricao="componente declarado em [[componentes]]")
D_TIPO_CRITERIO = CampoFonte(T_CRITERIOS_AVAL, "tipo", "texto",
                             dominio=("check", "medida", "manual"),
                             descricao="check: verificação automática; medida: métrica; "
                                       "manual: pergunta ao revisor")
CampoFonte(T_CRITERIOS_AVAL, "verificacao", "texto",
           descricao="id do registro de verificações ou da métrica; manual cita a skill")
CampoFonte(T_CRITERIOS_AVAL, "peso", "numero", descricao="peso positivo")
CampoFonte(T_CRITERIOS_AVAL, "etapa", "texto", OPCIONAL,
           descricao="etapa a partir da qual o critério se aplica; antes dela, não aplicável")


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
PROSA = "prosa: texto humano, lido como texto; nenhum parâmetro se extrai dele"
# O que o protocolo ainda não decidiu, declarado em vez de omitido: campo exigido, sem lacuna
# silenciosa. Vale, sozinho, nas listas `registro` e `ferramenta`.
A_DEFINIR = "A definir"

# Formas de identificador dos arquivos novos (`QERn`, `FCTn`, `STRn`, `EBn`, `CEn` e `BDn`
# são as declaradas acima); numeração em sequência a partir de 1, sem lacuna.
I_PROC = Identificador("procedimento", DOC["procedimentos"], None, "P")
I_INSTR = Identificador("instrumento", DOC["instrumentos"], None, "I")
I_FERR = Identificador("ferramenta", DOC["instrumentos"], None, "F")


# Campos que identificam o item de uma tabela de lista, na ordem em que a mensagem os escolhe.
CAMPOS_DE_IDENTIFICACAO = ("id", "elemento", "texto", "degrau", "faceta", "parametro", "item",
                           "sigla")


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


# Forma que só a base usa e que não está no quadro (`gestao-dos-termos`): escrita no bloco como
# declarada, sem flexão. Forma que também está no quadro reprova: cita-se o termo do quadro.
T_FORMAS_DA_BASE = TabelaFonte(
    "fonte.formas_da_base", F, "formas_da_base", multipla=True, exigencia=OPCIONAL, minimo=0,
    descricao="forma da base fora do quadro; a que também está no quadro reprova; termo de "
              "lista da estratégia fora do quadro e das formas da base reprova a base")
CampoFonte(T_FORMAS_DA_BASE, "faceta", "texto", descricao="faceta do protocolo (FCTn)")
CampoFonte(T_FORMAS_DA_BASE, "forma", "texto",
           descricao="a forma, escrita sem flexão no bloco da base")
CampoFonte(T_FORMAS_DA_BASE, "motivo", "texto",
           descricao="por que só esta base usa a forma; vazio ou PENDENTE não substitui o "
                     "motivo")


# Elementos da fonte que não são tabela nem campo, com o arquivo da pasta a que pertencem.
_ARQUIVO_POR_NOME = {"sd": "sondagens", "fonte.marca_referencia": "sondagens"}


def arquivo_do_elemento(e):
    """Papel do arquivo da pasta da base a que pertence o elemento da fonte, ou None quando
    vale para a pasta inteira (a raiz do esquema, `[prosa]` como tabela, a forma da prosa, a
    pasta fechada, a citação)."""
    if e.documento == SONDAGEM:
        return "sondagens"
    if e.documento != FONTE:
        return None
    if isinstance(e, TabelaFonte):
        raiz = e.chave.split(".")[0]
        return ARQUIVO_DA_TABELA.get(raiz)
    if isinstance(e, (CampoFonte, CampoCalculado)):
        t = e.tabela
        if t is T_RAIZ:
            return ARQUIVO_DA_TABELA.get(e.chave)
        if t is T_PROSA:
            return PROSA_DO_ARQUIVO.get(e.chave)
        return ARQUIVO_DA_TABELA.get(t.chave.split(".")[0])
    return _ARQUIVO_POR_NOME.get(e.nome)


def _linhas_do_elemento(e):
    linhas = [f"  [{e.exigencia:<9}] {e.rotulo}"]
    if e.forma():
        linhas.append(f"      forma: {e.forma()}")
    if e.descricao:
        if e.descricao.startswith(PROSA):
            linhas.append(f"      {e.descricao}")
        else:
            rotulo = "cálculo" if e.exigencia == CALCULADO else "reprova"
            linhas.append(f"      {rotulo}: {e.descricao}")
    return linhas


def _grupo_do_protocolo(chave):
    """Grupo de `[protocolo] <chave>` no contrato: as tabelas na ordem do arquivo, cada uma
    com o nome de exibição e os campos, com tipo, exigência e domínio."""
    linhas = [f"{'=' * 8} {DOC[chave]} (arquivo TOML do protocolo de busca)"]
    for e in (x for x in ELEMENTOS if x.documento == DOC[chave]):
        linhas += _linhas_do_elemento(e)
    linhas.append("")
    return linhas


def contrato():
    """O contrato legível, a partir das declarações, agrupado por documento; a fonte do
    procedimento de busca, por arquivo da pasta da base."""
    linhas = []
    for doc in DOCUMENTOS:
        if doc == SONDAGEM:
            continue                  # vai no grupo do sondagens.toml
        if doc == PROTOCOLO:
            # A forma Markdown anterior à decomposição não é contrato: o leitor Markdown
            # permanece só para a prova de equivalência da migração (design, decisão 4).
            for chave in CHAVES_PROTOCOLO:
                linhas += _grupo_do_protocolo(chave)
            continue
        if doc != FONTE:
            linhas.append(f"{'=' * 8} {doc}")
            for e in (x for x in ELEMENTOS if x.documento == doc):
                linhas += _linhas_do_elemento(e)
            linhas.append("")
            continue
        linhas.append(f"{'=' * 8} pasta da base ({FONTE}): `[execucao] buscas`, com "
                      f"`{{sigla}}`; quatro arquivos de nome fixo")
        for papel, (nome, natureza) in ARQUIVOS_DA_PASTA.items():
            tipo = "edita-se" if papel in ARQUIVOS_EDITAVEIS else "saída de geração"
            linhas.append(f"  {nome} ({tipo}): {natureza}")
        for e in (x for x in ELEMENTOS if x.documento == FONTE
                  and arquivo_do_elemento(x) is None):
            linhas += _linhas_do_elemento(e)
        linhas.append("")
        for papel in ARQUIVOS_EDITAVEIS:
            linhas.append(f"{'=' * 8} pasta da base › {arquivo(papel)}")
            for e in (x for x in ELEMENTOS if arquivo_do_elemento(x) == papel):
                linhas += _linhas_do_elemento(e)
            linhas.append("")
    linhas.append(f"{'=' * 8} {GUIA}")
    for tipo, forma, descricao in forma_guia():
        linhas.append(f"  [{'exigido':<8}] {tipo}: {forma}")
        linhas.append(f"      reprova: {descricao}")
    linhas.append("")
    linhas.append("O protocolo de busca legível (`[relato] protocolo`) não tem grupo: é saída "
                  "de `python3 -m rsl protocolo gerar`, montada só dos arquivos de "
                  "`[protocolo]` na ordem de `SECOES_LEGIVEIS`.")
    linhas.append("A forma Markdown do protocolo de busca anterior à decomposição não tem "
                  "grupo: não é fonte configurável, e o leitor dela permanece só para a prova "
                  "de equivalência da migração.")
    linhas.append(f"O {PROCEDIMENTO} de cada base ({arquivo('procedimento')}, na pasta da "
                  f"base) não tem grupo: é saída de `python3 -m rsl base gerar`, "
                  f"gerado da fonte, do protocolo e do arquivo de sementes; edita-se a fonte. "
                  f"Categorias mínimas de [[sintaxe]]: {', '.join(CATEGORIAS)}.")
    linhas.append("Níveis: exigido — ausente ou fora da forma, PROTOCOLO_ILEGIVEL; opcional — "
                  "ausente, vale o padrão ou a conferência relata; presente e fora da forma, "
                  "PROTOCOLO_ILEGIVEL; calculado — a leitura o calcula, e declará-lo "
                  "reprova.")
    return "\n".join(linhas)


# ------------------------------------------------------------------- esquema fechado
def _valida_tabela(decl, valor, onde, doc):
    """Confere um item de tabela contra a declaração: campos desconhecidos, obrigatórios,
    tipos e domínios, e recursivamente as subtabelas."""
    if not isinstance(valor, dict):
        raise ProtocoloInvalido(decl, f"{onde}: não é tabela", doc)
    conhecidos = {c.chave for c in decl.campos} | {s.local for s in decl.subtabelas}
    desconhecidos = sorted(set(valor) - conhecidos)
    # O item que a mensagem nomeia: o primeiro campo de identificação que o item traz.
    quem = next((f" ({valor[k]})" for k in CAMPOS_DE_IDENTIFICACAO
                 if isinstance(valor.get(k), str) and valor[k]), "")
    onde_item = f"{onde}{quem}"
    calculados = [x for x in desconhecidos if x in decl.calculados]
    if calculados:
        raise ProtocoloInvalido(decl, f"{onde_item}: campo calculado `{calculados[0]}` — "
                                      f"{decl.calculados[calculados[0]]}; retirá-lo", doc)
    retirados = [x for x in desconhecidos if x in decl.retirados]
    if retirados:
        raise ProtocoloInvalido(decl, f"{onde_item}: campo retirado `{retirados[0]}` — "
                                      f"{decl.retirados[retirados[0]]}; retirá-lo", doc)
    if desconhecidos:
        raise ProtocoloInvalido(decl, f"{onde_item}: campo desconhecido {desconhecidos} "
                                      f"(admitidos: {sorted(conhecidos)})", doc)
    for c in decl.campos:
        if c.chave not in valor:
            if c.exigido:
                raise ProtocoloInvalido(c, f"{onde_item}: falta o campo obrigatório "
                                           f"`{c.chave}`", doc)
            continue
        v = valor[c.chave]
        if not c.aceita(v):
            raise ProtocoloInvalido(c, f"{onde_item}: `{c.chave}` não é {c.tipo_valor} "
                                       f"({v!r})", doc)
        if c.dominio and isinstance(v, str) and c.tipo_valor == "texto" \
                and v not in c.dominio:
            raise ProtocoloInvalido(c, f"{onde_item}: `{c.chave}` = {v!r} fora do domínio; "
                                       f"admitidos: {list(c.dominio)}", doc)
        if c.dominio and c.tipo_valor == "lista de textos":
            fora = [x for x in v if x not in c.dominio]
            if fora:
                raise ProtocoloInvalido(c, f"{onde_item}: `{c.chave}` com {fora} fora do "
                                           f"domínio; admitidos: {list(c.dominio)}", doc)
    for s in decl.subtabelas:
        _valida_presenca(s, valor.get(s.local), f"{onde}.{s.local}" if onde else s.local,
                         doc)


def _valida_presenca(decl, valor, onde, doc):
    """Tabela única ou lista de tabelas: presença, quantidade mínima e cada item."""
    if valor is None:
        if decl.exigido:
            raise ProtocoloInvalido(decl, f"falta {decl.rotulo}", doc)
        return
    if decl.multipla:
        if not isinstance(valor, list) or not all(isinstance(x, dict) for x in valor):
            raise ProtocoloInvalido(decl, f"{onde}: não é lista de tabelas "
                                          f"({decl.rotulo})", doc)
        if len(valor) < decl.minimo:
            raise ProtocoloInvalido(decl, f"{onde}: {len(valor)} item(ns); exige ao menos "
                                          f"{decl.minimo}", doc)
        for i, item in enumerate(valor, 1):
            _valida_tabela(decl, item, f"{onde}[{i}]", doc)
    else:
        _valida_tabela(decl, valor, onde, doc)


def valida_esquema(dado, doc, raiz=T_RAIZ):
    """O esquema fechado de um arquivo TOML: raiz, tabelas e campos."""
    tabelas = [t for t in ELEMENTOS if isinstance(t, TabelaFonte)
               and t.documento == raiz.documento and t.pai is None and t is not raiz]
    conhecidos = {c.chave for c in raiz.campos} | {t.chave for t in tabelas}
    desconhecidos = sorted(set(dado) - conhecidos)
    if desconhecidos:
        raise ProtocoloInvalido(raiz, f"chave desconhecida {desconhecidos} (admitidas: "
                                      f"{sorted(conhecidos)})", doc)
    _valida_tabela(raiz, {k: v for k, v in dado.items() if k in
                          {c.chave for c in raiz.campos}}, "", doc)
    for t in tabelas:
        _valida_presenca(t, dado.get(t.chave), t.chave, doc)

