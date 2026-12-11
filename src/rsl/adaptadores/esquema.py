"""Forma da pasta da base e do resultado de sondagem registrado.

Cada base tem a sua pasta (`[execucao] buscas`, padrão com `{sigla}`), fechada, com arquivos
de nome fixo: três TOML de esquema fechado, que se editam e formam a fonte do procedimento de
busca, cada um com uma natureza; o procedimento, SAÍDA de `buscas gerar`, sem gramática de
leitura; e, depois da primeira execução importada, o `execucoes.toml`, escrito só pelo fluxo
de execução. O `sondagens.toml` guarda o roteiro editado e, no bloco do fim, os resultados
registrados. Nenhum valor de base entra aqui: só a forma.

O que `sondagens`, `dados` e `busca` usam se lê na interface do pacote
(`adaptadores/__init__.py`); fora de `adaptadores/` não se importa este módulo.
"""

import re

from ..dominio.esquema import (CampoCalculado, CampoFonte, EXIGIDO, FONTE, FrasePadrao,
                               Identificador, Marcador, OPCIONAL, SONDAGEM, TabelaFonte)
from ..dominio.comum import EXPRESSAO_CONTROLE
from ..dominio.controle_terminologico import MARCADOR_DOI
from ..dominio.expressoes import I_EB, I_STR, PAPEL_CONTROLE, PAPEL_EXECUTADA
from ..dominio.questoes import I_FCT
from ..dominio.revocacao import CATEGORIAS


# ======================================================== fonte do procedimento de busca
# Cada base tem a sua pasta (`[execucao] buscas`, padrão com `{sigla}`), fechada, com
# arquivos de nome fixo: três TOML de esquema fechado, que se editam e formam a fonte do
# procedimento de busca, cada um com uma natureza; o procedimento, SAÍDA de `buscas gerar`,
# sem gramática de leitura; e, depois da primeira execução importada, o `execucoes.toml`,
# escrito só pelo fluxo de execução. A prosa fica na tabela `[prosa]` de cada arquivo.
# Nenhum valor de base entra aqui: só a forma.
F = FONTE

# Arquivos da pasta da base: papel → (nome fixo, natureza). Os três primeiros se editam; o
# procedimento é saída de geração; o registro das execuções é escrito só pelo fluxo de
# execução e pode faltar.
ARQUIVOS_DA_PASTA = {
    "adaptador": ("adaptador.toml", "o que a base faz: elementos de sintaxe, regras de "
                                    "montagem, capacidades e as notas de sintaxe"),
    "sondagens": ("sondagens.toml", "os roteiros das sondagens (editados) e, no bloco "
                                    "delimitado do fim, os resultados registrados (gravados "
                                    "só por `buscas sondar`)"),
    "estrategia": ("estrategia.toml", "o que se decide fazer na base: critérios, cobertura, "
                                      "redução, composição, consultas de campo, "
                                      "subconjuntos, radical, curadas, execução, sementes, "
                                      "ressalvas e a prosa de execução"),
    "procedimento": ("procedimento.md", "o procedimento de busca, saída de `busca "
                                        "gerar`; não se edita"),
    "execucoes": ("execucoes.toml", "as execuções registradas, em `[[execucoes]]`; gravado "
                                    "só pelo fluxo de execução e ausente enquanto a base não "
                                    "tem execução"),
}
ARQUIVOS_EDITAVEIS = ("adaptador", "sondagens", "estrategia")
ARQUIVOS_OPCIONAIS = ("execucoes",)
# Escrito só pelo fluxo de execução, e não por geração: o contrato o apresenta com essa
# natureza, distinta da do `procedimento.md`.
ARQUIVOS_DO_FLUXO = ("execucoes",)
NOMES_DA_PASTA = tuple(nome for nome, _ in ARQUIVOS_DA_PASTA.values())


def arquivo(papel):
    """O nome fixo do arquivo da pasta da base com o `papel` dado."""
    return ARQUIVOS_DA_PASTA[papel][0]


# Distribuição das tabelas da fonte pelos arquivos editáveis: chave de primeiro nível →
# papel do arquivo. `[prosa]` se reparte por campo (`PROSA_DO_ARQUIVO`).
ARQUIVO_DA_TABELA = {
    "sintaxe": "adaptador", "regras_de_montagem": "adaptador", "adaptador": "adaptador",
    "formas_da_base": "adaptador",
    "sondagens": "sondagens", "resultados": "sondagens",
    "ressalvas": "estrategia", "criterios": "estrategia", "cobertura": "estrategia",
    "reducao": "estrategia", "composicao": "estrategia", "consultas_de_campo": "estrategia",
    "subconjuntos": "estrategia", "radical": "estrategia", "execucao": "estrategia",
    "curadas": "estrategia", "sementes": "estrategia", "variantes": "estrategia",
    "execucoes": "execucoes",
}
# Bloco de resultados registrados no fim do `sondagens.toml`: só `buscas sondar` o grava (o
# marcador não cita comando), e o trecho anterior ao marcador de início (o roteiro) se
# preserva byte a byte.
BLOCO_RESULTADOS_INICIO = "# >>> resultados registrados — gerado; não editar"
BLOCO_RESULTADOS_FIM = "# <<< fim dos resultados registrados"
TABELA_RESULTADOS = "resultados"










# Marca do que ainda não foi apurado: valor de campo ou linha de campo de `[prosa]`.
PENDENTE = "PENDENTE"

# Situação de um elemento de sintaxe, de uma regra de montagem e estado de uma leitura de
# sondagem. A leitura de estado `nao_verificado` é a leitura inconclusiva.
SITUACOES = ("oficial", "secundaria", "medicao", "nao_verificado", "inexistente")
SITUACAO_MEDICAO, SITUACAO_NAO_VERIFICADO = "medicao", "nao_verificado"
# Situações declaradas que exigem `fonte`: a verificação documental e a ausência afirmada.
SITUACOES_COM_FONTE = ("oficial", "secundaria", "inexistente")
SITUACAO_TEXTO = {"oficial": "Verificado em fonte oficial",
                  "secundaria": "Verificado em fonte secundária",
                  "medicao": "Verificado por medição",
                  "nao_verificado": "**Não verificado**",
                  "inexistente": "**Não existe**"}
# Categorias mínimas: cada uma tem ao menos um elemento de sintaxe em toda base.
CATEGORIA_LEMATIZACAO = "lematizacao"
CATEGORIA_TRUNCAMENTO = "truncamento"
DESTINOS = ("consulta", "ancora", "interface", "local", "variante", "aproximado",
            "dispensado", "nao")
DESTINOS_COM_CLAUSULA = ("consulta", "variante")
# Operador booleano no início ou no fim de uma `clausula`: a composição põe o conector.
CONECTOR_NA_BORDA = re.compile(r"^\s*(AND|OR|NOT)\b|\b(AND|OR|NOT)\s*$", re.IGNORECASE)
DESTINO_CONSULTA = "consulta"
DESTINO_LOCAL = "local"
DESTINO_TEXTO = {"consulta": "**Sim**", "ancora": "**Sim**, por âncora",
                 "interface": "**No filtro da interface**",
                 "local": "**Localmente**, pelo ano do registro exportado",
                 "variante": "Em variante", "aproximado": "Aproximado",
                 "dispensado": "**Dispensado**", "nao": "**Não**"}
