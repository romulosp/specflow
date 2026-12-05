# Comandos SpecFlow

No terminal, specflow prepara arquivos/verifica gates. O agente no editor executa desenvolvimento; phaseExecuted=false nao e conclusao de fase.

No Codex use $, no Copilot use / antes destes nomes:

- specflow-contexto: Retomar uma Change SpecFlow lendo estado, contrato, decisoes e pendencias sem promover gates.
- specflow-especificar: Criar ou revisar proposta, SPEC, design e tarefas de uma Change SpecFlow, sem implementar.
- specflow-esclarecer: Resolver ambiguidades materiais da SPEC com perguntas objetivas e registrar respostas sem inventar aceite.
- specflow-revisar-spec: Revisar tecnicamente o contrato SpecFlow e preparar a decisao humana de SPEC_APROVADA sem aprovar automaticamente.
- specflow-planejar: Preparar implementation-plan de uma Change SpecFlow com SPEC_APROVADA vigente, sem iniciar codigo.
- specflow-implementar: Implementar apenas tarefas autorizadas de uma Change SpecFlow com SPEC_APROVADA corrente e plano preparatorio.
- specflow-teste-humano: Conduzir uma Change ate IMPLEMENTADA com entrega executavel e roteiro para teste humano, respeitando SPEC_APROVADA e parando antes de revisao formal, validacao e aceite final.
- specflow-revisar-implementacao: Confrontar implementacao e SPEC aprovada e registrar achados de aderencia, sem corrigir codigo nesta fase.
- specflow-validar: Comando padrao da fase de validacao da implementacao, omitido apenas por prompt explicito; exige security-audit e gate de seguranca sem achados ou pendencias.
- specflow-aprovar: Consolidar evidencias e registrar aceite humano final da revisao SpecFlow testada, sem fabricar aprovacao.
- specflow-encerrar: Preparar encerramento de Change SpecFlow aceita e efetivar archive ou commit apenas com autorizacao aplicavel.

Leia [workflow](../../specs/shared/process/workflow.md) e [seguranca](../security-audit/GATE-SEGURANCA.md).

![Fluxo](fluxo-cli.svg)
