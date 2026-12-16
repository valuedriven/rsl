"""Protocolo de busca legível: o Markdown montado dos dez arquivos TOML de `[protocolo]`.

`protocolo gerar` é a única via de escrita de `[relato] protocolo`. O documento é saída:
nenhum subcomando lê valor dele, e `protocolo validar` reprova o que difere da geração a
partir dos arquivos correntes. Ordem e títulos vêm de `dominio.SECOES_LEGIVEIS`; o nome de
cada tabela é o da gramática. O documento
nomeia chaves, nunca caminhos configurados.
"""

import difflib

from . import modelo as M
from .config import rotulo as rotulo_de_chave
from .dominio import SECOES_LEGIVEIS, TITULOS_DE_REMISSAO, le_arquivo
from .dominio.analise import (F_A_AVALIACAO, F_A_BUSCA_RETROSPECTIVA, F_A_COBERTURA,
                              F_A_FORMALIZACAO, F_A_GRANULARIDADE, F_A_LIMITACOES,
                              F_A_RASTREABILIDADE, F_A_SINTESE, T_A_AUSENCIAS, T_A_NIVEIS,
                              T_A_REGISTROS, T_A_VERSAO)
from .dominio.controle_terminologico import (CAB_QUADRO, I_CT, LINHAS_CT, NIVEL_CT,
                                             T_CT_INSTRUMENTOS, T_CT_QUADROS)
from .dominio.criterios import T_C_CRITERIOS
from .dominio.esquema import CHAVES_PROTOCOLO
from .dominio.expressoes import T_E_EXPRESSOES, T_E_NOTAS, T_E_PARAMETROS, T_E_STRINGS
from .dominio.fontes import (MARCA_ORDEM, SUFIXO_ORDEM, TITULO_ACERVOS,
                             TITULO_ACERVOS_PESSOAIS, TITULO_SEMENTES, T_F_BASES)
from .dominio.geral import (F_G_ABORDAGEM, F_G_AGENCIAS, F_G_CODIGO, F_G_EQUIPE,
                            F_G_OBJETO_ESTUDO, F_G_PROJETO, F_G_TEMATICA, F_G_TITULO,
                            F_G_VINCULO, T_G_BIBLIOTECAS, T_G_ESTUDOS, T_G_OBRAS,
                            T_G_RECORTES)
from .dominio.instrumentos import T_I_FERRAMENTAS, T_I_INSTRUMENTOS
from .dominio.procedimentos import T_P_PROCEDIMENTOS
from .dominio.questoes import I_FCT, T_Q_ESPECIFICAS, T_Q_FACETAS
from .dominio.revocacao import T_R_DIMENSOES, T_R_ESCADA
from .arquivos import grava
from .saida import Saida

CHAVE = "relato.protocolo"
CHAVE_MODELO = "gestao.modelo_protocolo"
ROTULO_MODELO = rotulo_de_chave(CHAVE_MODELO)
CMD_GERAR = "python3 -m rsl protocolo gerar --gravar"
SIM, NAO = "Sim", "Não"


def _celula(valor):
    """Uma célula de tabela Markdown: a barra vertical se escapa e a quebra de linha vira
    espaço, para a linha não se partir."""
    return " ".join(str(valor).split()).replace("|", "\\|")


def _tabela(cabecalho, linhas):
    saida = ["| " + " | ".join(cabecalho) + " |", "| " + " | ".join("---" for _ in cabecalho) + " |"]
    saida += ["| " + " | ".join(_celula(c) for c in linha) + " |" for linha in linhas]
    return "\n".join(saida)


def _titulo(nivel, texto):
    return f"{'#' * nivel} {texto}"


def _lista(itens):
    return ", ".join(itens)


def _codigo(texto):
    return f"`{texto}`"


# --------------------------------------------------------------------- por seção
# Cada função recebe o dado do arquivo e devolve os blocos (parágrafos, listas, tabelas) que
# vêm sob o título; sem bloco, a seção opcional vazia não aparece.
def _questao_geral(d):
    return [f"- QGR: {d['questao_geral'].strip()}", d["estrutura"].strip()]


def _especificas(d):
    return ["\n".join(f"- {q['id']}: {q['texto']}" for q in d["especificas"])]


def _facetas(d):
    return [_tabela(("Id faceta", "Faceta", "Âncora obrigatória"),
                    [(f["id"], f["nome"], SIM if f["ancora"] else NAO) for f in d["facetas"]])]


def _quadros(d):
    """Um quadro por faceta, sob `### QTn (FCTn)`, com o cabeçalho e as linhas da gramática."""
    blocos = []
    for q in d["quadros"]:
        numero = q["faceta"].removeprefix(I_FCT.prefixo)
        blocos.append(_titulo(NIVEL_CT, f"{I_CT.prefixo}{numero} ({q['faceta']})"))
        idiomas = list(q[LINHAS_CT[0].interno])
        linhas = [(f"*{r.texto}*", *(_lista(q[r.interno][i]) for i in idiomas))
                  for r in LINHAS_CT]
        blocos.append(_tabela((CAB_QUADRO, *idiomas), linhas))
    return blocos


