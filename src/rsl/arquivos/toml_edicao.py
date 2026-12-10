"""Troca de um valor num texto TOML sem tocar no resto.

`localiza` percorre o texto (cabeçalhos, chaves, strings de quatro formas, listas e tabelas
embutidas) e devolve o trecho de cada valor; `troca` substitui um trecho. O que fica fora do
trecho — comentário, ordem, espaço, aspas das outras strings — fica igual byte a byte. O
chamador confere a troca relendo o resultado (`confere`): trecho mal localizado reprova na
releitura, e nunca grava.

O caminho de um valor é a tupla dos nomes da tabela até a chave; depois do nome de uma lista de
tabelas (`[[quadros]]`) vem o índice da tabela, a partir de zero: `("quadros", 2, "pt")`.
"""

import re
import tomllib

_ESPACO = " \t"
_CHAVE_NUA = re.compile(r"[A-Za-z0-9_-]+")


class EdicaoImpossivel(ValueError):
    """O texto não se edita no trecho pedido (caminho ausente ou forma que a varredura não
    entende)."""


class _Leitor:
    def __init__(self, t):
        self.t, self.i = t, 0
        self.achados = {}
        self.contagem = {}
        self.cabecalhos = []

    # ----------------------------------------------------------------- primitivos
    def _pula_espaco(self, quebra=False):
        t, n = self.t, len(self.t)
        while self.i < n:
            c = t[self.i]
            if c in _ESPACO or (quebra and c in "\r\n"):
                self.i += 1
            elif c == "#":
                while self.i < n and t[self.i] != "\n":
                    self.i += 1
            else:
                break

    def _string(self):
        """Avança sobre uma string TOML; devolve o seu valor só no caso de chave (sem
        escape complexo: o que a varredura precisa é do nome)."""
        t, i = self.t, self.i
        for aspa in ('"""', "'''"):
            if t.startswith(aspa, i):
                fim = i + 3
                while True:
                    fim = t.find(aspa, fim)
                    if fim < 0:
                        raise EdicaoImpossivel("string multilinha sem fim")
                    if aspa == '"""' and self._escapado(fim):
                        fim += 1
                        continue
                    break
                # aspas extras coladas no fim pertencem ao conteúdo
                while t.startswith(aspa[0], fim + 3):
                    fim += 1
                self.i = fim + 3
                return t[i + 3:fim]
        aspa = t[i]
        fim = i + 1
        while fim < len(t):
            c = t[fim]
            if c == "\n":
                raise EdicaoImpossivel("string sem fim na linha")
            if aspa == '"' and c == "\\":
                fim += 2
                continue
            if c == aspa:
                break
            fim += 1
        else:
            raise EdicaoImpossivel("string sem fim")
        self.i = fim + 1
        bruto = t[i + 1:fim]
        if aspa == '"':
            try:
                return tomllib.loads(f"k = {t[i:fim + 1]}")["k"]
            except tomllib.TOMLDecodeError:
                return bruto
        return bruto

    def _escapado(self, pos):
        n = 0
        while pos - 1 - n >= 0 and self.t[pos - 1 - n] == "\\":
            n += 1
        return n % 2 == 1

    def _chave(self):
        """Uma chave, possivelmente pontilhada: a tupla dos segmentos."""
        partes = []
        while True:
            self._pula_espaco()
            t = self.t
            if self.i >= len(t):
                raise EdicaoImpossivel("chave sem fim")
            if t[self.i] in "\"'":
                partes.append(self._string())
            else:
                m = _CHAVE_NUA.match(t, self.i)
                if not m:
                    raise EdicaoImpossivel(f"chave ilegível na posição {self.i}")
                partes.append(m.group(0))
                self.i = m.end()
            self._pula_espaco()
            if self.i < len(t) and t[self.i] == ".":
                self.i += 1
                continue
            return tuple(partes)

    def _valor(self, caminho):
        """Avança sobre um valor. Tabela embutida registra os seus membros."""
        t = self.t
        self._pula_espaco()
        c = t[self.i]
        if c in "\"'":
            self._string()
        elif c == "[":
            self.i += 1
            while True:
                self._pula_espaco(quebra=True)
                if t[self.i] == "]":
                    self.i += 1
                    break
                self._valor(None)
                self._pula_espaco(quebra=True)
                if t[self.i] == ",":
                    self.i += 1
        elif c == "{":
            self.i += 1
            while True:
                self._pula_espaco()
                if t[self.i] == "}":
                    self.i += 1
                    break
                chave = self._chave()
                self._pula_espaco()
                if t[self.i] != "=":
                    raise EdicaoImpossivel("tabela embutida sem `=`")
                self.i += 1
                self._pula_espaco()
                ini = self.i
                sub = None if caminho is None else caminho + chave
                self._valor(sub)
                if sub is not None:
                    self.achados[sub] = (ini, self.i)
                self._pula_espaco()
                if t[self.i] == ",":
                    self.i += 1
        else:
            m = re.compile(r"[^,\]\}\s#]+").match(t, self.i)
            if not m:
                raise EdicaoImpossivel(f"valor ilegível na posição {self.i}")
            self.i = m.end()

    # ------------------------------------------------------------------- documento
    def varre(self):
        t, n = self.t, len(self.t)
        base = ()
        while True:
            self._pula_espaco(quebra=True)
            if self.i >= n:
                return self.achados
            if t[self.i] == "[":
                inicio = self.i
                multipla = t.startswith("[[", self.i)
                self.i += 2 if multipla else 1
                caminho = self._chave()
                fecho = "]]" if multipla else "]"
                if not t.startswith(fecho, self.i):
                    raise EdicaoImpossivel("cabeçalho de tabela sem fecho")
                self.i += len(fecho)
                base = self._base(caminho, multipla)
                self.cabecalhos.append((base, inicio))
            else:
                chave = self._chave()
                self._pula_espaco()
                if self.i >= n or t[self.i] != "=":
                    raise EdicaoImpossivel(f"esperava `=` na posição {self.i}")
                self.i += 1
                self._pula_espaco()
                ini = self.i
                alvo = base + chave
                self._valor(alvo)
                self.achados[alvo] = (ini, self.i)

    def _base(self, caminho, multipla):
        """O caminho canônico do cabeçalho: cada nome que é lista de tabelas leva o índice da
        tabela corrente; o cabeçalho `[[x]]` abre a próxima."""
        saida = []
        for k, nome in enumerate(caminho):
            parcial = tuple(saida) + (nome,)
            if k == len(caminho) - 1 and multipla:
                self.contagem[parcial] = self.contagem.get(parcial, -1) + 1
                saida += [nome, self.contagem[parcial]]
            elif parcial in self.contagem:
                saida += [nome, self.contagem[parcial]]
            else:
                saida.append(nome)
        return tuple(saida)


def localiza(texto):
    """{caminho: (início, fim)} de cada valor do texto TOML (EdicaoImpossivel se a varredura
    não entende o texto)."""
    return _Leitor(texto).varre()


def cabecalhos(texto):
    """[(caminho, início)] de cada cabeçalho de tabela do texto, na ordem em que aparecem; o
    caminho é o canônico de `localiza`, com o índice depois de cada lista de tabelas."""
    leitor = _Leitor(texto)
    leitor.varre()
    return leitor.cabecalhos


def troca(texto, caminho, novo):
    """O texto com o valor de `caminho` trocado pelo texto TOML `novo`; o resto fica igual."""
    achados = localiza(texto)
    if caminho not in achados:
        raise EdicaoImpossivel(f"valor {caminho!r} não localizado no texto")
    ini, fim = achados[caminho]
    return texto[:ini] + novo + texto[fim:]


def confere(texto, esperado):
    """O texto relido é o dado `esperado`? (False se não lê.)"""
    try:
        return tomllib.loads(texto) == esperado
    except tomllib.TOMLDecodeError:
        return False