PAPEIS_CONSULTA = ("teste", "controle")
ESTATUTOS = (PAPEL_EXECUTADA, PAPEL_CONTROLE, "fidelidade", "derivada")
ESTATUTOS_COM_BLOCO = (PAPEL_EXECUTADA, PAPEL_CONTROLE, "fidelidade")

# A situação: declarada só no elemento sem sondagem; calculada no que aponta sondagem.
_DESCRICAO_SITUACAO = (
    "declarada só sem `sondagem`, em `oficial`, `secundaria`, `inexistente` ou "
    "`nao_verificado`; `medicao` declarada reprova (medição só existe por resultado "
    "registrado); com `sondagem`, declarar reprova, porque a situação é calculada; a falta "
    "de `sondagem` e de `situacao` reprova")
_DESCRICAO_SITUACAO_CALCULADA = (
    "com `sondagem`: sem resultado registrado, `nao_verificado`; com resultado, o `estado` "
    "da leitura observada, lido do roteiro no momento do cálculo")
_DESCRICAO_CITACAO_CALCULADA = (
    "`BDn/<id>` do resultado registrado da sondagem do elemento; não se declara — "
    "declarar reprova")
# Estado da capacidade, calculado da situação do elemento que a sustenta.
ESTADO_DA_SITUACAO = {"medicao": "medido", "oficial": "documentado",
                      "secundaria": "documentado", "nao_verificado": "nao_verificado",
                      "inexistente": "inexistente"}

T_RAIZ = TabelaFonte("fonte", F, "", descricao="TOML inválido ou chave fora do esquema "
                                                "reprova a base")
C_RESSALVAS = CampoFonte(T_RAIZ, "ressalvas", "lista de textos", OPCIONAL,
                         descricao="§6, uma ressalva por item")

T_SINTAXE = TabelaFonte("fonte.sintaxe", F, "sintaxe", multipla=True,
                        descricao="§1, uma linha por elemento; toda categoria mínima tem "
                                  "ao menos um elemento")
CampoFonte(T_SINTAXE, "elemento", "texto", descricao="nome repetido reprova")
D_CATEGORIA = CampoFonte(T_SINTAXE, "categoria", "texto", dominio=CATEGORIAS,
                         descricao="categoria sem elemento na base reprova")
CampoFonte(T_SINTAXE, "idioma", "texto", OPCIONAL,
           descricao="só na categoria `lematizacao`; idioma fora do quadro reprova")
D_SITUACAO = CampoFonte(T_SINTAXE, "situacao", "texto", OPCIONAL, dominio=SITUACOES,
                        descricao=_DESCRICAO_SITUACAO)
CampoFonte(T_SINTAXE, "fonte", "texto", OPCIONAL,
           descricao="fonte da verificação ou da ausência; exigida com `situacao` "
                     "declarada em `oficial`, `secundaria` ou `inexistente`")
CampoFonte(T_SINTAXE, "sondagem", "texto", OPCIONAL,
           descricao="`SDn` existente que lista o elemento; com ela, a situação e a "
                     "citação são calculadas do resultado registrado")
CampoFonte(T_SINTAXE, "sem_sondagem", "texto", OPCIONAL,
           descricao="motivo de não haver sondagem; exigido com `situacao = "
                     "\"nao_verificado\"` declarada")
CampoFonte(T_SINTAXE, "nota", "texto", OPCIONAL)
C_SITUACAO_CALCULADA = CampoCalculado(T_SINTAXE, "situacao (com sondagem)",
                                      _DESCRICAO_SITUACAO_CALCULADA)
C_CITACAO = CampoCalculado(T_SINTAXE, "citacao", _DESCRICAO_CITACAO_CALCULADA)

T_CRITERIOS_F = TabelaFonte("fonte.criterios", F, "criterios", multipla=True,
                            descricao="§2; o conjunto dos IDs tem de ser o do protocolo "
                                      "(conferência)")
CampoFonte(T_CRITERIOS_F, "ids", "lista de textos", descricao="CEn")
CampoFonte(T_CRITERIOS_F, "rotulo", "texto")
D_DESTINO = CampoFonte(T_CRITERIOS_F, "destino", "texto", dominio=DESTINOS,
                       descricao="`consulta` e `variante` exigem `clausula`")
CampoFonte(T_CRITERIOS_F, "como", "texto")
CampoFonte(T_CRITERIOS_F, "clausula", "texto", OPCIONAL,
           descricao="sintaxe literal do filtro, sem conector na borda (a composição "
                     "põe o AND); a de `consulta` é a única fonte dos filtros dos blocos")

T_COBERTURA = TabelaFonte("fonte.cobertura", F, "cobertura",
                          descricao="§3, declaração de cobertura")
CampoFonte(T_COBERTURA, "idiomas", "tabela de listas",
           descricao="FCTn = [idiomas]; faceta ou idioma desconhecido reprova")
PLURAL_EXPLICITO, PLURAL_LEMATIZACAO = "explícito", "pela lematização"
D_PLURAL_F = CampoFonte(T_COBERTURA, "plural", "texto ou tabela",
                        dominio=(PLURAL_EXPLICITO, PLURAL_LEMATIZACAO),
                        descricao="valor único, ou tabela por idioma cobrindo todos os "
                                  "idiomas da base; `pela lematização` exige elemento de "
                                  "`lematizacao` medido, com citação (conferir)")
TETO_NENHUM = "nenhum"
D_TETO_F = CampoFonte(T_COBERTURA, "teto", "inteiro ou texto", dominio=(TETO_NENHUM,),
                      descricao="inteiro positivo de caracteres ou `nenhum`")
DERIVACAO_MORFOLOGIA, DERIVACAO_RADICAL = "morfologia", "radical"
DERIVACAO_SINGULAR, DERIVACAO_PADRAO = "singular", "padrao"
D_DERIVACOES_F = CampoFonte(
    T_COBERTURA, "derivacoes", "lista de textos", OPCIONAL,
    dominio=(DERIVACAO_MORFOLOGIA, DERIVACAO_RADICAL, DERIVACAO_SINGULAR,
             DERIVACAO_PADRAO),
    descricao="classes que o adaptador usa; classe fora do domínio reprova")

# --------------------------------------------------------------- adaptador da base
# O `adaptador.toml` declara, em `[adaptador]`, as capacidades que a base usa. Cada capacidade
# aponta o elemento de `[[sintaxe]]` (ou de `[[regras_de_montagem]]`) que a sustenta, e o
# estado é calculado da situação dele (`ESTADO_DA_SITUACAO`): não se transcreve.
T_ADAPTADOR = TabelaFonte(
    "fonte.adaptador", F, "adaptador",
    descricao="capacidades que o adaptador aplica; capacidade com elemento inexistente "
              "reprova")
CAPACIDADES = ("campo", "frase", "truncamento", "numero", "vocabulario_controlado",
               "filtros", "execucao", "particao", "stemming")
ESTADOS_ADAPTADOR = ("medido", "documentado", "nao_verificado", "inexistente")
ESTADO_MEDIDO, ESTADO_DOCUMENTADO, ESTADO_NAO_VERIFICADO, ESTADO_INEXISTENTE = \
    ESTADOS_ADAPTADOR
