"""Modelo Markdown com marcadores de seção: conferência dos marcadores e substituição, num
ponto único reutilizado pelo protocolo legível e pelo plano.

O texto do modelo é fixo, salvo `$$` (que vira `$`) e cada marcador `${id}` em linha própria,
que é substituído pelo bloco que o chamador renderiza para a seção declarada. O conjunto de
marcadores é conferido contra as seções declaradas antes da substituição: falta, repetição e
desconhecido reprovam com `ProtocoloInvalido` (PROTOCOLO_ILEGIVEL), nomeando a chave do
modelo e a seção ou o marcador. Depois de montado o documento, as remissões de chave do mapa
recebem o título declarado, e cada título do mapa tem de ser título de seção do documento.
"""

import re
from string import Template

from .erros import ProtocoloInvalido

# Citação de chave nas crases do Markdown: `[secao] chave` (o espaço é o separador do
# regulamento de citação das fontes).
_CITACAO = re.compile(
    r"`\[(?P<secao>[A-Za-z_][A-Za-z0-9_.-]*)\][ \t]+"
    r"(?P<chave>[A-Za-z_][A-Za-z0-9_.-]*)`")
# Título de seção do documento montado (cabeçalho ATX).
_TITULO = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+(?P<titulo>.+?)[ \t]*$", re.MULTILINE)
_MARCADOR = re.compile(r"^\$\{(?P<id>[A-Za-z_][A-Za-z0-9_]*)\}$")
# Escape de pontuação do Markdown num título (`\.` nos arquivos do plano): a comparação do
# título do mapa com o título do documento ignora a barra, sem afrouxar o texto do título.
_ESCAPE = re.compile(r"\\([!\"#$%&'()*+,\-./:;<=>?@\[\\\]^_`{|}~])")


def _sem_escape(titulo):
    return _ESCAPE.sub(r"\1", titulo)


def _marcador(ident):
    return "${" + ident + "}"


def _erro(chave, detalhe):
    return ProtocoloInvalido(chave, detalhe)


def _linhas_do_modelo(texto, secoes, chave, conferir_falta):
    """Lista de (índice, token, id) dos marcadores, na ordem do modelo; valida a forma
    (linha própria, `${id}`), a declarada e a unicidade."""
    declaradas = {s.id for s in secoes}
    ocorrencias = []
    vistas = {}
    for i, linha in enumerate(texto.split("\n")):
        tokens = []
        for m in Template.pattern.finditer(linha):
            if m.group("escaped"):
                continue
            if m.group("invalid") is not None:
                raise _erro(chave, f"cifrão solto na linha {i + 1}; usar `$$` para cifrão "
                                   f"literal")
            if m.group("named"):
                ident = m.group("named")
                raise _erro(chave, f"marcador `${ident}` na linha {i + 1} fora da forma "
                                   f"`${{{ident}}}`")
            ident = m.group("braced")
            tokens.append((m.group(0), ident))
        if not tokens:
            continue
        if len(tokens) != 1 or linha != tokens[0][0]:
            nomes = ", ".join(f"`{t}`" for t, _ in tokens)
            raise _erro(chave, f"marcador(es) {nomes} na linha {i + 1} fora de linha própria")
        token, ident = tokens[0]
        if ident not in declaradas:
            raise _erro(chave, f"marcador `{token}` desconhecido na linha {i + 1}; seções "
                               f"declaradas: {', '.join(f'`{x}`' for x in declaradas)}")
        if ident in vistas:
            raise _erro(chave, f"marcador `{token}` repetido nas linhas {vistas[ident]} e "
                               f"{i + 1}")
        vistas[ident] = i + 1
        ocorrencias.append((i, token, ident))
    if conferir_falta:
        faltam = [s for s in secoes if s.id not in vistas]
        if faltam:
            nomes = ", ".join(f"`{s.id}` (`{_marcador(s.id)}`)" for s in faltam)
            raise _erro(chave, f"seção sem marcador no modelo: {nomes}")
    return ocorrencias


def resolver_remissoes(documento, mapa, chave_modelo, secao_remissao=None):
    """Substitui, no documento montado, cada citação `` `[<seção>] <chave>` `` do mapa pelo
    título declarado, sem crase; antes, confere que cada título do mapa é título de seção do
    documento (ProtocoloInvalido nomeando a chave e o título). Citação de chave fora do mapa
    ou de outra seção fica como está."""
    titulos = {_sem_escape(m.group("titulo").strip()) for m in _TITULO.finditer(documento)}
    for chave, titulo in mapa.items():
        if _sem_escape(titulo) not in titulos:
            rotulo = (f"[{secao_remissao}] {chave}" if secao_remissao else str(chave))
            raise _erro(chave_modelo,
                        f"título de remissão `{titulo}` de `{rotulo}` não é título de seção "
                        f"do documento gerado")

    def troca(m):
        if secao_remissao is not None and m.group("secao") != secao_remissao:
            return m.group(0)
        return mapa.get(m.group("chave"), m.group(0))
    return _CITACAO.sub(troca, documento)


def monta(texto_modelo, secoes, chave, render, *, remissoes=None, secao_remissao=None,
          conferir_falta=True, resolver=True):
    """O documento montado de `texto_modelo`: cada linha `${id}` é trocada por `render(secao)`
    (bloco sem quebra de linha final; `""` remove a linha, para seção opcional vazia); as
    demais linhas saem como estão, com `$$` virando `$`. `remissoes` (`{chave: título}`) roda
    sobre o documento montado, salvo `resolver=False`."""
    secoes = tuple(secoes)
    ocorrencias = _linhas_do_modelo(texto_modelo, secoes, chave, conferir_falta)
    por_id = {s.id: s for s in secoes}
    blocos = {i: render(por_id[ident]) for i, _token, ident in ocorrencias}
    linhas = texto_modelo.split("\n")
    saida = []
    i = 0
    while i < len(linhas):
        if i in blocos:
            bloco = blocos[i]
            if bloco == "":
                # A linha do marcador sai; se dos dois lados já há linha em branco, uma delas
                # também sai, para não deixar branco duplo no documento.
                if saida and saida[-1] == "" and i + 1 < len(linhas) and linhas[i + 1] == "":
                    i += 2
                else:
                    i += 1
                continue
            saida.append(bloco)
            i += 1
            continue
        saida.append(Template(linhas[i]).substitute({}))
        i += 1
    documento = "\n".join(saida)
    if not documento.endswith("\n"):
        documento += "\n"
    if remissoes is not None and resolver:
        documento = resolver_remissoes(documento, remissoes, chave, secao_remissao)
    return documento
