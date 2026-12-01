"""Consulta de um termo aos instrumentos planejados, com precedência e parada.

Para cada termo, os instrumentos `Automático` planejados vêm na ordem da tabela de
instrumentos do protocolo, e para cada um se faz a consulta do cliente TemaTres:

1. casamento exato com o rótulo preferido: `recomendacao = descritor`, e a busca **para**;
2. casamento exato com um não preferido: guarda o sinônimo (o primeiro, na ordem) e
   continua, porque um instrumento seguinte pode ter o termo como descritor;
3. casamento exato sem a forma informada pelo serviço: não recomenda (a forma não se
   infere); o rótulo vai para `termos_recomendados`;
   O casamento exato admite a variante de número (decisão do pesquisador, 2026-12-01): o
   quadro prioriza a forma sem flexão, e o instrumento pode registrar o descritor no plural
   (`tesauro` casa com o descritor `tesauros` do TBCI). A variante só vale quando não há
   casamento pela grafia, e a forma base vem das regras e exceções de flexão
   (`variante_de_numero`); o rótulo registrado é o do instrumento;
4. sem casamento exato: a consulta por prefixo (`suggestDetails`), com o termo inteiro; os
   itens vão para `termos_recomendados`, sem recomendação, e a escolha é do ReT.

Cada termo sugerido traz o instrumento entre parênteses (`registro.sugerido`); da entrada não
preferida, sugere-se o preferido a que ela remete. Com descritor, `termos_recomendados` é só o
descritor. Sem descritor, lista o que todos os instrumentos devolveram, sem repetição;
havendo sinônimo, `recomendacao = sinônimo`, e o preferido dele vem primeiro. Fora o termo
recomendado, que fica em primeiro, a lista vai em ordem decrescente de semelhança de grafia
com o termo buscado (`registro.ordena`). Sem nada
devolvido, `["sem sugestões"]`. O script nunca recomenda termo livre; o parecer, ele só
preenche como `ok` no termo sem sugestões (`validacao.py`).

A rede (`Rede`) faz uma requisição por vez, com pausa entre elas, e pede os metadados do
vocabulário (`fetchVocabularyData`) antes da primeira consulta a cada endereço resolvido. A
falha de fonte externa (`FonteExterna`) sobe sem nova tentativa, nem outro endereço.
"""

import time

from ..erros import FonteExterna
from . import registro as R
from . import tematres



class Rede:
    """`chamar(endereco, task, arg)` → (url, payload), uma requisição por vez, com pausa, e
    a pré-checagem de cada endereço antes da primeira consulta a ele. O autoteste injeta
    `chamar` com respostas em memória."""

    def __init__(self, chamar=None, pausa=None):
        self._chamar = chamar or tematres.chamada
        self.pausa = tematres.PAUSA if pausa is None else pausa
        self.feitas = []
        self.prechecados = set()

    def _requisicao(self, endereco, task, arg):
        if self.feitas and self.pausa:
            time.sleep(self.pausa)
        self.feitas.append((endereco, task, arg))
        return self._chamar(endereco, task, arg)

    def prechecagem(self, endereco):
        if endereco in self.prechecados:
            return
        try:
            self._requisicao(endereco, "fetchVocabularyData", "")
        except FonteExterna as e:
            raise FonteExterna(f"pré-checagem do endereço {endereco} (metadados do "
                               f"vocabulário) falhou: {e}") from None
        self.prechecados.add(endereco)

    def __call__(self, endereco, task, arg):
        self.prechecagem(endereco)
        return self._requisicao(endereco, task, arg)


def proposta_da_similaridade(sugestoes):
    """Recomendação que a consulta por prefixo gera: nenhuma, qualquer que seja o número de
    itens. Nomeada para que o autoteste a troque e prove que o caso falharia."""
    return None


