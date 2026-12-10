"""Leitura de Markdown: seções, escapes e a normalização de texto.

`Trecho` é o texto de uma seção com a linha (índice em `texto.splitlines()` do documento)
em que começa: a localização de cada valor lido sai daí, e o autoteste gera as cópias
defeituosas a partir dela, não de literais do documento.
"""

import functools
import re
import unicodedata

from .erros import ProtocoloInvalido


class Trecho(str):
    """Texto com a linha do documento em que começa (0 para o documento inteiro) e, para
    uma seção, a linha do seu cabeçalho."""

    def __new__(cls, texto, linha0=0, cabecalho=None):
        obj = super().__new__(cls, texto)
        obj.linha0 = linha0
        obj.cabecalho = cabecalho
        return obj


def documento(texto):
    return texto if isinstance(texto, Trecho) else Trecho(texto, 0)


@functools.lru_cache(maxsize=32768)
def normaliza(s):
    """Caixa baixa, sem acento (decomposição de compatibilidade NFKD), só letras e dígitos
    separados por um espaço. É a única normalização do pacote.

    Texto só ASCII pula a decomposição: nele a NFKD é a identidade e não há marca combinante
    a retirar. Folha pura da string (regra de `memo`): os mesmos títulos, resumos e
    palavras-chave se normalizam a cada leitura dos registros, e o resultado é imutável."""
    s = (s or "").lower()
    if not s.isascii():
        s = unicodedata.normalize("NFKD", s)
        s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


@functools.lru_cache(maxsize=65536)
def normaliza_termo(s):
    """A identidade de um termo do quadro: a de `normaliza` (caixa baixa, sem acento, só letras
    e dígitos separados por um espaço), com o hífen interno preservado. O termo com hífen é um
    termo único: `ensino-aprendizagem` não é `ensino aprendizagem`, nem a soma de `ensino` e
    `aprendizagem` (decisão do pesquisador, 2026-12-07). Vale para repetição, duplicata,
    atribuição única, chave do registro e padronização; título, nome e cabeçalho continuam com
    `normaliza`."""
    s = unicodedata.normalize("NFKD", (s or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9-]+", " ", s)
    s = re.sub(r"(?<![a-z0-9])-+|-+(?![a-z0-9])", " ", s)     # hífen solto ou de borda
    return re.sub(r" +", " ", s).strip()


def desescapa(s):
    """Desfaz os escapes do Markdown de origem (`\\-`, `\\(`, `\\.`, `\\_`)."""
    for de, para in (("\\-", "-"), ("\\_", "_"), ("\\*", "*"), ("\\(", "("),
                     ("\\)", ")"), ("\\.", "."), ("\\+", "+"), ("\\[", "["),
                     ("\\]", "]"), ("\\|", "|")):
        s = s.replace(de, para)
    return s








def _cabecalhos(t, titulo):
    """Os cabeçalhos de título `titulo` em `t`, como triplas (nível, início, fim)."""
    return _cabecalhos_do_texto(str(t), titulo)


@functools.lru_cache(maxsize=1024)
def _cabecalhos_do_texto(t, titulo):
    """Folha pura (regra de `memo`): as conferências pedem as mesmas seções do mesmo
    documento muitas vezes, e o resultado é uma tupla imutável de posições."""
    return tuple((len(m.group(1)), m.start(), m.end())
                 for m in re.finditer(r"^(#+)\s+" + re.escape(titulo) + r"\s*$", t, re.M))


def secao(t, elemento, documento_=None):
    """O trecho da seção `elemento` (`dominio.esquema.Secao`): do fim do cabeçalho até o
    próximo cabeçalho de nível igual ou maior. Seção com pai é procurada dentro do pai."""
    t = documento(t)
    if elemento.pai is not None:
        t = secao(t, elemento.pai, documento_)
    marcas = _cabecalhos(t, elemento.titulo)
    marca = next((m for m in marcas if m[0] == elemento.nivel), None)
    if marca is None:
        if marcas:
            raise ProtocoloInvalido(elemento, f"cabeçalho no nível {marcas[0][0]}"
                                              f"; a gramática exige o nível {elemento.nivel}",
                                    documento_)
        onde = f" dentro de '{elemento.pai.titulo}'" if elemento.pai else ""
        raise ProtocoloInvalido(elemento, f"seção não encontrada{onde}", documento_)
    _, inicio, fim_marca = marca
    resto = t[fim_marca:]
    fim = re.search(r"^#{1,%d}\s+\S" % elemento.nivel, resto, re.M)
    # O trecho começa no fim da marca, que pode já estar na linha seguinte ao cabeçalho
    # (`\s*$` consome a quebra): a linha é a da posição, não a do cabeçalho.
    linha0 = t.linha0 + t.count("\n", 0, fim_marca)
    cabecalho = t.linha0 + t.count("\n", 0, inicio)
    return Trecho(resto[:fim.start()] if fim else resto, linha0, cabecalho)








def linhas(trecho):
    """(índice da linha no documento, linha) de cada linha do trecho."""
    trecho = documento(trecho)
    return [(trecho.linha0 + k, l) for k, l in enumerate(trecho.split("\n"))]


# ------------------------------------------------------------------------- tabelas











