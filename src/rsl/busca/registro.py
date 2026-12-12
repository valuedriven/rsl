"""O registro das execuções (`execucoes.toml` da pasta de cada base) e as consultas dele.

Este módulo é o dono do registro: lê (pelo `Contexto`), grava, confere e define o vocabulário
(status e estado da execução), os predicados (execução vazia, versão ativa) e os caminhos (o
do registro e o do cache da exportação). Nenhum outro módulo os remonta. Também reúne a coleta
das exportações, a deduplicação e o recorte temporal.

O arquivo de uma base tem a raiz `[[execucoes]]`: a pasta identifica a base, e o arquivo não
repete o nível `bases.BDn` nem o campo `base`. A consulta (`texto`) vai em string literal,
sem escape, e a gravação troca só o trecho que mudou: o resto do arquivo fica igual byte a
byte. Só a reordenação de entradas já gravadas grava o documento inteiro na forma do
escritor; em qualquer caso o texto gravado é relido e conferido contra o dado antes de ir ao
arquivo.
"""

import datetime
import hashlib
import json
import pathlib
import re

from .. import arquivos as A
from .. import adaptadores as AD
from ..dominio.expressoes import PAPEL_CONTROLE
from ..config import relativo
from ..dados import CMD_IMPORTAR
from ..erros import DadosInvalidos, Reprovado
from ..markdown import normaliza
from ..adaptadores import arquivo as nome_do_arquivo, le_exportacao

# Vocabulário da execução: o status e o estado gravados. O nome por extenso fica aqui e nos
# textos de mensagem; o resto do código usa estas constantes.
STATUS_VALIDOS = ("valida", "divergente_justificada")
ATIVA, VENCIDO, EXPURGADA = "ativa", "vencido", "expurgada"
ESTADOS = (ATIVA, VENCIDO, EXPURGADA)


# Indicação de quem obtém a exportação do cache.
OBTER_DO_ZOTERO = "reobter com  python3 -m rsl buscas obter --base <base> --expressao <expressao>"


def exportacao(cfg, c):
    """O ponto único de resolução da exportação de uma execução, sem consultar o Zotero.

    `c` é a execução do registro, com a sigla da base em `base`. A exportação é a do cache:
    `<[temporarios] execucoes>/<sigla>/<identificador>.ris`. Execução sem `identificador` é DADOS:
    o registro das execuções não guarda caminho de arquivo."""
    ident = str(c.get("identificador") or "").strip()
    if not ident:
        raise DadosInvalidos(f"execução {c.get('id') or '?'} sem identificador: reimporte-a "
                             f"com  {CMD_IMPORTAR}")
    return caminho_do_cache(cfg, c.get("base"), ident)


def caminho_do_cache(cfg, sigla, identificador):
    """O cache da exportação de uma execução: `<[temporarios] execucoes>/<sigla>/<identificador>.ris`.
    O único ponto que monta esse caminho."""
    return cfg.caminho("temporarios.execucoes") / str(sigla or "") / f"{identificador}.ris"


def falta_exportacao(caminho, execucao):
    """A mensagem da exportação ausente no cache, nomeando a execução e o que a obtém."""
    return (f"execução {execucao}: exportação {relativo(caminho)} ausente no cache — "
            f"{OBTER_DO_ZOTERO}")


def exige_exportacao(c):
    """O caminho resolvido da consulta, ou DADOS quando ausente no disco."""
    caminho = c["exportacao"]
    if not caminho.exists():
        raise DadosInvalidos(f"consulta {c.get('id')}: "
                             + falta_exportacao(caminho, c.get("execucao")))
    return caminho


def vazia(c):
    """A execução de retorno zero: sem exportação e sem coleção no Zotero.

    É o único predicado do caso vazio: `registros_lidos` inteiro e zero. O valor que não é
    inteiro não é vazia: a conferência (`problemas_registro`) o reprova antes de qualquer
    leitor depender dele. Nenhuma marca nova entra no registro das execuções."""
    lidos = c.get("registros_lidos")
    return isinstance(lidos, int) and not isinstance(lidos, bool) and lidos == 0


def registros_da_consulta(c, memo=None):
    """Os registros da consulta, num único ponto de leitura.

    A execução de retorno zero tem zero registros e não toca o disco; as demais leem o cache
    da exportação, ou DADOS quando ele falta. Assim nenhum leitor novo pode esquecer o caso
    vazio. Com `memo`, a leitura fica cacheada por caminho, tamanho e
    mtime dentro do cálculo."""
    if vazia(c):
        return []
    return le_exportacao(exige_exportacao(c), memo=memo)


def estado_gravado(e):
    """O `estado` da execução normalizado; ausente é None."""
    return normaliza(e.get("estado")) or None


def _consulta(b, bd, nome, e):
    """A execução do registro como consulta, sem resolver a exportação."""
    ident = str(e.get("identificador") or "").strip()
    try:
        removidas = int(e.get("duplicatas_removidas") or 0)
    except (TypeError, ValueError):
        removidas = 0
    return {
        "id": f"{nome}-{e.get('expressao')}-{ident}",
        "execucao": f"{bd}/{e.get('id') or '?'}",
        "execucao_id": e.get("id") or "?",
        "base": nome,
        "expressao": e.get("expressao"),
        "data_hora": e.get("data_hora") or e.get("data") or "",
        "retorno_declarado": e.get("retorno"),
        "registros_lidos": e.get("registros_lidos"),
        "duplicatas_removidas": removidas,
        "duplicatas": e.get("duplicatas") or [],
        "identificador": ident,
        "colecao_zotero": e.get("colecao_zotero", ""),
        "status": e.get("status") or "valida",
        "justificativa_divergencia": e.get("justificativa_divergencia", ""),
        "texto": str(e.get("texto") or ""),
        "estado": estado_gravado(e),
    }


def _consultas_de(arquivos, sigla_de_bd):
    """As execuções de {BDn: dado lido ou None}, como `_consulta` as dá: a base
    canonicalizada e sem resolver a exportação. Núcleo único de `consultas_todas` e de
    `Registro.consultas`."""
    consultas = []
    for bd, base in arquivos.items():
        if not isinstance(base, dict):
            continue
        nome = sigla_de_bd.get(bd, base.get("base") or bd)
        for e in base.get("execucoes") or []:
            if not isinstance(e, dict):
                continue
            consultas.append(_consulta(None, bd, nome, e))
    return consultas


def consultas_todas(b, dado):
    """Todas as execuções do registro, com a base canonicalizada e sem resolver a
    exportação. A versão ativa é calculada a partir daqui."""
    return _consultas_de(dado.get("bases") or {}, b.sigla_de_bd)


def versao_ativa(consultas):
    """(ativas, vencidas, expurgadas, sem_ativa) por par `(base, expressao)`.

    A versão ativa é o grupo de execuções do par com o maior `data_hora`, empates
    incluídos; as anteriores ficam `vencidas`. A execução `expurgada` não concorre. Se o
    grupo de maior `data_hora` tiver status inválido, o par fica sem versão ativa — a
    anterior não é reativada —, e o par e as execuções do grupo voltam
    em `sem_ativa`."""
    grupos, expurgadas = {}, []
    for c in consultas:
        if c.get("estado") == EXPURGADA:
            expurgadas.append(c)
            continue
        grupos.setdefault((c.get("base"), c.get("expressao")), []).append(c)
    ativas, vencidas, sem_ativa = [], [], {}
    for par, grupo in grupos.items():
        maior = max(instante(c) for c in grupo)
        do_grupo = [c for c in grupo if instante(c) == maior]
        anteriores = [c for c in grupo if instante(c) != maior]
        invalidas = [c for c in do_grupo if c.get("status") not in STATUS_VALIDOS]
        if invalidas:
            sem_ativa[par] = invalidas
            vencidas.extend(anteriores)
        else:
            ativas.extend(do_grupo)
            vencidas.extend(anteriores)
    return ativas, vencidas, expurgadas, sem_ativa


