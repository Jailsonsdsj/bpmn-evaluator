# Relatório de Avaliação — Modelagem BPMN: Processo de Recrutamento e Seleção

Parabéns por concluir a modelagem do processo de Recrutamento e Seleção! Você demonstrou uma boa compreensão dos fundamentos do BPMN, conseguindo representar adequadamente os principais elementos do processo, incluindo tarefas, eventos, raias e gateways. Sua nota final de **8,10 / 10** reflete um trabalho sólido, com acertos importantes na sintaxe e na estrutura geral do diagrama. No entanto, alguns pontos relacionados à conectividade entre tarefas e às boas práticas de modelagem precisam de atenção para que seu diagrama fique completo e totalmente funcional. Vamos aos detalhes!

## Resultado

| Categoria | Peso | Penalidade | Nota | Máximo |
|---|---|---|---|---|
| syntax | 30% | -0.00 | 3.00 | 3.00 |
| proposal | 20% | -0.00 | 2.00 | 2.00 |
| semantics | 20% | -1.50 | 0.50 | 2.00 |
| best_practices | 20% | -0.40 | 1.60 | 2.00 |
| readability | 10% | -0.00 | 1.00 | 1.00 |

**Nota final: 8.10 / 10**

## Pontos a melhorar

<!-- criterio:semantics_1 -->
### Tarefa desconectada do fluxo principal

A tarefa "Selecionar candidato juntamente com o RH", localizada na raia do Gestor do departamento, está isolada no seu diagrama — não há nenhuma seta chegando até ela. Em BPMN, toda tarefa precisa estar conectada ao fluxo do processo para indicar quando e como ela será executada. Uma tarefa sem fluxo de entrada é como uma ilha: ela nunca será alcançada durante a execução do processo. Isso quebra a lógica do recrutamento, pois a seleção do candidato é uma etapa crucial que deveria acontecer após as entrevistas técnica e comportamental, mas no seu diagrama ela está desconectada e, portanto, nunca ocorreria.

**Como corrigir:** Conecte a tarefa "Realizar entrevista técnica" (que está na raia do Gestor) à tarefa "Selecionar candidato juntamente com o RH" usando uma seta de fluxo de sequência. Isso indicará que, após a entrevista técnica ser concluída, o gestor e o RH procedem juntos para a seleção do candidato mais adequado.

<!-- criterio:semantics_2 -->
### Tarefas sem fluxo de saída

No seu diagrama, as tarefas "Realizar entrevista técnica" e "Candidato eliminado" não possuem nenhum fluxo de saída — ou seja, não há setas saindo delas. Isso cria "becos sem saída" no processo, onde o fluxo simplesmente para sem indicar o que acontece depois. Em BPMN, toda tarefa deve ter exatamente um fluxo de saída que indique qual é o próximo passo do processo. Quando uma tarefa não tem saída, o modelo fica incompleto e não representa a realidade: após realizar a entrevista técnica, o que acontece? Os candidatos eliminados simplesmente desaparecem do processo? Isso compromete a compreensão e execução do processo, pois não fica claro como o fluxo continua ou termina.

**Como corrigir:** Conecte "Realizar entrevista técnica" à tarefa "Selecionar candidato juntamente com o RH" (que já existe no seu diagrama) para mostrar que após a entrevista técnica segue-se a seleção. Para "Candidato eliminado", adicione um evento de fim (círculo simples) logo após essa tarefa, indicando que o processo termina para aquele candidato específico. Isso fechará os fluxos corretamente.

<!-- criterio:best_practices_1 -->
### Evento de fim sem rótulo

No seu diagrama, o evento de fim (círculo com borda grossa) que encerra o processo após "Realizar integração e treinamentos" está sem rótulo. Esse evento aparece vazio, enquanto seus eventos de início ("Necessidade de contratação") e intermediário ("Resposta recebida") estão corretamente rotulados. Eventos rotulados ajudam qualquer pessoa que leia o diagrama a entender rapidamente o que inicia e o que finaliza o processo. Sem um rótulo no evento de fim, não fica claro qual é o resultado final do processo — neste caso, seria algo como "Funcionário integrado" ou "Contratação concluída". Isso prejudica a comunicação e pode gerar dúvidas sobre quando o processo realmente termina.

**Como corrigir:** Adicione um rótulo descritivo ao evento de fim vazio que está após a tarefa "Realizar integração e treinamentos". Sugestões de rótulo: "Funcionário integrado com sucesso", "Processo de contratação finalizado" ou "Novo colaborador integrado". Escolha um nome que deixe claro o estado final alcançado pelo processo.

<!-- criterio:best_practices_3 -->
### Falta de convergência nos gateways

Você utilizou dois gateways divergentes ("Resultado da triagem" e "Resultado da proposta") que criam caminhos alternativos no processo, mas esses caminhos não convergem novamente em gateways de convergência. Após o gateway "Resultado da triagem", um caminho leva à entrevista comportamental e outro ao descarte do candidato, mas esses fluxos nunca se juntam. O mesmo ocorre com o gateway "Resultado da proposta", onde um caminho leva à integração e outro à seleção de outro candidato. Gateways divergentes devem ter gateways convergentes correspondentes para reunir os fluxos alternativos antes de prosseguir no processo. Sem essa convergência, o diagrama fica confuso e não deixa claro como o processo continua após as decisões, o que compromete a legibilidade e pode gerar interpretações equivocadas.

**Como corrigir:** Adicione um gateway de convergência (exclusivo) após os caminhos do "Resultado da proposta" se reunirem. Por exemplo, tanto o fluxo "Oferta aceita" quanto o fluxo que passa por "Selecionar outro candidato" devem convergir em um único gateway antes de seguir para "Realizar integração e treinamentos". Isso deixará claro que, independentemente do caminho tomado, o processo converge para a mesma etapa de integração.

## O que você acertou

Você demonstrou domínio de vários aspectos fundamentais da modelagem BPMN! Sua sintaxe está perfeita — você utilizou corretamente os conectores de fluxo de sequência, respeitou as regras de conexão entre raias e aplicou adequadamente os gateways para representar decisões no processo. A estrutura do seu diagrama está bem organizada, com eventos de início e fim inseridos corretamente em cada piscina, e você respeitou a regra de ter apenas um evento inicial por piscina.

Além disso, você modelou todos os elementos esperados para o processo: as tarefas necessárias estão presentes, os atores (RH e Gestor do departamento) foram corretamente representados em raias distintas, e os eventos e gateways esperados foram incluídos. Suas tarefas estão bem nomeadas — todas representam ações (não resultados), estão escritas no infinitivo com substantivo, de forma breve e objetiva, sem siglas ou abreviações. Você também evitou redundâncias e manteve todos os elementos conectados ao processo principal.

Esses acertos mostram que você compreendeu bem os conceitos centrais do BPMN e está no caminho certo para criar modelos de processos claros e funcionais.

## Considerações finais

Você está muito bem encaminhado! Os pontos que precisam de ajuste são relativamente simples de corrigir e envolvem principalmente garantir que todas as tarefas estejam conectadas adequadamente e que o diagrama siga as boas práticas de convergência de fluxos e rotulação de eventos. Com essas pequenas correções, seu diagrama ficará completo, profissional e totalmente alinhado com os padrões BPMN. Continue praticando e refinando seus modelos — você já demonstrou uma base sólida e está desenvolvendo uma habilidade muito valiosa para a gestão de processos de negócio. Parabéns pelo esforço e pelo resultado alcançado!