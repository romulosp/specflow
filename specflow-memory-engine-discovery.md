# SpecFlow Memory Engine — Discovery técnico

**05/12/2026 · Minuta para revisão técnica humana**

## Decisão proposta

Adotar uma **memória local, versionada e compartilhada por Change**, com eventos incrementais em arquivos JSON, checkpoints reconstruíveis e uma visão de retomada que a Skill consiga ler com as ferramentas nativas do cliente. No desenho proposto, o CLI e o runtime opcional da Skill podem gravar ou verificar registros pelo mesmo contrato. As regras, os manifestos, as decisões humanas e as evidências do SpecFlow continuam determinando o estado oficial.

Os protótipos de dados e os ensaios de transporte sustentam a viabilidade da troca de contexto. O teste entre clientes reais e a durabilidade do mecanismo futuro permanecem pendentes. Esta minuta propõe o contrato que seguirá para revisão técnica e para a etapa de SPEC do SpecFlow.

## 1. Diagnóstico e linha de base

| Fonte | Linha de base examinada | Evidência operacional |
| --- | --- | --- |
| SpecFlow CLI | `3471e78ec89447b48568c3a5f556e64feebee7b6`, fonte `0.2.4`, árvore limpa no início | `init`, `nova-change`, `materializar-change`, `contexto`/`context`, `check` e `evaluate` são entradas do pacote Python. A CLI prepara ações para o editor e avalia gates. As verificações locais previstas em determinadas fases têm efeitos próprios. |
| SpecFlow Skill | `28fb82f8b8c06b6d93183c23a78254a78b09411c`, candidato local `0.1.0`, árvore limpa no início | O bootstrap prepara fases, inicializa, materializa, publica transições e usa um harness independente da CLI. Os ZIPs para Codex e Copilot incluem as 17 Skills e um runtime em fonte no consumidor. |

A base normativa do CLI é formada por `AGENTS.md`, regras consolidadas, workflow e convenções de evidência. Na Skill, a constituição é uma minuta que remete às regras consolidadas. A Change `00001-specflow-skill` tem SPEC r1 aprovada no escopo original e aceite final pendente na evidência consultada. As aprovações anteriores do CLI também se vinculam a seus respectivos manifestos e escopos. O Discovery anterior da Skill usa a base histórica `25ae75a…` (`0.2.1`) e uma árvore `0.2.4` que estava em edição. Os resultados novos abaixo usam os commits completos da tabela. [AGENTS do CLI](../specflow-investigacao/AGENTS.md) · [Regras consolidadas](../specflow-investigacao/specs/shared/process/regras-consolidadas.md) · [Workflow](../specflow-investigacao/specs/shared/process/workflow.md) · [Convenções de evidência](../specflow-investigacao/specs/shared/process/evidence-conventions.md) · [AGENTS da Skill](../specflow-skill/AGENTS.md) · [Constituição](../specflow-skill/docs/discovery/constituicao.md) · [SPEC r1](../specflow-skill/specs/changes/00001-specflow-skill/spec.md) · [Discovery anterior](../specflow-skill/docs/discovery/relatorio.md)