def exige_ativa(sem_ativa):
    """DADOS quando algum par tem a execução mais recente com status inválido."""
    if not sem_ativa:
        return
    par, execucoes = next(iter(sem_ativa.items()))
    nomes = ", ".join(f"{c['execucao']} (status {c.get('status')!r})"
                      for c in execucoes)
    raise DadosInvalidos(
        f"{par[0]} {par[1]}: a execução mais recente tem status inválido ({nomes}) — o "
        f"par fica sem versão ativa e nenhuma execução anterior é reativada. Corrija o "
        f"status no registro das execuções e reimporte ou justifique a divergência.")


def consultas_do_registro(b, dado):
    """A versão ativa de cada par, com a exportação resolvida no cache.

    O cálculo é do registro e não do campo `estado`. A leitura de um par sem versão
    ativa reprova com DADOS."""
    todas = consultas_todas(b, dado)
    ativas, _, _, sem_ativa = versao_ativa(todas)
    exige_ativa(sem_ativa)
    ativas_ids = {id(c) for c in ativas}
    ativas = [c for c in todas if id(c) in ativas_ids]
    for c in ativas:
        c["exportacao"] = exportacao(b.config, c)
    return ativas


def _estados_do_par(entradas, bd, nome, expressao):
    """(ativas, vencidas) do par, com o `estado` gravado nas entradas: o grupo de maior
    `data_hora` fica `ativa`, as anteriores `vencido`; a `expurgada` não muda e não disputa.
    Núcleo único de `recalcula_par` e de `Registro.recalcula`."""
    por_execucao = {f"{bd}/{e.get('id') or '?'}": e for e in entradas}
    consultas = [_consulta(None, bd, nome, e) for e in entradas]
    ativas, vencidas, _, _ = versao_ativa(consultas)
    for c in ativas:
        por_execucao[c["execucao"]]["estado"] = ATIVA
    for c in vencidas:
        por_execucao[c["execucao"]]["estado"] = VENCIDO
    return ([por_execucao[c["execucao"]] for c in ativas],
            [por_execucao[c["execucao"]] for c in vencidas])


def recalcula_par(dado, bd, expressao):
    """Grava o `estado` de um par no próprio registro e devolve `(ativas, vencidas)`.

    O grupo de maior `data_hora` fica `ativa`; as anteriores, `vencido`; a `expurgada` não
    muda e não disputa. O par sem versão ativa (maior grupo com status inválido) não tem
    estado gravado, porque não há versão a materializar."""
    base = (dado.get("bases") or {}).get(bd)
    if not isinstance(base, dict):
        return [], []
    nome = base.get("base") or bd
    entradas = [e for e in base.get("execucoes") or []
                if isinstance(e, dict) and e.get("expressao") == expressao]
    return _estados_do_par(entradas, bd, nome, expressao)


def caminho_do_registro(config, sigla):
    """O `execucoes.toml` da pasta da base `sigla`, absoluto. O único ponto que monta esse
    caminho."""
    return config.raiz / config.arquivo_da_base(sigla, "execucoes")


def registros_por_base(b):
    """[(bd, sigla, caminho)] das bases do protocolo."""
    return [(x["id"], x["sigla"], caminho_do_registro(b.config, x["sigla"]))
            for x in b.d["bases"]]


def existe_registro(b):
    """Alguma base do protocolo tem `execucoes.toml` (no `Contexto`: o da cópia em memória
    ou o do disco). Arquivo ilegível conta como existente: a leitura o reprova."""
    arquivos, erros = arquivos_das_bases(b.ctx, b.d["bases"])
    return bool(erros) or any(v is not None for v in arquivos.values())


def le_texto(texto, caminho):
    """(dado, erro): o registro lido do texto, ou já lido (dict); erro None quando legível. O
    erro é a mensagem do leitor TOML, com o caminho relativo."""
    if not isinstance(texto, str):
        return texto, None
    try:
        return A.le_toml(texto), None
    except A.TOMLDecodeError as e:
        return None, f"{relativo(caminho)} ilegível: {e}"


def arquivos_das_bases(ctx, bases):
    """({BDn: dado lido do `execucoes.toml` da base ou None}, {BDn: erro de leitura}).

    A leitura é a do `Contexto` (`fonte_bruta`): o texto da cópia em memória, ou o do disco.
    A base sem arquivo entra com None e não reprova: o arquivo nasce na primeira execução
    importada. O erro é a mensagem do leitor TOML, com o caminho relativo."""
    arquivos, erros = {}, {}
    for x in bases:
        bruta = ctx.fonte_bruta(x["sigla"], ctx.config.fonte(x["sigla"]))
        conteudo = ((bruta or {}).get("arquivos") or {}).get("execucoes")
        if conteudo is None:
            arquivos[x["id"]] = None
            continue
        lido, erro = le_texto(conteudo, caminho_do_registro(ctx.config, x["sigla"]))
        arquivos[x["id"]] = None if erro else lido
        if erro:
            erros[x["id"]] = erro
    return arquivos, erros


