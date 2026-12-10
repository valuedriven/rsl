"""Integrações com as fontes externas: o único lugar do código que abre conexão de rede.

Cada fonte tem o seu módulo: o Zotero (`zotero/`), a OpenAlex e o Crossref (`metadados`) e o
TemaTres (`tematres`). A regra de acesso do AGENTS.md §9 é cumprida aqui; o resto do código
recebe a integração pelo `Contexto` e não importa biblioteca de rede.
"""
