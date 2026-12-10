"""Integrações com as fontes externas: o único lugar do código que abre conexão de rede.

Cada fonte tem o seu módulo: o Zotero (`zotero/`), a OpenAlex e o Crossref (`metadados`) e o
TemaTres (`tematres`). A regra de acesso do AGENTS.md §9 é cumprida aqui; o resto do código
recebe a integração pelo `Contexto` (`ctx.integracoes`) e não importa biblioteca de rede.

Cada fonte tem dois adapters: o HTTP, construído da configuração, e o em memória
(`memoria.py`), que o autoteste entrega ao `Contexto` na construção, no lugar de trocar
atributo de módulo.
"""


class Integracoes:
    """O que o programa pede às fontes externas, construído da configuração.

    `zotero`, `metadados` e `tematres`, quando entregues, substituem o adapter HTTP da fonte
    (o em memória, no autoteste); omitidos, valem os de rede, construídos da configuração.
    """

    def __init__(self, config, zotero=None, metadados=None, tematres=None):
        self._config = config
        self._zotero = zotero
        self._metadados = metadados
        self._tematres = tematres

    def zotero(self):
        """O cliente do Zotero da via de `[zotero] acesso`; o entregue, quando há."""
        if self._zotero is not None:
            return self._zotero
        from .zotero.cliente import cliente                          # noqa: PLC0415
        return cliente(self._config)

    @property
    def metadados(self):
        """A consulta à OpenAlex e ao Crossref, por DOI."""
        if self._metadados is not None:
            return self._metadados
        from .metadados import Metadados                             # noqa: PLC0415
        return Metadados()

    @property
    def tematres(self):
        """A consulta ao TemaTres, com a política de rede de `[termos]`."""
        if self._tematres is not None:
            return self._tematres
        from .tematres import Tematres                               # noqa: PLC0415
        return Tematres()