class Registro:
    """O registro das execuções, construído da leitura tolerante dos `execucoes.toml`.

    A interface não expõe o dict: `existe`, `consultas()`, `entrada(sigla, id)` e
    `por_identificador(sigla, identificador)` leem; `registra(sigla, campos)`,
    `marca(sigla, id, estado)`, `acrescenta_duplicata(sigla, id, item, mantido)` e
    `recalcula(sigla, expressao)` mudam e marcam a base como alterada; `salva()` grava por
    `ctx.grava` só as bases alteradas, com a troca por bloco de `grava_toml`."""

    def __init__(self, ctx, bases, arquivos, erros=None, busca=None):
        self.ctx = ctx
        self.bases = bases
        # A `Busca` que criou este registro, quando houver: a `Leitura` precisa dela para a
        # composição da base e para a leitura das exportações. `Registro.le` chamado fora da
        # busca (dados, avaliação) a deixa ausente; a `Leitura` constrói uma sem Zotero.
        self.busca = busca
        # {BDn: dado lido do `execucoes.toml` da base, ou None}; a base sem arquivo nasce
        # com a primeira execução importada. O dado é o dict cru do TOML, sem a sigla (ela
        # vem da pasta): `{"execucoes": [...]}`.
        self.arquivos = arquivos
        # {BDn: mensagem de leitura}: base ilegível conta como existente (`existe`), porque
        # a leitura a reprova.
        self.erros = dict(erros or {})
        self.sigla_de_bd = {b["id"]: b["sigla"] for b in bases}
        self.bd_de = {b["sigla"]: b["id"] for b in bases}
        self._alteradas = set()                      # siglas com mudança ainda não gravada

    @classmethod
    def le(cls, ctx, bases, busca=None):
        """A leitura tolerante: `(Registro, {BDn: erro})`, sem levantar exceção. O erro é a
        mensagem do leitor TOML, com o caminho relativo. `busca` é a `Busca` que lê o
        registro, quando houver: a `Leitura` a usa para a composição e as exportações."""
        arquivos, erros = arquivos_das_bases(ctx, bases)
        return cls(ctx, bases, arquivos, erros, busca=busca), erros

    @property
    def existe(self):
        """Alguma base do protocolo tem `execucoes.toml` (na cópia em memória ou no disco),
        ou alguma leitura falhou: a leitura a reprova."""
        return bool(self.erros) or any(v is not None for v in self.arquivos.values())

    def consultas(self):
        """Todas as execuções do registro — o que `consultas_todas` dá — com a base
        canonicalizada e sem resolver a exportação."""
        return _consultas_de(self.arquivos, self.sigla_de_bd)

    def _base(self, sigla, criar=False):
        """O dado da base `sigla` (dict com `execucoes`); None se a base não existe no
        protocolo ou não tem arquivo. Com `criar`, a base sem arquivo entra no registro com
        a lista vazia, como a primeira execução importada."""
        bd = self.bd_de.get(sigla)
        if bd is None:
            return None
        base = self.arquivos.get(bd)
        if criar and not isinstance(base, dict):
            base = self.arquivos[bd] = {"execucoes": []}
        return base if isinstance(base, dict) else None

    def entrada(self, sigla, id):
        """A entrada `id` da base `sigla`; None se a base ou a entrada não existem."""
        base = self._base(sigla)
        if base is None:
            return None
        return next((e for e in base.get("execucoes") or []
                     if isinstance(e, dict) and e.get("id") == id), None)

    def por_identificador(self, sigla, identificador):
        """A entrada da base `sigla` com o `identificador`; None se não há."""
        base = self._base(sigla)
        if base is None:
            return None
        return next((e for e in base.get("execucoes") or []
                     if isinstance(e, dict) and e.get("identificador") == identificador),
                    None)

    def registra(self, sigla, campos):
        """Acrescenta a entrada `campos` à base, com o próximo `EXn` livre alocado, e
        devolve a entrada nova. Marca a base como alterada."""
        base = self._base(sigla, criar=True)
        ocupados = {e.get("id") for e in base.get("execucoes") or []
                    if isinstance(e, dict)}
        n = 1
        while f"EX{n}" in ocupados:
            n += 1
        entrada = dict(campos)
        entrada["id"] = f"EX{n}"
        base.setdefault("execucoes", []).append(entrada)
        self._alteradas.add(sigla)
        return entrada

    def marca(self, sigla, id, estado):
        """Grava o `estado` na entrada `id` da base e marca a base como alterada."""
        e = self.entrada(sigla, id)
        if e is None:
            raise DadosInvalidos(f"{sigla}/{id}: entrada inexistente no registro das "
                                 f"execuções")
        e["estado"] = estado
        self._alteradas.add(sigla)
        return e

    def acrescenta_duplicata(self, sigla, id, item, mantido):
        """Registra o movimento de uma duplicata na entrada `id` e marca a base como
        alterada: `item` entra em `duplicatas` com o mantido, e `duplicatas_removidas`
        acompanha a lista."""
        e = self.entrada(sigla, id)
        if e is None:
            raise DadosInvalidos(f"{sigla}/{id}: entrada inexistente no registro das "
                                 f"execuções")
        e.setdefault("duplicatas", []).append({"item": item, "mantido": mantido})
        e["duplicatas_removidas"] = len(e["duplicatas"])
        self._alteradas.add(sigla)
        return e

    def recalcula(self, sigla, expressao):
        """Grava o `estado` do par `expressao` da base, como `recalcula_par`, e devolve
        `(ativas, vencidas)`. Marca a base como alterada."""
        bd = self.bd_de.get(sigla)
        base = self.arquivos.get(bd) if bd is not None else None
        if not isinstance(base, dict):
            return [], []
        entradas = [e for e in base.get("execucoes") or []
                    if isinstance(e, dict) and e.get("expressao") == expressao]
        ativas, vencidas = _estados_do_par(entradas, bd, self.sigla_de_bd.get(bd, bd),
                                           expressao)
        self._alteradas.add(sigla)
        return ativas, vencidas

    def salva(self):
        """Grava as bases alteradas — só elas — por `ctx.grava(("fonte", sigla,
        "execucoes"), texto)`, com o texto de `grava_toml` (a troca por bloco de hoje,
        conferida contra o lido). A base sem alteração fica byte a byte; as gravadas saem
        do conjunto, e uma gravação recusada no meio deixa as demais por gravar."""
        for sigla in sorted(self._alteradas):
            base = self._base(sigla)
            if not isinstance(base, dict):
                continue
            execucoes = base.get("execucoes") or []
            self.ctx.grava(("fonte", sigla, "execucoes"),
                           grava_toml(self.ctx, sigla, execucoes))
        self._alteradas.clear()

    def _busca(self):
        """A `Busca` deste registro; fora da busca, uma que não acessa o Zotero."""
        if self.busca is None:
            from . import Busca                                        # noqa: PLC0415
            self.busca = Busca(self.ctx, com_zotero=False)
        return self.busca

    def leitura(self, sigla, expressao):
        """A `Leitura` de uma expressão numa base, das últimas informações disponíveis.

        Seleciona a versão ativa do par (as consultas da mesma execução particionada) e
        deixa as anteriores em `fora`; confere os três elos sem levantar por defasagem."""
        b = self._busca()
        todas = self.consultas()
        ativas, vencidas, _, sem_ativa = versao_ativa(todas)
        exige_ativa(sem_ativa)
        alvo = [c for c in ativas
                if c.get("base") == sigla and c.get("expressao") == expressao]
        fora = [(c, MOTIVO_ANTERIOR) for c in vencidas
                if c.get("base") == sigla and c.get("expressao") == expressao]
        return self._leitura(b, alvo, fora, {sigla})

    def corpus(self):
        """A `Leitura` do corpus: só a expressão executada, com as de fora e o motivo."""
        b = self._busca()
        todas = self.consultas()
        ativas, _, _, sem_ativa = versao_ativa(todas)
        exige_ativa(sem_ativa)
        lidas, fora = selecao_do_corpus(b, ativas)
        return self._leitura(b, lidas, fora, {x["sigla"] for x in self.bases})

    def _leitura(self, b, execucoes, fora, siglas):
        """A `Leitura` com os três elos conferidos, sem levantar por defasagem.

        Os elos: a STR do protocolo contra o quadro (toda base), o procedimento gravado de
        `siglas` contra a geração e o texto de cada execução selecionada contra o vigente na
        fonte da base. A exportação ausente no cache também é defasagem registrada, com o que
        houver; a baixa é passo explícito do pesquisador."""
        defasagens_elo = _elos_da_geracao(b.ctx, b.d, siglas)
        defasagens_elo += elos_das_execucoes(b, execucoes)
        return Leitura(b, execucoes, fora, defasagens_elo)


# ------------------------------------------------------------------ leitura e defasagem
ELO_STR = "STR"
ELO_PROCEDIMENTO = "procedimento"
ELO_EXECUCAO = "execução"

# O relato das defasagens é desligável para o autoteste provar que os casos de relato falham
# quando ele é retirado da `Leitura`.
RELATA_DEFASAGENS = True


def _elo(elo, base, motivo, correcao="", expressao=None, execucao=None):
    """Um elo defasado: o nome do elo, a base (quando há), o motivo e o comando corretor.

    Nos elos de execução, `expressao` e `execucao` acompanham o motivo, para o consumidor
    reconstruir a marca de defasagem sem interpretar o texto."""
    return {"elo": elo, "base": base, "motivo": motivo, "correcao": correcao,
            "expressao": expressao, "execucao": execucao}


