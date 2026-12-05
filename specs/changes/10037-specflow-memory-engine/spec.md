# SPEC r1 — SpecFlow Memory Engine

| Requisito | Critério de aceite |
| --- | --- |
| RF-01 Intercâmbio | CA-01 Uma Change criada por cada edição é retomada pela outra com mesma revisão, tarefas verificadas, decisões, evidências e próxima ação. Consumidores antigos preservam contexto e arquivos. |
| RF-02 Persistência | CA-02 Eventos publicados são imutáveis. Sob concorrência, repetição idêntica é idempotente e base divergente gera conflito. Interrupção recupera o último prefixo íntegro sem perder eventos confirmados. |
| RF-03 Integridade | CA-03 Detectar versão desconhecida, checkpoint inválido, referência fora da raiz e revisão superada. Nenhuma projeção de memória concede aprovação ou promove estado. |
| RF-04 Handoff | CA-04 A Skill com shell indisponível lê o pacote e encaminha alterações ao escritor habilitado. O contrato funciona sem telemetria e identifica referências que o destinatário precisa verificar. |
| RF-05 Entrega | CA-05 Wheel, sdist e ZIPs exercitados, com testes Windows/Linux e cobertura mínima de 80% por arquivo e no agregado. Entregar quickstart com resultados humanos pendentes, inclusive Claude Code → Qwen Code e Skill → CLI. |
