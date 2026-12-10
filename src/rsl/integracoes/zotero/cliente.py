"""O cliente do Zotero: credenciais, via de acesso e requisição.

Acesso (AGENTS.md §9):
  - a via é a de `[zotero] acesso`, para ler e para escrever: `local` (o Zotero da máquina,
    `API_LOCAL`, aberto e com o acesso local habilitado nas preferências) ou `web` (a API
    web, `API`). Os caminhos de biblioteca e de coleção são os mesmos nas duas. O único
    construtor é `cliente(ctx)`; o cliente conhece uma só base de endereço, e por isso
    nenhum pedido recusado se repete pela outra via, nem automaticamente nem por escolha
    do código;
  - a chave da API web só se lê na via web. Vem da variável de ambiente `ZOTERO_API_KEY` ou,
    na falta, da linha `ZOTERO_API_KEY=` do `.env` da raiz, que tem de estar no `.gitignore`;
    é emitida pelo pesquisador e nunca se grava nem se imprime — em relato, só os quatro
    últimos caracteres; vai só no cabeçalho da requisição, nunca no endereço. Na via local,
    a leitura não lê variável nem `.env`; a escrita exige a chave da API local
    (`ZOTERO_LOCAL_API_KEY`) e o identificador do servidor (`ZOTERO_SERVER_ID`), lidos do
    mesmo modo e com as mesmas guardas só no primeiro pedido de escrita, e enviados só nele
    e nos seguintes;
  - nas duas vias, uma requisição por vez, sem nova tentativa: erro de rede, resposta fora
    do esperado, conflito de versão (412), limite de uso (429), pedido de espera (`Backoff`,
    `Retry-After`) ou falta de permissão interrompem o subcomando com FONTE_EXTERNA, cuja
    mensagem nomeia a via e o pedido. Na via local, o erro de conexão diz que o Zotero tem
    de estar aberto com o acesso local habilitado, e a escrita recusada indica conferir as
    credenciais locais ou escrever pela via web;
  - a escrita só cria item, acrescenta à coleção ou completa (resumo onde está vazio,
    etiquetas novas), exceto a retirada da coleção do item fora do arquivo de sementes, que
    não apaga o item da biblioteca.
"""

import json
import os
import pathlib
import urllib.error
import urllib.request

from ... import config as _config
from ...config import linha_ignorada
from ...erros import ConfiguracaoInvalida, FonteExterna


VARIAVEL_CHAVE = "ZOTERO_API_KEY"


# Escrita pela API local: chave própria da API local e identificador do servidor, obtidos pelo
# pesquisador no Zotero da máquina (procedimento no README); lidos só quando há escrita.
VARIAVEL_CHAVE_LOCAL = "ZOTERO_LOCAL_API_KEY"


VARIAVEL_SERVIDOR = "ZOTERO_SERVER_ID"


# Arquivo de ambiente com a chave, na raiz; tem de estar no .gitignore.
ARQUIVO_CHAVE = _config.RAIZ / ".env"


API = "https://api.zotero.org"


# API local do Zotero da máquina do pesquisador: mesmos caminhos da API web; a leitura dispensa
# chave, a escrita exige a chave local e o identificador do servidor. Só responde com o Zotero
# aberto e o acesso local habilitado nas preferências.
API_LOCAL = "http://localhost:23119/api"


BASES = {"local": API_LOCAL, "web": API}


METODOS_ESCRITA = ("POST", "PUT", "PATCH", "DELETE")


TIMEOUT = 45


POR_PAGINA = 100


UA = "rsl-sementes/1.0"


def _do_arquivo(arquivo, variavel=VARIAVEL_CHAVE):
    """O valor de `<variavel>=` no arquivo de ambiente; "" se o arquivo ou a linha não
    existem. Arquivo que o `.gitignore` não lista é recusado: a chave iria ao controle de
    versão no próximo `git add`."""
    arquivo = pathlib.Path(arquivo)
    if not arquivo.exists():
        return ""
    if not linha_ignorada(arquivo.parent / ".gitignore", arquivo.name):
        raise ConfiguracaoInvalida(
            f"{arquivo.name} existe e o .gitignore não o lista: a chave iria ao controle de "
            f"versão. Acrescentar `{arquivo.name}` ao .gitignore antes de usá-lo")
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha.startswith("export "):
            linha = linha[len("export "):].strip()
        if linha.startswith(f"{variavel}="):
            return linha.split("=", 1)[1].strip().strip("'\"")
    return ""