def variante_de_numero(idioma, excecoes=None):
    """Critério de casamento pela forma base: `a` e `b` são a mesma grafia, ou um é o plural
    do outro pelas regras e exceções de flexão do idioma. Nomeada para que o autoteste a
    troque e prove que o caso falharia."""
    from .padronizacao import singular                              # noqa: PLC0415

    def mesmo(a, b):
        if tematres.norm(a) == tematres.norm(b):
            return True
        sa, sb = singular(a, idioma, excecoes or {}), singular(b, idioma, excecoes or {})
        return bool((sa and tematres.norm(sa) == tematres.norm(b))
                    or (sb and tematres.norm(sb) == tematres.norm(a)))
    return mesmo


def consulta_termo(termo, instrumentos, chamar, parada=True, idioma=None, excecoes=None):
    """Campos do script para o termo: `recomendacao` e `termos_recomendados`. `instrumentos`:
    os `Automático` planejados, na ordem da tabela, cada um com `sigla` e `endereco`.
    `parada=False` desliga a parada no primeiro descritor (para o autoteste provar que o caso
    falharia). `idioma`: com ele, o casamento admite a variante de número
    (`variante_de_numero`), depois do casamento pela grafia. FonteExterna sobe."""
    descritor, sinonimo, sugeridos = None, None, []

    def soma(rotulo, sigla):
        item = R.sugerido(rotulo, sigla)
        if item not in sugeridos:
            sugeridos.append(item)

    for i in instrumentos:
        sigla, end = i["sigla"], i["endereco"]

        def pede(task, sigla=sigla, end=end):
            try:
                return chamar(end, task, termo)
            except FonteExterna as e:
                raise FonteExterna(f"instrumento {sigla}: {e}") from None
        _, achado = pede("search")
        rotulo, _, forma = tematres.item_exato(achado, termo)
        if rotulo is None and idioma:
            rotulo, _, forma = tematres.item_exato(achado, termo,
                                                   variante_de_numero(idioma, excecoes))
        if rotulo is not None:
            if forma == tematres.FORMA_PREFERIDO:
                descritor = descritor or {"recomendacao": R.REC_DESCRITOR,
                                          "termos_recomendados": [R.sugerido(rotulo, sigla)]}
                if parada:
                    return descritor
                continue
            if forma == tematres.FORMA_NAO_PREFERIDO:
                # O não preferido remete ao preferido: o sugerido é o preferido.
                sinonimo = sinonimo or R.sugerido(rotulo, sigla)
            # Casamento exato sem a forma informada: sugerido, sem recomendação.
            soma(rotulo, sigla)
            continue
        _, resposta = pede("suggestDetails")
        sugs = tematres.sugestoes(resposta)
        if idioma:
            mesmo = variante_de_numero(idioma, excecoes)
            par = next(((rot, f) for ent, rot, _, f in sugs if mesmo(ent, termo)), None)
            if par and par[1] == tematres.FORMA_PREFERIDO:
                descritor = descritor or {"recomendacao": R.REC_DESCRITOR,
                                          "termos_recomendados": [R.sugerido(par[0], sigla)]}
                if parada:
                    return descritor
                continue
            if par and par[1] == tematres.FORMA_NAO_PREFERIDO:
                sinonimo = sinonimo or R.sugerido(par[0], sigla)
        # Entrada não preferida sugerida: o termo sugerido é o preferido a que remete.
        for _, rot, _, _ in sugs:
            soma(rot, sigla)
        rec = proposta_da_similaridade(sugs)
        if rec:
            descritor = descritor or {"recomendacao": rec,
                                      "termos_recomendados": [R.sugerido(sugs[0][1], sigla)]}
    if descritor:
        return descritor
    if sinonimo:
        return {"recomendacao": R.REC_SINONIMO,
                "termos_recomendados": R.ordena(
                    termo, [sinonimo] + [x for x in sugeridos if x != sinonimo], fixo=1)}
    return {"recomendacao": "",
            "termos_recomendados": R.ordena(termo, sugeridos) or [R.SEM_SUGESTOES]}
