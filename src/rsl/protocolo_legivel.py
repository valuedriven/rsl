"""Protocolo de busca legível: o Markdown montado dos dez arquivos TOML de `[protocolo]`.

`protocolo gerar` é a única via de escrita de `[relato] protocolo`. O documento é saída:
nenhum subcomando lê valor dele, e `protocolo validar` reprova o que difere da geração a
partir dos arquivos correntes. Ordem e títulos vêm de `dominio.SECOES_LEGIVEIS`; o nome de
cada tabela é o da gramática. O documento
nomeia chaves, nunca caminhos configurados.
"""

from . import modelo as M
from . import saida_gerada as SG
from .config import rotulo as rotulo_de_chave
from .dominio import SECOES_LEGIVEIS, TITULOS_DE_REMISSAO, le_arquivo
from .dominio.controle_terminologico import CAB_QUADRO, I_CT, LINHAS_CT, NIVEL_CT
from .dominio.esquema import CHAVES_PROTOCOLO
from .dominio.expressoes import ID_STR_EXCLUIDOS, exclusao_de
from .dominio.fontes import MARCA_ORDEM, SUFIXO_ORDEM
from .dominio.geral import (F_G_AGENCIAS, F_G_CODIGO, F_G_EQUIPE, F_G_PROJETO,
                            F_G_TITULO, F_G_VINCULO)
from .dominio.questoes import I_FCT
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
    """Um quadro por faceta, sob `#### QTn (FCTn)`, com o cabeçalho e as linhas da gramática."""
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


def _expressoes(d, dados=None):
    exclusao = bool(dados and exclusao_de(dados.get("controle_terminologico")))
    sufixo = f" AND NOT ({ID_STR_EXCLUIDOS})" if exclusao else ""
    return [_tabela(("ID", "Expressão", "Finalidade", "Modo de execução", "Uso dos resultados"),
                    [(e["id"], e["composicao"] + sufixo, e["finalidade"], e["modo_execucao"],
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


# Id da seção (de `SECOES_LEGIVEIS`) → o que ela traz. Seção sem entrada é só título.
# A seção sem título (id `identificacao`) traz a tabela da identificação logo após o marcador.
CORPO = {
    "identificacao": _identificacao,
    "tematica": _campo("tematica"),
    "abordagem": _campo("abordagem"),
    "objeto_estudo": _campo("objeto_estudo"),
    "obras_referencia": _lista_de_campo("obras_referencia", "referencia"),
    "bibliotecas": _lista_de_campo("bibliotecas", "descricao"),
    "estudos_iniciais": _lista_de_campo("estudos_iniciais", "referencia"),
    "recortes": _recortes,
    "questao_geral": _questao_geral,
    "questoes_especificas": _especificas,
    "facetas": _facetas,
    "quadros_terminologicos": _quadros,
    "instrumentos_ct": _instrumentos_ct,
    "strings": _strings,
    "expressoes": _expressoes,
    "notas_operacionais": _notas,
    "parametros_qualidade": _parametros,
    "criterios": _criterios,
    "dimensoes": _dimensoes,
    "escada": _escada,
    "bases": _bases,
    "acervos": _campo("acervos_especiais"),
    "acervos_pessoais": _campo("acervos_pessoais"),
    "sementes": _campo("conjunto_semente"),
    "procedimentos": _procedimentos,
    "instrumentos": _instrumentos,
    "ferramentas": _ferramentas,
    "extracao": _campo("extracao"),
    "avaliacao_validacao": _campo("avaliacao_validacao"),
    "limitacoes": _campo("limitacoes"),
    "sintese": _campo("sintese"),
    "busca_retrospectiva": _campo("busca_retrospectiva"),
    "rastreabilidade": _campo("rastreabilidade"),
    "cobertura_conceitual": _campo_parametro("cobertura_conceitual"),
    "granularidade": _campo_parametro("granularidade"),
    "formalizacao": _campo_parametro("formalizacao"),
    "niveis_formalizacao": _niveis_formalizacao,
    "ausencias": _ausencias,
    "registros": _registros,
    "versoes": _versoes,
}


def dados_do_protocolo(textos):
    """O dado de cada arquivo, pelo esquema da gramática (ProtocoloInvalido se algum não lê)."""
    return {c: le_arquivo(c, textos[c]) for c in CHAVES_PROTOCOLO}


def _bloco_da_secao(secao, dados):
    """O bloco Markdown de uma seção: o título (se há) e o corpo; "" para opcional vazia."""
    corpo = CORPO.get(secao.id)
    if secao.id == "expressoes":
        partes = _expressoes(dados[secao.chave], dados)
    else:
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
    return SG.problema_do_defasado(
        ctx.texto_relato, novo, chave=CHAVE, comando=CMD_GERAR, fonte="protocolo",
        assunto="o protocolo legível")


def _monta_do_contexto(ctx):
    """O protocolo legível do contexto; None se o modelo ausente impede a montagem na
    releitura (o modelo ausente na geração reprova ao levantar em `monta`)."""
    textos = ctx.arquivos_do_protocolo
    modelo = ctx.texto_modelo_protocolo
    return None if modelo is None else monta(textos, modelo)


def gera(ctx, gravar=False, saida=print):
    """Ensaio (diferença) ou gravação do protocolo legível. Devolve o código de saída."""
    textos = ctx.arquivos_do_protocolo
    if ctx.texto_modelo_protocolo is None:
        monta(textos, None)
    return SG.gera(
        ctx, gravar=gravar, saida=saida, chave=CHAVE, montador=_monta_do_contexto,
        comando=CMD_GERAR, fonte="protocolo", assunto="o protocolo legível",
        texto_atual=lambda: ctx.texto_relato, releitura=releitura)


def releitura(ctx):
    """Contexto que relê do disco os dez arquivos e o modelo (o autoteste injeta a mudança
    entre a leitura e a gravação por aqui). O modelo injetado em memória no contexto não é
    trocado pelo arquivo configurado: é a fonte da cópia do autoteste."""
    def preserva(novo, antigo):
        if antigo.modelo_em_memoria:
            return novo.com_modelo_protocolo(antigo.texto_modelo_protocolo)
        return novo
    return SG.releitura(ctx, preserva)


def cmd_gerar(ctx, a):
    return gera(ctx, gravar=a.gravar)