def _instrumentos_ct(d):
    return [_tabela(("Sigla", "Instrumento", "Modo", "Caminho", "Idiomas", "FCTs"),
                    [(i["sigla"], i["instrumento"], i["modo"], i["caminho"],
                      _lista(i["idiomas"]), _lista(i["facetas"])) for i in d["instrumentos"]])]


def _strings(d):
    return [_tabela(("ID String", "Faceta", "String"),
                    [(s["id"], s["faceta"], s["string"]) for s in d["strings"]])]


def _expressoes(d):
    return [_tabela(("ID", "Expressão", "Finalidade", "Modo de execução", "Uso dos resultados"),
                    [(e["id"], e["composicao"], e["finalidade"], e["modo_execucao"],
                      e["uso_resultados"]) for e in d["expressoes"]])]


def _notas(d):
    notas = d.get("notas", [])
    return [_tabela(("Item", "Regra operacional"), [(n["item"], n["regra"]) for n in notas])] \
        if notas else []


def _parametros(d):
    itens = d.get("parametros", [])
    return [_tabela(("Parâmetro", "Valor", "Uso"),
                    [(_codigo(p["parametro"]), p["valor"], p["uso"]) for p in itens])] \
        if itens else []


def _criterios(d):
    return [_tabela(("ID critério", "Dimensão", "Ação", "Critério", "Justificativa"),
                    [(c["id"], c["dimensao"], c["acao"], c["criterio"], c["justificativa"])
                     for c in d["criterios"]])]


def _dimensoes(d):
    return [_tabela(("Dimensão", "Situação do projeto", "Orientação", "Onde se materializa"),
                    [(x["id"], x["situacao"], x["orientacao"], x["onde"])
                     for x in d["dimensoes"]]),
            f"Orientação geral: {d['orientacao_geral']}."]


def _escada(d):
    degraus = d.get("escada", [])
    if not degraus:
        return []
    blocos = [_tabela(("Degrau", "Classe", "Ajuste", "Categoria de sintaxe", "Efeito esperado"),
                      [(x["degrau"], x["classe"], x["ajuste"], _codigo(x["categoria"]),
                        x["efeito"]) for x in degraus])]
    if d.get("escada_ordem", "").strip():
        blocos.append(f"Ordem: {d['escada_ordem'].strip()}")
    if d.get("escada_regra", "").strip():
        blocos.append(f"Regra de decisão: {d['escada_regra'].strip()}")
    return blocos


def _bases(d):
    return [_tabela(("ID Base", "Sigla", "Nome da base", "Justificativa"),
                    [(b["id"], b["sigla"], b["nome"], b["justificativa"]) for b in d["bases"]]),
            f"{MARCA_ORDEM}: {d['ordem_execucao'].strip()}{SUFIXO_ORDEM}",
            f"Via de acesso: {d['via_de_acesso'].strip()}"]


def _campo(nome):
    """Seção de um campo de prosa do nível do arquivo; vazio, a seção não aparece."""
    def blocos(d):
        texto = d.get(nome, "").strip()
        return [texto] if texto else []
    return blocos


def _campo_parametro(nome):
    """Seção de um campo de prosa de `[parametros]` em `[protocolo] analise`."""
    def blocos(d):
        texto = d.get("parametros", {}).get(nome, "").strip()
        return [texto] if texto else []
    return blocos


def _identificacao(d):
    return [_tabela(("Campo", "Valor"), [
        (F_G_TITULO.exibicao, d["titulo"]),
        (F_G_VINCULO.exibicao, d["vinculo_institucional"]),
        (F_G_AGENCIAS.exibicao, d["agencias_fomento"]),
        (F_G_PROJETO.exibicao, d["projeto_pesquisa"]),
        (F_G_CODIGO.exibicao, d["codigo_interno"]),
        (F_G_EQUIPE.exibicao, d["equipe_executiva"]),
    ])]


def _lista_de_campo(chave, campo):
    """Lista de itens, um por linha, de um campo de cada registro da tabela."""
    def blocos(d):
        itens = [x[campo] for x in d.get(chave, [])]
        return ["\n".join(f"- {x}" for x in itens)] if itens else []
    return blocos


def _recortes(d):
    itens = [f"- {r['nome']}: {r['descricao']}" for r in d.get("recortes", [])]
    return ["\n".join(itens)] if itens else []


def _niveis_formalizacao(d):
    return [_tabela(("ID", "Nível", "Descrição"),
                    [(n["id"], n["nome"], n["descricao"])
                     for n in d["parametros"]["niveis_formalizacao"]])]