def _elos_da_geracao(ctx, d, siglas):
    """Os elos da STR (toda base) e do procedimento (as `siglas`), sem levantar.

    O elo do procedimento não se avalia quando o protocolo foi lido sem a coleção de
    sementes (`com_zotero=False`, a leitura de `corpus contar`): a geração do procedimento
    inclui a tabela de sementes, cujos dados bibliográficos vêm do Zotero, e o comando não
    os lê. O elo do texto de cada execução continua sendo conferido."""
    from ..geracao import problemas_str                            # noqa: PLC0415
    from ..adaptadores import problemas_igualdade                  # noqa: PLC0415
    elos = [_elo(ELO_STR, None, texto) for texto in problemas_str(d)]
    if d.get("zotero") is None:
        return elos
    alvo = {str(s) for s in siglas}
    elos += [_elo(ELO_PROCEDIMENTO, sigla, texto)
             for sigla, texto in problemas_igualdade(ctx, d) if sigla in alvo]
    return elos


def elos_das_execucoes(b, consultas):
    """Os elos de execução das consultas dadas: texto fora do vigente e exportação ausente.

    É a conferência do elo de execução, compartilhada pela `Leitura` e pela marca `defasado`
    do relatório; não levanta por defasagem. Resolve o caminho da exportação no cache e o
    deixa em cada consulta. A consulta sem `identificador` nem `exportacao` (o ensaio
    sintético do autoteste) não tem cache a conferir."""
    elos = []
    for sigla, expr, execucao, motivo in defasagens(b, consultas):
        elos.append(_elo(ELO_EXECUCAO, sigla, motivo,
                         f"reexecutar e importar com {CMD_IMPORTAR}",
                         expressao=expr, execucao=execucao))
    for c in consultas:
        if "exportacao" in c:
            caminho = c["exportacao"]
        elif not c.get("identificador"):
            continue
        else:
            try:
                caminho = exportacao(b.config, c)
            except DadosInvalidos as e:
                caminho = None
                c["exportacao"] = None
                elos.append(_elo(ELO_EXECUCAO, c.get("base"), str(e),
                                 f"importar com {CMD_IMPORTAR}",
                                 expressao=c.get("expressao"),
                                 execucao=c.get("execucao")))
            else:
                c["exportacao"] = caminho
        if caminho is not None and not vazia(c) and not pathlib.Path(caminho).exists():
            elos.append(_elo(ELO_EXECUCAO, c.get("base"),
                             f"exportação {relativo(caminho)} ausente no cache",
                             OBTER_DO_ZOTERO, expressao=c.get("expressao"),
                             execucao=c.get("execucao")))
    return elos


def defasagens_da_leitura(leitura):
    """[(base, expressão, motivo)] dos elos de execução da `Leitura`, para a marca `defasado`.

    Só a execução marca o indicador (texto diferente do vigente, sem texto ou exportação
    ausente no cache). O motivo indeterminável continua fora, como antes."""
    achados, vistos = [], set()
    for d in leitura.defasagens:
        if d["elo"] != ELO_EXECUCAO or d["motivo"] == "texto vigente indeterminável":
            continue
        item = (d["base"], d.get("expressao"), d["motivo"])
        if item not in vistos:
            vistos.add(item)
            achados.append(item)
    return achados


class Leitura:
    """As últimas informações disponíveis de uma expressão (ou do corpus), com os três elos
    da cadeia conferidos e as defasagens registradas. Nunca levanta por defasagem.

    `execucoes` são as consultas selecionadas; `fora`, as deixadas de fora com o motivo;
    `defasagens`, os elos defasados (`elo`, `base`, `motivo` e `correcao`). `registros()` lê
    as exportações disponíveis no cache local; `identificados(saida)` lê, identifica e relata
    as defasagens; `relata(saida)` só relata."""

    def __init__(self, b, execucoes, fora, defasagens):
        self.b = b
        self.execucoes = list(execucoes)
        self.fora = list(fora)
        self.defasagens = list(defasagens)

    def _disponivel(self, c):
        return vazia(c) or (c.get("exportacao") is not None
                            and c["exportacao"].exists())

    def registros(self, memo=None, retirados=None, saida=print):
        """Os registros das exportações disponíveis no cache local; a ausência de uma
        exportação é defasagem registrada, não DADOS."""
        lidas = [c for c in self.execucoes if self._disponivel(c)]
        if not lidas:
            return []
        return coleta(self.b, lidas, saida=saida, retirados=retirados, memo=memo)

    def identificados(self, saida=print):
        """Os registros identificados, com o relato das defasagens por onde a saída vai."""
        self.relata(saida)
        return identifica(self.registros(), saida)

    def relata(self, saida=print):
        """Imprime cada elo defasado com o motivo e o comando que o corrige."""
        relata_defasagens(self.defasagens, saida)


def relata_defasagens(defasagens, saida=print):
    """O relato das defasagens: cada elo com a base, o motivo e o comando que o corrige.

    É o relato único de toda leitura: os comandos que reúnem várias `Leitura` (por base e na
    união) o chamam uma vez, sobre a união sem repetição."""
    if not RELATA_DEFASAGENS or not defasagens:
        return
    saida("Defasagem da cadeia (o comando prossegue com as últimas informações "
          "disponíveis):")
    for d in defasagens:
        onde = f" {d['base']}" if d.get("base") else ""
        alvo = (f"{d['expressao']} {d['execucao']}: "
                if d.get("expressao") else "")
        linha = f"  - {d['elo']}{onde}: {alvo}{d['motivo']}"
        if d.get("correcao"):
            linha += f"; {d['correcao']}"
        saida(linha)


def une_defasagens(leituras):
    """As defasagens de várias `Leitura`, sem repetição e na ordem em que aparecem."""
    vistos, uniao = set(), []
    for leitura in leituras:
        for d in leitura.defasagens:
            chave = (d["elo"], d.get("base"), d.get("expressao"), d.get("execucao"),
                     d["motivo"], d.get("correcao"))
            if chave not in vistos:
                vistos.add(chave)
                uniao.append(d)
    return uniao


def relata_corpus(leitura, saida=print):
    """Relata as execuções lidas e as deixadas de fora do corpus, e as defasagens; DADOS só
    quando nenhuma execução da executada está registrada (a ausência de exportação é
    defasagem registrada, com o que houver)."""
    b = leitura.b
    saida(f"Execuções lidas (expressão executada, {b.executada}):")
    for c in leitura.execucoes:
        saida(f"  {c['execucao']}  {c['base']} {c['expressao']}")
    if leitura.fora:
        saida("Execuções registradas deixadas de fora do corpus:")
        for c, motivo in leitura.fora:
            saida(f"  {c['execucao']}  {c['base']} {c['expressao']} — {motivo}")
    leitura.relata(saida)
    if not leitura.execucoes:
        raise DadosInvalidos(
            f"nenhuma execução de {b.executada} (a executada) registrada em "
            f"`{nome_do_arquivo('execucoes')}` das pastas das bases: o corpus é só a "
            f"executada.\n  {CMD_IMPORTAR} --base <base> --expressao {b.executada} --arquivo "
            f"<arquivo> --retorno <n> --data-hora <data-hora>")
    return leitura.execucoes