def _do_ambiente(variavel, arquivo=None):
    """O valor da variável de ambiente ou, na falta, o da linha do arquivo de ambiente."""
    valor = os.environ.get(variavel, "").strip()
    return valor or _do_arquivo(ARQUIVO_CHAVE if arquivo is None else arquivo, variavel)


def chave_api(arquivo=None):
    """A chave: a da variável de ambiente ou, na falta, a do arquivo de ambiente da raiz
    (`.env`, fora do controle de versão). Ausente nos dois é CONFIGURACAO."""
    chave = _do_ambiente(VARIAVEL_CHAVE, arquivo)
    if not chave:
        raise ConfiguracaoInvalida(
            f"chave da API web do Zotero ausente: nem a variável de ambiente "
            f"{VARIAVEL_CHAVE} nem a linha `{VARIAVEL_CHAVE}=` em {ARQUIVO_CHAVE.name} (raiz do "
            f"projeto, listado no .gitignore). O pesquisador emite a chave (escrita só na "
            f"biblioteca de grupo) e a guarda fora do controle de versão; os subcomandos que "
            f"não acessam o Zotero não dependem dela")
    return chave


def credenciais_locais(arquivo=None):
    """(chave da API local, identificador do servidor), para a escrita pela via local; a
    falta de qualquer um é CONFIGURACAO, antes de qualquer pedido."""
    chave = _do_ambiente(VARIAVEL_CHAVE_LOCAL, arquivo)
    servidor = _do_ambiente(VARIAVEL_SERVIDOR, arquivo)
    faltam = [v for v, x in ((VARIAVEL_CHAVE_LOCAL, chave), (VARIAVEL_SERVIDOR, servidor))
              if not x]
    if faltam:
        raise ConfiguracaoInvalida(
            f"escrita pela via local do Zotero sem {' nem '.join(faltam)}: nem na variável de "
            f"ambiente nem em {ARQUIVO_CHAVE.name} (raiz, listado no .gitignore). O pesquisador "
            f"os obtém no Zotero da máquina (procedimento no README) e os guarda fora do "
            f"controle de versão; a leitura pela via local não depende deles. Nada foi pedido "
            f"ao Zotero")
    return chave, servidor


def mascara(chave):
    """O que se pode imprimir da chave: só os quatro últimos caracteres."""
    return f"…{chave[-4:]}" if len(chave) > 4 else "…"


class Conflito(FonteExterna):
    """O item mudou no Zotero depois da cópia (HTTP 412)."""