def _ausencias(d):
    return ["\n".join(f"- {a['distincao']}" for a in d["ausencias"])]


def _registros(d):
    return ["\n".join(f"- {r['item']}" for r in d["registros"])]


def _versoes(d):
    return ["\n".join(f"- {v['regra']}" for v in d["versoes"])]


def _procedimentos(d):
    return [_tabela(("ID", "Etapa", "Ação operacional", "Registro", "Ferramenta"),
                    [(p["id"], p["etapa"], p["acao"], _lista(p["registro"]),
                      _lista(p["ferramenta"])) for p in d["procedimentos"]])]


def _instrumentos(d):
    return [_tabela(("ID", "Instrumento", "Conteúdo mínimo"),
                    [(i["id"], i["instrumento"], i["conteudo_minimo"])
                     for i in d["instrumentos"]])]


def _ferramentas(d):
    return [_tabela(("ID", "Ferramenta", "Uso previsto", "Controle"),
                    [(f["id"], f["ferramenta"], f["uso_previsto"], f["controle"])
                     for f in d["ferramentas"]])]


# Título da seção (de `SECOES_LEGIVEIS`) → o que ela traz. Seção sem entrada é só título.
# A seção sem título (título vazio) traz a tabela da identificação logo após o marcador.
CORPO = {
    "": _identificacao,
    F_G_TEMATICA.exibicao: _campo("tematica"),
    F_G_ABORDAGEM.exibicao: _campo("abordagem"),
    F_G_OBJETO_ESTUDO.exibicao: _campo("objeto_estudo"),
    T_G_OBRAS.exibicao: _lista_de_campo("obras_referencia", "referencia"),
    T_G_BIBLIOTECAS.exibicao: _lista_de_campo("bibliotecas", "descricao"),
    T_G_ESTUDOS.exibicao: _lista_de_campo("estudos_iniciais", "referencia"),
    T_G_RECORTES.exibicao: _recortes,
    "Questão geral de revisão": _questao_geral,
    T_Q_ESPECIFICAS.exibicao: _especificas,
    T_Q_FACETAS.exibicao: _facetas,
    T_CT_QUADROS.exibicao: _quadros,
    T_CT_INSTRUMENTOS.exibicao: _instrumentos_ct,
    T_E_STRINGS.exibicao: _strings,
    T_E_EXPRESSOES.exibicao: _expressoes,
    T_E_NOTAS.exibicao: _notas,
    T_E_PARAMETROS.exibicao: _parametros,
    T_C_CRITERIOS.exibicao: _criterios,
    T_R_DIMENSOES.exibicao: _dimensoes,
    T_R_ESCADA.exibicao: _escada,
    T_F_BASES.exibicao: _bases,
    TITULO_ACERVOS: _campo("acervos_especiais"),
    TITULO_ACERVOS_PESSOAIS: _campo("acervos_pessoais"),
    TITULO_SEMENTES: _campo("conjunto_semente"),
    T_P_PROCEDIMENTOS.exibicao: _procedimentos,
    T_I_INSTRUMENTOS.exibicao: _instrumentos,
    T_I_FERRAMENTAS.exibicao: _ferramentas,
    "Extração dos dados": _campo("extracao"),
    F_A_AVALIACAO.exibicao: _campo("avaliacao_validacao"),
    F_A_LIMITACOES.exibicao: _campo("limitacoes"),
    F_A_SINTESE.exibicao: _campo("sintese"),
    F_A_BUSCA_RETROSPECTIVA.exibicao: _campo("busca_retrospectiva"),
    F_A_RASTREABILIDADE.exibicao: _campo("rastreabilidade"),
    F_A_COBERTURA.exibicao: _campo_parametro("cobertura_conceitual"),
    F_A_GRANULARIDADE.exibicao: _campo_parametro("granularidade"),
    F_A_FORMALIZACAO.exibicao: _campo_parametro("formalizacao"),
    T_A_NIVEIS.exibicao: _niveis_formalizacao,
    T_A_AUSENCIAS.exibicao: _ausencias,
    T_A_REGISTROS.exibicao: _registros,
    T_A_VERSAO.exibicao: _versoes,
}


def dados_do_protocolo(textos):
    """O dado de cada arquivo, pelo esquema da gramática (ProtocoloInvalido se algum não lê)."""
    return {c: le_arquivo(c, textos[c]) for c in CHAVES_PROTOCOLO}


def _bloco_da_secao(secao, dados):
    """O bloco Markdown de uma seção: o título (se há) e o corpo; "" para opcional vazia."""
    corpo = CORPO.get(secao.titulo)
    partes = corpo(dados[secao.chave]) if corpo else []
    if secao.opcional and not partes:
        return ""
    blocos = []
    if secao.titulo:
        blocos.append(_titulo(secao.nivel, secao.titulo))
    blocos += partes
    return "\n\n".join(blocos)


