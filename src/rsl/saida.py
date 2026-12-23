"""Códigos de saída, iguais em todos os subcomandos, e a regra de gravidade."""

import contextlib
import enum
import json
import sys
import textwrap


class Saida(enum.IntEnum):
    OK = 0
    REPROVADO = 1
    USO = 2
    CONFIGURACAO = 3
    PROTOCOLO_ILEGIVEL = 4
    DADOS = 5
    PARCIAL = 6
    FONTE_EXTERNA = 7


QUANDO = {
    Saida.OK: "a operação terminou e nada reprovou",
    Saida.REPROVADO: "uma conferência ou condição de aceite reprovou o conteúdo",
    Saida.USO: "argumento ou subcomando inválido",
    Saida.CONFIGURACAO: "config.toml ausente, inválido ou incompleto, ou protocolo inexistente",
    Saida.PROTOCOLO_ILEGIVEL: "protocolo, fonte de procedimento de busca, arquivo de "
                              "sementes, de exceções de flexão, resultado de sondagem ou "
                              "arquivo de avaliação fora da gramática que o leitor exige",
    Saida.DADOS: "arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível",
    Saida.PARCIAL: "autoteste sem falha, com casos não executados; validação agregada sem "
                   "reprovação, com conferência pulada",
    Saida.FONTE_EXTERNA: "fonte externa com erro, bloqueio, captcha ou limite excedido",
}

# Da mais grave para a menos grave: quando mais de uma condição ocorre, vale a primeira.
GRAVIDADE = (Saida.CONFIGURACAO, Saida.PROTOCOLO_ILEGIVEL, Saida.DADOS, Saida.FONTE_EXTERNA,
             Saida.REPROVADO, Saida.PARCIAL, Saida.USO, Saida.OK)


def mais_grave(*codigos):
    """O código de maior gravidade entre `codigos`; OK se não houver nenhum."""
    presentes = {Saida(c) for c in codigos if c is not None}
    return next((c for c in GRAVIDADE if c in presentes), Saida.OK)


def tabela():
    """A tabela de códigos, para a ajuda e para o README."""
    return "\n".join(f"  {c.value}  {c.name:<19} {QUANDO[c]}" for c in Saida)


def linha_final(codigo):
    """Última linha de toda saída diferente de OK: o nome do código."""
    codigo = Saida(codigo)
    return f"Código de saída: {codigo.value} {codigo.name}"


_DESTINOS_JSON = []

_ACOES = []
TITULO_ACOES = "AÇÕES CORRETIVAS"
LARGURA_PADRAO = 80
# Ajuste interno: a validação agregada executa o filho nesta largura (descontado o recuo
# das saídas indentadas), para que o fluxo do pai não reenvelope linhas já quebradas.
VARIAVEL_LARGURA = "RSL_LARGURA"
ACAO_NAO_DECLARADA = ("ação corretiva não declarada — defeito do script; relatar o comando "
                      "e a sua saída")

_RESUMOS = []
TITULO_RESUMO = "RESUMO"
LIMITE_RESUMO = 5
RESUMO_NAO_DECLARADO = ("resumo não declarado — defeito do script; relatar o comando e a "
                        "sua saída")

_LARGURAS = []

_VERBOSOS = []


def verboso():
    """Se o modo verboso está ligado no estado em uso (padrão: saída enxuta)."""
    return _VERBOSOS[-1] if _VERBOSOS else False


@contextlib.contextmanager
def em_verboso(novo=False):
    """Empilha o modo verboso; a chamada aninhada troca o modo e devolve o de fora ao sair."""
    _VERBOSOS.append(bool(novo))
    try:
        yield _VERBOSOS[-1]
    finally:
        _VERBOSOS.pop()


def detalhe(*linhas, emite=print):
    """Imprime as linhas só no modo verboso; na saída enxuta, nada sai.

    `emite` é o destino (o `print` do chamador, ou o emissor que ele recebe): o detalhe
    respeita o mesmo canal das demais linhas do comando.
    """
    if not verboso():
        return
    for linha in linhas:
        emite(linha)


def largura():
    """Largura máxima, em caracteres, da saída textual em uso (padrão 80)."""
    return _LARGURAS[-1] if _LARGURAS else LARGURA_PADRAO


@contextlib.contextmanager
def em_largura(nova):
    """Empilha a largura em uso; a chamada aninhada herda e devolve a de fora ao sair."""
    _LARGURAS.append(int(nova))
    try:
        yield _LARGURAS[-1]
    finally:
        _LARGURAS.pop()