class Cliente:
    """Uma requisição por vez à base da via, sem nova tentativa. A via (`local` ou `web`)
    fixa a base de endereço: o cliente conhece uma só, e por isso nenhum pedido recusado se
    repete pela outra. Na via web, a chave vai em todo pedido. Na via local, a leitura vai sem
    chave, e a escrita leva a chave local e o identificador do servidor, obtidos de
    `credenciais` (por padrão, `credenciais_locais`) só no primeiro pedido de escrita. `abrir`
    substitui `urllib.request.urlopen` (autoteste, servidor simulado)."""

    def __init__(self, via, chave=None, abrir=None, credenciais=None):
        if via not in BASES:
            raise ConfiguracaoInvalida(f"via de acesso ao Zotero {via!r} fora dos valores "
                                       f"aceitos: {', '.join(BASES)}")
        if via == "web" and not chave:
            raise ConfiguracaoInvalida("a via web do Zotero exige a chave da API")
        self.via = via
        self.chave = chave if via == "web" else None
        self._servidor = None
        self._credenciais = credenciais or credenciais_locais
        self._abrir = abrir or urllib.request.urlopen
        self.base = BASES[via]

    def _cabecalhos_de_acesso(self, metodo):
        if self.via == "web":
            return {"Zotero-API-Key": self.chave}
        if metodo not in METODOS_ESCRITA:
            return {}
        if self._servidor is None:
            self.chave, self._servidor = self._credenciais()
        return {"Zotero-API-Key": self.chave, "Zotero-Server-ID": self._servidor}

    def rotulo(self, metodo, caminho):
        return f"{metodo} {caminho.split('?')[0]} (via {self.via})"

    def _recusa(self, metodo, condicao, rotulo, extra=""):
        """FonteExterna do pedido; na via local, a escrita recusada indica o que conferir."""
        dica = ""
        if self.via == "local" and metodo in METODOS_ESCRITA:
            dica = (f"; escrita recusada pela via local, e nada foi repetido pela via web: "
                    f"conferir {VARIAVEL_CHAVE_LOCAL} e {VARIAVEL_SERVIDOR} (procedimento no "
                    f"README) ou escrever com `[zotero] acesso = \"web\"` na configuração")
        return FonteExterna(f"{condicao} em {rotulo}{extra}{dica}")

    def pedido(self, metodo, caminho, corpo=None, cabecalhos=None, aceitar=()):
        """(status, cabeçalhos em minúsculas, corpo em texto). Falha é FonteExterna, cuja
        mensagem nomeia o método e o caminho, nunca a chave. Código de `aceitar` volta como
        resposta, e não como falha, para quem precisa distinguir a ausência (404) de outra
        recusa."""
        url = f"{self.base}/{caminho.lstrip('/')}"
        dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8") if corpo is not None \
            else None
        cab = {"User-Agent": UA, "Zotero-API-Version": "3",
               **self._cabecalhos_de_acesso(metodo),
               **({"Content-Type": "application/json"} if dados is not None else {}),
               **(cabecalhos or {})}
        req = urllib.request.Request(url, data=dados, headers=cab, method=metodo)
        rotulo = self.rotulo(metodo, caminho)
        try:
            with self._abrir(req, timeout=TIMEOUT) as r:
                status = r.status
                h = {k.lower(): v for k, v in r.headers.items()}
                texto = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            h = {k.lower(): v for k, v in (e.headers or {}).items()}
            if e.code in aceitar:
                return e.code, h, ""
            espera = h.get("retry-after")
            if e.code == 412:
                raise Conflito(f"conflito de versão (HTTP 412) em {rotulo}") from None
            permissao = ("chave sem permissão (HTTP 403) — conferir em "
                         "zotero.org/settings/keys se a chave tem escrita na biblioteca de "
                         "grupo (permissão por grupo)" if self.via == "web"
                         else "acesso recusado pelo Zotero local (HTTP 403)")
            condicao = {403: permissao,
                        429: "limite de uso excedido (HTTP 429)",
                        503: "serviço indisponível (HTTP 503)"}.get(e.code,
                                                                    f"resposta HTTP {e.code}")
            extra = f"; pedido de espera de {espera} s" if espera else ""
            raise self._recusa(metodo, condicao, rotulo, extra) from None
        except Exception as e:                                      # noqa: BLE001
            local = ("; o Zotero tem de estar aberto nesta máquina, com o acesso local "
                     "habilitado nas preferências" if self.via == "local" else "")
            raise FonteExterna(f"erro de rede em {rotulo}: {type(e).__name__}{local}") \
                from None
        if metodo in METODOS_ESCRITA and not 200 <= status < 300:
            raise self._recusa(metodo, f"resposta HTTP {status}", rotulo)
        return status, h, texto


def cliente(config, abrir=None):
    """O cliente HTTP da via de `[zotero] acesso`: o único construtor de que o acesso real ao
    Zotero depende (`Integracoes.zotero`). A chave da API web só se lê na via web; as
    credenciais da via local, só no primeiro pedido de escrita."""
    via = config.valor("zotero.acesso")
    return Cliente(via, chave_api() if via == "web" else None, abrir)


def sem_espera(h, rotulo):
    """Pedido de espera numa resposta bem-sucedida também interrompe."""
    for nome in ("backoff", "retry-after"):
        if h.get(nome):
            raise FonteExterna(f"pedido de espera do Zotero ({nome}: {h[nome]} s) em {rotulo}")


def acesso(cliente):
    """O que se imprime da via: o nome e, na web, só os quatro últimos caracteres da chave."""
    return f"via {cliente.via}" + (f", chave {mascara(cliente.chave)}" if cliente.chave else "")


def configurado(ctx):
    return ctx.config.biblioteca(), ctx.config.valor("zotero.seeds_collection")
