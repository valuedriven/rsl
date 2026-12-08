"""Consulta de um termo aos instrumentos planejados, com precedência e parada.

Para cada termo, os instrumentos `Automático` planejados vêm na ordem da tabela de
instrumentos do protocolo, e para cada um se faz a consulta do cliente TemaTres:

1. casamento exato com o rótulo preferido: `recomendacao = descritor`, e a busca **para**;
2. casamento exato com um não preferido: guarda o sinônimo (o primeiro, na ordem) e
   continua, porque um instrumento seguinte pode ter o termo como descritor;
3. casamento exato sem a forma informada pelo serviço: não recomenda (a forma não se
   infere); o rótulo vai para `termos_localizados`;
   O casamento exato admite a variante de número (decisão do pesquisador, 2026-12-01): o
   quadro prioriza a forma sem flexão, e o instrumento pode registrar o descritor no plural
   (`tesauro` casa com o descritor `tesauros` do TBCI). A variante só vale quando não há
   casamento pela grafia, e a forma base vem das regras e exceções de flexão
   (`variante_de_numero`); o rótulo registrado é o do instrumento;
4. sem casamento exato: a consulta por prefixo (`suggestDetails`), com o termo inteiro; os
   itens vão para `termos_localizados`, sem recomendação, e a escolha é do ReT.

Cada termo sugerido traz o instrumento entre parênteses (`registro.sugerido`); da entrada não
preferida, sugere-se o preferido a que ela remete. Com descritor, `termos_localizados` é só o
descritor. Sem descritor, lista o que todos os instrumentos devolveram, sem repetição;
havendo sinônimo, `recomendacao = sinônimo`, e o preferido dele vem primeiro. Fora o termo
recomendado, que fica em primeiro, a lista vai em ordem decrescente de semelhança de grafia
com o termo buscado (`registro.ordena`). Sem nada
devolvido, `["sem sugestões"]`. O script nunca recomenda termo livre; o aceite, ele só
preenche como `true` no termo sem sugestões (`registro.atualiza`).

A rede (`Rede`) faz uma requisição por vez, com pausa entre elas, e pede os metadados do
vocabulário (`fetchVocabularyData`) antes da primeira consulta a cada endereço resolvido. A
falha de fonte externa (`FonteExterna`) sobe sem nova tentativa, nem outro endereço; só o erro
de rede transitório (`FonteTransitoria`) é repetido, na mesma requisição e no mesmo endereço,
até `novas_tentativas` vezes, com espera crescente (`espera_da_tentativa`; AGENTS.md §9).
"""

import random
import time

from ..erros import FonteExterna, FonteTransitoria
from . import registro as R
from . import tematres



def espera_da_tentativa(espera, k, sorteio=None):
    """Segundos antes da k-ésima nova tentativa (k ≥ 1): `espera × 2^(k−1)`, acrescida de até
    50 % (`sorteio` em [0, 1); por omissão, `random.random`, lido na chamada), para não
    repetir em cadência fixa."""
    return espera * 2 ** (k - 1) * (1 + 0.5 * (sorteio or random.random)())


class Rede:
    """`chamar(endereco, task, arg)` → (url, payload), uma requisição por vez, com pausa, e
    a pré-checagem de cada endereço antes da primeira consulta a ele. O autoteste injeta
    `chamar` com respostas em memória.

    `novas_tentativas` (0 por omissão) e `espera`: a repetição do erro de rede transitório,
    avisada por `avisa`. `feitas` guarda cada requisição de fato enviada, nova tentativa
    inclusive."""

    def __init__(self, chamar=None, pausa=None, novas_tentativas=0, espera=0.0, avisa=print):
        self._chamar = chamar or tematres.chamada
        self.pausa = tematres.PAUSA if pausa is None else pausa
        self.novas_tentativas, self.espera, self.avisa = novas_tentativas, espera, avisa
        self.feitas = []
        self.prechecados = set()

    def _requisicao(self, endereco, task, arg):
        if self.feitas and self.pausa:
            time.sleep(self.pausa)
        k = 0
        while True:
            self.feitas.append((endereco, task, arg))
            try:
                return self._chamar(endereco, task, arg)
            except FonteTransitoria as e:
                if k >= self.novas_tentativas:
                    if not k:
                        raise
                    raise FonteTransitoria(f"{e} (depois de {k} nova(s) tentativa(s))") \
                        from None
                k += 1
                segundos = espera_da_tentativa(self.espera, k)
                self.avisa(f"  nova tentativa {k}/{self.novas_tentativas} de {task} em "
                           f"{endereco}, em {segundos:.1f} s: {e}")
                time.sleep(segundos)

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
    """Campos do script para o termo: `recomendacao` e `termos_localizados`. `instrumentos`:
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
                                          "termos_localizados": [R.sugerido(rotulo, sigla)]}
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
                                          "termos_localizados": [R.sugerido(par[0], sigla)]}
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
                                      "termos_localizados": [R.sugerido(sugs[0][1], sigla)]}
    if descritor:
        return descritor
    if sinonimo:
        return {"recomendacao": R.REC_SINONIMO,
                "termos_localizados": R.ordena(
                    termo, [sinonimo] + [x for x in sugeridos if x != sinonimo], fixo=1)}
    return {"recomendacao": "",
            "termos_localizados": R.ordena(termo, sugeridos) or [R.SEM_SUGESTOES]}