| Mecanismo | Como funciona hoje | Reuso e lacuna |
| --- | --- | --- |
| Identidade, contrato e materialização | Os dois produtos usam `.specflow/project.json`, `draft.json`, `change.json`, política e manifesto dos quatro documentos. A materialização verifica parecer, matriz e artefatos. O rascunho arquivado ajuda a retomar uma falha durante a publicação. A Skill tem operação própria de nova revisão. | Reusar identidades, perfis de digest e validação de referências. A memória deve sinalizar rascunho, revisão ativa e revisão em preparação. |
| `AGENTS-MEMORY.md` | O CLI cria o documento no rascunho. A Skill o entrega por template e o preflight resolve `memoryRef` a partir do rascunho, da revisão ativa ou da revisão preparada para especificação. Se o arquivo não existir, o preflight devolve `null`. O `specflow-contexto` do editor pede a leitura da memória e das fontes relacionadas. | Manter o Markdown disponível como memória editorial e ponto de entrada humano. Os leitores Python de contexto derivam o estado de registros estruturados e reservam a autoridade de decisão aos registros tipados. |
| Contexto, conhecimento e progresso | Os leitores carregam fontes, decisões, lições e pendências de conhecimento, inclusive supersessão. `STATUS.md` é confrontado com o estado observado. Há `task-progress.json` em Changes históricas e o progresso parcial também aparece em notas e arquivos. | Reusar `specs/knowledge/` e os apontadores existentes. Falta um registro interoperável de eventos de tarefa. Um arquivo alterado ou uma tarefa marcada em texto é uma pista a reconciliar com a evidência. |
| Decisões, evidências e handoff | Decisões tipadas, fontes humanas, perfis de digest, rastreabilidade, segurança e recibos dão suporte aos gates. O handoff existente liga uma entrega ao quickstart, build e cenários humanos. | Reusar referências e validadores. Dar nome distinto ao handoff de continuidade para evitar confusão com o handoff de teste humano. Tarefas, decisões e resultados observados permanecem vinculados à revisão pertinente. |
| Escrita e recuperação | Ambos usam `.specflow/write.lock`, criação exclusiva, comparação, substituição e rollback conservador. A Skill compara o hash anterior em `publicar-transicao` e guarda a versão anterior em `history/`. Morte abrupta pode deixar o lock ativo. | Reusar o protocolo de escrita cooperativo e confirmação de conflitos. A proteção atual tem escopo de projeto. Serializar o fluxo lógico por Change usando o mesmo lock de projeto no MVP. |

Fontes do inventário. [Núcleo de contexto CLI](../specflow-investigacao/framework/src/specflow/memory/__init__.py) · [Skill de contexto do CLI](../specflow-investigacao/.agents/skills/specflow-contexto/SKILL.md) · [Criação de consumidores CLI](../specflow-investigacao/framework/src/specflow/consumer.py) · [Memória de uma Change do CLI](../specflow-investigacao/specs/changes/10035-modelagem-por-dominio/AGENTS-MEMORY.md) · [Template de memória da Skill](../specflow-skill/templates/changes/memory.md) · [Preparação de fase da Skill](../specflow-skill/validators/specflow_core/orchestration.py) · [Memória do projeto Skill](../specflow-skill/AGENTS-MEMORY.md) · [Protocolo da Skill](../specflow-skill/docs/protocolo.md)

## 2. Arquitetura e contrato preliminar

```mermaid
flowchart TD
    A["Codex · Claude Code · Qwen Code · Gemini CLI · Copilot · OpenCode · API"]
    B["Contrato de memória e handoff versionado"]
    C["Memory Engine · recuperar · compactar · validar · persistir"]
    P["Procedural · regras e Skills"]
    S["Semântica · conhecimento"]
    E["Episódica · eventos e experiências"]
    K["Checkpoint · estado de retomada"]
    W["Workspace do consumidor · SPECs · Git · código · evidências"]
    A <--> B
    B <--> C
    C --> P & S & E & K
    P & S & E & K --> W
```

A **memória de trabalho** é a seleção de requisitos, decisões, tarefas e bloqueios montada para o turno ou para o handoff. A **memória sensorial** referencia saídas, testes, logs pertinentes e outros artefatos observáveis. Ambas cruzam as camadas do diagrama. O workspace consumidor pode ser o mesmo diretório ou uma cópia compatível que resolva identidade, revisão e referências. Exportar apenas o pacote reduzido é suficiente para leitura assistida quando o cliente não tem acesso aos arquivos. Confirmação de integridade e aplicação de escritas continuam no workspace com ferramentas habilitadas.