def _le_registro(b):
    """O registro das execuções em memória, ou DadosInvalidos quando nenhuma base tem arquivo.

    A base sem arquivo não entra; arquivo ilegível ou sem a lista `execucoes` é
    DadosInvalidos. A forma devolvida é a agregada que `consultas_do_registro` e
    `consultas_todas` leem; a interface pública é o `Registro`."""
    arquivos, erros = arquivos_das_bases(b.ctx, b.d["bases"])
    if erros:
        raise DadosInvalidos(next(iter(erros.values())))
    dado = {"bases": {}}
    for x in b.d["bases"]:
        lido = arquivos.get(x["id"])
        if lido is None:
            continue
        onde = relativo(caminho_do_registro(b.config, x["sigla"]))
        if not isinstance(lido, dict):
            raise DadosInvalidos(f"{onde}: o registro não é um objeto TOML")
        if not isinstance(lido.get("execucoes"), list):
            raise DadosInvalidos(f"{onde}: sem a lista `execucoes`")
        dado["bases"][x["id"]] = {"base": x["sigla"], "execucoes": lido["execucoes"]}
    if not dado["bases"]:
        pastas = ", ".join(b.config.relativo(b.config.raiz / b.config.busca(x["sigla"]))
                           for x in b.d["bases"])
        raise DadosInvalidos(
            f"nenhum {nome_do_arquivo('execucoes')} nas pastas das bases ({pastas}): registre "
            f"cada execução com  {CMD_IMPORTAR}  antes de derivar")
    return dado


def _descreve_registro(b):
    """As pastas das bases, para a mensagem de um registro vazio."""
    return ", ".join(b.config.relativo(b.config.raiz / b.config.busca(x["sigla"]))
                     for x in b.d["bases"])


def carrega_consultas(b, exigir=True):
    dado = _le_registro(b)
    validas = [c for c in consultas_do_registro(b, dado) if c.get("status") in STATUS_VALIDOS]
    if exigir and not validas:
        raise DadosInvalidos(
            f"nenhuma execução com exportação registrada em `{nome_do_arquivo('execucoes')}` "
            f"das pastas das bases ({_descreve_registro(b)}).\n"
            f"  Registre a execução primeiro:\n"
            f"  {CMD_IMPORTAR} --base <base> --expressao <expressao> --arquivo <arquivo> "
            f"--retorno <n> --data-hora <data-hora>")
    return dado, validas


def problemas_defasagem(ctx, d, sigla, ligada=True):
    """[texto] das divergências entre a execução e a geração, pelas conferências que já
    existem: cada STR do protocolo contra a STR gerada do quadro e o procedimento gravado da
    base da execução contra a geração. A STR defasada bloqueia toda base; o procedimento
    defasado bloqueia só a sua. `ligada=False` desliga a guarda (para o autoteste provar que
    o caso falharia sem ela)."""
    if not ligada:
        return []
    from ..geracao import problemas_str                            # noqa: PLC0415
    from ..adaptadores import problemas_igualdade                 # noqa: PLC0415
    return list(problemas_str(d)) + [texto for s, texto in problemas_igualdade(ctx, d)
                                     if s == sigla]


def _textos_vigentes(b, cache, sigla, expr):
    """Textos vigentes da expressão na fonte da base, normalizados; None quando não se
    determinam (composição da base ou expressão inexistente). Nomeada para o autoteste
    desligar o tratamento da partição e provar que o caso falharia."""
    if sigla not in cache:
        try:
            cache[sigla] = AD.da_base(b.ctx, b.d, sigla).composicao
        except Exception:                                           # noqa: BLE001
            cache[sigla] = None
    comp = cache[sigla]
    if comp is None:
        return None
    try:
        consultas = comp.expressoes[expr]["consultas"]
    except (KeyError, TypeError):
        return None
    textos = {" ".join(str(c.get("texto") or "").split()) for c in consultas}
    textos.discard("")
    return textos or None


def defasagens(b, consultas):
    """[(base, expressão, execução, motivo)] das execuções cujo texto não é o vigente.

    O texto vigente é o de qualquer consulta da expressão na fonte da base, o que cobre a
    expressão particionada. A execução só se compara ao limiar quando o texto submetido é
    esse; sem texto registrado ou sem texto vigente conferível, a igualdade não se confere.
    """
    cache, achados = {}, []
    for c in consultas or []:
        sigla, expr = c.get("base"), c.get("expressao")
        if not sigla or not expr:
            continue
        vigentes = _textos_vigentes(b, cache, sigla, expr)
        if vigentes is None:
            motivo = "texto vigente indeterminável"
        else:
            registrado = " ".join(str(c.get("texto") or "").split())
            if not registrado:
                motivo = "sem texto registrado"
            elif registrado not in vigentes:
                motivo = "texto diferente do vigente"
            else:
                continue
        achados.append((sigla, expr, str(c.get("execucao") or c.get("id") or ""), motivo))
    return achados


def _espacos(texto):
    return " ".join(str(texto or "").split())


def execucoes_da_expressao(b, sigla, ident, validas):
    """Consultas registradas e válidas de `ident` na base."""
    return [c for c in validas if c.get("base") == sigla and c.get("expressao") == ident]


def motivo_sem_leitura(b, sigla, nivel, validas):
    """Por que a execução registrada do nível não se lê, ou None.

    Lê-se só a execução cujo texto registrado é o texto vigente da expressão: com as strings
    alteradas depois da execução, ler a exportação misturaria dois vocabulários entre os
    níveis. Execução sem texto registrado também não se lê: a igualdade não se confere."""
    if nivel["expressao"] is None:
        return None
    for c in execucoes_da_expressao(b, sigla, nivel["expressao"], validas):
        if not _espacos(c.get("texto")):
            return f"{c['execucao']} sem texto registrado: a igualdade ao vigente não se confere"
        if _espacos(c["texto"]) != _espacos(nivel["texto_expressao"]):
            return (f"{c['execucao']} registrada com texto diferente do vigente; as strings "
                    f"mudaram depois da execução")
    return None


def exige_vigentes(b, sigla, expressoes, validas):
    """Reprova a leitura de execução cujo texto registrado não é o vigente da expressão.

    A defasagem é a mesma do relatório (`defasagens`): texto diferente do vigente, sem texto
    registrado ou texto vigente indeterminável. Uma linha por execução (base, expressão,
    execução, identificador, motivo), seguida da ação que a corrige: reexecutar pelo
    procedimento vigente e importar. Sem texto vigente, a igualdade não se confere.
    """
    alvo = {str(e) for e in expressoes}
    consultas = [c for c in validas
                 if c.get("base") == sigla and c.get("expressao") in alvo]
    achados = defasagens(b, consultas)
    if not achados:
        return
    identificador_de = {str(c.get("execucao") or c.get("id") or ""):
                         c.get("identificador", "") for c in consultas}
    linhas = [f"execução defasada — o texto registrado não é o vigente da expressão na "
              f"base {sigla}:"]
    linhas += [f"  - {s} {e} {x} ({identificador_de.get(x, '')}): {m}"
               for s, e, x, m in achados]
    linhas.append(f"Reexecute pelo procedimento vigente ({b.config.procedimento(sigla)}) e "
                  f"importe: {CMD_IMPORTAR} --base {sigla} --expressao <expressão> --arquivo <arquivo> "
                  f"--retorno <n> --data-hora <data-hora>")
    raise Reprovado("\n".join(linhas))


MOTIVO_CONTROLE = PAPEL_CONTROLE
MOTIVO_CONFERENCIA = "execução direta de conferência"