def quebra(linha, largura_=None):
    """As linhas em que `linha` cabe na largura em uso, sem partir palavra nem hífen.

    A continuação tem recuo maior que o da linha de origem: o recuo dela mais dois espaços,
    ou mais quatro em linha de lista (`  - `). A linha formada por uma só palavra mais longa
    que a largura, como um caminho, sai inteira.
    """
    w = largura() if largura_ is None else largura_
    if len(linha) <= w:
        return [linha]
    recuo = linha[:len(linha) - len(linha.lstrip(" "))]
    conteudo = linha[len(recuo):]
    if conteudo.startswith("- "):
        primeira, texto, seguinte = recuo + "- ", conteudo[2:], recuo + "    "
    else:
        primeira, texto, seguinte = recuo, conteudo, recuo + "  "
    if len(texto.split()) <= 1:
        return [linha]
    linhas = textwrap.wrap(texto, width=w, initial_indent=primeira,
                           subsequent_indent=seguinte, break_long_words=False,
                           break_on_hyphens=False, replace_whitespace=False,
                           drop_whitespace=True)
    return linhas or [linha]


class _Fluxo:
    """Fluxo de saída que quebra cada linha na largura em uso."""

    def __init__(self, destino):
        self.destino = destino
        self._pendente = ""

    def write(self, texto):
        if not isinstance(texto, str):
            texto = str(texto)
        self._pendente += texto
        while "\n" in self._pendente:
            linha, self._pendente = self._pendente.split("\n", 1)
            self._emite(linha, "\n")
        return len(texto)

    def _emite(self, linha, fim):
        partes = quebra(linha)
        for i, parte in enumerate(partes):
            self.destino.write(parte)
            if i < len(partes) - 1 or fim:
                self.destino.write("\n")

    def flush(self):
        if self._pendente:
            self._emite(self._pendente, "")
            self._pendente = ""
        self.destino.flush()

    def __getattr__(self, nome):
        return getattr(self.destino, nome)


def bruto(fluxo):
    """O destino real por baixo dos fluxos de quebra (o JSON não se quebra)."""
    while isinstance(fluxo, _Fluxo):
        fluxo = fluxo.destino
    return fluxo


@contextlib.contextmanager
def em_fluxo():
    """Envolve stdout e stderr no fluxo de quebra, empilhável como `em_json`.

    O fluxo de dentro escreve no de fora; o destino real é o que `bruto` devolve.
    """
    original_out, original_err = sys.stdout, sys.stderr
    if not isinstance(sys.stdout, _Fluxo):
        sys.stdout = _Fluxo(sys.stdout)
    if not isinstance(sys.stderr, _Fluxo):
        sys.stderr = _Fluxo(sys.stderr)
    try:
        yield
    finally:
        for s in (sys.stdout, sys.stderr):
            if isinstance(s, _Fluxo):
                s.flush()
        sys.stdout, sys.stderr = original_out, original_err


def __getattr__(nome):
    if nome == "LARGURA_DA_ACAO":
        return largura()
    raise AttributeError(nome)


@contextlib.contextmanager
def em_acoes():
    """Abre um coletor de ações corretivas, empilhável como `em_json`.

    O comando registra as ações com `reprova` ou `registra_acao`; o coletor de dentro não
    enxerga as do de fora, e a pilha mantém correta uma chamada aninhada — o autoteste
    executa comandos dentro de comandos.
    """
    _ACOES.append([])
    try:
        yield _ACOES[-1]
    finally:
        _ACOES.pop()


def _normaliza(acao):
    return " ".join(str(acao).split())


def _unicas(acoes):
    vistas, saida = set(), []
    for acao in acoes:
        texto = _normaliza(acao)
        if texto and texto not in vistas:
            vistas.add(texto)
            saida.append(texto)
    return saida


def registra_acao(*acoes):
    """Registra as ações no coletor aberto, sem repetição e na ordem em que chegam."""
    if not _ACOES:
        return
    for texto in _unicas(acoes):
        if texto not in _ACOES[-1]:
            _ACOES[-1].append(texto)


def acoes():
    """As ações do coletor aberto, sem repetição e na ordem de registro."""
    return list(_ACOES[-1]) if _ACOES else []


def reprova(*acoes):
    """Registra as ações corretivas e devolve o código REPROVADO."""
    registra_acao(*acoes)
    return Saida.REPROVADO


def garante_acao():
    """Sem ação registrada, acrescenta o aviso de defeito do script (decisão 3)."""
    if _ACOES and not _ACOES[-1]:
        _ACOES[-1].append(ACAO_NAO_DECLARADA)


@contextlib.contextmanager
def em_resumo(descartavel=False):
    """Abre um coletor de resumo, empilhável como `em_acoes`.

    O comando registra as linhas com `registra_resumo`; o coletor de dentro não enxerga as
    do de fora, e a pilha mantém correta uma chamada aninhada. Com `descartavel`, os
    registros feitos neste nível são descartados (o autoteste executa comandos dentro de um
    grupo, e o resumo de cada comando não pode chegar ao resumo do comando externo); uma
    chamada aninhada que abra o seu próprio coletor volta a registrá-los.
    """
    _RESUMOS.append(None if descartavel else [])
    try:
        yield _RESUMOS[-1]
    finally:
        _RESUMOS.pop()


