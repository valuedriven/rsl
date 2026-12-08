"""Cliente HTTP da validação terminológica: uma requisição; a nova tentativa não é daqui.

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
a nova tentativa limitada do erro transitório é da rede do TemaTres (`consulta.Rede`), e
não há concorrência, nem outra rota ou endereço (AGENTS.md §9). A pausa entre requisições
também é da rede.
"""

import http.client
import json
import ssl
import urllib.error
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


def requisicao(url, dados=None, cabecalhos=None):
    """Uma requisição. Devolve o corpo (texto) da resposta 200; senão, FonteExterna."""
    req = urllib.request.Request(url, data=dados, headers={"User-Agent": UA,
                                                           **(cabecalhos or {})})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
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
