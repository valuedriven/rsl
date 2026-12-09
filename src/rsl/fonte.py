"""Leitura da fonte do procedimento de busca de cada base.

A fonte é a pasta da base (`[execucao] buscas`): três arquivos TOML de esquema fechado que
se editam — `adaptador.toml` (o que a base faz), `sondagens.toml` (os roteiros e, no bloco
do fim, os resultados registrados) e `estrategia.toml` (o que se decide fazer na base) —,
cada tabela no arquivo que a gramática declara, com a prosa na tabela `[prosa]` de cada um.
A leitura une os três num só dicionário (`fonte["dado"]`), com os campos calculados: a
situação e a citação de todo elemento e regra que aponta sondagem, calculadas do resultado
registrado, e o estado de cada capacidade, calculado do elemento que a sustenta. Nada disso
se transcreve. O procedimento de busca é saída de `base gerar` e não se lê.

A validação reprova a base com PROTOCOLO_ILEGIVEL, nomeando a base, a tabela e o campo, ou o
campo de `[prosa]` e a linha dentro dele; as demais bases não são afetadas. A marca PENDENTE reprova antes de
tudo, com a lista completa das marcas numa só mensagem. Nenhum valor de base está aqui: o
que difere de base para base vem da fonte.
"""

import collections
import hashlib
import json
import re
import tomllib

from . import doi as _doi
from . import gramatica as G
from .erros import BlocoInvalido, ProtocoloInvalido
from .markdown import normaliza_termo
from .memo import le_toml

_PENDENTE = re.compile(rf"\b{G.PENDENTE}\b")
# Semente citada na prosa: pelo marcador `{semente:DOI}`, nunca por `SEn` por extenso.
MARCADOR_SEMENTE = re.compile(r"\{semente:([^}]+)\}")
_ID_POR_EXTENSO = re.compile(r"\bSE\d+\b")


def documento(sigla, caminho):
    return f"{G.FONTE} de {sigla} ({caminho})"


# ------------------------------------------------------- bloco de resultados das sondagens
_CABECALHO_RESULTADOS = re.compile(rf"^\s*\[\[\s*{G.TABELA_RESULTADOS}\s*\]\]")