def monta(textos, modelo, *, conferir_falta=True, resolver=True):
    """O protocolo consolidado legível, a partir dos textos dos dez arquivos (`{chave:
    texto}`) e do texto do modelo (`[gestao] modelo_protocolo`)."""
    if modelo is None:
        raise M.ProtocoloInvalido(
            ROTULO_MODELO, "modelo ausente; o protocolo legível precisa do arquivo de "
            "`[gestao] modelo_protocolo`")
    dados = dados_do_protocolo(textos)

    def render(secao):
        return _bloco_da_secao(secao, dados)

    return M.monta(modelo, SECOES_LEGIVEIS, ROTULO_MODELO, render,
                   remissoes=TITULOS_DE_REMISSAO, secao_remissao="protocolo",
                   conferir_falta=conferir_falta, resolver=resolver)


# ------------------------------------------------------------ conferência e geração
def problema_do_gerado(ctx, ligada=True):
    """Texto do problema se `[relato] protocolo` não é o que a geração produz (ou não existe);
    None se confere. `ligada=False` desliga a conferência, para o autoteste provar que o caso
    da edição à mão falha sem ela."""
    if not ligada:
        return None
    modelo = ctx.texto_modelo_protocolo
    if modelo is None:
        return ("`[gestao] modelo_protocolo` não existe; o modelo do protocolo legível é "
                "fonte — criá-lo e gerar com "
                f"`{CMD_GERAR}`")
    novo = monta(ctx.arquivos_do_protocolo, modelo)
    atual = ctx.texto_relato
    if atual is None:
        return ("`[relato] protocolo` não existe; o protocolo legível é saída — gerar com "
                f"`{CMD_GERAR}`")
    if atual == novo:
        return None
    a, b = atual.splitlines(), novo.splitlines()
    k = next((i for i, (x, y) in enumerate(zip(a + [None] * len(b), b + [None] * len(a)), 1)
              if x != y), 1)
    return (f"`[relato] protocolo` difere da geração a partir da linha {k}; o protocolo "
            f"legível é saída — corrigir o arquivo de `[protocolo]` e gerar com `{CMD_GERAR}`")


def _diferenca(atual, novo, limite=40):
    linhas = list(difflib.unified_diff((atual or "").splitlines(), novo.splitlines(),
                                       "gravado", "gerado", lineterm="", n=0))
    saida = [f"  {x[:160]}" for x in linhas[:limite]]
    if len(linhas) > limite:
        saida.append(f"  … mais {len(linhas) - limite} linha(s) de diferença")
    return saida


def gera(ctx, gravar=False, saida=print):
    """Ensaio (diferença) ou gravação do protocolo legível. Devolve o código de saída."""
    novo = monta(ctx.arquivos_do_protocolo, ctx.texto_modelo_protocolo)
    atual = ctx.texto_relato
    rotulo = "[relato] protocolo"
    if atual == novo:
        saida(f"Sem diferença: `{rotulo}` é o gerado; nada mudaria e nada foi gravado.")
        return Saida.OK
    saida(f"`{rotulo}` {'não existe' if atual is None else 'difere do gerado'}:")
    for linha in _diferenca(atual, novo):
        saida(linha)
    if not gravar:
        saida("Ensaio: nada foi gravado.")
        return Saida.REPROVADO
    # Relê os arquivos e o modelo do disco imediatamente antes de gravar: o que mudou depois
    # da leitura recusa a gravação, e a edição do pesquisador não se perde.
    r = releitura(ctx)
    modelo_r = r.texto_modelo_protocolo
    if modelo_r is None or monta(r.arquivos_do_protocolo, modelo_r) != novo:
        saida("Gravação recusada: um arquivo de `[protocolo]` ou o modelo mudou durante a "
              "execução. Nada foi gravado.")
        return Saida.REPROVADO
    caminho = ctx.config.caminho(CHAVE)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    grava(caminho, novo)
    saida(f"Gravado: {ctx.config.valor(CHAVE)}")
    return Saida.OK


def releitura(ctx):
    """Contexto que relê do disco os dez arquivos e o modelo (o autoteste injeta a mudança
    entre a leitura e a gravação por aqui). O modelo injetado em memória no contexto não é
    trocado pelo arquivo configurado: é a fonte da cópia do autoteste."""
    from .contexto import Contexto                                  # noqa: PLC0415
    novo = Contexto(ctx.config)
    if ctx.modelo_em_memoria:
        novo = novo.com_modelo_protocolo(ctx.texto_modelo_protocolo)
    return novo


def cmd_gerar(ctx, a):
    return gera(ctx, gravar=a.gravar)