# Estados que o adaptador aplica: a capacidade com outro estado não tem lastro.
ESTADOS_APLICAVEIS = (ESTADO_MEDIDO, ESTADO_DOCUMENTADO)
# O que, na estratégia, usa cada capacidade: o campo do `estrategia.toml` que a reprovação
# nomeia. A decisão de uso é do gerador (`Composicao._verifica_capacidades`).
USO_DA_CAPACIDADE = {
    "campo": "`[[composicao.facetas]] campo` (e o campo das consultas de campo, dos "
             "subconjuntos e da forma radical)",
    "frase": "`[composicao] aspas` ou termo composto entre aspas",
    "truncamento": "termo com `*` (subconjunto, forma radical ou `[[curadas]]`)",
    "numero": "`[cobertura] plural = \"explícito\"`",
    "vocabulario_controlado": "`[[composicao.facetas]] campo` de descritor",
    "filtros": "`[[criterios]] clausula` de destino `consulta`",
    "execucao": "`[[execucao.expressoes]]`",
    "particao": "`[execucao] forma = \"particionada\"` ou consulta acima do teto",
    "stemming": "—",
}
T_ADAPTADOR_CAPACIDADES = {}
for _cap in CAPACIDADES:
    _t = TabelaFonte(
        f"fonte.adaptador.{_cap}", F, f"adaptador.{_cap}", pai=T_ADAPTADOR,
        exigencia=OPCIONAL,
        descricao=f"capacidade `{_cap}`; o estado é calculado do elemento; usada pela "
                  f"estratégia sem estado medido ou documentado, reprova")
    CampoFonte(_t, "elemento", "texto",
               descricao="elemento de [[sintaxe]] ou de [[regras_de_montagem]] que sustenta "
                         "a capacidade; inexistente reprova")
    CampoFonte(_t, "nota", "texto", OPCIONAL,
               descricao="observação sobre o uso da capacidade")
    CampoCalculado(_t, "estado",
                   "calculado da situação do elemento: medicao → medido; oficial ou "
                   "secundaria → documentado; nao_verificado e inexistente, iguais; o "
                   "adaptador aplica só medido ou documentado; declarar reprova")
    _t.retirados["citacao"] = ("a evidência da capacidade é o elemento que a sustenta, cuja "
                               "citação é calculada do resultado registrado")
    T_ADAPTADOR_CAPACIDADES[_cap] = _t

T_REDUCAO = TabelaFonte("fonte.reducao", F, "reducao", multipla=True, exigencia=OPCIONAL,
                        minimo=0, descricao="§3, termo vigente fora dos blocos")
CampoFonte(T_REDUCAO, "faceta", "texto")
CampoFonte(T_REDUCAO, "termo", "texto")
CampoFonte(T_REDUCAO, "motivo", "texto",
           descricao="com `radical`, afirma alcance pela forma radical (conferido); com "
                     "`pendente`, lacuna em aberto")
MOTIVO_RADICAL = "radical"
MOTIVO_PENDENTE = "pendente"

T_COMPOSICAO = TabelaFonte("fonte.composicao", F, "composicao",
                           descricao="parâmetros de composição dos blocos")
D_ASPAS = CampoFonte(T_COMPOSICAO, "aspas", "texto", dominio=("todo_termo", "locucao"),
                     descricao="`locucao`: aspas só no termo com espaço ou hífen")
ASPAS_TODO_TERMO, ASPAS_LOCUCAO = D_ASPAS.dominio
D_PROXIMIDADE = CampoFonte(T_COMPOSICAO, "proximidade", "texto ou tabela",
                           dominio=("nenhum",),
                           descricao="`nenhum` ou {operador = \"NEAR\", distancia = 5}; "
                                     "com proximidade, as âncoras ficam no mesmo campo")
D_DISJUNCAO = CampoFonte(T_COMPOSICAO, "disjuncao", "texto",
                         dominio=("em_linha", "consultas_separadas"),
                         descricao="`consultas_separadas`: cada alternativa de um grupo "
                                   "com OR vira consulta própria")
DISJUNCAO_EM_LINHA, DISJUNCAO_SEPARADA = D_DISJUNCAO.dominio
# Modelo da restrição a um DOI (ex.: `DOI({doi})`), usado só pelo diagnóstico da perda.
C_DOI_MODELO = CampoFonte(
    T_COMPOSICAO, "doi", "texto", OPCIONAL,
    descricao=f"modelo da restrição a um DOI, com o marcador {MARCADOR_DOI}; sem o "
              f"marcador, reprova")
T_COMP_FACETAS = TabelaFonte("fonte.composicao.facetas", F, "composicao.facetas",
                             multipla=True, pai=T_COMPOSICAO,
                             descricao="uma por faceta do protocolo")
CampoFonte(T_COMP_FACETAS, "faceta", "texto")
CampoFonte(T_COMP_FACETAS, "campo", "texto",
           descricao="texto literal do campo, como a base o escreve; vazio = sem campo")
D_FORMA_CAMPO = CampoFonte(T_COMP_FACETAS, "forma", "texto", dominio=("envolve", "prefixa"),
                           descricao="`envolve`: campo(grupo); `prefixa`: campo em cada termo")
FORMA_ENVOLVE, FORMA_PREFIXA = D_FORMA_CAMPO.dominio
CampoFonte(T_COMP_FACETAS, "rotulo", "texto", OPCIONAL,
           descricao="nome curto da faceta no rótulo das consultas separadas")
CampoFonte(T_COMP_FACETAS, "cor", "texto", OPCIONAL, descricao="marca da faceta no texto")

T_CONSULTAS_CAMPO = TabelaFonte("fonte.consultas_de_campo", F, "consultas_de_campo",
                                multipla=True, exigencia=OPCIONAL, minimo=0,
                                descricao="cada expressão executada vira uma consulta por "
                                          "entrada, rotulada `<n><letra>`")
CampoFonte(T_CONSULTAS_CAMPO, "letra", "texto")
CampoFonte(T_CONSULTAS_CAMPO, "faceta", "texto")
CampoFonte(T_CONSULTAS_CAMPO, "string", "texto", descricao="STRn ou id de subconjunto")
CampoFonte(T_CONSULTAS_CAMPO, "campo", "texto")
CampoFonte(T_CONSULTAS_CAMPO, "rotulo", "texto")

T_SUBCONJUNTOS = TabelaFonte("fonte.subconjuntos", F, "subconjuntos", multipla=True,
                             exigencia=OPCIONAL, minimo=0,
                             descricao="termo fora da STR da faceta, e não subsumido por "
                                       "ela, reprova")
T_RADICAL = TabelaFonte("fonte.radical", F, "radical", multipla=True, exigencia=OPCIONAL,
                        minimo=0, descricao="forma radical que substitui a STR da faceta")
for _t in (T_SUBCONJUNTOS, T_RADICAL):
    CampoFonte(_t, "id", "texto", descricao="`STRn` ou `STRn<letra>`")
    CampoFonte(_t, "faceta", "texto")
    CampoFonte(_t, "campo", "texto")
    CampoFonte(_t, "termos", "lista de textos")
    CampoFonte(_t, "rotulo", "texto")

