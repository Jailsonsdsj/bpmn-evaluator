

## Pontos a melhorar (complemento)

<!-- criterio:syntax_6 -->
### Existe apenas um evento inicial na piscina?

**Onde está o problema:** O diagrama tem apenas um evento inicial explícito, "Necessidade de contratação", e isso está correto. O ponto de atenção é a tarefa "Selecionar candidato juntamente com o RH", que não recebe nenhum fluxo de entrada. Ao mesmo tempo, "Realizar entrevista técnica" não tem fluxo de saída. O trecho do processo a partir da seleção fica solto e funciona, na prática, como um segundo ponto de partida sem evento.

**Por que isso importa:** Em BPMN, um processo deve começar em um ponto claro. Toda atividade que não seja o início precisa ser alcançada por algum fluxo de sequência. Sem essa conexão, o modelo deixa de dizer quando a seleção acontece e o que a dispara. Quem lê o diagrama não consegue seguir o caminho do candidato desde a entrevista até a oferta. O fluxo de "Selecionar candidato juntamente com o RH" até "Enviar oferta ao candidato" e o laço da recusa ficam desligados do restante do processo.

**Como corrigir:** Crie um fluxo de sequência de "Realizar entrevista técnica" para "Selecionar candidato juntamente com o RH". Assim o caminho fica contínuo: triagem, entrevista comportamental, entrevista técnica, seleção, oferta. Mantenha "Necessidade de contratação" como único evento inicial. Depois, confira se não restou nenhuma outra tarefa sem entrada, além da primeira atividade ligada ao início.

<!-- criterio:syntax_7 -->
### Evento de término estabelecido quando o fluxo é interrompido por alguma inconsistência ou em algum fluxo alternativo?

O problema está em dois ramos que terminam sem um evento de fim. A tarefa **"Realizar entrevista técnica"** não tem nenhum fluxo de saída, então o fluxo para ali sem chegar a lugar algum. Já o ramo "Descartado" do gateway **"Resultado da triagem"** termina em **"Candidato eliminado"**, que está modelado como tarefa e também não tem saída. O único evento de término do diagrama é o que vem depois de "Realizar integração e treinamentos", e ele está sem nome.

Isso importa porque o evento de fim indica que aquele caminho do processo acabou e qual foi o resultado. Sem ele, o leitor não sabe se o fluxo foi interrompido por engano, se faltou uma conexão ou se o desfecho é mesmo esse. No caso da entrevista técnica, a falta de ligação deixa o processo "travado": a tarefa "Selecionar candidato juntamente com o RH" não recebe fluxo de entrada de nenhum lugar, e a etapa de seleção fica desconectada das entrevistas. No caso do candidato eliminado, uma tarefa sem saída deixa o fim do ramo ambíguo.

Para corrigir, ligue "Realizar entrevista técnica" a "Selecionar candidato juntamente com o RH". Assim o fluxo segue de forma contínua até a oferta. Depois, substitua a tarefa "Candidato eliminado" por um evento de fim, por exemplo "Candidato descartado", ligado ao fluxo "Descartado" do gateway. Por fim, dê um nome ao evento de fim existente, como "Funcionário integrado", para diferenciar os desfechos do processo.

<!-- criterio:syntax_11 -->
### O tipo de cada evento está correto?

**Onde está o erro:** No ramo "Descartado" do gateway "Resultado da triagem", o desfecho foi modelado como uma tarefa chamada "Candidato eliminado". Essa tarefa não tem fluxo de saída, então o caminho termina sem um evento de fim. Além disso, o diagrama tem só três eventos: o início "Necessidade de contratação", o intermediário "Resposta recebida" e um evento final sem nome, depois de "Realizar integração e treinamentos". Esse evento final é o único término explícito do processo.

**Por que é um problema:** Tarefas representam trabalho executado por um ator, enquanto eventos representam algo que acontece, como o início, um marco ou o término de um caminho. "Candidato eliminado" é um resultado, não uma atividade do RH. Ao modelá-lo como tarefa, o fluxo fica "pendurado", sem indicar que aquele caminho termina ali. Isso deixa ambíguo se o processo acaba ou se falta alguma etapa. O evento final sem nome também não diz qual resultado o processo alcançou.

**Como corrigir:** Substitua a tarefa "Candidato eliminado" por um evento de fim simples na raia de Recursos Humanos, ligado ao fluxo "Descartado" e nomeado "Candidato descartado na triagem". Dê também um nome ao evento final que vem depois de "Realizar integração e treinamentos", por exemplo "Novo funcionário integrado". Assim o diagrama mostra os dois desfechos possíveis do processo, com cada caminho terminando em um evento de fim.

<!-- criterio:semantics_1 -->
### Todas as tarefas estão sendo conectadas com o restante do processo por meio dos objetos de conexão?

