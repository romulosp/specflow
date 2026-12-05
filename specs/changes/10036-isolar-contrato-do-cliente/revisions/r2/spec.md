# SpecFlow 0.2.4 · requisitos e aceites

RF-01: O comando nova-change deve gerar proposal.md, spec.md, DESIGN.md e tasks.md com seções restritas ao produto. O objetivo informado pelo cliente deve aparecer na proposta. O estado do rascunho pertence ao registro técnico.
CA-01: Um rascunho novo conserva o objetivo do cliente e seus documentos não contêm nomes de agentes, estados de aprovação ou metas internas de cobertura inseridas pelo framework.

RF-02: A materialização pode receber processPolicy=true. Nesse caso, a CLI deriva a política operacional da distribuição instalada, vincula identidade da Change, revisão e manifesto e publica processPolicyRef junto ao parecer. A matriz do produto conserva seus vínculos de requisitos, aceites e tarefas.
CA-02: A materialização de um contrato limpo produz o registro separado. Repetir a mesma tentativa reaproveita o registro consistente.

RF-03: O gate deve validar o vínculo do registro de política com o parecer corrente e comparar o conteúdo com a política instalada. As evidências e a decisão humana de cada fase continuam obrigatórias.
CA-03: Um registro ausente, divergente ou ligado a outro parecer bloqueia o gate. Um registro válido, sozinho, não concede aprovação.

RF-04: A CLI deve reconhecer inventários 0.2.2 e 0.2.3. Em uma inicialização explícita, deve atualizar modelos e instruções elegíveis com inventário íntegro e preservar personalizações quando houver conflito.
CA-04: Um consumidor 0.2.3 pode atualizar os modelos gerenciados. Um arquivo personalizado provoca diagnóstico e mantém seu hash. A leitura de registros legados sem processPolicyRef continua disponível.