T_EXECUCAO = TabelaFonte("fonte.execucao", F, "execucao", descricao="§4")
FORMAS_EXECUCAO = ("unica", "particionada", "curada")
FORMA_EXECUCAO_TEXTO = {"unica": "única", "particionada": "particionada",
                        "curada": "curada"}
D_EXECUCAO_F = CampoFonte(T_EXECUCAO, "forma", "texto", dominio=FORMAS_EXECUCAO,
                          descricao="sem padrão; `unica` com partição necessária reprova")
T_EXPRESSOES_F = TabelaFonte("fonte.execucao.expressoes", F, "execucao.expressoes",
                             multipla=True, pai=T_EXECUCAO,
                             descricao="uma por expressão do protocolo")
CampoFonte(T_EXPRESSOES_F, "id", "texto", descricao="EBn do protocolo")
CampoFonte(T_EXPRESSOES_F, "titulo", "texto", descricao="vai a `### EBn (<titulo>)`")
CampoFonte(T_EXPRESSOES_F, "estatuto", "texto", OPCIONAL, dominio=ESTATUTOS,
           descricao="só quando difere do papel lido do protocolo")

T_REGRAS = TabelaFonte("fonte.regras_de_montagem", F, "regras_de_montagem", multipla=True,
                       exigencia=OPCIONAL, minimo=0,
                       descricao="§4, \"Como esta base exige a montagem\"")
CampoFonte(T_REGRAS, "texto", "texto")
CampoFonte(T_REGRAS, "situacao", "texto", OPCIONAL, dominio=SITUACOES,
           descricao="as mesmas exigências da situação de [[sintaxe]]")
CampoFonte(T_REGRAS, "fonte", "texto", OPCIONAL,
           descricao="as mesmas exigências da fonte de [[sintaxe]]")
CampoFonte(T_REGRAS, "sondagem", "texto", OPCIONAL)
CampoFonte(T_REGRAS, "sem_sondagem", "texto", OPCIONAL)
CampoCalculado(T_REGRAS, "situacao (com sondagem)", _DESCRICAO_SITUACAO_CALCULADA)
CampoCalculado(T_REGRAS, "citacao", _DESCRICAO_CITACAO_CALCULADA)

T_CURADAS = TabelaFonte("fonte.curadas", F, "curadas", multipla=True, exigencia=OPCIONAL,
                        minimo=0, descricao="exigida com `forma = \"curada\"`")
CampoFonte(T_CURADAS, "grupo", "texto")
CampoFonte(T_CURADAS, "consulta", "texto")
CampoFonte(T_CURADAS, "facetas", "lista de textos")

T_SEMENTES_F = TabelaFonte("fonte.sementes", F, "sementes", multipla=True,
                           exigencia=OPCIONAL, minimo=0,
                           descricao="observação por semente, citada pelo `doi`; DOI fora do "
                                     "arquivo de sementes ou de semente sem a base reprova")
CampoFonte(T_SEMENTES_F, "doi", "texto")
CampoFonte(T_SEMENTES_F, "observacao", "texto")
T_SEMENTES_F.retirados["id"] = ("a semente se cita pelo `doi`, que não muda quando o `id` "
                                "é renumerado")

T_SONDAGENS = TabelaFonte("fonte.sondagens", F, "sondagens", multipla=True,
                          exigencia=OPCIONAL, minimo=0,
                          descricao="roteiro executável; ciclo em `depende_de` reprova")
I_SD = Identificador("sd", F, None, "SD", descricao="SDn em sequência por base")
CampoFonte(T_SONDAGENS, "id", "texto", descricao="SDn")
CampoFonte(T_SONDAGENS, "elementos", "lista de textos",
           descricao="elementos de [[sintaxe]] ou textos de [[regras_de_montagem]]")
CampoFonte(T_SONDAGENS, "objetivo", "texto")
CampoFonte(T_SONDAGENS, "pre_requisitos", "lista de textos")
CampoFonte(T_SONDAGENS, "passos", "lista de textos")
CampoFonte(T_SONDAGENS, "observar", "lista de textos")
T_SONDAGENS.retirados["evidencia"] = (
    "o roteiro não pede evidência a guardar em arquivo: o que se registra é o resultado, por "
    "`buscas sondar`, e o que observar (mensagem visível, exportação) vai em `observar`")
CampoFonte(T_SONDAGENS, "depende_de", "lista de textos", OPCIONAL)
T_SOND_CONSULTAS = TabelaFonte("fonte.sondagens.consultas", F, "sondagens.consultas",
                               multipla=True, pai=T_SONDAGENS,
                               descricao="ao menos uma por sondagem")
D_PAPEL_CONSULTA = CampoFonte(T_SOND_CONSULTAS, "papel", "texto", dominio=PAPEIS_CONSULTA)
C_SOND_TEXTO = CampoFonte(
    T_SOND_CONSULTAS, "texto", "texto", OPCIONAL,
    descricao="consulta literal, exclusiva com `expressao` e com `sementes = true` (as duas "
              "formas juntas, ou nenhuma sem `sementes = true`, reprovam); marca de "
              "referência no texto reprova (frase-padrão de marca de referência)")
C_SOND_EXPRESSAO = CampoFonte(
    T_SOND_CONSULTAS, "expressao", "texto", OPCIONAL,
    descricao="EBn do protocolo, com bloco nesta base: o texto é o da consulta na composição "
              "corrente, o mesmo da §4; exclusiva com `texto`")
CONSULTA_MAIS_LONGA = "mais_longa"
C_SOND_CONSULTA = CampoFonte(
    T_SOND_CONSULTAS, "consulta", "texto", OPCIONAL,
    descricao=f"com `expressao`: o id de uma consulta da expressão ou `{CONSULTA_MAIS_LONGA}` "
              f"(empate: a primeira na ordem da §4); exigida quando a expressão tem várias "
              f"consultas; id inexistente reprova")
C_SOND_SEM_PROXIMIDADE = CampoFonte(
    T_SOND_CONSULTAS, "sem_proximidade", "booleano", OPCIONAL,
    descricao="com `expressao` de consulta única: as âncoras unidas por AND no lugar do "
              "operador de proximidade; reprova na base sem `[composicao] proximidade` e na "
              "expressão que não usa proximidade")
METADE_PARTES = (1, 2)
C_SOND_METADE = CampoFonte(
    T_SOND_CONSULTAS, "metade", "tabela", OPCIONAL,
    descricao="com `expressao` de consulta única: {faceta = \"FCTn\", parte = 1 | 2}; só a "
              "metade indicada dos termos da faceta, em ordem, entra (a parte 1 fica com o "
              "termo excedente); faceta fora da composição ou da expressão, e parte fora de "
              "{1, 2}, reprovam")
C_SOND_DISTANCIA = CampoFonte(
    T_SOND_CONSULTAS, "distancia", "inteiro", OPCIONAL,
    descricao="com `expressao` de consulta única: o operador de proximidade da base com esta "
              "distância (inteiro positivo) no lugar da declarada; reprova na base sem "
              "`[composicao] proximidade`, igual à distância da base e junto com "
              "`sem_proximidade`")
