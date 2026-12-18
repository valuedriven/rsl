"""Esquema do adaptador e o lastro de cada capacidade.

As capacidades de `[adaptador]` apontam um elemento de `[[sintaxe]]` ou de
`[[regras_de_montagem]]`; o estado de cada uma é calculado da situação desse elemento. O
lastro é o que a estratégia pode usar: capacidade medida ou documentada. As variantes, o
plural e o teto completam a validação do que o adaptador declara.
"""

import re

from ..dominio.revocacao import T_R_ESCADA
from . import esquema as A
from ..erros import ProtocoloInvalido


# --------------------------------------------------------------------- vocabulário
def _capacidade(fonte, nome):
    """A capacidade declarada no `[adaptador]`, com o estado calculado, ou None."""
    return (fonte.get("dado", {}).get("adaptador") or {}).get(nome)


def _capacidade_ativa(fonte, nome):
    """O adaptador aplica só a capacidade de estado `medido` ou `documentado`."""
    item = _capacidade(fonte, nome)
    return bool(item) and item["estado"] in A.ESTADOS_APLICAVEIS


def sem_lastro(fonte, nome, uso):
    """(capacidade, estado, uso, elemento, sondagem) da capacidade usada pela estratégia e
    não aplicável (não declarada, ou de estado fora de `medido` e `documentado`); None quando
    tem lastro."""
    if _capacidade_ativa(fonte, nome):
        return None
    item = _capacidade(fonte, nome) or {}
    calc = (fonte.get("capacidades") or {}).get(nome) or {}
    return (nome, item.get("estado", "não declarada"), uso, item.get("elemento"),
            calc.get("sondagem"))


def mensagem_sem_lastro(faltas, sigla):
    """O texto da reprovação, uma capacidade por item: a capacidade, o estado, o campo da
    estratégia que a usa e a sondagem que a sustentaria."""
    partes = []
    for nome, estado, uso, elemento, sondagem in faltas:
        if nome == "negacao":
            if sondagem:
                apoio = (f"a negação da base {sigla} deve ser declarada e verificada na "
                         f"fonte oficial ou por sondagem: roteiro em `python3 -m rsl buscas "
                         f"sondar --base {sigla} --sondagem {sondagem}`; registrar com "
                         f"`python3 -m rsl buscas sondar --base {sigla} --sondagem {sondagem} "
                         f"--retorno …`")
            elif elemento:
                apoio = (f"a negação da base {sigla} deve ser declarada e verificada na "
                         f"fonte oficial ou por sondagem (sustentada por {elemento!r}, sem "
                         f"sondagem)")
            else:
                apoio = (f"a negação da base {sigla} deve ser declarada e verificada na "
                         f"fonte oficial ou por sondagem (não declarada no `[adaptador]`)")
            partes.append(f"{uso} exige a capacidade {nome!r} medida ou documentada (estado "
                          f"atual: {estado}; {apoio})")
            continue
        apoio = (f"sustentada por {elemento!r}, cuja sondagem {sondagem} não tem resultado "
                 f"de medição — roteiro em `python3 -m rsl buscas sondar --base {sigla} "
                 f"--sondagem {sondagem}`; registrar com `python3 -m rsl buscas sondar "
                 f"--base {sigla} --sondagem {sondagem} --retorno …`"
                 if sondagem else
                 f"sustentada por {elemento!r}, sem sondagem" if elemento else
                 "não declarada no `[adaptador]`")
        partes.append(f"{uso} exige a capacidade {nome!r} medida ou documentada (estado "
                      f"atual: {estado}; {apoio})")
    return "; ".join(partes)


def _exige_capacidade(fonte, nome, uso, faltas=None):
    """Reprova o uso de uma capacidade sem lastro; com `faltas`, acumula em vez de reprovar
    (a composição de uma base bloqueada segue para o roteiro das sondagens e o registro).
    Nomeada para que o autoteste desligue o bloqueio."""
    falta = sem_lastro(fonte, nome, uso)
    if falta is None:
        return
    if faltas is not None:
        if falta not in faltas:
            faltas.append(falta)
        return
    raise ProtocoloInvalido(A.T_ADAPTADOR_CAPACIDADES.get(nome, A.T_ADAPTADOR),
                            mensagem_sem_lastro([falta], fonte["sigla"]), fonte["doc"])