def selo_de(resultado):
    """SHA-256 da serialização canônica do resultado sem `selo`: JSON com chaves ordenadas,
    sem espaços, UTF-8. Não é segurança: garante que o resultado só muda pelo comando."""
    canonico = {k: v for k, v in resultado.items() if k != "selo"}
    texto = json.dumps(canonico, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def divide_bloco(texto):
    """(roteiro, bloco) do texto do `sondagens.toml`: o roteiro é o texto anterior ao marcador
    de início (o texto inteiro, sem bloco), preservado byte a byte; o bloco, o texto entre os
    marcadores, ou None. Fora da forma, ValueError com a linha."""
    linhas = texto.splitlines(keepends=True)

    def onde(marca):
        return [k for k, x in enumerate(linhas) if x.rstrip("\r\n") == marca]
    ini, fim = onde(G.BLOCO_RESULTADOS_INICIO), onde(G.BLOCO_RESULTADOS_FIM)
    cabecalhos = [k for k, x in enumerate(linhas) if _CABECALHO_RESULTADOS.match(x)]
    if len(ini) > 1 or len(fim) > 1:
        repetido = "de início" if len(ini) > 1 else "de fim"
        raise ValueError(f"marcador {repetido} do bloco de resultados repetido (linhas "
                         f"{[k + 1 for k in (ini if len(ini) > 1 else fim)]})")
    if bool(ini) != bool(fim):
        falta = "de fim" if ini else "de início"
        raise ValueError(f"falta o marcador {falta} do bloco de resultados")
    if not ini:
        if cabecalhos:
            raise ValueError(f"[[{G.TABELA_RESULTADOS}]] na linha {cabecalhos[0] + 1}, sem o "
                             f"bloco de resultados: o resultado se grava por `sondagem "
                             f"executar`")
        return texto, None
    a, b = ini[0], fim[0]
    if b < a:
        raise ValueError(f"marcador de fim (linha {b + 1}) antes do de início (linha {a + 1})")
    fora = [k for k in cabecalhos if not a < k < b]
    if fora:
        raise ValueError(f"[[{G.TABELA_RESULTADOS}]] na linha {fora[0] + 1}, fora do bloco de "
                         f"resultados (linhas {a + 1} a {b + 1})")
    depois = [k for k in range(b + 1, len(linhas)) if linhas[k].strip()]
    if depois:
        raise ValueError(f"linha {depois[0] + 1} depois do fim do bloco de resultados: o "
                         f"bloco fica no fim do arquivo")
    return "".join(linhas[:a]), "".join(linhas[a + 1:b])


def le_bloco(texto, doc):
    """(roteiro em texto, lista de resultados) do `sondagens.toml`. O bloco fora da forma
    reprova com DADOS (BlocoInvalido); o roteiro ilegível, com PROTOCOLO_ILEGIVEL."""
    try:
        roteiro, bloco = divide_bloco(texto)
    except ValueError as e:
        raise BlocoInvalido(G.T_RES_SONDAGEM, str(e), doc) from None
    if bloco is None:
        return roteiro, []
    try:
        lido = le_toml(bloco)
    except tomllib.TOMLDecodeError as e:
        raise BlocoInvalido(G.T_RES_SONDAGEM, f"bloco de resultados ilegível: {e}",
                            doc) from None
    alheias = sorted(set(lido) - {G.TABELA_RESULTADOS})
    if alheias:
        raise BlocoInvalido(G.T_RES_SONDAGEM, f"bloco de resultados com {alheias}; só "
                                              f"[[{G.TABELA_RESULTADOS}]]", doc)
    return roteiro, lido.get(G.TABELA_RESULTADOS, [])


def resultado_admitido(r, sondagens):
    """O resultado sustenta o cálculo da situação: selo que confere, `id` na forma, sondagem
    do roteiro e leitura declarada. O que não sustenta é relatado por `dados validar`, e o
    elemento fica sem resultado (`nao_verificado`)."""
    if not isinstance(r, dict) or r.get("selo") != selo_de(r):
        return False
    s = sondagens.get(r.get("sondagem"))
    k = r.get("leitura")
    return (s is not None and G.e_id_de_sondagem(r.get("id"))
            and isinstance(k, int) and not isinstance(k, bool)
            and 1 <= k <= len(s["leituras"]))


def resultados_vigentes(resultados, sondagens):
    """{SDn: resultado} dos resultados admitidos; sondagem com mais de um resultado não
    entra (a repetição reprova em `dados validar`)."""
    vezes = collections.Counter(r.get("sondagem") for r in resultados if isinstance(r, dict))
    return {r["sondagem"]: r for r in resultados
            if resultado_admitido(r, sondagens) and vezes[r["sondagem"]] == 1}


def situacao_calculada(item, sondagens, vigentes, bd):
    """(situação, citação) do elemento ou regra que aponta sondagem: sem resultado,
    `nao_verificado`, sem citação; com resultado, o estado da leitura observada, lido do
    roteiro, e `BDn/<id>`. Nomeada para que o autoteste a desligue."""
    r = vigentes.get(item["sondagem"])
    if r is None:
        return G.SITUACAO_NAO_VERIFICADO, None
    leitura = sondagens[item["sondagem"]]["leituras"][r["leitura"] - 1]
    return leitura["estado"], f"{bd}/{r['id']}"


# ------------------------------------------------------------------- marca PENDENTE
def pendentes(dado):
    """Todas as marcas PENDENTE: ["tabela.campo"; "prosa.campo:linha" nos campos de
    `[prosa]`], na ordem do texto."""
    saida = []

    def percorre(valor, caminho):
        if isinstance(valor, str):
            if caminho.startswith(f"{G.T_PROSA.chave}."):
                for n, linha in enumerate(linhas_da_prosa(valor), 1):
                    if _PENDENTE.search(linha):
                        saida.append(f"{caminho}:{n}")
            elif _PENDENTE.search(valor):
                saida.append(caminho)
        elif isinstance(valor, list):
            for i, x in enumerate(valor):
                percorre(x, f"{caminho}[{i + 1}]" if isinstance(x, (dict, list)) or
                         len(valor) > 1 else caminho)
        elif isinstance(valor, dict):
            for k, v in valor.items():
                percorre(v, f"{caminho}.{k}" if caminho else k)
    percorre(dado, "")
    return saida


def linhas_da_prosa(texto):
    """As linhas de um campo de `[prosa]`, numeradas a partir de 1 na primeira linha do
    texto: a quebra que abre a string literal de várias linhas não conta."""
    return texto.splitlines()


# ------------------------------------------------------------------- esquema fechado
def _valida_tabela(decl, valor, onde, doc):
    """Confere um item de tabela contra a declaração: campos desconhecidos, obrigatórios,
    tipos e domínios, e recursivamente as subtabelas."""
    if not isinstance(valor, dict):
        raise ProtocoloInvalido(decl, f"{onde}: não é tabela", doc)
    conhecidos = {c.chave for c in decl.campos} | {s.local for s in decl.subtabelas}
    desconhecidos = sorted(set(valor) - conhecidos)
    # O item que a mensagem nomeia: o primeiro campo de identificação que o item traz.
    quem = next((f" ({valor[k]})" for k in G.CAMPOS_DE_IDENTIFICACAO
                 if isinstance(valor.get(k), str) and valor[k]), "")
    onde_item = f"{onde}{quem}"
    calculados = [x for x in desconhecidos if x in decl.calculados]
    if calculados:
        raise ProtocoloInvalido(decl, f"{onde_item}: campo calculado `{calculados[0]}` — "
                                      f"{decl.calculados[calculados[0]]}; retirá-lo", doc)
    retirados = [x for x in desconhecidos if x in decl.retirados]
    if retirados:
        raise ProtocoloInvalido(decl, f"{onde_item}: campo retirado `{retirados[0]}` — "
                                      f"{decl.retirados[retirados[0]]}; retirá-lo", doc)
    if desconhecidos:
        raise ProtocoloInvalido(decl, f"{onde_item}: campo desconhecido {desconhecidos} "
                                      f"(admitidos: {sorted(conhecidos)})", doc)
    for c in decl.campos:
        if c.chave not in valor:
            if c.exigido:
                raise ProtocoloInvalido(c, f"{onde_item}: falta o campo obrigatório "
                                           f"`{c.chave}`", doc)
            continue
        v = valor[c.chave]
        if not c.aceita(v):
            raise ProtocoloInvalido(c, f"{onde_item}: `{c.chave}` não é {c.tipo_valor} "
                                       f"({v!r})", doc)
        if c.dominio and isinstance(v, str) and c.tipo_valor == "texto" \
                and v not in c.dominio:
            raise ProtocoloInvalido(c, f"{onde_item}: `{c.chave}` = {v!r} fora do domínio; "
                                       f"admitidos: {list(c.dominio)}", doc)
        if c.dominio and c.tipo_valor == "lista de textos":
            fora = [x for x in v if x not in c.dominio]
            if fora:
                raise ProtocoloInvalido(c, f"{onde_item}: `{c.chave}` com {fora} fora do "
                                           f"domínio; admitidos: {list(c.dominio)}", doc)
    for s in decl.subtabelas:
        _valida_presenca(s, valor.get(s.local), f"{onde}.{s.local}" if onde else s.local,
                         doc)


def _valida_presenca(decl, valor, onde, doc):
    """Tabela única ou lista de tabelas: presença, quantidade mínima e cada item."""
    if valor is None:
        if decl.exigido:
            raise ProtocoloInvalido(decl, f"falta {decl.rotulo}", doc)
        return
    if decl.multipla:
        if not isinstance(valor, list) or not all(isinstance(x, dict) for x in valor):
            raise ProtocoloInvalido(decl, f"{onde}: não é lista de tabelas "
                                          f"({decl.rotulo})", doc)
        if len(valor) < decl.minimo:
            raise ProtocoloInvalido(decl, f"{onde}: {len(valor)} item(ns); exige ao menos "
                                          f"{decl.minimo}", doc)
        for i, item in enumerate(valor, 1):
            _valida_tabela(decl, item, f"{onde}[{i}]", doc)
    else:
        _valida_tabela(decl, valor, onde, doc)


def valida_esquema(dado, doc, raiz=G.T_RAIZ):
    """O esquema fechado de um arquivo TOML: raiz, tabelas e campos."""
    tabelas = [t for t in G.ELEMENTOS if isinstance(t, G.TabelaFonte)
               and t.documento == raiz.documento and t.pai is None and t is not raiz]
    conhecidos = {c.chave for c in raiz.campos} | {t.chave for t in tabelas}
    desconhecidos = sorted(set(dado) - conhecidos)
    if desconhecidos:
        raise ProtocoloInvalido(raiz, f"chave desconhecida {desconhecidos} (admitidas: "
                                      f"{sorted(conhecidos)})", doc)
    _valida_tabela(raiz, {k: v for k, v in dado.items() if k in
                          {c.chave for c in raiz.campos}}, "", doc)
    for t in tabelas:
        _valida_presenca(t, dado.get(t.chave), t.chave, doc)


# ------------------------------------------------------------------ validações da fonte
def _verificacao(item, nome, tabela, sondagens, doc):
    """Situação de um elemento ou regra: com `sondagem`, a sondagem existe e o lista, e a
    situação não se declara (é calculada); sem ela, a situação se declara, sem `medicao`,
    com a fonte ou o motivo de não haver sondagem."""
    onde = f"{tabela.chave} {nome!r}"
    sd = item.get("sondagem")
    if sd is not None:
        _situacao_transcrita(item, tabela, onde, doc)
        if sd not in sondagens:
            raise ProtocoloInvalido(tabela, f"{onde}: sondagem {sd!r} não existe em "
                                            f"[[sondagens]] do {G.arquivo('sondagens')}", doc)
        if nome not in sondagens[sd]["elementos"]:
            raise ProtocoloInvalido(tabela, f"{onde}: a sondagem {sd} não lista o elemento "
                                            f"em `elementos`", doc)
        return
    if "situacao" not in item:
        raise ProtocoloInvalido(tabela, f"{onde}: sem `sondagem` nem `situacao` — o elemento "
                                        f"aponta a sondagem que o verifica ou declara a "
                                        f"situação", doc)
    _medicao_declarada(item, tabela, onde, doc)
    _motivo_do_nao_verificado(item, tabela, onde, doc)
    _fonte_da_situacao(item, tabela, onde, doc)


def _situacao_transcrita(item, tabela, onde, doc):
    """O elemento que aponta sondagem não declara `situacao`: ela é calculada do resultado."""
    if "situacao" in item:
        raise ProtocoloInvalido(tabela, f"{onde}: declara `situacao` e `sondagem`; a situação "
                                        f"é calculada do resultado registrado da sondagem "
                                        f"{item['sondagem']} — retirar `situacao`", doc)


def _medicao_declarada(item, tabela, onde, doc):
    """`situacao = "medicao"` não se declara: medição só existe por resultado registrado."""
    if item["situacao"] == G.SITUACAO_MEDICAO:
        raise ProtocoloInvalido(tabela, f"{onde}: `situacao = \"medicao\"` declarada; a "
                                        f"medição só existe por resultado registrado — "
                                        f"apontar a `sondagem` que a mede", doc)


def _motivo_do_nao_verificado(item, tabela, onde, doc):
    """`situacao = "nao_verificado"` declarada exige o motivo de não haver sondagem."""
    if item["situacao"] == G.SITUACAO_NAO_VERIFICADO and not item.get("sem_sondagem"):
        raise ProtocoloInvalido(tabela, f"{onde}: `nao_verificado` sem `sondagem` nem "
                                        f"`sem_sondagem`", doc)


def _fonte_da_situacao(item, tabela, onde, doc):
    """Situação declarada por fonte documental, ou a ausência afirmada, nomeia a fonte."""
    if item["situacao"] in G.SITUACOES_COM_FONTE and not item.get("fonte"):
        raise ProtocoloInvalido(tabela, f"{onde}: `situacao = \"{item['situacao']}\"` sem "
                                        f"`fonte`", doc)


def _ciclo(sondagens):
    """Primeiro ciclo em `depende_de`, como lista de ids; None se não há."""
    estado = {}

    def visita(sd, pilha):
        estado[sd] = 1
        for dep in sondagens[sd].get("depende_de", []):
            if estado.get(dep) == 1:
                return pilha[pilha.index(dep):] + [dep] if dep in pilha else [sd, dep]
            if dep not in estado:
                achado = visita(dep, pilha + [dep])
                if achado:
                    return achado
        estado[sd] = 2
        return None
    for sd in sondagens:
        if sd not in estado:
            achado = visita(sd, [sd])
            if achado:
                return achado
    return None


def ordem_das_sondagens(sondagens, prioridade=()):
    """Ids na ordem de `depende_de` e, dentro dela, na ordem do id (sem ciclo). As de
    `prioridade` (e as de que elas dependem) vêm antes das demais, sem quebrar a ordem de
    dependência."""
    primeiro = set()
    pilha = [sd for sd in prioridade if sd in sondagens]
    while pilha:
        sd = pilha.pop()
        if sd not in primeiro:
            primeiro.add(sd)
            pilha += [x for x in sondagens[sd].get("depende_de", []) if x in sondagens]
    feitos, saida = set(), []
    numero = {sd: int(sd[len(G.I_SD.prefixo):]) for sd in sondagens}
    pendentes_ = sorted(sondagens, key=lambda sd: (sd not in primeiro, numero[sd]))
    while pendentes_:
        prontos = [sd for sd in pendentes_
                   if set(sondagens[sd].get("depende_de", [])) <= feitos]
        proximo = prontos[0]
        saida.append(proximo)
        feitos.add(proximo)
        pendentes_.remove(proximo)
    return saida


def _valida_sondagens(lista, nomes, doc):
    sondagens = {}
    for i, s in enumerate(lista, 1):
        sd = s["id"]
        if not G.I_SD.casa(sd):
            raise ProtocoloInvalido(G.I_SD, f"sondagens[{i}]: id {sd!r} fora da forma SDn",
                                    doc)
        if sd in sondagens:
            raise ProtocoloInvalido(G.T_SONDAGENS, f"sondagem {sd} repetida", doc)
        sondagens[sd] = s
    esperado = [f"{G.I_SD.prefixo}{n}" for n in range(1, len(lista) + 1)]
    if sorted(sondagens, key=lambda x: int(x[2:])) != esperado:
        raise ProtocoloInvalido(G.I_SD, f"ids {sorted(sondagens)} fora da sequência "
                                        f"{esperado}", doc)
    for sd, s in sondagens.items():
        _elementos_da_sondagem(sd, s, nomes, doc)
        _leitura_inconclusiva(sd, s, doc)
        valida_relacoes(sd, s, doc)
        for dep in s.get("depende_de", []):
            if dep not in sondagens:
                raise ProtocoloInvalido(G.T_SONDAGENS, f"{sd}: depende de {dep!r}, que não "
                                                       f"existe", doc)
    ciclo = _ciclo(sondagens)
    if ciclo:
        raise ProtocoloInvalido(G.T_SONDAGENS, f"ciclo em `depende_de`: "
                                               f"{' → '.join(ciclo)}", doc)
    return sondagens


def _elementos_da_sondagem(sd, s, nomes, doc):
    """Cada elemento listado pela sondagem existe em `[[sintaxe]]` ou em
    `[[regras_de_montagem]]`."""
    for el in s["elementos"]:
        if el not in nomes:
            raise ProtocoloInvalido(G.T_SONDAGENS, f"{sd}: elemento {el!r} não existe em "
                                                   f"[[sintaxe]] nem em "
                                                   f"[[regras_de_montagem]]", doc)


def _leitura_inconclusiva(sd, s, doc):
    """A sondagem declara a leitura inconclusiva (estado `nao_verificado`)."""
    if not any(l["estado"] == G.SITUACAO_NAO_VERIFICADO for l in s["leituras"]):
        raise ProtocoloInvalido(G.T_SOND_LEITURAS, f"{sd}: falta a leitura inconclusiva "
                                                    f"(estado \"nao_verificado\")", doc)


_TOKEN_RELACAO = re.compile(r"\s*(?:(R\d+)|(\d+)|([<>=!]+)|(\S))")


class RelacaoIlegivel(ValueError):
    """A `relacao` de uma leitura fora da gramática; a mensagem diz o que não se leu."""


def le_relacao(texto, n_consultas):
    """A `relacao` como lista de cadeias [termo, op, termo, op, …], com termo `("R", k)` ou
    `("N", inteiro)`. Recusa, com RelacaoIlegivel, consulta inexistente, operador fora de
    `G.OPERADORES_RELACAO`, cadeia sem comparação ou sem `R<k>` e texto que não se lê."""
    cadeias = []
    for i, parte in enumerate(texto.split(","), 1):
        tokens, pos = [], 0
        parte = parte.rstrip()
        while pos < len(parte):
            m = _TOKEN_RELACAO.match(parte, pos)
            if m is None:
                break
            pos = m.end()
            r, num, op, outro = m.groups()
            if outro is not None:
                raise RelacaoIlegivel(f"comparação {i}: {outro!r} não se lê (só R<k>, inteiros "
                                      f"e {list(G.OPERADORES_RELACAO)})")
            if op is not None:
                if op not in G.OPERADORES_RELACAO:
                    raise RelacaoIlegivel(f"comparação {i}: operador {op!r} fora do conjunto "
                                          f"{list(G.OPERADORES_RELACAO)}")
                tokens.append(op)
            elif r is not None:
                k = int(r[1:])
                if not 1 <= k <= n_consultas:
                    raise RelacaoIlegivel(f"{r} cita consulta inexistente (a sondagem tem as "
                                          f"consultas 1 a {n_consultas})")
                tokens.append(("R", k))
            else:
                tokens.append(("N", int(num)))
        forma_ok = (len(tokens) >= 3 and len(tokens) % 2 == 1
                    and all(isinstance(x, tuple) for x in tokens[::2])
                    and all(isinstance(x, str) for x in tokens[1::2]))
        if not forma_ok:
            raise RelacaoIlegivel(f"comparação {i} ({parte.strip()!r}) não se lê como termo "
                                  f"operador termo [operador termo …]")
        if not any(x[0] == "R" for x in tokens[::2]):
            raise RelacaoIlegivel(f"comparação {i} ({parte.strip()!r}) não cita retorno R<k>")
        cadeias.append(tokens)
    return cadeias


_COMPARA = {"<": int.__lt__, "<=": int.__le__, "=": int.__eq__, "!=": int.__ne__,
            ">=": int.__ge__, ">": int.__gt__}


def relacao_verificada(cadeias, retornos):
    """Toda comparação de toda cadeia se verifica com os `retornos` (R1 é o primeiro)."""
    valor = lambda x: retornos[x[1] - 1] if x[0] == "R" else x[1]       # noqa: E731
    return all(_COMPARA[c[j]](valor(c[j - 1]), valor(c[j + 1]))
               for c in cadeias for j in range(1, len(c), 2))


def valida_relacoes(sd, s, doc):
    """`relacao` legível em cada leitura que a declara, nunca na inconclusiva; `conferir`
    só com `relacao`. Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    for k, l in enumerate(s["leituras"], 1):
        if "conferir" in l and "relacao" not in l:
            raise ProtocoloInvalido(G.T_SOND_LEITURAS, f"{sd}, leitura {k}: `conferir` sem "
                                                        f"`relacao`", doc)
        if "relacao" not in l:
            continue
        if l["estado"] == G.SITUACAO_NAO_VERIFICADO:
            raise ProtocoloInvalido(G.T_SOND_LEITURAS, f"{sd}, leitura {k}: a leitura "
                                                        f"inconclusiva não declara `relacao`",
                                    doc)
        try:
            le_relacao(l["relacao"], len(s["consultas"]))
        except RelacaoIlegivel as e:
            raise ProtocoloInvalido(G.T_SOND_LEITURAS, f"{sd}, leitura {k}: `relacao` "
                                                        f"{l['relacao']!r}: {e}", doc) from None


def marcas_de_referencia(texto, cores):
    """Marcas de referência a outro trecho do procedimento em `texto`, na ordem: EBn, STRn,
    FCTn, a locução da gramática e as cores de faceta declaradas na fonte."""
    achadas = [m.group(0) for m in G.FR_MARCA_REFERENCIA.padrao.finditer(texto)]
    if G.LOCUCAO_REFERENCIA in texto.lower():
        achadas.append(G.LOCUCAO_REFERENCIA)
    achadas += [c for c in cores if c in texto]
    return achadas


def sementes_true(c, onde, doc):
    """`sementes`, quando presente, vale exatamente `true`. Nomeada para que o autoteste a
    desligue e o caso falhe."""
    if "sementes" in c and c["sementes"] is not True:
        raise ProtocoloInvalido(G.C_SOND_SEMENTES, f"{onde}: `sementes` "
                                f"{c['sementes']!r}: exige `true`", doc)


def sementes_sem_texto(c, onde, doc):
    """`sementes = true` não vem com `texto`: restringe a `expressao`, ou fica sozinha.
    Nomeada para que o autoteste a desligue e o caso falhe."""
    if "sementes" in c and "texto" in c:
        raise ProtocoloInvalido(G.C_SOND_SEMENTES, f"{onde}: declara `texto` e `sementes` "
                                f"juntos; `sementes` restringe a consulta por `expressao` ou "
                                f"fica sozinha", doc)


def transformacao_com_expressao(c, onde, doc):
    """`consulta` e as transformações só se declaram com `expressao`. Nomeada para que o
    autoteste a desligue e o caso falhe."""
    if "expressao" not in c:
        fora = [x for x in ("consulta",) + G.TRANSFORMACOES if x in c]
        if fora:
            raise ProtocoloInvalido(G.T_SOND_CONSULTAS, f"{onde}: {fora} só se declaram com "
                                    f"`expressao`", doc)


def _valida_consultas_de_sondagem(sondagens, d, por_faceta, prox, doc):
    """A camada da consulta de sondagem que depende só da fonte e do protocolo: `texto` ou
    `expressao`, exclusivos (ou só `sementes = true`); transformações só com `expressao` e
    na forma declarada; marca de referência em `texto`. A camada que depende da composição
    fica em `Composicao.resolve`."""
    cores = [f["cor"] for f in por_faceta.values() if f.get("cor")]
    for sd, s in sondagens.items():
        for k, c in enumerate(s["consultas"], 1):
            onde = f"{sd}, consulta {k}"
            tem_texto, tem_expr = "texto" in c, "expressao" in c
            tem_sementes = "sementes" in c
            sementes_true(c, onde, doc)
            sementes_sem_texto(c, onde, doc)
            if tem_texto and tem_expr:
                raise ProtocoloInvalido(G.C_SOND_TEXTO, f"{onde}: declara `texto` e "
                                        f"`expressao` juntos; a consulta é um dos dois", doc)
            if not tem_texto and not tem_expr and not tem_sementes:
                raise ProtocoloInvalido(G.C_SOND_TEXTO, f"{onde}: declara nem `texto` nem "
                                        f"`expressao`, sem `sementes = true`; a consulta é "
                                        f"um dos dois ou só as sementes", doc)
            transformacao_com_expressao(c, onde, doc)
            if tem_texto:
                marcas = marcas_de_referencia(c["texto"], cores)
                if marcas:
                    raise ProtocoloInvalido(G.FR_MARCA_REFERENCIA, f"{onde}: `texto` com a "
                                            f"marca de referência {marcas[0]!r}; `texto` é a "
                                            f"consulta literal — para usar a consulta de uma "
                                            f"expressão, declarar `expressao = \"EBn\"`", doc)
                continue
            if not tem_expr:
                continue
            ident = c["expressao"]
            if not G.I_EB.casa(ident) or ident not in d["expressoes"]:
                raise ProtocoloInvalido(G.C_SOND_EXPRESSAO, f"{onde}: `expressao` {ident!r} não "
                                        f"é expressão do protocolo "
                                        f"({sorted(d['expressoes'])})", doc)
            if "consulta" in c and not c["consulta"].strip():
                raise ProtocoloInvalido(G.C_SOND_CONSULTA, f"{onde}: `consulta` vazia", doc)
            if c.get("sem_proximidade") and prox is None:
                raise ProtocoloInvalido(G.C_SOND_SEM_PROXIMIDADE, f"{onde}: `sem_proximidade` "
                                        f"numa base sem proximidade (`[composicao] "
                                        f"proximidade = \"nenhum\"`)", doc)
            if "distancia" in c:
                dist = c["distancia"]
                if isinstance(dist, bool) or not isinstance(dist, int) or dist <= 0:
                    raise ProtocoloInvalido(G.C_SOND_DISTANCIA, f"{onde}: `distancia` {dist!r}: "
                                            f"exige inteiro positivo", doc)
                if prox is None:
                    raise ProtocoloInvalido(G.C_SOND_DISTANCIA, f"{onde}: `distancia` numa base "
                                            f"sem proximidade (`[composicao] proximidade = "
                                            f"\"nenhum\"`)", doc)
                if c.get("sem_proximidade"):
                    raise ProtocoloInvalido(G.C_SOND_DISTANCIA, f"{onde}: `sem_proximidade` e "
                                            f"`distancia` juntas; a consulta é uma das duas", doc)
                if dist == prox["distancia"]:
                    raise ProtocoloInvalido(G.C_SOND_DISTANCIA, f"{onde}: `distancia` {dist}, a "
                                            f"mesma da base; a transformação não muda a "
                                            f"consulta", doc)
            if "restricao" in c:
                r = c["restricao"]
                termos = r.get("termos") if isinstance(r, dict) else None
                if not isinstance(r, dict) or set(r) != {"termos"} \
                        or not isinstance(termos, list) \
                        or not all(isinstance(t, str) and t.strip() for t in termos):
                    raise ProtocoloInvalido(G.C_SOND_RESTRICAO, f"{onde}: `restricao` {r!r}: "
                                            f"exige só `termos`, lista de textos", doc)
                if not termos:
                    raise ProtocoloInvalido(G.C_SOND_RESTRICAO, f"{onde}: `restricao` com lista "
                                            f"vazia", doc)
            if "metade" in c:
                m = c["metade"]
                if set(m) != {"faceta", "parte"} or not isinstance(m["faceta"], str) \
                        or isinstance(m["parte"], bool) or not isinstance(m["parte"], int):
                    raise ProtocoloInvalido(G.C_SOND_METADE, f"{onde}: `metade` {m!r}: exige "
                                            f"`faceta` (texto) e `parte` (inteiro)", doc)
                if m["parte"] not in G.METADE_PARTES:
                    raise ProtocoloInvalido(G.C_SOND_METADE, f"{onde}: `metade` com parte "
                                            f"{m['parte']}; admitidas: "
                                            f"{list(G.METADE_PARTES)}", doc)
                if m["faceta"] not in por_faceta:
                    raise ProtocoloInvalido(G.C_SOND_METADE, f"{onde}: `metade` da faceta "
                                            f"{m['faceta']!r}, que não está na composição "
                                            f"({sorted(por_faceta)})", doc)


def _valida_adaptador(dado, nomes, doc):
    """Capacidades de `[adaptador]`: cada uma aponta um elemento existente de `[[sintaxe]]`
    ou de `[[regras_de_montagem]]` (o esquema fechado já exigiu `elemento` e recusou
    `estado` declarado)."""
    for cap, item in (dado.get("adaptador") or {}).items():
        if cap not in G.CAPACIDADES:
            continue                    # o esquema fechado já reprovou
        elemento_existente(cap, item["elemento"], nomes, doc)


def elemento_existente(cap, elemento, nomes, doc):
    """O elemento que sustenta a capacidade existe. Nomeada para que o autoteste a desligue."""
    if elemento not in nomes:
        raise ProtocoloInvalido(G.T_ADAPTADOR_CAPACIDADES[cap],
                                f"{cap!r}: `elemento` {elemento!r} não existe em [[sintaxe]] "
                                f"nem em [[regras_de_montagem]]", doc)


def capacidades_calculadas(dado, situacao, sondagem_de):
    """{capacidade: {estado, elemento, situacao, sondagem}}: o estado de cada capacidade,
    calculado da situação do elemento que a sustenta."""
    saida = {}
    for cap, item in (dado.get("adaptador") or {}).items():
        el = item["elemento"]
        sit = situacao[el]
        saida[cap] = {"estado": G.ESTADO_DA_SITUACAO[sit], "elemento": el, "situacao": sit,
                      "sondagem": sondagem_de.get(el)}
    return saida


def _forma_do_texto(texto, onde, doc):
    """Título de qualquer nível e a linha `- Execução:` reprovam, fora de bloco de código
    cercado, nomeando o lugar e a linha: os títulos do procedimento são gerados."""
    cercado = False
    for n, linha in enumerate(linhas_da_prosa(texto), 1):
        if linha.strip().startswith("```"):
            cercado = not cercado
            continue
        if cercado:
            continue
        if re.match(r"^#{1,6}\s", linha):
            raise ProtocoloInvalido(G.FR_PROSA, f"{onde}, linha {n}: título "
                                                f"{linha.strip()[:60]!r} quebraria o "
                                                f"esqueleto: o título é gerado", doc)
        if linha.strip().startswith(G.LINHA_EXECUCAO):
            raise ProtocoloInvalido(G.FR_PROSA, f"{onde}, linha {n}: a linha "
                                                f"`{G.LINHA_EXECUCAO}` só vem da fonte "
                                                f"(`[execucao] forma`)", doc)


def semente_na_prosa(texto, sementes, sigla, onde, doc):
    """A prosa cita semente só pelo marcador `{semente:DOI}`: o DOI, normalizado, tem de ser
    de semente do arquivo com a sigla da base em `bases`; `SE` seguido de número, escrito por
    extenso, reprova. Nomeada para que o autoteste a desligue."""
    por_doi = {_doi.normaliza(s.get("doi")): s for s in sementes if s.get("doi")}
    for n, linha in enumerate(linhas_da_prosa(texto), 1):
        for m in _ID_POR_EXTENSO.finditer(linha):
            raise ProtocoloInvalido(
                G.T_PROSA, f"{onde}, linha {n}: semente citada por extenso "
                           f"{m.group(0)!r} em {linha.strip()[:80]!r}; citar por "
                           f"`{{semente:DOI}}`", doc)
        for m in MARCADOR_SEMENTE.finditer(linha):
            achada = por_doi.get(_doi.normaliza(m.group(1)))
            if achada is None:
                raise ProtocoloInvalido(
                    G.T_PROSA, f"{onde}, linha {n}: marcador {m.group(0)!r} com DOI "
                               f"{m.group(1)!r} fora do arquivo de sementes, em "
                               f"{linha.strip()[:80]!r}", doc)
            if sigla not in achada["bases"]:
                raise ProtocoloInvalido(
                    G.T_PROSA, f"{onde}, linha {n}: marcador {m.group(0)!r} com DOI "
                               f"{m.group(1)!r} da semente {achada['id']}, que não tem "
                               f"{sigla!r} em `bases`, em {linha.strip()[:80]!r}", doc)


def semente_no_texto(texto, doi_para_id):
    """Troca cada marcador `{semente:DOI}` pelo `id` vigente da semente."""
    return MARCADOR_SEMENTE.sub(lambda m: doi_para_id[_doi.normaliza(m.group(1))], texto)


def sementes_da_fonte(lista, sementes, sigla, doc):
    """Cada `[[sementes]]` cita, pelo `doi` normalizado, uma semente do arquivo cuja lista
    `bases` contém a sigla; DOI repetido na fonte reprova. Nomeada para que o autoteste a
    desligue."""
    por_doi = {_doi.normaliza(s.get("doi")): s for s in sementes if s.get("doi")}
    vistos = set()
    for s in lista:
        chave = _doi.normaliza(s.get("doi"))
        achada = por_doi.get(chave)
        if achada is None:
            raise ProtocoloInvalido(G.T_SEMENTES_F, f"DOI {s.get('doi')!r} não está no arquivo "
                                                    f"de sementes", doc)
        if sigla not in achada["bases"]:
            raise ProtocoloInvalido(G.T_SEMENTES_F, f"DOI {s.get('doi')!r} é da semente "
                                                    f"{achada['id']}, que não tem {sigla!r} em "
                                                    f"`bases`", doc)
        if chave in vistos:
            raise ProtocoloInvalido(G.T_SEMENTES_F, f"DOI {s.get('doi')!r} repetido na fonte",
                                    doc)
        vistos.add(chave)


def _valida_prosa(prosa, sementes, sigla, doc):
    """A forma de cada campo de `[prosa]` (o nome e a presença de `como_executar` já vêm do
    esquema) e a citação de semente pelo marcador."""
    for nome, texto in prosa.items():
        onde = f"[{G.T_PROSA.chave}].{nome}"
        _forma_do_texto(texto, onde, doc)
        semente_na_prosa(texto, sementes, sigla, onde, doc)
    return prosa


def _valida_variantes(variantes, escada, sintaxe, doc):
    """Cada variante: título único, degrau da escada do protocolo e da classe (só nas classes
    que o exigem), disparo da classe, categoria do degrau sustentada na base e forma sem
    título. O tipo e o domínio dos campos já vêm do esquema."""
    T = G.T_VARIANTES
    degraus = {x["degrau"]: x for x in (escada or [])}
    sustentadas = {s["categoria"] for s in sintaxe if s["situacao"] != "inexistente"}
    titulos = []
    for v in variantes:
        onde = f"variante {v['titulo']!r}"
        if v["titulo"] in titulos:
            raise ProtocoloInvalido(T, f"{onde}: `titulo` repetido", doc)
        titulos.append(v["titulo"])
        classe, degrau = v["classe"], v.get("degrau")
        admitidos = G.DISPAROS_DA_CLASSE[classe]
        if v["disparo"] not in admitidos:
            raise ProtocoloInvalido(T, f"{onde}: `disparo` {v['disparo']!r} incoerente com a "
                                       f"classe {classe!r}; admitidos: {list(admitidos)}", doc)
        if classe not in G.CLASSES_COM_DEGRAU:
            if degrau is not None:
                raise ProtocoloInvalido(T, f"{onde}: `degrau` proibido na classe {classe!r}",
                                        doc)
        else:
            da_classe = [k for k, x in degraus.items() if x["classe"] == classe]
            if degrau is None:
                raise ProtocoloInvalido(T, f"{onde}: falta o `degrau`, exigido na classe "
                                           f"{classe!r}; admitidos: {da_classe}", doc)
            if escada is None:
                raise ProtocoloInvalido(T, f"{onde}: `degrau` {degrau!r} sem escada: "
                                           f"`[protocolo] revocacao` não traz a "
                                           f"'{G.T_R_ESCADA.exibicao}'", doc)
            if degrau not in da_classe:
                raise ProtocoloInvalido(T, f"{onde}: `degrau` {degrau!r} fora da escada da "
                                           f"classe {classe!r}; admitidos: {da_classe}", doc)
            categoria = degraus[degrau]["categoria"]
            if categoria not in sustentadas:
                raise ProtocoloInvalido(T, f"{onde}: degrau {degrau!r} exige a categoria "
                                           f"{categoria!r}, sem elemento em [[sintaxe]] com "
                                           f"situação diferente de `inexistente`", doc)
        _forma_do_texto(v["forma"], f"{onde}, `forma`", doc)
    return variantes


def _plural(cobertura, idiomas_base, doc):
    """{idioma: valor} do plural, único ou por idioma."""
    plural = cobertura["plural"]
    dominio = G.D_PLURAL_F.dominio
    if isinstance(plural, str):
        if plural not in dominio:
            raise ProtocoloInvalido(G.D_PLURAL_F, f"plural {plural!r} fora do domínio; "
                                                  f"admitidos: {list(dominio)}", doc)
        return {i: plural for i in idiomas_base}
    fora = {k: v for k, v in plural.items() if v not in dominio}
    if fora:
        raise ProtocoloInvalido(G.D_PLURAL_F, f"plural {fora} fora do domínio; admitidos: "
                                              f"{list(dominio)}", doc)
    faltam = [i for i in idiomas_base if i not in plural]
    if faltam:
        raise ProtocoloInvalido(G.D_PLURAL_F, f"plural sem valor para {faltam}", doc)
    return {i: plural[i] for i in idiomas_base}


def _teto(valor, doc):
    if valor == G.TETO_NENHUM:
        return None
    if isinstance(valor, int) and valor > 0:
        return valor
    raise ProtocoloInvalido(G.D_TETO_F, f"teto {valor!r} não é inteiro positivo de "
                                        f"caracteres nem {G.TETO_NENHUM!r}", doc)


def _categorias_minimas(sintaxe, doc):
    """Cada categoria mínima da gramática tem ao menos um elemento em `[[sintaxe]]`."""
    sem_categoria = [c for c in G.CATEGORIAS if not any(s["categoria"] == c
                                                        for s in sintaxe)]
    if sem_categoria:
        raise ProtocoloInvalido(G.D_CATEGORIA, f"categoria mínima sem elemento: "
                                               f"{sem_categoria}", doc)


def _clausula_do_filtro(c, doc):
    """Critério com destino que se aplica por cláusula exige `clausula`."""
    if c["destino"] in G.DESTINOS_COM_CLAUSULA and not c.get("clausula"):
        raise ProtocoloInvalido(G.T_CRITERIOS_F, f"criterios {'/'.join(c['ids'])}: "
                                                 f"destino {c['destino']!r} sem "
                                                 f"`clausula`", doc)


def _local_do_recorte(c, ids_recorte, doc):
    """`local` só vale para critério da dimensão do recorte temporal do protocolo."""
    if c["destino"] == G.DESTINO_LOCAL and not set(c["ids"]) <= ids_recorte:
        raise ProtocoloInvalido(
            G.T_CRITERIOS_F, f"criterios {'/'.join(c['ids'])}: destino "
                             f"{G.DESTINO_LOCAL!r} vale só para o critério de intervalo "
                             f"temporal", doc)


def _conector_na_borda(c, doc):
    """A cláusula não começa nem termina em conector: o conector sai da composição."""
    if c.get("clausula") and G.CONECTOR_NA_BORDA.search(c["clausula"]):
        raise ProtocoloInvalido(G.T_CRITERIOS_F, f"criterios {'/'.join(c['ids'])}: "
                                                 f"`clausula` com conector na borda "
                                                 f"({c['clausula']!r}); o conector sai "
                                                 f"da composição", doc)


def _marcador_do_doi(modelo_doi, doc):
    """O modelo `[composicao] doi`, quando declarado, contém o marcador do DOI."""
    if modelo_doi is not None and G.MARCADOR_DOI not in modelo_doi:
        raise ProtocoloInvalido(G.C_DOI_MODELO, f"[composicao] doi = {modelo_doi!r} sem o "
                                                f"marcador {G.MARCADOR_DOI}: o modelo da "
                                                f"restrição a um DOI tem de conter o "
                                                f"marcador", doc)


def _rotulo_da_chave(chave):
    """O rótulo da tabela ou do campo de primeiro nível `chave`, para as mensagens."""
    t = next((x for x in G.ELEMENTOS if isinstance(x, G.TabelaFonte)
              and x.documento in (G.FONTE, G.SONDAGEM) and x.chave == chave), None)
    return t.rotulo if t else f"campo '{chave}'"


def tabela_no_arquivo(papel, dado, doc):
    """Cada tabela de primeiro nível (e cada campo de `[prosa]`) está no arquivo que a
    gramática declara; a do arquivo errado reprova, nomeando a tabela e o arquivo onde ela
    pertence. A chave que nenhum arquivo declara fica para o esquema fechado. Nomeada para
    que o autoteste a desligue."""
    for chave, valor in dado.items():
        if chave == G.T_PROSA.chave and isinstance(valor, dict):
            for campo in valor:
                dono = G.PROSA_DO_ARQUIVO.get(campo)
                if dono and dono != papel:
                    raise ProtocoloInvalido(G.T_PROSA, f"`[{G.T_PROSA.chave}] {campo}` em "
                                                       f"{G.arquivo(papel)}: pertence a "
                                                       f"{G.arquivo(dono)}", doc)
            continue
        dono = G.ARQUIVO_DA_TABELA.get(chave)
        if dono and dono != papel:
            raise ProtocoloInvalido(G.T_RAIZ, f"{_rotulo_da_chave(chave)} em "
                                              f"{G.arquivo(papel)}: pertence a "
                                              f"{G.arquivo(dono)}", doc)


def _le_arquivos(sigla, pasta, bruta, b):
    """({papel: dado}, [resultados]) dos três arquivos editáveis; arquivo ausente, TOML
    inválido, bloco fora da forma e tabela no arquivo errado reprovam."""
    dados, resultados = {}, []
    for papel in G.ARQUIVOS_EDITAVEIS:
        caminho = f"{pasta}/{G.arquivo(papel)}"
        doc = documento(sigla, caminho)
        conteudo = bruta["arquivos"].get(papel)
        if conteudo is None:
            raise ProtocoloInvalido(G.FR_PASTA_FECHADA, f"{b['id']} {sigla!r}: falta "
                                                        f"{caminho} na pasta da base", doc)
        if isinstance(conteudo, str):
            if papel == "sondagens":
                conteudo, resultados = le_bloco(conteudo, doc)
            try:
                conteudo = le_toml(conteudo)
            except tomllib.TOMLDecodeError as e:
                raise ProtocoloInvalido(G.T_RAIZ, f"{caminho} não é TOML válido: {e}",
                                        doc) from None
            if G.TABELA_RESULTADOS in conteudo:
                raise BlocoInvalido(G.T_RES_SONDAGEM, f"`{G.TABELA_RESULTADOS}` fora do "
                                                      f"bloco de resultados", doc)
        else:
            # Cópia em memória (autoteste): os resultados vêm na própria tabela.
            conteudo = dict(conteudo)
            if papel == "sondagens":
                resultados = list(conteudo.pop(G.TABELA_RESULTADOS, []))
        tabela_no_arquivo(papel, conteudo, doc)
        dados[papel] = conteudo
    if not isinstance(resultados, list):
        raise BlocoInvalido(G.T_RES_SONDAGEM, f"`{G.TABELA_RESULTADOS}` não é lista de "
                                              f"tabelas", documento(sigla, f"{pasta}/"
                                                                    f"{G.arquivo('sondagens')}"))
    return dados, resultados


def _une(dados):
    """O dicionário único da fonte, na forma de antes da pasta: as tabelas dos três arquivos e
    a `[prosa]` de cada um numa só."""
    dado = {}
    for papel in G.ARQUIVOS_EDITAVEIS:
        for chave, valor in dados[papel].items():
            if chave == G.T_PROSA.chave and isinstance(valor, dict):
                dado.setdefault(chave, {}).update(valor)
            else:
                dado[chave] = valor
    return dado


def le_fonte(ctx, d, sigla, sem_pendente=True):
    """A fonte validada da base `sigla`, lida dos três arquivos editáveis da pasta da base,
    com a situação, a citação e o estado calculados. ProtocoloInvalido nomeia a base, o
    arquivo e o defeito."""
    b = next((x for x in d["bases"] if x["sigla"] == sigla), None)
    if b is None:
        raise ProtocoloInvalido(G.T_BASES, f"base {sigla!r} não consta da tabela "
                                           f"({[x['sigla'] for x in d['bases']]})")
    pasta = ctx.config.fonte(sigla)
    doc = documento(sigla, pasta)
    bruta = ctx.fonte_bruta(sigla, pasta)
    if bruta is None:
        raise ProtocoloInvalido(G.FR_PASTA_FECHADA, f"{b['id']} {sigla!r}: pasta da base "
                                                    f"inexistente — procurado {pasta}/ "
                                                    f"(`execucao.buscas` do "
                                                    f"{ctx.config.nome})", doc)
    dados, resultados = _le_arquivos(sigla, pasta, bruta, b)
    marcas = []
    for papel in G.ARQUIVOS_EDITAVEIS:
        marcas += [f"{G.arquivo(papel)}: {m}" for m in pendentes(dados[papel])]
    if marcas and sem_pendente:
        raise ProtocoloInvalido(G.T_RAIZ, f"{len(marcas)} marca(s) {G.PENDENTE} — "
                                          f"{', '.join(marcas)}", doc)
    dado = _une(dados)
    try:
        return _valida(ctx, d, sigla, b, pasta, doc, dado, resultados, marcas)
    except BlocoInvalido:
        raise
    except ProtocoloInvalido as e:
        # A reprovação nomeia o arquivo da pasta a que o elemento pertence.
        papel = G.arquivo_do_elemento(e.elemento) if e.documento == doc else None
        if papel is None:
            raise
        raise ProtocoloInvalido(e.elemento, e.detalhe,
                                documento(sigla, f"{pasta}/{G.arquivo(papel)}")) from None


def _quadro_da_base(d, dado):
    """{faceta: termos do quadro normalizados, com as formas de número}, nos idiomas que a base
    declara para a faceta."""
    from .leitura import LINHAS                                     # noqa: PLC0415
    saida = {}
    for f in d["tabelas"]:
        conj = set()
        for i in dado["cobertura"]["idiomas"].get(f["id"], []):
            for c in LINHAS:
                conj |= {normaliza_termo(t) for t in f["linhas"][i][c]}
        saida[f["id"]] = conj
    return saida


def _valida_formas_e_listas(ctx, d, dado, facetas, doc):
    """`[[formas_da_base]]` do adaptador e os termos das listas da estratégia: a forma da base
    é de uma faceta, tem motivo, não repete e não está no quadro (cita-se o termo do quadro); o
    termo de `[[radical]]`, `[[subconjuntos]]` e `[[reducao]]` é termo do quadro da faceta, nos
    idiomas que a base declara, forma de número de um deles ou forma da base declarada.
    Devolve {(faceta, forma normalizada): tabela} das formas da base."""
    from .flexao import Indecidivel, formas, le_excecoes            # noqa: PLC0415
    from .leitura import LINHAS                                     # noqa: PLC0415
    exc = le_excecoes(ctx)
    quadro = _quadro_da_base(d, dado)
    com_numero = {}
    for f in d["tabelas"]:
        conj = set(quadro[f["id"]])
        for i in dado["cobertura"]["idiomas"].get(f["id"], []):
            for c in LINHAS:
                for t in f["linhas"][i][c]:
                    try:
                        conj |= {normaliza_termo(x) for x, _ in formas(t, i, exc)}
                    except Indecidivel:
                        pass
        com_numero[f["id"]] = conj
    declaradas = {}
    for n, x in enumerate(dado.get("formas_da_base", []), 1):
        onde = f"formas_da_base[{n}] {x['forma']!r} ({x['faceta']})"
        if x["faceta"] not in facetas:
            raise ProtocoloInvalido(G.T_FORMAS_DA_BASE, f"{onde}: a faceta não existe", doc)
        if not x["forma"].strip() or not x["motivo"].strip():
            raise ProtocoloInvalido(G.T_FORMAS_DA_BASE, f"{onde}: `forma` ou `motivo` vazio",
                                    doc)
        k = (x["faceta"], normaliza_termo(x["forma"]))
        if k in declaradas:
            raise ProtocoloInvalido(G.T_FORMAS_DA_BASE, f"{onde}: declarada duas vezes", doc)
        if k[1] in quadro[x["faceta"]]:
            raise ProtocoloInvalido(
                G.T_FORMAS_DA_BASE, f"{onde}: a forma está no quadro da faceta; citar o termo "
                                    f"do quadro nas listas e retirar a declaração da forma da "
                                    f"base", doc)
        declaradas[k] = x
    listas = [(G.T_RADICAL, s["id"], s["faceta"], s["termos"]) for s in dado.get("radical", [])]
    listas += [(G.T_SUBCONJUNTOS, s["id"], s["faceta"], s["termos"])
               for s in dado.get("subconjuntos", [])]
    listas += [(G.T_REDUCAO, "reducao", r["faceta"], [r["termo"]])
               for r in dado.get("reducao", [])]
    for decl, ident, faceta, termos in listas:
        for t in termos:
            k = normaliza_termo(t)
            if k not in com_numero[faceta] and (faceta, k) not in declaradas:
                raise ProtocoloInvalido(
                    decl, f"{ident} ({faceta}): o termo {t!r} não está no quadro da faceta nem "
                          f"é forma da base; incluí-lo no quadro ou declará-lo em "
                          f"[[formas_da_base]] do {G.arquivo('adaptador')}", doc)
    return declaradas


def _valida(ctx, d, sigla, b, pasta, doc, dado, resultados, marcas):
    valida_esquema(dado, doc)
    prosa = _valida_prosa(dado[G.T_PROSA.chave], d["sementes"], sigla, doc)
    bd = b["id"]

    # Facetas, idiomas e expressões do protocolo: a fonte não declara o que não existe.
    facetas = [f["id"] for f in d["facetas"]]
    cobertura = dado["cobertura"]
    for fid, idiomas in cobertura["idiomas"].items():
        if fid not in facetas:
            raise ProtocoloInvalido(G.T_COBERTURA, f"idiomas: faceta {fid!r} não existe no "
                                                   f"protocolo", doc)
        fora = [i for i in idiomas if i not in d["idiomas"]]
        if fora:
            raise ProtocoloInvalido(G.T_COBERTURA, f"idiomas de {fid}: {fora} fora do quadro "
                                                   f"{list(d['idiomas'])}", doc)
    idiomas_base = [i for i in d["idiomas"]
                    if any(i in v for v in cobertura["idiomas"].values())]
    plural = _plural(cobertura, idiomas_base, doc)
    teto = _teto(cobertura["teto"], doc)

    # Sintaxe, regras e sondagens.
    sintaxe = dado["sintaxe"]
    nomes = [s["elemento"] for s in sintaxe]
    repetidos = sorted({n for n in nomes if nomes.count(n) > 1})
    if repetidos:
        raise ProtocoloInvalido(G.T_SINTAXE, f"elemento repetido {repetidos}", doc)
    for s in sintaxe:
        if "idioma" in s:
            if s["categoria"] != G.CATEGORIA_LEMATIZACAO:
                raise ProtocoloInvalido(G.T_SINTAXE, f"sintaxe {s['elemento']!r}: `idioma` "
                                                     f"só na categoria "
                                                     f"{G.CATEGORIA_LEMATIZACAO!r}", doc)
            if s["idioma"] not in d["idiomas"]:
                raise ProtocoloInvalido(G.T_SINTAXE, f"sintaxe {s['elemento']!r}: idioma "
                                                     f"{s['idioma']!r} fora do quadro", doc)
    _categorias_minimas(sintaxe, doc)
    regras = dado.get("regras_de_montagem", [])
    nomes_regras = [r["texto"] for r in regras]
    _valida_adaptador(dado, set(nomes) | set(nomes_regras), doc)
    sondagens = _valida_sondagens(dado.get("sondagens", []), set(nomes) | set(nomes_regras),
                                  doc)
    for s in sintaxe:
        _verificacao(s, s["elemento"], G.T_SINTAXE, sondagens, doc)
    for r in regras:
        _verificacao(r, r["texto"], G.T_REGRAS, sondagens, doc)

    # Situação e citação calculadas dos resultados registrados; estado das capacidades
    # calculado do elemento. O dado devolvido é uma cópia com os campos calculados.
    vigentes = resultados_vigentes(resultados, sondagens)
    dado = dict(dado, sintaxe=[dict(s) for s in sintaxe],
                regras_de_montagem=[dict(r) for r in regras])
    if not regras:
        dado.pop("regras_de_montagem")
    sintaxe, regras = dado["sintaxe"], dado.get("regras_de_montagem", [])
    situacao, sondagem_de = {}, {}
    for item, nome in [(s, s["elemento"]) for s in sintaxe] + [(r, r["texto"]) for r in regras]:
        if item.get("sondagem") is not None:
            sit, cit = situacao_calculada(item, sondagens, vigentes, bd)
            item["situacao"] = sit
            if cit:
                item["citacao"] = cit
            sondagem_de[nome] = item["sondagem"]
        situacao[nome] = item["situacao"]
    capacidades = capacidades_calculadas(dado, situacao, sondagem_de)
    dado["adaptador"] = {cap: dict(item, estado=capacidades[cap]["estado"])
                         for cap, item in (dado.get("adaptador") or {}).items()}

    _valida_variantes(dado.get("variantes", []), d.get("escada"), sintaxe, doc)

    # Critérios.
    dimensao_recorte = ctx.config.valor("conferencia.dimensao_recorte")
    ids_recorte = {x["id"] for x in d["criterios"] if x["dimensao"] == dimensao_recorte}
    for c in dado["criterios"]:
        for cid in c["ids"]:
            if not G.I_CE.casa(cid):
                raise ProtocoloInvalido(G.T_CRITERIOS_F, f"criterios: id {cid!r} fora da "
                                                         f"forma CEn", doc)
        _clausula_do_filtro(c, doc)
        _conector_na_borda(c, doc)
        _local_do_recorte(c, ids_recorte, doc)

    # Redução, composição, consultas de campo, subconjuntos e forma radical.
    for r in dado.get("reducao", []):
        if r["faceta"] not in facetas:
            raise ProtocoloInvalido(G.T_REDUCAO, f"faceta {r['faceta']!r} não existe", doc)
    comp = dado["composicao"]
    modelo_doi = comp.get("doi")
    _marcador_do_doi(modelo_doi, doc)
    por_faceta = {}
    for f in comp["facetas"]:
        if f["faceta"] not in facetas or f["faceta"] in por_faceta:
            raise ProtocoloInvalido(G.T_COMP_FACETAS, f"faceta {f['faceta']!r} inexistente "
                                                      f"ou repetida", doc)
        por_faceta[f["faceta"]] = f
    faltam = [f for f in facetas if f not in por_faceta]
    if faltam:
        raise ProtocoloInvalido(G.T_COMP_FACETAS, f"sem composição para {faltam}", doc)
    prox = comp["proximidade"]
    if isinstance(prox, str):
        if prox not in G.D_PROXIMIDADE.dominio:
            raise ProtocoloInvalido(G.D_PROXIMIDADE, f"proximidade {prox!r} fora do domínio",
                                    doc)
        prox = None
    elif set(prox) != {"operador", "distancia"} or not isinstance(prox["operador"], str) \
            or not isinstance(prox["distancia"], int):
        raise ProtocoloInvalido(G.D_PROXIMIDADE, f"proximidade {prox!r}: exige `operador` "
                                                 f"(texto) e `distancia` (inteiro)", doc)
    _valida_consultas_de_sondagem(sondagens, d, por_faceta, prox, doc)
    extras = {}
    for tab, decl in (("subconjuntos", G.T_SUBCONJUNTOS), ("radical", G.T_RADICAL)):
        for s in dado.get(tab, []):
            if s["faceta"] not in facetas:
                raise ProtocoloInvalido(decl, f"{s['id']}: faceta {s['faceta']!r} não existe",
                                        doc)
            if not re.fullmatch(rf"{G.I_STR.prefixo}\d+[a-z]?", s["id"]) or s["id"] in extras:
                raise ProtocoloInvalido(decl, f"id {s['id']!r} fora da forma STRn[letra] ou "
                                              f"repetido", doc)
            extras[s["id"]] = s
    radicais = {s["faceta"] for s in dado.get("radical", [])}
    if len(radicais) != len(dado.get("radical", [])):
        raise ProtocoloInvalido(G.T_RADICAL, "mais de uma forma radical para a mesma faceta",
                                doc)
    if dado.get("radical") and G.DERIVACAO_RADICAL not in cobertura.get("derivacoes", []):
        raise ProtocoloInvalido(G.T_RADICAL, "forma radical sem `radical` em "
                                             "`[cobertura] derivacoes`", doc)
    _valida_formas_e_listas(ctx, d, dado, facetas, doc)
    letras = []
    for q in dado.get("consultas_de_campo", []):
        if not re.fullmatch(r"[a-z]", q["letra"]) or q["letra"] in letras:
            raise ProtocoloInvalido(G.T_CONSULTAS_CAMPO, f"letra {q['letra']!r} fora da "
                                                         f"forma ou repetida", doc)
        letras.append(q["letra"])
        if q["faceta"] not in facetas:
            raise ProtocoloInvalido(G.T_CONSULTAS_CAMPO, f"{q['letra']}: faceta "
                                                         f"{q['faceta']!r} não existe", doc)
        sid = d["strings"][q["faceta"]]["id"] if q["faceta"] in d["strings"] else None
        if q["string"] != sid and (q["string"] not in extras
                                   or extras[q["string"]]["faceta"] != q["faceta"]):
            raise ProtocoloInvalido(G.T_CONSULTAS_CAMPO, f"{q['letra']}: string "
                                                         f"{q['string']!r} não é a STR nem "
                                                         f"um subconjunto de "
                                                         f"{q['faceta']}", doc)
    faceta_campo = {q["faceta"] for q in dado.get("consultas_de_campo", [])}
    if len(faceta_campo) > 1:
        raise ProtocoloInvalido(G.T_CONSULTAS_CAMPO, f"consultas de campo em mais de uma "
                                                     f"faceta {sorted(faceta_campo)}", doc)

    # Execução e expressões.
    execucao = dado["execucao"]
    ids_exp = [e["id"] for e in execucao["expressoes"]]
    if sorted(ids_exp) != sorted(d["expressoes"]) or len(set(ids_exp)) != len(ids_exp):
        raise ProtocoloInvalido(G.T_EXPRESSOES_F, f"expressões {ids_exp} não são as do "
                                                  f"protocolo {sorted(d['expressoes'])}", doc)
    if execucao["forma"] == "curada" and not dado.get("curadas"):
        raise ProtocoloInvalido(G.T_CURADAS, "forma curada sem [[curadas]]", doc)
    sementes_da_fonte(dado.get("sementes", []), d["sementes"], sigla, doc)

    return {"sigla": sigla, "bd": bd, "nome": b["nome"], "arquivo": pasta, "pasta": pasta,
            "arquivos": {papel: f"{pasta}/{G.arquivo(papel)}" for papel in G.ARQUIVOS_DA_PASTA},
            "doc": doc, "dado": dado, "prosa": prosa, "sondagens": sondagens,
            "resultados": vigentes, "resultados_registrados": resultados,
            "capacidades": capacidades,
            "plural": plural, "teto": teto, "idiomas_base": idiomas_base,
            "proximidade": prox, "composicao": por_faceta, "extras": extras,
            "doi": modelo_doi, "pendentes": marcas,
            "doi_para_id": {_doi.normaliza(s["doi"]): s["id"] for s in d["sementes"]
                            if s.get("doi")}}