def selecao_do_corpus(b, validas):
    """(lidas, deixadas de fora): o corpus é só a expressão executada.

    A expressão de controle fica fora do corpus pelo protocolo, e as execuções diretas das expressões de
    conferência são subconjuntos da executada: lidas, inflariam as contagens brutas e a
    coluna `duplicata_de` sem acrescentar registro. Cada deixada de fora leva o motivo."""
    lidas, fora = [], []
    for c in validas:
        if c.get("expressao") == b.executada:
            lidas.append(c)
        else:
            motivo = MOTIVO_CONTROLE if c.get("expressao") == b.controle else MOTIVO_CONFERENCIA
            fora.append((c, motivo))
    return lidas, fora


def consultas_do_corpus(b):
    """As consultas da executada, com o relato das lidas e das deixadas de fora; DADOS se
    nenhuma execução da executada está registrada. O relato é o de `relata_corpus`; a
    `Leitura` daqui ainda não confere os elos (o corpus pela `Leitura` vem no bloco dos
    comandos do corpus)."""
    _, validas = carrega_consultas(b)
    lidas, fora = selecao_do_corpus(b, validas)
    return relata_corpus(Leitura(b, lidas, fora, []), print)


MOTIVO_ANTERIOR = "anterior à execução mais recente"


def instante(c):
    """A data e hora da execução como instante; a sem fuso recebe o fuso local, como
    `buscas importar` grava. Vazia ou ilegível é DADOS, nomeando a execução: ordenar por
    texto ou supor a ordem esconderia uma execução trocada."""
    texto = str(c.get("data_hora") or "").strip()
    try:
        quando = datetime.datetime.fromisoformat(texto) if texto else None
    except ValueError:
        quando = None
    if quando is None:
        raise DadosInvalidos(
            f"execução {c.get('execucao') or c.get('id') or '?'} ({c.get('base')} "
            f"{c.get('expressao')}): data e hora ilegível ({texto!r}) — sem ela não se sabe "
            f"qual é a execução mais recente. Corrija `data_hora` no registro das execuções.")
    return quando if quando.tzinfo else quando.astimezone()


def mais_recentes(validas, expressao):
    """(lidas, deixadas de fora) da `expressao`: por base, só as execuções de maior instante,
    que são as partes de uma mesma execução. As anteriores vão para as deixadas de fora com o
    motivo; a ordem do registro se mantém."""
    das = [(c, instante(c)) for c in validas if c.get("expressao") == expressao]
    maior = {}
    for c, quando in das:
        if c.get("base") not in maior or quando > maior[c.get("base")]:
            maior[c.get("base")] = quando
    lidas = [c for c, quando in das if quando == maior[c.get("base")]]
    fora = [(c, MOTIVO_ANTERIOR) for c, quando in das if quando != maior[c.get("base")]]
    return lidas, fora


def coleta(b, consultas, saida=print, retirados=None, memo=None):
    """Lê as exportações registradas e reconfere a contagem de cada uma.

    Na base que declara o recorte local, o registro fora da janela do protocolo sai da
    leitura depois de conferida a contagem do arquivo inteiro. `retirados`, quando dado,
    recebe esses registros (marcados com `recorte = "local"`). Com `b.conferir`, a cópia de
    cada consulta é conferida com o Zotero antes da leitura (ponto único). A leitura usa o
    memo do cálculo (caminho, tamanho e mtime do arquivo)."""
    memo = b.memo if memo is None else memo
    if getattr(b, "conferir", False):
        from .copias import confere_execucoes                       # noqa: PLC0415
        confere_execucoes(b, consultas, force=getattr(b, "force", False))
    tudo = []
    for c in consultas:
        caminho = c["exportacao"]
        regs = registros_da_consulta(c, memo=memo)
        if len(regs) != int(c.get("registros_lidos", -1)):
            raise DadosInvalidos(
                f"consulta {c.get('id')}: o arquivo tem {len(regs)} registros e o registro "
                f"diz {c.get('registros_lidos')}. Arquivo trocado ou reexportado: "
                f"reimporte antes de derivar.")
        for r in regs:
            r["base"] = c.get("base", "?")
            r["arquivo_origem"] = caminho.name
            r["consulta"] = c.get("id", "")
        mantidos, fora = recorta_local(b, c.get("base", "?"), regs)
        if retirados is not None:
            retirados.extend(fora)
        saida(f"  {c.get('id')}: {len(regs)} registros")
        tudo += mantidos
    return tudo


def chave_dedup(reg):
    d = (reg.get("doi") or "").strip().lower()
    return "doi:" + d if d else "ti:" + normaliza(reg.get("titulo"))[:120]


def registros_da_expressao(b, base, ident, validas):
    """Registros distintos (por chave de deduplicação) de uma expressão, numa base, com o
    recorte local da base aplicado à leitura."""
    consultas = [c for c in validas if c.get("base") == base and c.get("expressao") == ident]
    if not consultas:
        return None
    chaves, registros = set(), []
    for r in coleta(b, consultas):
        k = chave_dedup(r)
        if k not in chaves:
            chaves.add(k)
            registros.append(r)
    return registros


# Hexadecimais do SHA-256 que formam o identificador da execução (48 bits).
TAMANHO_IDENTIFICADOR = 12


