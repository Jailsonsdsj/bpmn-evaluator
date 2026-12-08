# Relatório de Avaliação: Modelagem do Processo de Recrutamento e Seleção

Parabéns! Seu modelo obteve a nota máxima. Ele atendeu a todos os critérios de sintaxe, proposta, semântica, boas práticas e legibilidade. Você representou o processo de forma completa e coerente com o enunciado, e a avaliação não identificou nenhum erro.

## Resultado

| Categoria | Peso | Penalidade | Nota | Máximo |
|---|---|---|---|---|
| syntax | 30% | -0.00 | 3.00 | 3.00 |
| proposal | 20% | -0.00 | 2.00 | 2.00 |
| semantics | 20% | -0.00 | 2.00 | 2.00 |
| best_practices | 20% | -0.00 | 2.00 | 2.00 |
| readability | 10% | -0.00 | 1.00 | 1.00 |

**Nota final: 10.00 / 10**

## Pontos a melhorar

Nenhum erro foi identificado na sua modelagem, então não há correções obrigatórias. Em trabalhos futuros, vale continuar aplicando as mesmas práticas e revisar o modelo antes de entregá-lo.

## O que você acertou

**Estrutura e sintaxe**
- Você usou o fluxo de sequência apenas dentro de cada raia, e os gateways estão conectados por esse mesmo tipo de conector.
- Cada piscina tem um único evento de início e um evento de fim. Você também encerrou o fluxo com eventos de término nos caminhos alternativos ou interrompidos por alguma inconsistência.
- Os tipos de evento estão corretos.
- Os gateways têm mais de um fluxo de saída e, quando aplicável, uma convergência.
- Todos os elementos estão conectados ao restante do processo, e cada tarefa tem apenas um fluxo de saída.

**Proposta e semântica**
- Você modelou as tarefas, os atores, os eventos e os gateways esperados para o processo.
- Cada raia tem seu responsável, e cada tarefa está associada a apenas uma raia.

**Boas práticas e legibilidade**
- As tarefas representam ações, com um substantivo e o verbo no infinitivo. As descrições são breves e objetivas, sem siglas ou abreviaturas.
- Você excluiu as tarefas redundantes.
- Os eventos de início e fim têm rótulo, e os gateways exclusivos trazem a decisão a ser tomada.
- O nome da piscina corresponde ao nome do processo.

## Considerações finais

Seu trabalho mostra domínio da notação BPMN e atenção aos detalhes. Continue com esse cuidado ao modelar processos mais complexos, por exemplo com múltiplas piscinas e troca de mensagens. Bom trabalho!