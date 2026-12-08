# Relatório de Avaliação: Modelagem do Processo de Recrutamento e Seleção

Parabéns pelo excelente trabalho! Sua modelagem obteve nota 9,80 de 10. Você atendeu a todos os elementos esperados (tarefas, eventos, piscina, raias e gateways) e seguiu bem as convenções de sintaxe, semântica e legibilidade. Houve apenas um ponto de atenção, ligado às boas práticas, que você pode ajustar com facilidade.

## Resultado

| Categoria | Peso | Penalidade | Nota | Máximo |
|---|---|---|---|---|
| syntax | 30% | -0.00 | 3.00 | 3.00 |
| proposal | 20% | -0.00 | 2.00 | 2.00 |
| semantics | 20% | -0.00 | 2.00 | 2.00 |
| best_practices | 20% | -0.20 | 1.80 | 2.00 |
| readability | 10% | -0.00 | 1.00 | 1.00 |

**Nota final: 9.80 / 10**

## Pontos a melhorar

<!-- criterio:best_practices_3 -->
### Falta de gateway de convergência antes de "Enviar oferta ao candidato"

**Critério avaliado:** os gateways possuem uma convergência quando aplicável?

**Onde está o ponto de atenção:** Os dois gateways divergentes do seu modelo, "Resultado da triagem" e "Resultado da proposta", não precisam de convergência em todos os ramos, pois um termina em "Candidato eliminado" e o outro em "Funcionário integrado". O ponto de atenção está no laço de retorno da recusa. A tarefa "Enviar oferta ao candidato" recebe dois fluxos de entrada: um vindo de "Selecionar candidato juntamente com o RH" e outro vindo de "Selecionar outro candidato", após o ramo "Oferta recusada". Esses dois caminhos se encontram direto na tarefa, sem um gateway de convergência.

**Por que isso importa:** Quando vários fluxos entram na mesma tarefa sem um gateway, a união fica implícita. Quem lê o diagrama precisa deduzir que a tarefa é executada quando qualquer um dos caminhos chega, o que pode gerar dúvida, como achar que seria preciso esperar os dois. Um gateway de convergência deixa claro que o laço "recusou, escolhe outro, reenvia a oferta" é um retorno ao mesmo ponto do fluxo, e isso deixa a leitura mais clara e menos ambígua.

**Como corrigir:** Insira um gateway exclusivo (XOR) logo antes de "Enviar oferta ao candidato". Ligue a ele o fluxo vindo de "Selecionar candidato juntamente com o RH" e o fluxo vindo de "Selecionar outro candidato". Depois, faça uma única seta sair desse gateway para "Enviar oferta ao candidato". Não é necessário adicionar convergência nos ramos que já terminam em eventos de fim.

## O que você acertou

**Estrutura e elementos do processo**
- Você modelou as tarefas, os atores, os eventos e os gateways esperados para o processo.
- O nome da piscina corresponde ao nome do processo, e cada raia tem seu respectivo responsável.
- Cada tarefa está associada a apenas uma raia.
- Há evento de início e de fim para cada piscina, com apenas um evento inicial, e ambos possuem rótulo.

**Conexões e fluxos**
- Todos os elementos estão conectados, e todas as tarefas se ligam ao restante do processo por objetos de conexão.
- O fluxo de sequência foi usado corretamente, inclusive entre raias, e os gateways estão conectados por ele.
- Os gateways possuem mais de um fluxo.
- Todas as tarefas têm apenas um fluxo de saída.

**Qualidade das tarefas**
- O tipo de cada tarefa está correto.
- As tarefas representam ações, e não resultados.
- Os nomes usam substantivo e verbo no infinitivo, são breves e objetivos, e não usam siglas nem abreviaturas.
- Não há tarefas redundantes.

## Considerações finais

Seu modelo está muito bem construído e mostra domínio da notação BPMN. O ajuste sugerido é pequeno, mas ajuda a deixar a lógica do laço de recusa explícita para qualquer leitor. Continue aplicando esse cuidado nos próximos modelos. Bom trabalho!