def identificador_execucao(sigla, expressao, data_hora, registros, texto=None):
    """O identificador de uma execução, calculado: os primeiros hexadecimais do SHA-256
    da sigla da base, do identificador da expressão, da data e hora da execução e da lista
    ordenada das chaves de deduplicação dos registros, com as repetições. Indiferente à ordem
    dos registros; diferente com um registro a mais ou com outra data e hora.

    Na execução de retorno zero não há chaves: o texto submetido entra no lugar da lista, para
    duas consultas vazias da mesma expressão, na mesma base e na mesma data e hora, com textos
    diferentes, receberem identificadores distintos. Com registros, `texto` não é lido e o
    cálculo é o de sempre."""
    chaves = (sorted(chave_dedup(r) for r in registros) if registros
              else str(texto or ""))
    objeto = json.dumps([sigla, expressao, data_hora, chaves],
                        ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(objeto.encode("utf-8")).hexdigest()[:TAMANHO_IDENTIFICADOR]


def identifica(regs, saida=print):
    """Dá identificador a cada registro e marca a duplicata, sem apagar nada."""
    for i, r in enumerate(regs, 1):
        r["registro"] = f"R{i:05d}"
        r["duplicata_de"] = ""
    vistos = {}
    for r in regs:
        k = chave_dedup(r)
        if k in vistos:
            r["duplicata_de"] = vistos[k]
        else:
            vistos[k] = r["registro"]
    dup = sum(1 for r in regs if r["duplicata_de"])
    if dup:
        saida(f"\nDeduplicação: {dup} registro(s) repetido(s) no mesmo DOI ou título, "
              f"marcados em `duplicata_de`. Nenhum foi apagado.")
    return regs


def exige_registros(regs):
    if not regs:
        raise DadosInvalidos("Nenhum registro lido.")
    return regs


def ano_de(reg):
    """Ano publicado como inteiro; 0 quando não há ano legível no registro."""
    m = re.search(r"(19|20)\d{2}", reg.get("ano") or "")
    return int(m.group(0)) if m else 0


def recorta_local(b, sigla, regs):
    """(mantidos, retirados) do recorte local da base, pelo ano do registro exportado.

    Só age na base que declara o critério de intervalo com `destino = "local"`; nas demais,
    devolve os registros como vieram. Registro sem ano legível é mantido e marcado, como na
    regra geral."""
    if sigla not in b.bases_recorte_local:
        return regs, []
    mantidos, retirados = [], []
    for r in regs:
        a = ano_de(r)
        if a == 0:
            r["recorte"] = "ano ausente"
            mantidos.append(r)
        elif b.ano_min <= a <= b.ano_max:
            mantidos.append(r)
        else:
            r["recorte"] = "local"
            retirados.append(r)
    return mantidos, retirados


def aplica_recorte(b, regs):
    """Aplica o recorte temporal e devolve (dentro, fora), com relatório."""
    dentro, fora, sem_ano = [], [], []
    for r in regs:
        a = ano_de(r)
        if a == 0:
            r["recorte"] = "ano ausente"
            sem_ano.append(r)
        elif b.ano_min <= a <= b.ano_max:
            r["recorte"] = "dentro"
            dentro.append(r)
        else:
            r["recorte"] = "fora"
            fora.append(r)
    print(f"\nRecorte temporal {b.ano_min}-{b.ano_max} (conferência):")
    print(f"  dentro ......... {len(dentro)}")
    print(f"  fora ........... {len(fora)}  (retirados)")
    print(f"  ano ausente .... {len(sem_ano)}  (MANTIDOS e marcados: decidir um a um "
          f"na 1ª filtragem)")
    if fora:
        bases = sorted({r.get("base", "?") for r in fora})
        print(f"  bases de origem dos retirados: {', '.join(bases)}")
        print("  O recorte é aplicado na busca em todas as bases — na consulta ou no filtro")
        print("  da página, como o procedimento de busca de cada base declara. Esta linha "
              "deveria ser zero:")
        print("  registro fora da janela")
        print("  indica divergência entre o declarado e o devolvido. Investigar antes de")
        print("  prosseguir, e não apenas registrar.")
    print("  Registrar os três números nas contagens da busca.")
    return dentro + sem_ano, fora


# ----------------------------------------------------------- gravação do TOML
def _com_literais(execucoes):
    """Cópia das execuções com o `texto` de cada uma marcado para string literal."""
    return [{k: (A.Literal(v) if k == "texto" and isinstance(v, str) else v)
             for k, v in e.items()} for e in execucoes]


def texto_do_registro(execucoes):
    """O registro de uma base como texto TOML, na raiz `[[execucoes]]`."""
    return A.documento({"execucoes": _com_literais(execucoes)})


def _fim_do_bloco(cabecalhos, i, texto):
    """Início do primeiro cabeçalho depois do `i`-ésimo que não é filho dele (ou o fim)."""
    caminho = cabecalhos[i][0]
    for outro, ini in cabecalhos[i + 1:]:
        if outro[:len(caminho)] != caminho:
            return ini
    return len(texto)


def _bloco(entrada):
    return A.tabela("execucoes", entrada, multipla=True)


def _linha_do_valor(texto, ini, fim):
    """(início, fim) da linha inteira do valor em [ini, fim), quebra incluída."""
    comeco = texto.rfind("\n", 0, ini) + 1
    termino = texto.find("\n", fim)
    return comeco, len(texto) if termino < 0 else termino + 1


def _chaves(execucoes):
    """Os `id` das entradas, se únicos e presentes em todas; senão, None."""
    ids = [e.get("id") if isinstance(e, dict) else None for e in execucoes]
    return ids if None not in ids and len(set(ids)) == len(ids) else None


def _por_bloco(antigo, novo):
    """O texto antigo com só os trechos que mudaram trocados: bloco de entrada alterada,
    entrada retirada e entradas novas ao fim do arquivo. None se a mudança reordena entradas
    já gravadas (nenhum comando faz isso): aí se grava o documento inteiro."""
    velho = A.le_toml(antigo).get("execucoes") or []
    heads = A.cabecalhos(antigo)
    indices = {c: n for n, (c, _) in enumerate(heads)}
    valores = A.localiza(antigo)
    trocas = []                                  # (início, fim, texto novo)

    def bloco_de(caminho):
        n = indices[caminho]
        return heads[n][1], _fim_do_bloco(heads, n, antigo)

    ids_v, ids_n = _chaves(velho), _chaves(novo)
    if ids_v is None or ids_n is None:
        return None
    ficam = [i for i in ids_n if i in ids_v]
    if ficam != [i for i in ids_v if i in ids_n] or \
            ids_n[:len(ficam)] != ficam:     # reordenação, ou nova no meio
        return None
    pos_v = {i: k for k, i in enumerate(ids_v)}
    for i in ids_v:
        if i not in ids_n:
            trocas.append((*bloco_de(("execucoes", pos_v[i])), ""))
    for e in novo[:len(ficam)]:
        k = pos_v[e["id"]]
        if e != velho[k]:
            ini, fim = bloco_de(("execucoes", k))
            branco = "\n" if antigo[ini:fim].endswith("\n\n") else ""
            trocas.append((ini, fim, _bloco(e) + branco))
    acrescentar = [_bloco(e) for e in novo[len(ficam):]]
    if acrescentar:
        if velho:
            pos = bloco_de(("execucoes", len(velho) - 1))[1]
        else:
            # O arquivo sem entrada traz `execucoes = []`: a linha sai, e as tabelas entram
            # no fim do arquivo.
            if ("execucoes",) in valores:
                trocas.append((*_linha_do_valor(antigo, *valores[("execucoes",)]), ""))
            pos = len(antigo)
        trocas.append(_insercao(antigo, pos, acrescentar))
    texto = antigo
    # De trás para frente, para que a posição de um trecho não mude a dos anteriores; no
    # mesmo ponto, a inserção (fim == início) entra depois da troca que começa ali.
    for ini, fim, novo_texto in sorted(trocas, key=lambda x: (x[0], x[1]), reverse=True):
        texto = texto[:ini] + novo_texto + texto[fim:]
    return texto


def _insercao(texto, pos, blocos):
    """A inserção dos blocos em `pos`, separados por uma linha em branco do que vem antes e
    do que vem depois."""
    if pos >= len(texto):
        if not texto:
            return (pos, pos, "\n".join(blocos))
        return (pos, pos, ("\n" if texto.endswith("\n") else "\n\n") + "\n".join(blocos))
    return (pos, pos, "\n".join(blocos) + "\n")


def grava_toml(ctx, sigla, execucoes):
    """O texto do registro de uma base, para `ctx.grava(("fonte", sigla, "execucoes"),
    texto)` gravar: o texto atual vem da leitura do `ctx` (`fonte_bruta`), e a conferência
    da gravação compara o arquivo contra o lido. Arquivo existente: só os trechos que
    mudaram. A releitura do texto precisa devolver `execucoes`; senão, DadosInvalidos e nada
    é gravado."""
    nomes = caminho_do_registro(ctx.config, sigla)
    bruta = ctx.fonte_bruta(sigla, ctx.config.fonte(sigla))
    atual = None if bruta is None else (bruta["arquivos"] or {}).get("execucoes")
    novo = _com_literais(execucoes)
    esperado = {"execucoes": execucoes}
    texto = None
    if atual is not None:
        try:
            texto = _por_bloco(atual, novo)
        except (A.EdicaoImpossivel, A.TOMLDecodeError, KeyError):
            texto = None
        if texto is not None and not A.confere(texto, esperado):
            texto = None
    if texto is None:
        texto = A.documento({"execucoes": novo})
    if not A.confere(texto, esperado):
        raise DadosInvalidos(f"{nomes.name}: o texto TOML gravado não devolve o registro; "
                             f"nada foi gravado")
    return texto


# ------------------------------------------------------------------ conferência
Obrigatorios = ("id", "identificador", "expressao", "texto", "filtros", "data_hora",
                "retorno", "registros_lidos", "colecao_zotero", "duplicatas_removidas",
                "duplicatas", "estado")
# Campos opcionais da execução; com os obrigatórios, formam o conjunto fechado de campos.
OPCIONAIS = ("status", "justificativa_divergencia")


def campos_fora_do_conjunto(e):
    """Os campos da execução que não são obrigatórios nem opcionais (esquema fechado)."""
    return [c for c in e if c not in Obrigatorios and c not in OPCIONAIS]


# Esquema fechado de cada `execucoes.toml`: qualquer outra chave reprova.
CHAVES_DO_ARQUIVO = frozenset(("execucoes",))


def problemas_registro(ctx, arquivos, bases):
    """Confere o registro das execuções: campos e coleção de cada execução.

    `arquivos` é {BDn: dado lido do `execucoes.toml` da base, ou None}; `bases`, a tabela de
    bases do protocolo. A base sem arquivo não reprova e não entra na conferência de versão."""
    nome = nome_do_arquivo("execucoes")
    problemas = []
    agregado = {"bases": {}}
    for b in bases:
        bd, sigla = b["id"], b["sigla"]
        onde = relativo(caminho_do_registro(ctx.config, sigla))
        base = arquivos.get(bd)
        if base is None:
            continue
        if not isinstance(base, dict):
            problemas.append(f"{onde}: o registro não é um objeto TOML")
            continue
        alheias = sorted(set(base) - CHAVES_DO_ARQUIVO)
        if alheias:
            problemas.append(f"{onde}: traz chave fora do esquema {alheias}; o {nome} tem só "
                             f"{sorted(CHAVES_DO_ARQUIVO)}")
        execucoes = base.get("execucoes")
        if not isinstance(execucoes, list):
            problemas.append(f"{onde}: sem a lista `execucoes`")
            continue
        agregado["bases"][bd] = {"base": sigla, "execucoes": execucoes}
        ids = [e.get("id") for e in execucoes if isinstance(e, dict)]
        repetidos = sorted({x for x in ids if ids.count(x) > 1})
        if repetidos:
            problemas.append(f"{onde}: {bd} com execuções repetidas {repetidos}")
        for e in execucoes:
            if not isinstance(e, dict):
                problemas.append(f"{onde}: {bd} com execução que não é objeto")
                continue
            faltam = [c for c in Obrigatorios if c not in e]
            if faltam:
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem {faltam}")
                continue
            if AD.e_id_de_sondagem(e.get("id")):
                problemas.append(f"{onde}: {bd}/{e.get('id')}: id na forma reservada aos "
                                 f"resultados de sondagem ({AD.FORMA_ID_RES_SONDAGEM})")
            fora = campos_fora_do_conjunto(e)
            if fora:
                problemas.append(f"{onde}: {bd}/{e.get('id')} traz campo fora do conjunto "
                                 f"{fora}")
            if not isinstance(e.get("filtros"), dict):
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem `filtros` declarados")
            if not isinstance(e.get("retorno"), int) or isinstance(e.get("retorno"), bool):
                problemas.append(f"{onde}: {bd}/{e.get('id')} com `retorno` que não é inteiro")
            # A execução de retorno zero é a única sem exportação e sem coleção no Zotero;
            # fora dela, `colecao_zotero` vazio reprova.
            lidos = e.get("registros_lidos")
            if not isinstance(lidos, int) or isinstance(lidos, bool):
                problemas.append(f"{onde}: {bd}/{e.get('id')} com `registros_lidos` que não "
                                 f"é inteiro")
            if not isinstance(e.get("duplicatas_removidas"), int) \
                    or isinstance(e.get("duplicatas_removidas"), bool):
                problemas.append(f"{onde}: {bd}/{e.get('id')} com `duplicatas_removidas` que "
                                 f"não é inteiro")
            if not isinstance(e.get("duplicatas"), list):
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem a lista `duplicatas`")
            if not str(e.get("texto") or "").strip():
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem `texto`")
            if not str(e.get("colecao_zotero") or "").strip() and not vazia(e):
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem `colecao_zotero`")
            if not str(e.get("identificador") or "").strip():
                problemas.append(f"{onde}: {bd}/{e.get('id')} sem `identificador`")
            status = e.get("status")
            if status and status not in STATUS_VALIDOS:
                problemas.append(f"{onde}: {bd}/{e.get('id')} com status {status!r} "
                                 f"desconhecido")
            estado = e.get("estado")
            if estado not in ESTADOS:
                problemas.append(f"{onde}: {bd}/{e.get('id')} com estado {estado!r} fora de "
                                 f"{list(ESTADOS)}")
    sigla_de = {b["id"]: b["sigla"] for b in bases}
    problemas += _problemas_versao_ativa(agregado, sigla_de, nome)
    return problemas


def _problemas_versao_ativa(dado, sigla_de, nome):
    """Confere o `estado` gravado contra a versão ativa calculada.

    O grupo de maior `data_hora` de cada par tem de estar `ativa`; as anteriores, `vencido`
    ou `expurgada`; e nenhuma `expurgada` pode ser mais recente que o grupo ativo. O estado
    ausente já reprova como campo obrigatório e não entra na coerência, para não repetir o
    mesmo defeito."""
    from types import SimpleNamespace                                # noqa: PLC0415
    try:
        todas = consultas_todas(SimpleNamespace(sigla_de_bd=sigla_de), dado)
        ativas, vencidas, expurgadas, sem_ativa = versao_ativa(todas)
    except DadosInvalidos as e:
        return [f"{nome}: {e}"]
    problemas = []

    def divergencia(c, calculado):
        return (f"{nome}: {c['execucao']} ({c['base']} {c['expressao']}): estado gravado "
                f"{c['estado']!r}, calculado {calculado!r}")

    for c in ativas:
        if c["estado"] is not None and c["estado"] != ATIVA:
            problemas.append(divergencia(c, ATIVA))
    for c in vencidas:
        if c["estado"] is not None and c["estado"] not in (VENCIDO, EXPURGADA):
            problemas.append(divergencia(c, VENCIDO))
    for par, execucoes in sem_ativa.items():
        nomes = ", ".join(f"{c['execucao']} (status {c.get('status')!r})"
                          for c in execucoes)
        problemas.append(f"{nome}: {par[0]} {par[1]} sem versão ativa: a execução mais "
                         f"recente tem status inválido ({nomes})")
    grupos = {}
    for c in ativas:
        grupos.setdefault((c["base"], c["expressao"]), []).append(c)
    for c in expurgadas:
        grupo = grupos.get((c["base"], c["expressao"]))
        if not grupo:
            continue
        try:
            quando, maior = instante(c), max(instante(x) for x in grupo)
        except DadosInvalidos as e:
            problemas.append(f"{nome}: {e}")
            continue
        if quando > maior:
            problemas.append(
                f"{nome}: {c['execucao']} ({c['base']} {c['expressao']}): execução expurgada "
                f"em {c.get('data_hora')}, mais recente que o grupo ativo "
                f"({', '.join(x['execucao'] for x in grupo)}); o expurgo só vale para a versão "
                f"vencida")
    return problemas
