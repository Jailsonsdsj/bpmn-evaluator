"""Módulo de modelo de contexto (disciplina Contexto Computacional, CIn-UFPE).

Ciclo de vida do contexto no pipeline:
  aquisição   -> aquisicao.construir_pacote (JSON bruto + metadados do exercício)
  modelagem   -> modelo (ContextoExercicio, ContextoArtefato, QoC, PacoteContexto)
  raciocínio  -> raciocinio.avaliar (regras RC1-RC6, determinísticas)
  disseminação-> PacoteContexto.resumo() enviado ao Agente 2 e observações com a regra de origem
"""
from agents.context.aquisicao import carregar_exercicio, construir_pacote
from agents.context.modelo import PacoteContexto
from agents.context.raciocinio import Resultado, avaliar, visao_estrutural

__all__ = ["carregar_exercicio", "construir_pacote", "PacoteContexto", "Resultado", "avaliar", "visao_estrutural"]
