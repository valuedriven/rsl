"""Cliente do serviço TemaTres (`services.php`), único para todo instrumento `Automático`: a
requisição HTTP, a leitura da resposta e a rede (pausa, pré-checagem e nova tentativa).

Cliente do serviço TemaTres (`services.php`), único para todo instrumento `Automático`.

O endereço não pertence ao cliente: é o `Caminho` do instrumento no protocolo, resolvido
para o idioma do termo (`dominio.controle_terminologico.endereco`). O cliente sabe só o
protocolo de consulta do TemaTres — `search`, `suggestDetails`, `fetchAlt`, `fetchUp`,
`fetchDown`, `fetchRelated` e `fetchVocabularyData`, com `output=json` — e a pausa padrão
entre requisições. Uma requisição por vez; a pausa e a nova tentativa do erro de rede
transitório são da rede (`Rede`), e a classificação do erro, da requisição
(`requisicao`).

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

--- A requisição ---

Cliente HTTP da validação terminológica: uma requisição; a nova tentativa não é daqui.

Cada chamada faz uma requisição e classifica o resultado em três tipos: resposta útil
(devolvida), termo ausente (decidido pelo cliente do instrumento, sobre a resposta útil) ou
`FonteExterna`, que interrompe a validação na hora. São `FonteExterna`:

  - erro de rede (DNS, conexão, TLS, tempo esgotado); o transitório, como `FonteTransitoria`;
  - resposta HTTP diferente de 200 (403 bloqueio, 429 limite, 5xx, e qualquer outra);
  - resposta 200 com marca de captcha, de verificação anti-robô ou de aviso de atividade
    atípica no corpo;
  - resposta 200 cujo corpo não está no formato esperado (JSON, SPARQL JSON).

A detecção de captcha é HEURÍSTICA, por marcadores no corpo: ela pode falhar. O caminho
conservador é o último item — corpo fora do formato esperado também interrompe —, de modo
que a falha de reconhecimento para a validação em vez de seguir adiante.

O erro de rede de conexão interrompida ou de tempo esgotado (`TRANSITORIOS`, direto ou
como `reason` de `URLError`) sobe como `FonteTransitoria`, subclasse de `FonteExterna`; DNS,
conexão recusada e certificado continuam `FonteExterna` simples. Este módulo nunca repete:
a nova tentativa limitada do erro transitório é da rede do TemaTres (`Rede`), e
não há concorrência, nem outra rota ou endereço (AGENTS.md §9). A pausa entre requisições
também é da rede.

A rede (`Rede`) é daqui: uma requisição por vez, com pausa entre elas, e a pré-checagem do
endereço (`fetchVocabularyData`) antes da primeira consulta a ele. Só o erro de rede
transitório é repetido, na mesma requisição e no mesmo endereço, até `novas_tentativas`
vezes, com espera crescente (`espera_da_tentativa`; AGENTS.md §9).
"""

import http.client
import json
import random
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

from ..erros import FonteExterna, FonteTransitoria

TIMEOUT = 45
UA = "validacao-terminologica-RSL/1.0 (pesquisa academica; uso nao comercial)"
# Marcadores de captcha, de verificação anti-robô ou de aviso de atividade atípica,
# procurados no corpo em minúsculas.
MARCAS_BLOQUEIO = ("captcha", "unusual traffic", "atividade atípica", "atividade incomum",
                   "are you a robot", "are you human", "access denied", "too many requests",
                   "rate limit", "verifying your browser", "just a moment")
# Erro de rede transitório: a conexão que estava funcionando foi interrompida ou não
# respondeu a tempo. `RemoteDisconnected` é `ConnectionResetError`; `socket.timeout` é
# `TimeoutError`. DNS (`socket.gaierror`), `ConnectionRefusedError` e erro de certificado
# ficam fora: indicam configuração ou indisponibilidade, e interrompem sem nova tentativa.
TRANSITORIOS = (ConnectionResetError, ConnectionAbortedError, BrokenPipeError, TimeoutError,
                http.client.IncompleteRead, ssl.SSLEOFError, ssl.SSLZeroReturnError)


def transitorio(erro):
    """Se o erro de rede é transitório, direto ou como `reason` de `URLError`."""
    causa = erro.reason if isinstance(erro, urllib.error.URLError) else erro
    return isinstance(causa, TRANSITORIOS)