C_SOND_RESTRICAO = CampoFonte(
    T_SOND_CONSULTAS, "restricao", "tabela", OPCIONAL,
    descricao="com `expressao` de consulta única: {termos = [\"…\"]}; um grupo com os termos, "
              "em forma literal e fora do protocolo, unido por AND no campo das âncoras, antes "
              "das cláusulas de filtro; lista vazia reprova")
C_SOND_SEMENTES = CampoFonte(
    T_SOND_CONSULTAS, "sementes", "booleano", OPCIONAL,
    descricao="só `true`: restringe a consulta às sementes esperadas na base pelo modelo "
              "`[composicao] doi`, num grupo unido por AND ao texto da `expressao` antes das "
              "cláusulas de filtro; sem `texto` nem `expressao`, o grupo sozinho é o controle. "
              "Junto com `texto`, ou sem `[composicao] doi`, ou sem semente com DOI, reprova")
CampoFonte(T_SOND_CONSULTAS, "onde", "texto", descricao="caixa, campo ou filtro")
CampoFonte(T_SOND_CONSULTAS, "muda", "texto", OPCIONAL,
           descricao="o que muda em relação ao controle")
# Transformações da referência: conjunto fechado, aplicadas na composição.
TRANSFORMACOES = (C_SOND_SEM_PROXIMIDADE.chave, C_SOND_METADE.chave, C_SOND_DISTANCIA.chave,
                  C_SOND_RESTRICAO.chave)
# Marca, no roteiro, dos termos que uma transformação leva à consulta sem estarem no protocolo.
MARCA_FORA_DO_PROTOCOLO = "fora do protocolo"
# Marcas de referência a outro trecho do procedimento: lista fechada. Em `texto`, reprovam
# (a consulta seria prosa, não literal); a garantia é `expressao`, e a detecção impede que o
# defeito conhecido volte. A cor de cada faceta vem de `[composicao.facetas] cor` da fonte.
LOCUCAO_REFERENCIA = "procedimento gerado"
FR_MARCA_REFERENCIA = FrasePadrao(
    "fonte.marca_referencia", F, None,
    f"EBn, STRn, FCTn, a cor de uma faceta ou \"{LOCUCAO_REFERENCIA}\"  (em `texto` de "
    f"[[sondagens.consultas]])",
    rf"\b(?:{I_EB.prefixo}|{I_STR.prefixo}|{I_FCT.prefixo})\d+\b", exigencia=OPCIONAL,
    descricao="marca em `texto` reprova a base, nomeando a sondagem, a consulta e a marca; "
              "a consulta por referência se declara com `expressao`")
T_SOND_LEITURAS = TabelaFonte("fonte.sondagens.leituras", F, "sondagens.leituras",
                              multipla=True, pai=T_SONDAGENS, minimo=2,
                              descricao="ao menos duas; uma delas, a inconclusiva, com "
                                        "`estado = \"nao_verificado\"`")
CampoFonte(T_SOND_LEITURAS, "resultado", "texto", descricao="condição observável")
CampoFonte(T_SOND_LEITURAS, "conclusao", "texto")
CampoFonte(T_SOND_LEITURAS, "estado", "texto", dominio=SITUACOES,
           descricao="a situação que o elemento passa a ter")
# Leitura calculada: conjunção de comparações encadeadas, separadas por vírgula, só entre
# `R<k>` (retorno da consulta k da sondagem, na ordem) e inteiros não negativos. Sem
# aritmética nem disjunção: o que não cabe nisso fica como leitura declarada.
OPERADORES_RELACAO = ("<=", ">=", "!=", "<", ">", "=")
CampoFonte(T_SOND_LEITURAS, "relacao", "texto", OPCIONAL,
           descricao="conjunção de comparações entre os retornos (`R<k>`, k da consulta na "
                     "ordem) e inteiros não negativos, com os operadores "
                     f"{{{', '.join(OPERADORES_RELACAO)}}}, encadeadas e separadas por "
                     "vírgula (ex.: \"0 < R2 < R1 <= R3, 0 < R4 <= R3\"); com ela em toda "
                     "leitura não inconclusiva, `buscas sondar` calcula a leitura. Proibida na "
                     "leitura inconclusiva; consulta inexistente, operador fora do conjunto ou "
                     "texto ilegível reprova a base")
CampoFonte(T_SOND_LEITURAS, "conferir", "texto", OPCIONAL,
           descricao="verificação qualitativa que o retorno não decide; só com `relacao`. "
                     "Com ela, o registro da leitura calculada exige `--conferido`")

# Prosa da fonte: a tabela `[prosa]`, no próprio arquivo da fonte. Cada campo é texto em
# markdown, de várias linhas (string literal `'''`, sem escape); campo → posição no
# procedimento. Nenhum campo admite título: os títulos do procedimento são gerados.
_PROSA = {
    "notas_sintaxe": "§1, depois da tabela de sintaxe",
    "estrategia_de_proximidade": "§4, subseção \"Estratégia de proximidade\"",
    "como_executar": "§6, subseção \"Como executar\" (obrigatório)",
    "notas_execucao": "§6, depois das linhas fixas de execução",
    "notas_sementes": "§5, depois do limiar",
}
# Arquivo de cada campo de `[prosa]`: as notas de sintaxe ficam com o que a base faz; o
# resto, com o que se decide fazer nela.
PROSA_DO_ARQUIVO = {nome: ("adaptador" if nome == "notas_sintaxe" else "estrategia")
                    for nome in _PROSA}
PROSA_OBRIGATORIA = "como_executar"
LINHA_EXECUCAO = "- Execução:"
T_PROSA = TabelaFonte("fonte.prosa", F, "prosa",
                      descricao="campo de nome desconhecido ou falta de `como_executar` "
                                "reprova a base, nomeando o campo e os admitidos")
for _nome, _posicao in _PROSA.items():
    CampoFonte(T_PROSA, _nome, "texto",
               EXIGIDO if _nome == PROSA_OBRIGATORIA else OPCIONAL,
               descricao=f"markdown de várias linhas; {_posicao}")
T_PROSA.retirados["variantes"] = ("as variantes se declaram em `[[variantes]]`, com classe, "
                                  "degrau, disparo e forma")
FR_PROSA = FrasePadrao(
    "fonte.prosa.forma", F, None,
    "markdown sem título de nenhum nível, em `[prosa]` e na `forma` de `[[variantes]]`; sem a "
    "linha `- Execução:`; a linha PENDENTE marca o que falta apurar",
    r"^(#{1,6})\s", exigencia=OPCIONAL,
    descricao="título de qualquer nível e a linha `- Execução:` reprovam a base, nomeando "
              "`[prosa].<campo>` ou a variante, e a linha dentro dele; fora de bloco de "
              "código cercado")