**Onde está o erro:** a tarefa "Selecionar candidato juntamente com o RH" não tem nenhum fluxo de entrada. Ela só tem um fluxo de saída, para "Enviar oferta ao candidato". O fluxo do processo termina em "Realizar entrevista técnica", que não está ligada a nenhuma outra atividade. Há ali uma quebra na sequência.

**Por que isso é um problema:** em BPMN, cada tarefa precisa estar ligada ao restante do processo por fluxos de sequência, para que se possa seguir o caminho do início ao fim. Sem fluxo de entrada, a seleção nunca é ativada. Na prática, o processo "para" depois da entrevista técnica. Toda a parte final fica inalcançável a partir do evento inicial "Necessidade de contratação": a oferta, o gateway "Resultado da proposta", a integração e o laço de "Selecionar outro candidato". O diagrama deixa de representar o que o enunciado descreve, que é a avaliação pós-entrevistas feita pelo RH e pelo gestor.

**Como corrigir:** acrescente um fluxo de sequência saindo de "Realizar entrevista técnica" e chegando em "Selecionar candidato juntamente com o RH". Assim, a sequência fica: entrevista comportamental → entrevista técnica → seleção do candidato → envio da oferta. Depois de criar a conexão, percorra o diagrama com o dedo, do evento inicial até o final, para conferir que nenhuma tarefa ficou isolada.

<!-- criterio:semantics_2 -->
### Todas as tarefas possuem apenas um fluxo de saída?

**Onde está o erro:** Duas tarefas do seu diagrama ficam sem nenhum fluxo de saída. "Realizar entrevista técnica" recebe o fluxo da entrevista comportamental, mas dela não sai nada. Com isso, a tarefa "Selecionar candidato juntamente com o RH" fica desconectada, pois só tem fluxo de saída para "Enviar oferta ao candidato" e nenhum de entrada. A outra é "Candidato eliminado", que recebe o fluxo "Descartado" do gateway "Resultado da triagem" e também termina sem saída.

**Por que é um problema:** Em BPMN, cada tarefa deve ter um fluxo de saída que indique o que acontece depois. Sem ele, o processo "trava" ali, e quem lê não sabe se a execução termina ou se falta uma etapa. No seu caso, o caminho do candidato aprovado nunca chega à seleção e à oferta, então a parte final do processo (oferta, integração) fica inalcançável a partir do início. Já "Candidato eliminado" descreve um estado final, não uma atividade de trabalho. Modelá-lo como tarefa é o que gera o problema de saída ausente.

**Como corrigir:** (1) Crie um fluxo de "Realizar entrevista técnica" para "Selecionar candidato juntamente com o RH". Assim a sequência fica contínua: entrevista comportamental, entrevista técnica, seleção, oferta, resultado da proposta. (2) Troque "Candidato eliminado" por um evento de fim, que pode ter o mesmo nome ou algo como "Candidato descartado". Eventos de fim não precisam de fluxo de saída, então o ramo "Descartado" termina corretamente. Depois, confira se cada tarefa restante tem exatamente um fluxo saindo e se as bifurcações ficam só nos gateways.

<!-- criterio:semantics_3 -->
### Todas as tarefas representam ações? (há ausência de tarefa que representa um resultado?)

Não foi possível gerar o feedback detalhado deste item. Avaliação registrada: 'Candidato eliminado' names a result or state and not an action, and the exercise describes it as an event. Nao_cumprido is well-supported. It shares a root cause with syntax_11.

<!-- criterio:best_practices_1 -->
### Evento de início e fim possuem rótulo?

Não foi possível gerar o feedback detalhado deste item. Avaliação registrada: The end event idv55pArqXxb has no label, so the criterion is unmet. The evidence is direct.

<!-- criterio:best_practices_6 -->
### O nome da piscina corresponde ao nome do processo?

Não foi possível gerar o feedback detalhado deste item. Avaliação registrada: The pool title is empty, while the process is 'Recrutamento e Seleção'. The criterion is clearly unmet.

<!-- criterio:readability_4 -->
### Todos os elementos estão conectados?

Não foi possível gerar o feedback detalhado deste item. Avaliação registrada: Path analysis confirms disconnected elements and dead ends, so the criterion is unmet as modeled. The root cause is a single missing link between 'Realizar entrevista técnica' and 'Selecionar candidato juntamente com o RH', and it overlaps with semantics_1 and semantics_2.

## Resultado (oficial)

| Categoria | Peso | Penalidade | Nota | Máximo |
|---|---|---|---|---|
| syntax | 30% | -0.60 | 2.40 | 3.00 |
| proposal | 20% | -0.00 | 2.00 | 2.00 |
| semantics | 20% | -1.75 | 0.25 | 2.00 |
| best_practices | 20% | -0.40 | 1.60 | 2.00 |
| readability | 10% | -0.20 | 0.80 | 1.00 |

**Nota final: 7.05 / 10**