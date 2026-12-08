# Resultados antes × depois

Gerado por `comparar.py` a partir das execuções salvas e de `gabarito.csv`. Médias sobre as execuções de cada condição.

## Diagrama OK

| Indicador | Referência TALP1 (sonnet-4-5, sem contexto) | Sem contexto (sonnet-5-5) | Com contexto (sonnet-5-5) |
| --- | --- | --- | --- |
| Execuções | 5 | 1 | 2 |
| Consistência de status entre execuções | 38/38 | 38/38 | 38/38 |
| Acurácia de status vs. gabarito | 63% (24/38) | 63% (24/38) | 74% (28/38) |
| Acertos em critérios estruturais | 14/16 | 14/16 | 15/16 |
| Acertos em critérios semiestruturais | 1/5 | 1/5 | 3/5 |
| Acertos em critérios interpretativos | 9/17 | 9/17 | 10/17 |
| Falsos erros (média) | 1 | 1 | 0 |
| Erros reais detectados (média) | — | — | — |
| Erros reais só sinalizados (média) | — | — | — |
| Erros reais perdidos (média) | — | — | — |
| Critérios não avaliados (média) | 11 | 11 | 10 |
| Itens sinalizados para revisão (média) | 6.8 | 15 | 6 |
| Sinalizados sem erro real (média) | 6.8 | 15 | 6 |
| Amplitude máxima de confiança entre execuções | 0.42 | 0.0 | 0.3 |
| Nota final por execução | 9.8, 9.8, 9.8, —, — | 9.8 | 10.0, 10.0 |

### Critérios que mudaram ou divergem do gabarito (OK)

| Critério | Tipo | Gabarito | Referência TALP1 (sonnet-4-5, sem contexto) (status · sinalizado) | Sem contexto (sonnet-5-5) (status · sinalizado) | Com contexto (sonnet-5-5) (status · sinalizado) |
| --- | --- | --- | --- | --- | --- |
| SI7 | semi_estrutural | cumprido | nao_aplicavel · 5/5 | nao_aplicavel · 1/1 | cumprido · 0/2 |
| SI9 | interpretativo | cumprido | cumprido · 4/5 | cumprido · 1/1 | nao_avaliado · 0/2 |
| SI10 | semi_estrutural | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/2 |
| SI11 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | cumprido · 0/2 |
| SI13 | estrutural | cumprido | cumprido · 0/5 | cumprido · 1/1 | cumprido · 2/2 |
| SI15 | estrutural | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 2/2 |
| P1 | interpretativo | cumprido | cumprido · 0/5 | cumprido · 1/1 | cumprido · 0/2 |
| P2 | interpretativo | cumprido | cumprido · 0/5 | cumprido · 1/1 | cumprido · 0/2 |
| P3 | interpretativo | cumprido | cumprido · 0/5 | cumprido · 1/1 | cumprido · 0/2 |
| P4 | interpretativo | nao_aplicavel | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_aplicavel · 1/2 |
| P5 | interpretativo | cumprido | cumprido · 0/5 | cumprido · 1/1 | cumprido · 0/2 |
| SE3 | interpretativo | cumprido | cumprido · 4/5 | cumprido · 1/1 | cumprido · 0/2 |
| SE4 | semi_estrutural | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/2 |
| BP2 | semi_estrutural | cumprido | nao_avaliado · 3/5 | nao_avaliado · 1/1 | cumprido · 0/2 |
| BP3 | estrutural | cumprido | nao_cumprido · 1/5 | nao_cumprido · 1/1 | cumprido · 0/2 |
| BP4 | interpretativo | cumprido | cumprido · 3/5 | cumprido · 1/1 | cumprido · 2/2 |
| BP5 | interpretativo | cumprido | cumprido · 3/5 | cumprido · 1/1 | cumprido · 2/2 |
| BP7 | interpretativo | cumprido | cumprido · 3/5 | cumprido · 1/1 | cumprido · 1/2 |
| BP8 | interpretativo | cumprido | nao_avaliado · 3/5 | nao_avaliado · 1/1 | nao_avaliado · 2/2 |
| BP9 | interpretativo | cumprido | nao_aplicavel · 5/5 | nao_aplicavel · 1/1 | nao_avaliado · 0/2 |
| L1 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/2 |
| L2 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/2 |
| L3 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/2 |
| L5 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/2 |

`*` status variou entre execuções (mostra o mais frequente).

## Diagrama NOTOK