def registra_resumo(*linhas):
    """Registra as linhas do resumo no coletor aberto, sem repetição e na ordem em que
    chegam. Mais de `LIMITE_RESUMO` linhas levanta ValueError: o bloco RESUMO tem de uma a
    cinco linhas."""
    if not _RESUMOS or _RESUMOS[-1] is None:
        return
    novas = [t for t in _unicas(linhas) if t not in _RESUMOS[-1]]
    if len(_RESUMOS[-1]) + len(novas) > LIMITE_RESUMO:
        raise ValueError(f"resumo com mais de {LIMITE_RESUMO} linhas: "
                         f"{_RESUMOS[-1] + novas!r}")
    _RESUMOS[-1].extend(novas)


def resumo_declarado():
    """Se há ao menos uma linha no resumo do coletor aberto."""
    return bool(_RESUMOS and _RESUMOS[-1])


def _linhas_do_resumo():
    """As linhas de conteúdo do resumo em uso; sem resumo declarado, a linha de defeito."""
    if not _RESUMOS or _RESUMOS[-1] is None:
        return [RESUMO_NAO_DECLARADO]
    return list(_RESUMOS[-1]) or [RESUMO_NAO_DECLARADO]


def bloco_resumo(lista=None):
    """Linhas do bloco `RESUMO`, quebradas na largura em uso como `bloco_acoes`.

    Sem linha registrada, devolve a linha de defeito do script (decisão 3)."""
    linhas = _unicas(_linhas_do_resumo() if lista is None else lista)
    if not linhas:
        linhas = [RESUMO_NAO_DECLARADO]
    saida = [TITULO_RESUMO]
    for texto in linhas:
        saida += textwrap.wrap(texto, width=largura(), initial_indent="  - ",
                               subsequent_indent="    ", break_long_words=False,
                               break_on_hyphens=False) or ["  - "]
    return saida


def bloco_acoes(lista=None):
    """Linhas do bloco `AÇÕES CORRETIVAS`, sem repetição e quebradas na largura em uso."""
    lista = _unicas(acoes() if lista is None else lista)
    if not lista:
        return []
    linhas = [TITULO_ACOES]
    for acao in lista:
        linhas += textwrap.wrap(acao, width=largura(), initial_indent="  - ",
                                subsequent_indent="    ", break_long_words=False,
                                break_on_hyphens=False) or ["  - "]
    return linhas


def le_bloco_acoes(texto):
    """As ações do bloco `AÇÕES CORRETIVAS` de `texto` (texto ou linhas), sem repetição.

    A leitura desfaz a quebra na largura em uso e para na primeira linha que não pertence ao
    bloco; texto sem o bloco devolve lista vazia.
    """
    linhas = (texto.splitlines() if isinstance(texto, str) else list(texto))
    try:
        inicio = next(i for i, linha in enumerate(linhas)
                      if linha.strip() == TITULO_ACOES)
    except StopIteration:
        return []
    lidas, atual = [], None
    for linha in linhas[inicio + 1:]:
        if linha.startswith("  - "):
            if atual is not None:
                lidas.append(atual)
            atual = linha[4:].strip()
        elif linha.startswith("    ") and atual is not None:
            atual += " " + linha.strip()
        else:
            break
    if atual is not None:
        lidas.append(atual)
    return _unicas(lidas)


@contextlib.contextmanager
def em_json():
    """Reserva o stdout real para o documento JSON e desvia o resto para o stderr.

    O handler escreve o documento por `imprime_json`; qualquer saída incidental de uma
    função interna continua legível no stderr, sem corromper o objeto legível por máquina.
    A pilha de destinos mantém correta uma chamada aninhada — o autoteste executa comandos
    com `--json` dentro do próprio autoteste — devolvendo o destino anterior no fim.
    """
    _DESTINOS_JSON.append(bruto(sys.stdout))
    try:
        with contextlib.redirect_stdout(sys.stderr):
            yield
    finally:
        _DESTINOS_JSON.pop()


def imprime_json(dado, saida=None):
    """Imprime `dado` como um documento JSON no destino reservado por `em_json` ou no
    chamável `saida` (quando dado).

    Fora de `em_json`, ou quando o stdout corrente foi redirecionado depois dele (um teste
    que captura a saída do handler), o destino é o stdout corrente: só o redirecionamento do
    próprio `em_json` (stdout no stderr) faz valer o destino reservado.
    """
    destino = bruto(_DESTINOS_JSON[-1] if _DESTINOS_JSON and sys.stdout is sys.stderr
                    else sys.stdout)
    if isinstance(dado, dict):
        dado = {**dado, "resumo": _linhas_do_resumo()}
    texto = json.dumps(dado, ensure_ascii=False, indent=2, default=str)
    if saida is not None:
        saida(texto)
    else:
        print(texto, file=destino)