# Variantes previstas: cada uma com classe, degrau da escada do protocolo e disparo. A §6
# as ordena pela escada; a declaração não decide a ordem.
CLASSES_VARIANTE = ("contingencia", "revocacao", "precisao", "medicao")
CLASSES_COM_DEGRAU = ("revocacao", "precisao")
DISPAROS_DA_CLASSE = {
    "contingencia": ("recusa_interface", "teto_retorno"),
    "revocacao": ("recuperacao_sementes", "anatomia_da_perda"),
    "precisao": ("volume",),
    "medicao": ("medicao",),
}
DISPAROS = tuple(x for v in DISPAROS_DA_CLASSE.values() for x in v)
T_VARIANTES = TabelaFonte(
    "fonte.variantes", F, "variantes", multipla=True, exigencia=OPCIONAL,
    descricao="título repetido, degrau fora da escada do protocolo ou da classe, degrau em "
              "contingência ou medição, disparo incoerente com a classe e degrau cuja "
              "categoria de sintaxe não tem elemento com situação diferente de `inexistente` "
              "reprovam a base, nomeando a variante e o campo")
CampoFonte(T_VARIANTES, "titulo", "texto", descricao="único na base")
CampoFonte(T_VARIANTES, "classe", "texto", dominio=CLASSES_VARIANTE)
CampoFonte(T_VARIANTES, "degrau", "texto", OPCIONAL,
           descricao="exigido em `revocacao` e `precisao`, degrau da escada do protocolo da "
                     "mesma classe; proibido nas demais")
CampoFonte(T_VARIANTES, "disparo", "texto", dominio=DISPAROS,
           descricao="; ".join(f"`{c}`: {', '.join(v)}" for c, v in DISPAROS_DA_CLASSE.items()))
CampoFonte(T_VARIANTES, "nota_disparo", "texto", OPCIONAL,
           descricao="concretiza o disparo na base")
CampoFonte(T_VARIANTES, "forma", "texto",
           descricao="markdown de várias linhas, sem título; pode trazer bloco de código com "
                     "a consulta literal")
# Pasta da base fechada: só os arquivos de nome fixo; e, quando o padrão termina na sigla, a
# pasta que contém as pastas das bases só tem pastas de base.
FR_PASTA_FECHADA = FrasePadrao(
    "fonte.pasta_fechada", F, None,
    f"na pasta da base, só {', '.join(NOMES_DA_PASTA)}; na pasta das bases, só uma pasta "
    f"por sigla da tabela de bases",
    r".*", exigencia=OPCIONAL,
    descricao="arquivo ou subpasta estranha na pasta da base reprova a base, e entrada da "
              "pasta das bases que não é sigla do protocolo reprova, nomeando o caminho "
              "(buscas validar)")
F_CITACAO = FrasePadrao(
    "fonte.citacao_execucao", F, None,
    "BDn/<id>  (no texto, `(BDn/<id>)`) em toda menção ao registro das execuções ou ao "
    f"{arquivo('sondagens')}",
    r"\b(BD\d+)/([A-Za-z0-9][\w.-]*)", exigencia=OPCIONAL,
    descricao="menção ao arquivo sem a citação, ou citação com BDn de outra base ou com id "
              "ausente do seu arquivo, reprova a base: id na forma de resultado de sondagem "
              f"resolve só no bloco de resultados do {arquivo('sondagens')} da base, e outro, "
              "só em `execucoes` do registro das execuções (python3 -m rsl buscas validar)")

# Esqueleto e texto fixo do procedimento gerado (saída; não tem leitura).
ESQUELETO = {
    "titulo": "# Strings de busca — {nome}",
    "s1": "## 1. Estado de verificação da sintaxe e capacidades",
    "s1_colunas": ("Elemento", "Categoria", "Situação", "Fonte", "Sondagem"),
    "s1_capacidades": "### Capacidades do adaptador",
    "s1_capacidades_colunas": ("Capacidade", "Estado", "Elemento", "Sondagem"),
    "s2": "## 2. Critérios de elegibilidade e sua implementação",
    "s2_colunas": ("Critério", "ID", "Na consulta?", "Como"),
    "s3": "## 3. Strings por faceta e declaração de cobertura",
    "s3_declaracao": "### Declaração de cobertura",
    "s4": "## 4. Expressões e consultas operacionais",
    "s4_montagem": "### Como esta base exige a montagem",
    "s4_proximidade": "### Estratégia de proximidade",
    "s4_curadas": "### Forma curada",
    "s5": "## 5. Conjunto-semente e procedimento de recuperação das sementes",
    "s6": "## 6. Instruções de execução, exportação, registro, variantes e ressalvas",
    "s6_como": "### Como executar",
    "s6_variantes": "### Variantes previstas",
    # Grupo por classe e título de cada variante; o de revocação e precisão traz o degrau e
    # o ajuste da escada do protocolo.
    "s6_classe": "#### {classe}",
    "s6_variante": "##### {titulo}",
    "s6_variante_degrau": "##### {degrau} ({ajuste}): {titulo}",
    "s6_ressalvas": "### Ressalvas",
    "s7": "## 7. Sondagens pendentes e registradas",
    "s7_sondagens": "### Sondagens a executar",
    "s7_registradas": "### Sondagens registradas",
    "s7_registradas_colunas": ("Sondagem", "Objetivo", "Leitura", "Conclusão", "Estado",
                               "Citação"),
    "separador": "---",
}
# Variantes previstas: nome de cada classe, na ordem da §6; texto do disparo, com o parâmetro
# pelo nome e o comando que exibe o valor; regra fixa de cada classe.
CLASSE_TEXTO = {"contingencia": "Contingência", "revocacao": "Revocação",
                "precisao": "Precisão", "medicao": "Medição"}
_MOSTRAR = "`python3 -m rsl projeto mostrar --configuracao`"
DISPARO_TEXTO = {
    "recusa_interface": "a interface recusa a consulta.",
    "teto_retorno": "o retorno excede o teto de exibição ou de exportação da base (§1).",
    "recuperacao_sementes": f"recuperação das sementes da união abaixo de "
                            f"`limiar_recuperacao_sementes` ({_MOSTRAR}), com o volume da "
                            f"filtragem dentro de `capacidade_filtragem`.",
    "anatomia_da_perda": f"a anatomia da perda (`python3 -m rsl indicadores diagnosticar --recuperacao`) "
                         f"atribui a perda de sementes ao que este degrau ajusta, com a "
                         f"recuperação abaixo de `limiar_recuperacao_sementes` ({_MOSTRAR}).",
    "volume": f"volume da filtragem acima de `capacidade_filtragem` ({_MOSTRAR}; indicador "
              f"`volume_filtragem` de `python3 -m rsl indicadores gerar`), com a recuperação "
              f"das sementes da união aprovada.",
    "medicao": "medição prevista no procedimento.",
}
_REGRA_DEGRAU = ("medir o degrau contra o conjunto-semente; degrau com recuperação das "
                 "sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige "
                 "emenda ao protocolo.")
REGRA_DA_CLASSE = {
    "contingencia": "a forma se registra como adaptação, e a união das partes é por "
                    "deduplicação.",
    "revocacao": _REGRA_DEGRAU,
    "precisao": _REGRA_DEGRAU,
    "medicao": "executada fora do corpus, nunca como forma de execução.",
}
# Degrau de negação: o ajuste da escada nomeia o operador NOT.
NEGACAO = re.compile(r"\bNOT\b")

