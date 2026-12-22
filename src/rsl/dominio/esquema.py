"""Arcabouço do esquema: os elementos declarados, o registro global e a conferência
fechada de um arquivo TOML."""


import re

from ..erros import ProtocoloInvalido



EXIGIDO = "exigido"
OPCIONAL = "opcional"

# Os documentos do contrato: os dez arquivos TOML do protocolo, a fonte do
# procedimento de busca por arquivo da pasta da base, o arquivo de sementes, o de termos, o
# bloco de resultados do sondagens.toml e o arquivo de avaliação.
PROTOCOLO = "protocolo"
FONTE = "fonte do procedimento de busca"
SEMENTES = "arquivo de sementes"
TERMOS = "arquivo de termos"
SONDAGEM = "bloco de resultados do sondagens.toml"
AVALIACAO = "arquivo de avaliação"
MAPEAMENTO = "arquivo de mapeamento das etapas do Zotero"
INSTANTANEO = "instantâneo das chaves por etapa"
DOCUMENTOS = (PROTOCOLO, FONTE, SEMENTES, TERMOS, SONDAGEM, AVALIACAO, MAPEAMENTO,
              INSTANTANEO)
# O procedimento de busca de cada base é saída de geração: não tem grupo no contrato.
PROCEDIMENTO = "procedimento de busca"
CHAVES_PROTOCOLO = ("geral", "questoes", "controle_terminologico", "expressoes",
                    "criterios", "revocacao", "fontes", "procedimentos", "instrumentos",
                    "analise")
DOC = {c: f"[protocolo] {c}" for c in CHAVES_PROTOCOLO}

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
        # Campos que o dado tem hoje em outro artefato: {chave: onde ficam}. A presença
        # reprova como campo desconhecido, com a mensagem que aponta a regra vigente.
        self.de_outro_lugar = {}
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
    """Campo de uma tabela de esquema fechado: tipo, exigência e, quando há, domínio e nome
    de exibição."""

    tipo = "campo"
    TIPOS = ("texto", "lista de textos", "inteiro", "numero", "booleano", "booleano ou vazio",
             "tabela de listas", "tabela de textos",
             "inteiro ou texto", "texto ou tabela", "tabela", "lista de tabelas")

    def __init__(self, tabela, chave, tipo_valor, exigencia=EXIGIDO, dominio=None,
                 descricao="", exibicao=""):
        assert tipo_valor in self.TIPOS, tipo_valor
        self.tabela = tabela
        self.chave = chave
        self.tipo_valor = tipo_valor
        self.dominio = tuple(dominio) if dominio else None
        # Nome de exibição do campo nas mensagens e na gramática ("Especificação da temática
        # da revisão"); vazio nos campos que não o têm. Segue o padrão de `TabelaFonte`.
        self.exibicao = exibicao
        tabela.campos.append(self)
        nome = f"{tabela.chave or 'raiz'}.{chave}"
        super().__init__(nome, tabela.documento, exigencia, descricao)

    @property
    def rotulo(self):
        if self.exibicao:
            return f"campo '{self.chave}' «{self.exibicao}» da {self.tabela.rotulo}"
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
        if t == "booleano ou vazio":
            return isinstance(valor, bool) or valor == ""
        if t == "tabela de listas":
            return isinstance(valor, dict) and all(lista(v) for v in valor.values())
        if t == "tabela de textos":
            return isinstance(valor, dict) and all(texto(v) for v in valor.values())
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

PROSA = "prosa: texto humano, lido como texto; nenhum parâmetro se extrai dele"

A_DEFINIR = "A definir"

CAMPOS_DE_IDENTIFICACAO = ("id", "elemento", "texto", "degrau", "faceta", "parametro", "item",
                           "sigla")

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
    de_outro_lugar = [x for x in desconhecidos if x in decl.de_outro_lugar]
    if de_outro_lugar:
        raise ProtocoloInvalido(decl, f"{onde_item}: campo de outro lugar "
                                      f"`{de_outro_lugar[0]}` — "
                                      f"{decl.de_outro_lugar[de_outro_lugar[0]]}; "
                                      f"retirá-lo daqui", doc)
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


def _campo(tabela, chave):
    """O campo `chave` da tabela declarada."""
    return next(c for c in tabela.campos if c.chave == chave)


def _recusa(chave, elemento, detalhe):
    """Reprova a leitura do arquivo `[protocolo] <chave>`, nomeando o elemento violado."""
    raise ProtocoloInvalido(elemento, detalhe, DOC[chave])


def _no_arquivo(chave, funcao, *args):
    """Chama um conferidor que não sabe o arquivo e põe o documento certo na reprovação."""
    try:
        return funcao(*args)
    except ProtocoloInvalido as e:
        raise ProtocoloInvalido(e.elemento, e.detalhe, DOC[chave]) from None


def prefixos_compartilhados():
    """{prefixo: [identificadores]} dos prefixos de identificador usados por mais de uma
    família da gramática."""
    por_prefixo = {}
    for e in ELEMENTOS:
        if isinstance(e, Identificador):
            por_prefixo.setdefault(e.prefixo, []).append(e)
    return {p: es for p, es in por_prefixo.items() if len(es) > 1}


def confere_prefixos():
    """Reprova o prefixo de identificador que serve a duas famílias da gramática."""
    repetidos = prefixos_compartilhados()
    if repetidos:
        prefixo, elementos = next(iter(repetidos.items()))
        familias = ", ".join(f"{e.nome} ({e.rotulo})" for e in elementos)
        raise ProtocoloInvalido(
            elementos[-1],
            f"prefixo {prefixo!r} serve a mais de uma família: {familias}")


def exigidos(documento=None):
    """Os elementos exigidos, de um documento ou de todos."""
    return [e for e in ELEMENTOS if e.exigido and (documento is None or
                                                    e.documento == documento)]


def valida_esquema(dado, doc, raiz=None):
    """O esquema fechado de um arquivo TOML: raiz, tabelas e campos."""
    if raiz is None:
        raise TypeError("valida_esquema exige a raiz da tabela")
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
