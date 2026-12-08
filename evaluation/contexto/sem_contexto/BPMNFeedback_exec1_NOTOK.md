

## Pontos a melhorar (complemento)

<!-- criterio:semantics_1 -->
### Todas as tarefas estão sendo conectadas com o restante do processo por meio dos objetos de conexão?

**Onde está o erro:** a tarefa "Selecionar candidato juntamente com o RH" não tem nenhum fluxo de entrada. Ela só tem uma saída, para "Enviar oferta ao candidato". A tarefa anterior, "Realizar entrevista técnica", recebe o fluxo de "Realizar entrevista comportamental", mas não tem fluxo de saída. Há uma quebra entre as entrevistas e a seleção do candidato.

**Por que isso é um problema:** em BPMN, toda tarefa precisa estar ligada ao restante do processo por fluxos de sequência, para que haja um caminho contínuo do evento inicial até o final. Do jeito que está, o trecho que vai da seleção até a oferta e a contratação fica desconectado do que vem antes. Pela leitura do diagrama, o processo "morre" na entrevista técnica. Isso também deixa ambígua a regra do enunciado de que RH e gestor avaliam os candidatos depois das entrevistas.

**Como corrigir:** trace um fluxo de sequência de "Realizar entrevista técnica" para "Selecionar candidato juntamente com o RH". Assim, o caminho fica completo: entrevista comportamental → entrevista técnica → seleção → "Enviar oferta ao candidato" → "Resposta recebida" → gateway "Resultado da proposta". Depois de conectar, confira se não restou nenhuma tarefa sem entrada ou sem saída. Vale rever também "Candidato eliminado": ela está modelada como tarefa e termina sem saída. Seria mais claro representá-la como um evento de fim.

<!-- criterio:semantics_2 -->
### Todas as tarefas possuem apenas um fluxo de saída?

**Onde está o erro:** Duas tarefas do seu diagrama não têm nenhum fluxo de saída. A primeira é "Realizar entrevista técnica", que recebe o fluxo da entrevista comportamental e para por aí. Com isso, "Selecionar candidato juntamente com o RH" fica sem fluxo de entrada, e o ramo principal do processo fica desconectado do restante. A segunda é "Candidato eliminado", que sai do gateway "Resultado da triagem" pelo caminho "Descartado" e também não leva a lugar nenhum. Ela está modelada como tarefa, mas representa um resultado, não uma atividade.

**Por que é um problema:** Em BPMN, cada tarefa deve ter um caminho de saída que indique o que acontece depois. Sem ele, o token do processo "morre" no meio do fluxo, e quem lê o diagrama não sabe como continuar. No seu caso, o processo nunca chegaria da entrevista técnica à seleção, à oferta e à contratação. No caso de "Candidato eliminado", o fim de um ramo deve ser marcado por um evento de fim, que sinaliza que aquele caminho terminou de forma intencional. Uma tarefa sem saída parece um erro de modelagem, não um término.

**Como corrigir:** Crie um fluxo de "Realizar entrevista técnica" para "Selecionar candidato juntamente com o RH", para que a sequência fique entrevista comportamental → entrevista técnica → seleção → oferta. Substitua a tarefa "Candidato eliminado" por um evento de fim, que pode se chamar "Candidato descartado", ligado ao fluxo "Descartado" do gateway. Se quiser, mantenha o texto como rótulo do evento. Assim, cada tarefa terá exatamente uma saída e cada ramo terminará de modo claro.

<!-- criterio:best_practices_1 -->
### Evento de início e fim possuem rótulo?

**Onde está o erro:** O evento de fim do seu diagrama (`idv55pArqXxb`) está sem rótulo. Ele recebe o fluxo vindo da tarefa "Realizar integração e treinamentos", mas não diz qual estado final foi alcançado. O evento de início, "Necessidade de contratação", está rotulado corretamente, então o problema está só no encerramento.

**Por que isso é um problema:** O rótulo de um evento de fim informa o resultado do processo, ou seja, como ele termina. Sem essa informação, quem lê o modelo precisa deduzir o desfecho. Isso fica mais grave porque seu processo tem vários caminhos: contratação com oferta aceita, candidato descartado na triagem (a tarefa "Candidato eliminado") e a retomada com "Selecionar outro candidato". Um fim sem nome dificulta ver se todos os caminhos chegam a um encerramento coerente e prejudica a leitura e a comunicação do processo com outras pessoas.

**Como corrigir:** Dê um nome ao evento de fim `idv55pArqXxb` que descreva o resultado, em geral com um particípio ou substantivo, como "Funcionário contratado e integrado" ou "Contratação concluída". Aproveite para revisar o ramo "Descartado": hoje ele termina na tarefa "Candidato eliminado", sem nenhum evento de fim. Esse ramo precisaria de um evento de fim próprio, por exemplo "Candidato descartado", também rotulado. Assim, cada desfecho do processo fica explícito e identificável.

<!-- criterio:best_practices_3 -->
### Os gateways possuem uma convergência quando aplicável?

**Onde está o erro:** O ponto mais claro está no gateway "Resultado da proposta". O ramo "Oferta recusada" segue para "Selecionar outro candidato" e volta direto para a tarefa "Enviar oferta ao candidato". Essa tarefa recebe dois fluxos de entrada (um de "Selecionar candidato juntamente com o RH" e outro de "Selecionar outro candidato") sem nenhum gateway de convergência. No gateway "Resultado da triagem", o ramo "Descartado" termina em "Candidato eliminado", que é uma tarefa sem evento de fim. Nesse caso, uma convergência não seria necessária, mas o ramo fica sem um encerramento claro.

**Por que isso é um problema:** O gateway de convergência mostra onde caminhos alternativos voltam a se unir. Sem ele, a tarefa que recebe dois fluxos fica ambígua: quem lê não sabe se ela espera as duas entradas ou só uma delas. Isso enfraquece a leitura do laço de repetição, em que o RH volta a ofertar a vaga ao próximo candidato. Já o ramo descartado, sem evento de fim, deixa o processo com um caminho que não termina formalmente.

**Como corrigir:** Antes de "Enviar oferta ao candidato", insira um gateway exclusivo (XOR) de convergência. Ligue a ele a saída de "Selecionar candidato juntamente com o RH" e a saída de "Selecionar outro candidato", e faça uma única seta sair dele para "Enviar oferta ao candidato". No ramo "Descartado", transforme "Candidato eliminado" em um evento de fim (por exemplo, "Candidato eliminado"), ou conecte-o a um evento de fim. Assim, esse ramo termina de forma explícita e dispensa um gateway de convergência.

## Resultado (oficial)

| Categoria | Peso | Penalidade | Nota | Máximo |
|---|---|---|---|---|
| syntax | 30% | -0.00 | 3.00 | 3.00 |
| proposal | 20% | -0.00 | 2.00 | 2.00 |
| semantics | 20% | -1.50 | 0.50 | 2.00 |
| best_practices | 20% | -0.40 | 1.60 | 2.00 |
| readability | 10% | -0.00 | 1.00 | 1.00 |

**Nota final: 8.10 / 10**