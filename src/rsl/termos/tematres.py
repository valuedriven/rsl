"""Cliente do serviço TemaTres (`services.php`), único para todo instrumento `Automático`.

O endereço não pertence ao cliente: é o `Caminho` do instrumento no protocolo, resolvido
para o idioma do termo (`leitura.endereco`). O cliente sabe só o protocolo de consulta do
TemaTres — `search`, `suggestDetails`, `fetchAlt`, `fetchUp`, `fetchDown`, `fetchRelated` e
`fetchVocabularyData`, com `output=json` — e a pausa padrão entre requisições. Uma
requisição por vez; a pausa e a nova tentativa do erro de rede transitório são da rede
(`consulta.Rede`), e a classificação do erro, de `http.py`.

A interpretação da resposta é daqui: o casamento exato pelo rótulo preferido ou não
preferido (`item_exato`) e os itens da consulta por prefixo (`sugestoes`). O que se faz com
eles, a precedência entre instrumentos e a recomendação, é de `consulta.py`.

Interface:
  PAUSA                               padrão de segundos entre requisições, sem configuração
  url(endereco, task, arg)            URL da requisição, sem rede
  chamada(endereco, task, arg)        (url, payload); falha de fonte é FonteExterna
  item_exato(resposta, termo)         (rótulo, id, forma) do casamento exato
  sugestoes(resposta)                 itens de suggestDetails: (entrada, rótulo, id, forma)
  texto_versao(payload)               título e lastMod de fetchVocabularyData
"""

import urllib.parse

from . import http
from .planejamento import norm

# Segundo entre requisições quando o cliente é construído sem valor da configuração; no uso
# real vale `[termos] pausa`. Serviço público de terceiro.
PAUSA = 1.0
ROTULOS = {"term", "string", "value", "nombre", "term_name", "label"}
IDS = {"id", "key", "term_id", "tema"}
# Forma do termo no instrumento, pela resposta de `search` (medida na expressão de controle de 2026-11-24):
# item com `no_term_string` = false é termo preferido em `string`; item com `no_term_string`
# texto é a entrada do termo não preferido `no_term_string`, que remete ao preferido
# `string` (o `term_id` é o do preferido). Item sem o campo não informa a forma.
NAO_PREFERIDO = "no_term_string"
FORMA_PREFERIDO, FORMA_NAO_PREFERIDO = "preferido", "não preferido"


def achata(obj, chaves):
    """Colhe, em qualquer profundidade, os valores cujas chaves batam com `chaves`."""
    saida = []

    def anda(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k.lower() in chaves and isinstance(v, (str, int, float)) \
                        and not isinstance(v, bool):
                    saida.append(str(v))
                anda(v)
        elif isinstance(o, list):
            for v in o:
                anda(v)
    anda(obj)
    return saida


def itens(resposta):
    """Os itens de `result` de uma resposta TemaTres, como lista."""
    r = resposta.get("result") if isinstance(resposta, dict) else None
    r = list(r.values()) if isinstance(r, dict) else (r if isinstance(r, list) else [])
    return [i for i in r if isinstance(i, dict)]


def item_exato(achado, termo, mesmo=None):
    """(rótulo, identificador, forma) do item da busca cujo rótulo casa exatamente com o
    termo, sem distinção de caixa e de espaços.

    Primeiro o rótulo preferido (`string`); só sem ele, o não preferido (`no_term_string`),
    caso em que o rótulo devolvido é o preferido a que ele remete. A forma é a que o item
    informa, ou "" quando o item não traz o campo. O identificador é colhido do mesmo item
    que casou, e não da resposta inteira: a busca devolve vários conceitos (`organização do
    conhecimento` traz também `sistemas de organização do conhecimento`), e o primeiro
    identificador da resposta pode ser de outro. Item sem identificador próprio devolve
    (rótulo, None, forma). Nenhum casamento: (None, None, None). `mesmo(a, b)`: o critério
    de casamento; por omissão, a igualdade sem caixa e espaços (`consulta.variante_de_numero`
    é o casamento pela forma base)."""
    if mesmo is None:
        def mesmo(a, b):
            return norm(a) == norm(b)
    lista_ = itens(achado)
    for item in lista_:
        if isinstance(item.get(NAO_PREFERIDO), str):
            continue                    # entrada de não preferido: o `string` é remissão
        for r in achata(item, ROTULOS):
            if mesmo(r, termo):
                ids = achata(item, IDS)
                forma_ = FORMA_PREFERIDO if NAO_PREFERIDO in item else ""
                return r, (ids[0] if ids else None), forma_
    for item in lista_:
        np_ = item.get(NAO_PREFERIDO)
        if isinstance(np_, str) and mesmo(np_, termo):
            ids = achata(item, IDS)
            return (str(item.get("string") or np_), (ids[0] if ids else None),
                    FORMA_NAO_PREFERIDO)
    return None, None, None


def url(endereco, task, arg):
    """A URL da requisição ao TemaTres, sem rede."""
    return f"{endereco}?{urllib.parse.urlencode({'task': task, 'arg': arg, 'output': 'json'})}"


def chamada(endereco, task, arg):
    endereco = url(endereco, task, arg)
    return endereco, http.json_de(http.requisicao(endereco), endereco)


def texto_versao(payload):
    """Título e `lastMod` declarados em `fetchVocabularyData`; o que a instância não
    declarar fica dito como não declarado."""
    titulo = next(iter(achata(payload, {"title"})), "")
    data = next(iter(achata(payload, {"lastmod"})), "")
    return (f"{titulo or 'título não declarado'} — lastMod "
            f"{data or 'não declarado'} (fetchVocabularyData)")


def sugestoes(resposta):
    """Os itens de `suggestDetails`, na ordem do serviço, como (entrada, rótulo, id, forma).

    Forma medida na sondagem de 2026-11-24 (ERIC, UNESCO, TBCI, Brased): itens como os de
    `search`. Item com `no_term_string` texto casou pela entrada não preferida, que remete ao
    preferido `string`; `false`, pelo preferido; sem o campo, a forma não é informada. Sem
    item, a resposta não traz `result`."""
    lista_ = itens(resposta)
    lista_.sort(key=lambda i: int(i["order"]) if str(i.get("order", "")).isdigit() else 0)
    saida = []
    for item in lista_:
        np_, rotulo = item.get(NAO_PREFERIDO), str(item.get("string") or "")
        ids = achata(item, IDS)
        if isinstance(np_, str) and np_.strip():
            saida.append((np_, rotulo or np_, ids[0] if ids else None, FORMA_NAO_PREFERIDO))
        elif rotulo:
            saida.append((rotulo, rotulo, ids[0] if ids else None,
                          FORMA_PREFERIDO if NAO_PREFERIDO in item else ""))
    return saida