# As sete seções de nível 2 do procedimento, na ordem.
SECOES_DO_PROCEDIMENTO = tuple(ESQUELETO[f"s{n}"] for n in range(1, 8))
TEXTO_FIXO = {
    "aviso": "<!-- Gerado por `python3 -m rsl buscas gerar --base {sigla} --gravar` a partir "
             "da pasta da base (`[execucao] buscas`: adaptador.toml, sondagens.toml e "
             "estrategia.toml), do protocolo "
             "e do arquivo de sementes. Não editar: a edição à mão reprova em `buscas "
             "validar`. -->",
    "s3_intro": "`STRn` é o identificador do protocolo e `#n` o número da string na "
                "composição. Mapa das facetas: {mapa}.",
    "s3_declaracao": "Declarada em `estrategia.toml` da pasta da base (`[execucao] buscas`), `[cobertura]`; conferida por `python3 -m "
                     "rsl buscas validar`.",
    "s3_reducao": "**Redução desta base.**",
    "s7_registradas": "Uma linha por sondagem com resultado registrado vigente, no bloco de "
                      "resultados de `sondagens.toml` da pasta da base (`[execucao] buscas`). O roteiro completo de uma delas, para "
                      "refazê-la, sai impresso, sem gravar, por `python3 -m rsl buscas sondar "
                      "--base {sigla} --sondagem SDn`.",
    "s7_seguranca": "Uma consulta por vez, sem nova tentativa automática; parar diante de "
                    "captcha, aviso de atividade atípica ou bloqueio, e registrar com "
                    "`python3 -m rsl buscas sondar --base {sigla} --sondagem SDn --retorno …`.",
    "s7_nenhuma": "Nenhuma sondagem declarada em `sondagens.toml` da pasta da base (`[execucao] buscas`).",
    "fidelidade": "- **Fidelidade:** divergência acima de `divergencia_fidelidade` "
                  "(`python3 -m rsl projeto mostrar --configuracao`) entre {expressoes} executadas e "
                  "derivadas reprova a derivação.",
    "sensibilidade": "- **Sensibilidade:** fração elegível de `{controle} \\ {executada}` abaixo "
                     "do limite inferior da faixa `sensibilidade` (`python3 -m rsl "
                     "projeto mostrar --configuracao`) mantém {executada}; acima do superior, leva à "
                     "reconsideração, com emenda.",
    "retorno_zero": "- **Retorno zero:** {executada} = 0 ou {controle} = 0 é defeito de "
                    "execução até prova em contrário; contagem derivada próxima de zero "
                    "exige execução direta antes do relato.",
    "s5_intro": "Esperadas nesta base, conforme o protocolo. Estado de conferência e "
                "indexação declarada (`bases`) no arquivo de sementes "
                "(`[protocolo] sementes`); recuperação medida por "
                "`python3 -m rsl indicadores medir --recuperacao`.",
    "s5_procedimento": "**Procedimento.** *Etapa 1:* buscar o título entre aspas, sem "
                       "recorte temporal e sem as expressões; semente não indexada sai do "
                       "denominador e se registra no campo `bases` do arquivo de sementes. "
                       "*Etapa 2:* `indicadores medir --recuperacao` procura a semente na exportação de "
                       "{executada} pelo DOI e pelo título, sem reexecutar a busca.",
    "s6_orientacao": "Orientação geral do protocolo: {geral}. Ordem pela escada de ajuste e "
                     "regra de decisão do protocolo (\"{subsecao}\"); a ordem de declaração "
                     "na fonte não a altera.",
    "s6_disparo": "- **Disparo:** {texto}",
    "s6_nota_disparo": " {nota}",
    "s6_regra": "- **Regra:** {texto}",
    "s6_negacao": "- **Inspeção:** antes da adoção, listar e inspecionar os registros que a "
                  "negação retira.",
    "s5_limiar": "**Limiar de recuperação das sementes** "
                 "(`limiar_recuperacao_sementes`, `python3 -m rsl projeto mostrar --configuracao`), "
                 "sobre a união das bases. A recuperação por base indica qual base e qual "
                 "faceta falharam.",
}
EXECUCAO_TEXTO = {PAPEL_EXECUTADA: "executar e exportar: é o corpus desta base",
                  PAPEL_CONTROLE: "executar uma única vez, na mesma data; não compõe o corpus",
                  "fidelidade": "executar só para o teste de fidelidade da derivação",
                  "derivada": "não executar; derivação local"}
ESTATUTO_FRASE = {PAPEL_EXECUTADA: "Executada e exportada nesta base.",
                  PAPEL_CONTROLE: f"{EXPRESSAO_CONTROLE.capitalize()} de sensibilidade — executada uma única vez; não compõe o "
                           "corpus.",
                  "fidelidade": "Derivada localmente — executar apenas no teste de "
                                "fidelidade.",
                  "derivada": "Derivada localmente — não executar."}
ESTATUTO_PAPEL = {PAPEL_EXECUTADA: "(executada)", PAPEL_CONTROLE: f"({EXPRESSAO_CONTROLE} de sensibilidade)"}

# Modelos textuais de `buscas iniciar`, um por arquivo editável da pasta: a biblioteca
# padrão lê TOML e não o escreve. `{...}` é preenchido com o derivável; o resto vem com a marca
# PENDENTE.
_CABECALHO_INICIO = '''# {natureza} de {nome} ({bd}): `{arquivo}` da pasta da base, criado por
# `python3 -m rsl buscas iniciar --base {sigla}`. Esquema: `python3 -m rsl projeto mostrar --gramatica`.
# Toda marca "{pendente}" é trabalho a fazer: a base fica reprovada até não restar nenhuma.
'''
MODELOS_INICIO = {
    "adaptador": _CABECALHO_INICIO + '''
{sintaxe}
# Capacidades do adaptador: cada uma aponta o elemento de [[sintaxe]] que a sustenta; o estado
# é calculado da situação dele, e o adaptador aplica só o medido ou o documentado.
[adaptador]
{capacidades}''',
    "sondagens": _CABECALHO_INICIO + '''
# Roteiro das sondagens: uma tabela [[sondagens]] por sondagem, com consultas e leituras. Os
# resultados registrados vêm, no fim, no bloco gravado só por `buscas sondar`.
''',
    "estrategia": _CABECALHO_INICIO + '''
ressalvas = []

{criterios}
[cobertura]
plural = "explícito"
teto = "{pendente}"
derivacoes = ["{pendente}"]

[cobertura.idiomas]
{idiomas}

[composicao]
aspas = "{pendente}"
proximidade = "{pendente}"
disjuncao = "{pendente}"
{composicao}
[execucao]
forma = "{pendente}"
{expressoes}
{sementes}
[prosa]
como_executar = "{pendente}"

# Variantes previstas (opcional): uma tabela [[variantes]] por variante, com `titulo`,
# `classe` (contingencia, revocacao, precisao, medicao), `degrau` da escada do protocolo (só
# em revocacao e precisao), `disparo` da classe, `nota_disparo` e `forma`, sem título. A §6
# as ordena pela escada; `python3 -m rsl projeto mostrar --gramatica` dá o contrato.
''',
}
NATUREZA_INICIO = {"adaptador": "Sintaxe e capacidades", "sondagens": "Sondagens",
                   "estrategia": "Estratégia"}