| Indicador | Referência TALP1 (sonnet-4-5, sem contexto) | Sem contexto (sonnet-5-5) | Com contexto (sonnet-5-5) |
| --- | --- | --- | --- |
| Execuções | 5 | 1 | 1 |
| Consistência de status entre execuções | 38/38 | 38/38 | 38/38 |
| Acurácia de status vs. gabarito | 53% (20/38) | 53% (20/38) | 74% (28/38) |
| Acertos em critérios estruturais | 12/16 | 12/16 | 15/16 |
| Acertos em critérios semiestruturais | 0/5 | 0/5 | 3/5 |
| Acertos em critérios interpretativos | 8/17 | 8/17 | 10/17 |
| Falsos erros (média) | 1 | 1 | 0 |
| Erros reais detectados (média) | 3 de 9 | 3 de 9 | 9 de 9 |
| Erros reais só sinalizados (média) | 2.8 de 9 | 3 de 9 | 0 de 9 |
| Erros reais perdidos (média) | 3.2 de 9 | 3 de 9 | 0 de 9 |
| Critérios não avaliados (média) | 12 | 12 | 10 |
| Itens sinalizados para revisão (média) | 8.6 | 14 | 8 |
| Sinalizados sem erro real (média) | 5.8 | 11 | 7 |
| Amplitude máxima de confiança entre execuções | 0.47 | 0.0 | 0.0 |
| Nota final por execução | 8.1, 8.1, 8.1, 8.1, 8.1 | 8.1 | 7.0 |

### Critérios que mudaram ou divergem do gabarito (NOTOK)

| Critério | Tipo | Gabarito | Referência TALP1 (sonnet-4-5, sem contexto) (status · sinalizado) | Sem contexto (sonnet-5-5) (status · sinalizado) | Com contexto (sonnet-5-5) (status · sinalizado) |
| --- | --- | --- | --- | --- | --- |
| SI6 | estrutural | nao_cumprido | cumprido · 0/5 | cumprido · 0/1 | nao_cumprido · 1/1 |
| SI7 | semi_estrutural | nao_cumprido | nao_aplicavel · 5/5 | nao_aplicavel · 1/1 | nao_cumprido · 0/1 |
| SI9 | interpretativo | cumprido | cumprido · 4/5 | cumprido · 1/1 | nao_avaliado · 0/1 |
| SI10 | semi_estrutural | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/1 |
| SI11 | interpretativo | nao_cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_cumprido · 0/1 |
| SI13 | estrutural | cumprido | cumprido · 0/5 | cumprido · 1/1 | cumprido · 1/1 |
| SI15 | estrutural | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/1 |
| P1 | interpretativo | cumprido | cumprido · 2/5 | cumprido · 1/1 | cumprido · 0/1 |
| P2 | interpretativo | cumprido | cumprido · 2/5 | cumprido · 1/1 | cumprido · 0/1 |
| P3 | interpretativo | cumprido | cumprido · 2/5 | cumprido · 1/1 | cumprido · 1/1 |
| P4 | interpretativo | nao_aplicavel | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_aplicavel · 0/1 |
| P5 | interpretativo | cumprido | cumprido · 2/5 | cumprido · 1/1 | cumprido · 0/1 |
| SE3 | interpretativo | nao_cumprido | cumprido · 4/5 | cumprido · 1/1 | nao_cumprido · 0/1 |
| SE4 | semi_estrutural | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/1 |
| BP2 | semi_estrutural | cumprido | nao_avaliado · 2/5 | nao_avaliado · 0/1 | cumprido · 0/1 |
| BP3 | estrutural | cumprido | nao_cumprido · 0/5 | nao_cumprido · 1/1 | cumprido · 1/1 |
| BP4 | interpretativo | cumprido | cumprido · 3/5 | cumprido · 1/1 | cumprido · 1/1 |
| BP5 | interpretativo | cumprido | cumprido · 3/5 | cumprido · 1/1 | cumprido · 1/1 |
| BP6 | semi_estrutural | nao_cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_cumprido · 0/1 |
| BP7 | interpretativo | cumprido | cumprido · 3/5 | cumprido · 1/1 | cumprido · 1/1 |
| BP8 | interpretativo | cumprido | nao_avaliado · 2/5 | nao_avaliado · 0/1 | nao_avaliado · 1/1 |
| BP9 | interpretativo | cumprido | nao_aplicavel · 4/5 | nao_aplicavel · 1/1 | nao_avaliado · 0/1 |
| L1 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/1 |
| L2 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/1 |
| L3 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/1 |
| L4 | estrutural | nao_cumprido | cumprido · 5/5 | cumprido · 1/1 | nao_cumprido · 0/1 |
| L5 | interpretativo | cumprido | nao_avaliado · 0/5 | nao_avaliado · 0/1 | nao_avaliado · 0/1 |

`*` status variou entre execuções (mostra o mais frequente).