| Alternativa | Avaliação |
| --- | --- |
| **A — estender registros e Markdown atuais** | Baixo custo e leitura direta. Para satisfazer ordenação, replay, deduplicação e concorrência, exigiria adicionar garantias que a memória editorial hoje não possui. Adequada para interoperabilidade inicial com legado. |
| **B — eventos JSON por Change, checkpoint e handoff** | **Recomendada.** Leitura por ferramentas comuns, evolução de formato, recuperação a partir de eventos confirmados e integração com o workspace existente. Exige definir commit, limites e recuperação, testar o custo de arquivos pequenos e provar o comportamento no sistema de arquivos suportado. |
| **C — SQLite com exportação de arquivos** | Transações e consultas maduras. O exportador seria parte crítica do contrato, com risco de divergência entre o banco e os arquivos consumidos pela Skill. Reavaliar como índice derivado se o volume justificar. |

A alternativa B preserva a separação entre processo SpecFlow e interface, oferece recuperação explícita e mantém disponível uma representação legível por clientes sem runtime. A recomendação depende do teste de interrupção da futura publicação de eventos, da leitura sem shell em clientes representativos e da medição de volume em Changes reais. [Event Sourcing e seus trade-offs](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) · [SQLite WAL e limites de armazenamento compartilhado](https://www.sqlite.org/wal.html)

### Responsabilidades

| Componente | Responsabilidade proposta |
| --- | --- |
| Memory Manager | Localizar a memória da Change e da revisão, ler legado e coordenar a escrita cooperativa. |
| Checkpoint Engine | Registrar eventos relevantes e reconstruir a visão de retomada a partir do prefixo íntegro da sequência publicada. |
| Handoff Engine | Produzir pacote mínimo, identificar escopo e registrar dependências que o destinatário ainda precisa verificar. |
| Context Engine | Selecionar pela Change, revisão, tarefa e exigências da fase. Carregar primeiro requisitos, decisões ativas, bloqueios e referências. |
| Memory Compactor | Remover repetição e histórico irrelevante da projeção. Preservar originais, cláusulas críticas, IDs, decisões, pendências e vínculos. |
| Learning Engine | Candidatar lições com fonte, escopo e supersessão. Promover conhecimento de forma explícita e manter políticas em seus artefatos próprios. |
| Memory Validator | Conferir versão, identidade, escopo, caminhos, digests, predecessor, lacunas, duplicidades e validade das referências. |
| Resource Monitor | Capturar telemetria opcional por capacidade. O orçamento de contexto limita a seleção complementar e preserva o conjunto obrigatório. |

### Interfaces e compromisso de escrita

Propor `memory/` dentro da Change, com fluxos separados por revisão, eventos ordenados, checkpoint e arquivos de handoff. `AGENTS-MEMORY.md` permanece como entrada editorial. **Um arquivo final de evento publicado é a unidade de commit.** O checkpoint é derivado e pode ficar atrasado. A serialização proposta usa UTF-8 estrito, JSON com esquema explícito, sem chaves duplicadas, caminhos relativos à raiz do consumidor identificada por `.specflow/project.json` e SHA-256 pelo perfil apropriado. Durante o rascunho, o vínculo aponta para o `draft.json` aplicável e seu SHA-256 bruto. Após a materialização, aponta para o `change.json` ativo e seu SHA-256 bruto. Um evento de reconciliação liga os vínculos quando a referência ativa muda dentro da mesma revisão. Uma nova revisão inicia sua própria sequência. Os eventos anteriores preservam a origem histórica. O manifesto existente preserva o perfil `sha256-utf8-lf-v1` dos quatro documentos e `sha256-bytes-v1` para artefatos pertinentes.

Exemplo ilustrativo. `<sha256>` representa um campo que, no formato aceito, contém 64 caracteres hexadecimais. O objeto `binding` abreviado seria obrigatório no evento, no checkpoint e no handoff.

```json
{
  "binding": {
    "projectId": "consumer-a",
    "changeId": "00001-demo",
    "revision": "r1",
    "changeRef": "specs/changes/00001-demo/change.json",
    "changeSha256": "<sha256>"
  },
  "event": {
    "schemaVersion": 1,
    "id": "evt-000007",
    "sequence": 7,
    "type": "evidence-linked",
    "recordedAt": "2026-12-05T14:10:00-03:00",
    "origin": {"client": "claude-code", "model": "fixture", "kind": "agent"},
    "previousEventSha256": "<sha256>",
    "taskIds": ["T01"],
    "sourceRefs": [{"path": "evidence/suite.log", "digestProfile": "sha256-bytes-v1", "sha256": "<sha256>"}]
  },
  "checkpoint": {
    "schemaVersion": 1,
    "throughSequence": 7,
    "lastEventSha256": "<sha256>",
    "observedState": "SPEC_APROVADA",
    "work": {"completed": ["T01"], "pending": ["T02"]},
    "blockers": ["IMPLEMENTATION_MISSING"]
  },
  "handoff": {
    "schemaVersion": 1,
    "checkpointSha256": "<sha256>",
    "requirementIds": ["RF-01"],
    "decisionRefs": ["specs/changes/00001-demo/spec-decision.json"],
    "evidenceRefs": ["evidence/suite.log"],
    "nextAction": {"kind": "resume-task", "taskId": "T02"}
  }
}
```

O evento é preparado no mesmo diretório do destino, gravado por um escritor cooperativo, validado contra a base e publicado atomicamente no nome final sob o lock existente. O escritor confirma a persistência conforme as primitivas suportadas e verifica o resultado. Repetir uma operação com o mesmo ID e conteúdo reconhece o registro anterior. Reutilizar o ID com conteúdo divergente, tentar gravar sobre outra base ou encontrar um destino incompatível gera conflito. O MVP especificará o método de publicação sem sobrescrita e o alcance de durabilidade em Windows e Linux. Bloqueios corporativos, compartilhamentos de rede e perda de energia exigem evidência própria.

A leitura considera somente a sequência final contínua e válida. O nome final identifica eventos confirmados. Arquivos temporários ficam fora da sequência. Lacuna, predecessor incompatível ou digest divergente interrompem o replay no último ponto íntegro. Um checkpoint inválido pode ser reconstruído. Divergência do registro ativo ou do manifesto requer reconciliação com as fontes SpecFlow antes de agir. Em caso de revisão superada, o pacote antigo continua consultável como histórico. Versão principal desconhecida deixa os bytes intactos, sinaliza incompatibilidade e permite a leitura legada quando disponível.

Quando a Skill só dispõe de leitura, o agente resolve manifesto, memória e handoff pelos apontadores portáveis, comunica o grau de verificação e prepara uma proposta de atualização para aplicação pelo escritor habilitado. Mudanças já realizadas no código entre checkpoints devem ser reconciliadas com o Git e as evidências antes de repetir tarefas. A memória registra ações permitidas e resultados observados. A publicação de `SPEC_APROVADA`, `VALIDADA`, teste humano e aceite final continua no fluxo nativo do SpecFlow com seus requisitos próprios. [Escrita cooperativa CLI](../specflow-investigacao/framework/src/specflow/fileops.py) · [Transições na Skill](../specflow-skill/validators/specflow_core/transitions.py) · [Convenções de evidência](../specflow-investigacao/specs/shared/process/evidence-conventions.md)

## 3. Compatibilidade por cliente e fornecedor

Identificar separadamente **cliente, superfície, versão, modelo, fornecedor e modo de acesso**. Descoberta nativa de Skill, acesso a arquivos, capacidade de gravação e telemetria são capacidades verificadas individualmente.

| Superfície | Integração e maturidade | Telemetria a verificar em conta autorizada |
| --- | --- | --- |
| Codex | ZIP da Skill e bootstrap exercitados neste Discovery. O acervo registra sessões anteriores com execução de comandos bloqueada. | O App Server documenta eventos de uso por thread e leitura de limites conforme autenticação. Confirmar exposição na superfície usada. [Skills](https://learn.chatgpt.com/docs/build-skills) · [App Server](https://learn.chatgpt.com/docs/app-server) |
| Claude Code | Descoberta de Skills documentada. Retomada e escrita pelo SpecFlow pendentes. | Conferir `/usage`, contexto e dados de custo de acordo com o plano e modo de acesso. [Skills](https://code.claude.com/docs/en/skills) · [Uso e custos](https://code.claude.com/docs/en/costs) |
| Qwen Code | Descoberta de Skills documentada. Retomada e escrita pelo SpecFlow pendentes. | Conferir estatísticas, contexto e origem da métrica no modelo e provedor ativos. [Skills](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) · [Comandos](https://qwenlm.github.io/qwen-code-docs/en/users/features/commands/) |
| Gemini CLI | Descoberta de Skills documentada. Retomada e escrita pelo SpecFlow pendentes. | Conferir estatísticas de sessão e tokens. Tratar quota comercial como outra fonte. [Skills](https://geminicli.com/docs/cli/skills/) · [Comandos](https://geminicli.com/docs/reference/commands/) |
| Copilot no VS Code e Copilot CLI | ZIP para VS Code exercitado. A evidência anterior registra descoberta no VS Code e retomada via leitura nativa. O Copilot CLI tem superfície própria. | No CLI, verificar `/context` e `/usage`. Atribuir dados apenas à superfície observada. [Skills no VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) · [Uso no Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/overview#context-management) |
| OpenCode | Skills e múltiplos fornecedores documentados. Usar para isolar uma troca de fornecedor com o mesmo cliente. Retomada SpecFlow pendente. | Verificar estatísticas de tokens e custos. Registrar a granularidade e se o valor é estimado. [Skills](https://opencode.ai/docs/skills/) · [Fornecedores](https://opencode.ai/docs/providers/) · [Estatísticas](https://opencode.ai/docs/cli/commands/#stats) |
| DeepSeek via API ou cliente compatível | A API recebe contexto pelo aplicativo que a chama. O aplicativo é responsável por ler, conferir e gravar no workspace. Integração SpecFlow pendente. | `usage` por chamada, saldo de conta e limites de serviço são observações diferentes. [Completions](https://api-docs.deepseek.com/api/create-chat-completion/) · [Saldo](https://api-docs.deepseek.com/api/get-user-balance/) · [Limites](https://api-docs.deepseek.com/quick_start/rate_limit/) |
| ChatGPT por arquivo | Incluir o percurso de upload de um handoff sanitizado e retorno de uma proposta. O teste deste Discovery simulou o arquivo anexado. | Registrar apenas métrica observável na superfície. O handoff funciona sem telemetria de conta ou sessão. |

Registrar medida, unidade, instante, origem, granularidade e qualidade (`observada`, `estimada`, `indisponível`). Usar bytes UTF-8 e contagem de artefatos como alternativa de dimensionamento. Para modelos com mecanismos de cache ou contabilização distinta, conservar a granularidade original. Evitar armazenar credenciais, conteúdo privado de sessões ou inferir saldo por volume textual. Acrescentar novos clientes pela mesma matriz de capacidade, com prioridade para um ambiente sem shell, um IDE corporativo e um cliente com troca de fornecedor.

**Compatibilidade legada.** Consumidores anteriores sem `memory/` entram pelo contexto vigente e pela memória editorial. O primeiro evento da revisão referencia os registros já existentes, preservando decisões, artefatos e seus digests. Uma habilitação explícita e aditiva pode gerar a primeira visão de retomada. Preservar os caminhos legados e os arquivos personalizados. Distinguir versão da distribuição, versão dos contratos SpecFlow e versão do esquema de memória. A Skill já tem evidência histórica de atualização a partir do wheel `0.2.1` e da fonte `0.2.4`, e fixtures para `0.2.2` e `0.2.3`. Essa evidência orienta a matriz de migração da memória, que será testada após o MVP. [Relatório de compatibilidade da Skill](../specflow-skill/docs/discovery/distribuicao-compatibilidade.md) · [Migração verificada no candidato](../specflow-skill/specs/changes/00001-specflow-skill/evidence/homologacao/t07/upgrade-cli.json)

## 4. Ensaios e resultados

Ambiente desta rodada: Windows, Python `3.14.6`. Os cenários usaram consumidores descartáveis. Decisões humanas representadas nos testes são fixtures. Houve **62 casos aprovados e um pulado no CLI**, **63 aprovados e um pulado na Skill**. O mesmo teste de symlink foi pulado nas duas suítes por falta de permissão no Windows. Os dois smoke tests dos ZIPs validaram integridade, 50 arquivos por pacote, instalação de 17 Skills, diagnóstico, rascunho e preflight com o limite de teste humano em `IMPLEMENTADA`. Isso exercitou os pacotes pelo bootstrap, sem sessão de modelo. [Suíte CLI](../specflow-investigacao/framework/tests) · [Suíte Skill](../specflow-skill/tests/contracts) · [Smoke de distribuição](../specflow-skill/tests/integration/smoke_release.py) · [Histórico de homologação dos clientes](../specflow-skill/specs/changes/00001-specflow-skill/evidence/homologacao/README.md)

| Cenário | Resultado observado ou simulado | Limite que segue para teste |
| --- | --- | --- |
| Troca de cliente ou fornecedor | **Simulado.** O mesmo handoff de 378 bytes foi recuperado em oito rotas locais por arquivo, corpo JSON ou anexo simulado. As seis verificações de identidade, revisão, estado, requisitos e próxima ação coincidiram. O transporte também conferiu o hash de `change.json` no destino e a existência das referências de decisão. | Sessões reais entre clientes e troca de fornecedor no mesmo cliente. |
| Interrupção inesperada | **Observado.** Um processo real foi encerrado em cada produto, após arquivar o rascunho e antes de publicar `change.json`. Ambos retornaram `PROJECT_BUSY` na retomada. Com o escritor terminado e o mesmo lock identificado, a remoção explícita do lock no consumidor de teste permitiu repetir a materialização com código 0, preservando o rascunho arquivado e chegando a `EM_REVISAO_SPEC`. | Injeção de falha no ciclo de publicação de eventos do MVP e durabilidade em cada sistema suportado. |
| Retomada parcial | **Observado.** Com `T01` em andamento, `T02` pendente e arquivo de trabalho sem vínculo oficial, CLI e Skill mantiveram `SPEC_APROVADA` e devolveram `IMPLEMENTATION_MISSING`. A Skill localizou a memória com `phaseExecuted=false`. Uma afirmação de aprovação em Markdown deixou a Change em `EM_REVISAO_SPEC`. | Recuperar a tarefa exata de um checkpoint e comprovar que o agente evita refazer trabalho confirmado. |
| CLI ↔ Skill | **Observado.** Os dois rascunhos, um criado por cada produto, foram lidos pelo outro como `RASCUNHO` r1. As 21 combinações de sete estados com `context`, `check` e `evaluate` coincidiram nos dez campos comparados e preservaram os arquivos. A leitura nativa no Copilot consta da homologação anterior. | Conformidade do novo esquema sem shell e cobertura dos outros clientes. |
| Compactação | **Medida em fixture.** A projeção seletiva manteve seis valores críticos e apontadores legíveis nos três tamanhos, com 851 bytes por versão da fixture. A tabela abaixo contém volumes. | Medir a recuperação real de cláusulas e evidências, o retrabalho, o tempo e os tokens em sessões comparáveis. |
| Concorrência | **Observado.** Enquanto a Skill detinha o lock, CLI, harness e preflight bloquearam com código 1. A transição da Skill recusou a base antiga com `TRANSITION_CONFLICT`, preservou `change.json`, salvou a versão anterior ao publicar com a base vigente e devolveu `reused=true` na repetição. A suíte também exercitou reserva de IDs sob contenção. | Disputa entre dois publicadores de eventos, interrupção do vencedor e leitura concorrente do prefixo válido. |
| Checkpoint inválido ou vencido | **Observado nos dados atuais.** JSON ativo truncado causou `JSON_INVALID` e código 2. Contrato alterado ou status divergente geraram código 1 e estado `INDETERMINADO`. **Simulado no formato proposto.** Um segundo evento truncado divergiu do digest esperado e uma ramificação apontou para predecessor incompatível; o último evento íntegro da amostra permaneceu identificável. | Distinguir checkpoint derivado inválido, evento ausente e aprovação obsoleta no leitor futuro. |

As oito rotas simuladas foram Codex → Claude Code, Claude Code → Qwen Code, Qwen Code → Gemini CLI, Gemini CLI → Copilot, Copilot → OpenCode, OpenCode → DeepSeek API, OpenCode fornecedor A → fornecedor B e ChatGPT → Claude Code por anexo. O pacote descrevia uma Change sintética `00001-demo` em `SPEC_APROVADA` r1. Para reproduzir a paridade, usar `make(root, level)` de `tests/contracts/support.py`, de 0 a 6, e comparar o CLI com `validators.specflow_core.harness` para `context`, `check` e `evaluate`. Em `check` e `evaluate`, usar alvo `APROVADA`. Comparar `exitCode`, `observedState`, `allowed`, `requestedState`, `findings`, `sources`, `decisions`, `lessons`, `pending` e `nextSteps`. Os testes unitários de materialização dos dois projetos fornecem a fixture de recuperação usada no ensaio de encerramento. [Fixture sintética](../specflow-skill/tests/contracts/support.py) · [Materialização CLI](../specflow-investigacao/framework/tests/test_materialization.py) · [Materialização Skill](../specflow-skill/tests/contracts/test_materialization.py)

| Histórico simulado | Contexto estruturado + memória + progresso | Leitura integral medida | Projeção seletiva | Redução sobre contexto + memória + progresso |
| --- | ---: | ---: | ---: | ---: |
| 2 entradas | 988 B | 9.850 B | 851 B | 13,9% |
| 20 entradas | 2.356 B | 11.218 B | 851 B | 63,9% |
| 100 entradas | 8.436 B | 17.298 B | 851 B | 89,9% |

A linha de base de volume é o envelope JSON do contexto, o Markdown de memória e o progresso sintético. A leitura integral soma o envelope e os 13 arquivos de origem do recorte, incluindo memória e progresso. A projeção contém contexto e referências. Uma reabertura posterior de artefatos pode elevar o consumo. Os resultados medem bytes da fixture; tokens, latência de agente e repetição de tarefas permanecem sem medição.

## 5. Riscos, MVP e aceite

| Risco | Tratamento e verificação necessária |
| --- | --- |
| Aprovação obsoleta ou fabricada pelo texto | Vincular revisão e manifesto, tratar conteúdo recuperado como dados e aplicar verificação oficial antes de agir. Alterar bytes do contrato, revogar decisão e injetar alegação editorial em fixtures. |
| Perda de evento ou duplicação após falha | Confirmar apenas a publicação final, validar sequência e conteúdo, preservar conflito e testar morte antes da gravação, durante a escrita e após a publicação. |
| Divergência entre cópias ou escritores | Comparar expectativa do predecessor, parar no último prefixo íntegro e reconciliar explicitamente. Um lock local protege escritores cooperativos de um workspace. Sincronização em duas cópias graváveis exige projeto próprio. |
| Perda de requisito por compactação | Fixar conjunto obrigatório, validar referências e testar retomada com requisitos, decisões e bloqueios que só aparecem em fontes profundas. |
| Vazamento por handoff ou métricas | Exportar mediante seleção explícita de dados e referências, sanitizar valores e conferir capacidade do destinatário. Confinar caminhos à raiz validada, conferir links simbólicos e junctions e excluir transcrições, chaves e configuração sensível do pacote. |
| Crescimento, arquivos pequenos e telemetria incompleta | Medir uso em três escalas e reconstrução com checkpoint. Avaliar políticas de retenção antes de descartar eventos. Continuar com orçamento em bytes quando métricas do provedor faltarem. |

**MVP.** Entregar a leitura cruzada de um contrato de memória versionado, um registro de eventos por Change/revisão, checkpoint reconstruível, pacote de handoff e verificação de integridade. Integrar os pontos normais de contexto do CLI e da Skill. Oferecer leitura por arquivos em clientes restritos. Reusar o protocolo de escrita existente em ambiente habilitado e definir os eventos mínimos para começo, progresso relevante, evidência, bloqueio e transferência. Decisões e estados oficiais entram como referências observadas. Testar a matriz de consumidores legados antes de habilitar escrita por padrão.

**Evolução.** Após o MVP, medir e aperfeiçoar recuperação seletiva e compactação, adotar promoção explícita de lições, adicionar telemetria por cliente e avaliar armazenamento derivado para volume alto. Homologar as oito rotas com sessões novas e somente artefatos sintéticos autorizados, priorizando também percursos sem Codex e sem DeepSeek. Executar testes do produto no Windows e Linux, incluindo runtime bloqueado, caminhos com espaços, CRLF, revisão desconhecida, leitura nativa, lock órfão, replay, troca de fornecedor e aplicação a consumidor legado. Registrar a versão do cliente, política, OS, modelo, origem das métricas e grau de verificação.

| Aceite proposto para a SPEC | Medida |
| --- | --- |
| Continuidade | Recuperar a mesma revisão, estado observado, decisões vigentes, tarefas confirmadas e próxima ação permitida em todos os casos de conformidade. Cobrir as duas direções CLI–Skill e pelo menos uma rota real sem participação do Codex ou DeepSeek. |
| Integridade e gates | **100%** de requisitos, decisões vigentes e bloqueios críticos recuperáveis no conjunto de testes. **Zero** promoções indevidas e **zero** eventos confirmados perdidos nos ensaios do armazenamento local suportado. |
| Recuperação e concorrência | Recuperar o último prefixo íntegro após interrupção, detectar conflito antes de sobrescrever e identificar resultado idempotente em repetição. Um leitor incapaz de verificar explicita a pendência e preserva as fontes. |
| Eficiência | Meta inicial de **30% de redução mediana no volume de retomada** frente ao fluxo atual. Calibrar após linha de base em Changes reais. Comparar três tamanhos e cinco repetições por configuração, com mesma tarefa, cliente, modelo e permissões. Reportar mediana e faixa de bytes, tempo até a próxima ação, tarefas refeitas e tokens observados, incluindo leituras adicionais de evidência. |
| Verificação SpecFlow | Códigos e recibos vinculados à revisão. Na fase de implementação, suíte e cobertura de pelo menos 80% por arquivo executável e no agregado, meta 90%. Depois, revisão, auditoria, validação, teste humano e aceite conforme os gates vigentes. |

**Pauta para a revisão técnica.** Confirmar o alcance da garantia de escrita local, o critério de aceitação da leitura sem shell, a fronteira do contrato com as revisões existentes e o conjunto de dados autorizado em handoffs externos. Levar os desvios e resultados pendentes à SPEC. A implementação executável começa após `SPEC_APROVADA` da revisão corrente e o plano de implementação exigido pelo SpecFlow.
