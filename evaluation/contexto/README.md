# Avaliação do módulo de modelo de contexto

Comparação do pipeline sem e com o módulo `agents/context/` (opção `--contexto on`) sobre os dois diagramas de teste do exercício P1 (Recrutamento e Seleção), contra o gabarito do autor.

| Pasta ou arquivo | Conteúdo |
| --- | --- |
| `gabarito.csv` | Status atribuído pelo autor a cada um dos 38 critérios, nos diagramas OK e NOTOK |
| `antes/` | Execuções de referência do relatório anterior (`claude-sonnet-4-5`, sem contexto, 5 por diagrama) |
| `sem_contexto/` | Execuções com `claude-sonnet-5-5`, módulo desligado |
| `com_contexto/` | Execuções com `claude-sonnet-5-5`, módulo ligado (inclui `BPMNContext_*.json`) |
| `metricas.py` | Métricas de uma pasta de execuções contra o gabarito |
| `comparar.py` | Gera `resultados.md` e `metricas_*.json` em cada pasta |
| `rodar_lote.sh` | Executa o pipeline em lote e copia as saídas para a pasta da condição |

## Reproduzir

```bash
export MODEL_NAME=claude-sonnet-5-5 LLM_PROVIDER=anthropic LLM_OMIT_TEMPERATURE=1 LLM_MAX_TOKENS=16000
evaluation/contexto/rodar_lote.sh off OK 5      # sem contexto, diagrama OK, execuções 1 a 5
evaluation/contexto/rodar_lote.sh on NOTOK 4 2  # com contexto, diagrama NOTOK, execuções 2 a 5
python3 evaluation/contexto/comparar.py
```

## Estado das execuções (08/12/2026)

Estavam planejadas 5 execuções por diagrama e condição. O crédito da conta do LLM esgotou durante o lote, e terminaram:

- **Sem contexto:** OK exec1 e NOTOK exec1.
- **Com contexto:** OK exec1 e exec2, e NOTOK exec1.

Na execução NOTOK exec1 com contexto, quatro textos de feedback são o texto de contingência do Agente 3, porque o crédito acabou durante essa etapa.

O Agente 2 não altera status nem penalidade. Por isso, acurácia, detecção de erros e nota são determinísticas e iguais em toda execução. As sinalizações para revisão e os textos variam com o LLM.

## Resumo

| Indicador (`claude-sonnet-5-5`) | OK sem | OK com | NOTOK sem | NOTOK com |
| --- | --- | --- | --- | --- |
| Acurácia de status | 63% | 74% | 53% | 74% |
| Falsos erros | 1 | 0 | 1 | 0 |
| Erros reais detectados | — | — | 3 de 9 | 9 de 9 |
| Itens sinalizados para revisão | 15 | 6 | 14 | 8 |
| Nota (gabarito: 10,0 e 7,05) | 9,8 | 10,0 | 8,1 | 7,05 |

Os números descrevem um único processo, com regras desenhadas conhecendo esse caso. Detalhes por critério estão em `resultados.md`.