def requisicao(url, dados=None, cabecalhos=None, abrir=None):
    """Uma requisição. Devolve o corpo (texto) da resposta 200; senão, FonteExterna. `abrir`
    substitui `urllib.request.urlopen` (o autoteste prova a classificação do erro por ele)."""
    req = urllib.request.Request(url, data=dados, headers={"User-Agent": UA,
                                                           **(cabecalhos or {})})
    try:
        with (abrir or urllib.request.urlopen)(req, timeout=TIMEOUT) as r:
            status, corpo = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        condicao = {403: "bloqueio (HTTP 403)", 429: "limite excedido (HTTP 429)"}.get(
            e.code, f"erro do servidor (HTTP {e.code})" if e.code >= 500
            else f"resposta HTTP {e.code}")
        raise FonteExterna(f"{condicao} em {url}") from None
    except Exception as e:                                          # noqa: BLE001
        tipo = FonteTransitoria if transitorio(e) else FonteExterna
        raise tipo(f"erro de rede em {url}: {e!r}") from None
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {url}")
    return sem_bloqueio(corpo, url)


def sem_bloqueio(corpo, url):
    """O corpo, se não trouxer marca de bloqueio; senão, FonteExterna."""
    baixo = corpo.lower()
    marca = next((m for m in MARCAS_BLOQUEIO if m in baixo), None)
    if marca:
        raise FonteExterna(f"página com marca de captcha, de verificação anti-robô ou de "
                           f"atividade atípica ({marca!r}) em {url}")
    return corpo


def json_de(corpo, url):
    """O corpo como JSON; corpo fora do formato esperado é FonteExterna."""
    try:
        return json.loads(corpo)
    except json.JSONDecodeError:
        raise FonteExterna(f"corpo fora do formato esperado (JSON) em {url}: "
                           f"{corpo[:120]!r}") from None


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip().lower()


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
    return endereco, json_de(requisicao(endereco), endereco)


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


def espera_da_tentativa(espera, k, sorteio=None):
    """Segundos antes da k-ésima nova tentativa (k ≥ 1): `espera × 2^(k−1)`, acrescida de até
    50 % (`sorteio` em [0, 1); por omissão, `random.random`, lido na chamada), para não
    repetir em cadência fixa."""
    return espera * 2 ** (k - 1) * (1 + 0.5 * (sorteio or random.random)())


class Tematres:
    """O adapter do TemaTres: a rede com a política de `[termos]`. `chamar(endereco, task,
    arg)` → (url, payload) substitui a requisição HTTP (adapter em memória, `memoria.py`); com
    ele, não há pausa nem nova tentativa."""

    def __init__(self, chamar=None):
        self._chamar = chamar

    def pausa(self, cfg):
        """Segundos entre requisições: zero no adapter em memória, que responde na hora; senão,
        o valor de `[termos] pausa`."""
        return 0 if self._chamar is not None else cfg.valor("termos.pausa")

    def tentativas(self, cfg):
        """(novas tentativas, espera base) do erro de rede transitório: (0, 0) no adapter em
        memória; senão, `[termos] novas_tentativas` e `espera_nova_tentativa`."""
        if self._chamar is not None:
            return 0, 0.0
        return cfg.valor("termos.novas_tentativas"), cfg.valor("termos.espera_nova_tentativa")

    def rede(self, cfg):
        n, espera = self.tentativas(cfg)
        return Rede(self._chamar, pausa=self.pausa(cfg), novas_tentativas=n, espera=espera)


class Rede:
    """`chamar(endereco, task, arg)` → (url, payload), uma requisição por vez, com pausa, e
    a pré-checagem de cada endereço antes da primeira consulta a ele. O autoteste injeta
    `chamar` com respostas em memória.

    `novas_tentativas` (0 por omissão) e `espera`: a repetição do erro de rede transitório,
    avisada por `avisa`. `feitas` guarda cada requisição de fato enviada, nova tentativa
    inclusive."""

    def __init__(self, chamar=None, pausa=None, novas_tentativas=0, espera=0.0, avisa=print):
        self._chamar = chamar or chamada
        self.pausa = PAUSA if pausa is None else pausa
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