# ======================================================= resultado de sondagem registrado
R = SONDAGEM
# Forma do `id` de resultado de sondagem: `sd<n>-<data>`. O sufixo `-<k>` só existe nos
# migrados do arquivo misto, enumerados e congelados: `buscas sondar` não o gera, e
# nenhum se acrescenta. Roteia a citação `BDn/<id>`: nessa forma, resolve só no bloco de
# resultados do `sondagens.toml` da base; fora dela, só no registro das execuções, cujo `id`
# não pode tê-la.
ID_RES_SONDAGEM = re.compile(r"sd\d+-\d{4}-\d{2}-\d{2}")
IDS_MIGRADOS_COM_SUFIXO = frozenset({"sd1-2026-11-25-2", "sd8-2026-11-26-2"})


def e_id_de_sondagem(ident):
    """O `id` tem a forma de resultado de sondagem (citação que resolve no bloco de
    resultados): `sd<n>-<data>`, ou um dos migrados com sufixo."""
    return isinstance(ident, str) and (ID_RES_SONDAGEM.fullmatch(ident) is not None
                                       or ident in IDS_MIGRADOS_COM_SUFIXO)


FORMA_ID_RES_SONDAGEM = (f"`sd<n>-<data>` ({ID_RES_SONDAGEM.pattern}); com sufixo, só os "
                         f"migrados {sorted(IDS_MIGRADOS_COM_SUFIXO)}")

M_BLOCO_INICIO = Marcador("bloco_resultados_inicio", R, None, BLOCO_RESULTADOS_INICIO,
                          rf"^{re.escape(BLOCO_RESULTADOS_INICIO)}$", exigencia=OPCIONAL,
                          descricao="linha própria, uma vez; ausente com [[resultados]] "
                                    "presente, repetido ou depois do fim reprova com DADOS")
M_BLOCO_FIM = Marcador("bloco_resultados_fim", R, None, BLOCO_RESULTADOS_FIM,
                       rf"^{re.escape(BLOCO_RESULTADOS_FIM)}$", exigencia=OPCIONAL,
                       descricao="linha própria, uma vez, depois do início; depois dele, só "
                                 "linhas vazias; fora disso reprova com DADOS")
T_RES_SONDAGEM = TabelaFonte(f"{arquivo('sondagens')}.resultados", R, TABELA_RESULTADOS,
                             multipla=True, minimo=0,
                             descricao="só entre os marcadores do bloco, gravado por "
                                       "`buscas sondar`; fora do bloco reprova com "
                                       "DADOS; uma por sondagem, e a repetida reprova")
CampoFonte(T_RES_SONDAGEM, "id", "texto",
           descricao=f"forma {FORMA_ID_RES_SONDAGEM}; fora dela reprova, e a citação nessa "
                     f"forma resolve só no bloco de resultados da base")
CampoFonte(T_RES_SONDAGEM, "sondagem", "texto", descricao="SDn existente no roteiro da base")
CampoFonte(T_RES_SONDAGEM, "data_hora", "texto", descricao="ISO 8601")
CampoFonte(T_RES_SONDAGEM, "consultas", "lista de tabelas",
           descricao="lista de {texto, retorno, mensagem}, na ordem das consultas declaradas; "
                     "`mensagem` (opcional) é a mensagem exibida pela interface naquela "
                     "consulta, gravada por `--mensagem CONSULTA TEXTO`")
CampoFonte(T_RES_SONDAGEM, "leitura", "inteiro",
           descricao="número de uma das leituras declaradas na sondagem do roteiro; o "
                     "resultado e o estado da leitura são lidos do roteiro, não copiados")
LEITURA_CALCULADA, LEITURA_DECLARADA = "calculada", "declarada"
CampoFonte(T_RES_SONDAGEM, "leitura_origem", "texto", OPCIONAL,
           dominio=(LEITURA_CALCULADA, LEITURA_DECLARADA),
           descricao="se a leitura foi calculada pela `relacao` das leituras do roteiro ou "
                     "declarada por `--leitura`; gravada por `buscas sondar` e coberta pelo "
                     "selo; ausente só nos resultados registrados antes do campo")
CampoFonte(T_RES_SONDAGEM, "exportacao", "tabela", OPCIONAL,
           descricao="exportação usada na sondagem, em `[temporarios] pasta`, fora do "
                     "controle de versão: {arquivo, sha256, registros, com_titulo, com_resumo, "
                     "com_palavras_chave, com_doi}, calculados por `buscas sondar "
                     "--exportacao`; com o arquivo presente e SHA-256 diferente, reprova")
T_RES_SONDAGEM.retirados["evidencia"] = (
    "o resultado registrado é a evidência da sondagem, sem arquivo de transcrição; a "
    "exportação, se houver, vai em `exportacao`")
CampoFonte(T_RES_SONDAGEM, "observacao", "texto",
           descricao="gravada por `buscas sondar`, vazia quando não há observação")
CampoFonte(T_RES_SONDAGEM, "selo", "texto",
           descricao="SHA-256 da serialização canônica (JSON com chaves ordenadas, sem "
                     "espaços, UTF-8) dos demais campos, calculado por `sondagem "
                     "executar`; ausente ou divergente (resultado editado à mão) reprova")



# Forma que só a base usa e que não está no quadro (`gestao-dos-termos`): escrita no bloco como
# declarada, sem flexão. Forma que também está no quadro reprova: cita-se o termo do quadro.
T_FORMAS_DA_BASE = TabelaFonte(
    "fonte.formas_da_base", F, "formas_da_base", multipla=True, exigencia=OPCIONAL, minimo=0,
    descricao="forma da base fora do quadro; a que também está no quadro reprova; termo de "
              "lista da estratégia fora do quadro e das formas da base reprova a base")
CampoFonte(T_FORMAS_DA_BASE, "faceta", "texto", descricao="faceta do protocolo (FCTn)")
CampoFonte(T_FORMAS_DA_BASE, "forma", "texto",
           descricao="a forma, escrita sem flexão no bloco da base")
CampoFonte(T_FORMAS_DA_BASE, "motivo", "texto",
           descricao="por que só esta base usa a forma; vazio ou PENDENTE não substitui o "
                     "motivo")


# Elementos da fonte que não são tabela nem campo, com o arquivo da pasta a que pertencem.
_ARQUIVO_POR_NOME = {"sd": "sondagens", "fonte.marca_referencia": "sondagens"}


def arquivo_do_elemento(e):
    """Papel do arquivo da pasta da base a que pertence o elemento da fonte, ou None quando
    vale para a pasta inteira (a raiz do esquema, `[prosa]` como tabela, a forma da prosa, a
    pasta fechada, a citação)."""
    if e.documento == SONDAGEM:
        return "sondagens"
    if e.documento != FONTE:
        return None
    if isinstance(e, TabelaFonte):
        raiz = e.chave.split(".")[0]
        return ARQUIVO_DA_TABELA.get(raiz)
    if isinstance(e, (CampoFonte, CampoCalculado)):
        t = e.tabela
        if t is T_RAIZ:
            return ARQUIVO_DA_TABELA.get(e.chave)
        if t is T_PROSA:
            return PROSA_DO_ARQUIVO.get(e.chave)
        return ARQUIVO_DA_TABELA.get(t.chave.split(".")[0])
    return _ARQUIVO_POR_NOME.get(e.nome)