def linhas_da_prosa(texto):
    """As linhas de um campo de `[prosa]`, numeradas a partir de 1 na primeira linha do
    texto: a quebra que abre a string literal de várias linhas não conta."""
    return texto.splitlines()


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
            raise ProtocoloInvalido(A.FR_PROSA, f"{onde}, linha {n}: título "
                                                f"{linha.strip()[:60]!r} quebraria o "
                                                f"esqueleto: o título é gerado", doc)
        if linha.strip().startswith(A.LINHA_EXECUCAO):
            raise ProtocoloInvalido(A.FR_PROSA, f"{onde}, linha {n}: a linha "
                                                f"`{A.LINHA_EXECUCAO}` só vem da fonte "
                                                f"(`[execucao] forma`)", doc)



def _valida_adaptador(dado, nomes, doc):
    """Capacidades de `[adaptador]`: cada uma aponta um elemento existente de `[[sintaxe]]`
    ou de `[[regras_de_montagem]]` (o esquema fechado já exigiu `elemento` e recusou
    `estado` declarado)."""
    for cap, item in (dado.get("adaptador") or {}).items():
        if cap not in A.CAPACIDADES:
            continue                    # o esquema fechado já reprovou
        elemento_existente(cap, item["elemento"], nomes, doc)


def elemento_existente(cap, elemento, nomes, doc):
    """O elemento que sustenta a capacidade existe. Nomeada para que o autoteste a desligue."""
    if elemento not in nomes:
        raise ProtocoloInvalido(A.T_ADAPTADOR_CAPACIDADES[cap],
                                f"{cap!r}: `elemento` {elemento!r} não existe em [[sintaxe]] "
                                f"nem em [[regras_de_montagem]]", doc)


def capacidades_calculadas(dado, situacao, sondagem_de):
    """{capacidade: {estado, elemento, situacao, sondagem}}: o estado de cada capacidade,
    calculado da situação do elemento que a sustenta."""
    saida = {}
    for cap, item in (dado.get("adaptador") or {}).items():
        el = item["elemento"]
        sit = situacao[el]
        saida[cap] = {"estado": A.ESTADO_DA_SITUACAO[sit], "elemento": el, "situacao": sit,
                      "sondagem": sondagem_de.get(el)}
    return saida


def _valida_variantes(variantes, escada, sintaxe, doc):
    """Cada variante: título único, degrau da escada do protocolo e da classe (só nas classes
    que o exigem), disparo da classe, categoria do degrau sustentada na base e forma sem
    título. O tipo e o domínio dos campos já vêm do esquema."""
    T = A.T_VARIANTES
    degraus = {x["degrau"]: x for x in (escada or [])}
    sustentadas = {s["categoria"] for s in sintaxe if s["situacao"] != "inexistente"}
    titulos = []
    for v in variantes:
        onde = f"variante {v['titulo']!r}"
        if v["titulo"] in titulos:
            raise ProtocoloInvalido(T, f"{onde}: `titulo` repetido", doc)
        titulos.append(v["titulo"])
        classe, degrau = v["classe"], v.get("degrau")
        admitidos = A.DISPAROS_DA_CLASSE[classe]
        if v["disparo"] not in admitidos:
            raise ProtocoloInvalido(T, f"{onde}: `disparo` {v['disparo']!r} incoerente com a "
                                       f"classe {classe!r}; admitidos: {list(admitidos)}", doc)
        if classe not in A.CLASSES_COM_DEGRAU:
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
                                           f"'{T_R_ESCADA.exibicao}'", doc)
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
    dominio = A.D_PLURAL_F.dominio
    if isinstance(plural, str):
        if plural not in dominio:
            raise ProtocoloInvalido(A.D_PLURAL_F, f"plural {plural!r} fora do domínio; "
                                                  f"admitidos: {list(dominio)}", doc)
        return {i: plural for i in idiomas_base}
    fora = {k: v for k, v in plural.items() if v not in dominio}
    if fora:
        raise ProtocoloInvalido(A.D_PLURAL_F, f"plural {fora} fora do domínio; admitidos: "
                                              f"{list(dominio)}", doc)
    faltam = [i for i in idiomas_base if i not in plural]
    if faltam:
        raise ProtocoloInvalido(A.D_PLURAL_F, f"plural sem valor para {faltam}", doc)
    return {i: plural[i] for i in idiomas_base}


def _teto(valor, doc):
    if valor == A.TETO_NENHUM:
        return None
    if isinstance(valor, int) and valor > 0:
        return valor
    raise ProtocoloInvalido(A.D_TETO_F, f"teto {valor!r} não é inteiro positivo de "
                                        f"caracteres nem {A.TETO_NENHUM!r}", doc)
