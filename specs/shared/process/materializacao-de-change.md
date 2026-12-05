# Materialização de Change na CLI SpecFlow 0.2.3

Contrato da integração local entregue com a Change 00036 r1 do jogo Fábrica. A autorização e o manifesto ficam nessa Change. Os quatro documentos aprovados das Changes anteriores mantêm seus hashes.

## Operação e entradas

`specflow --json materializar-change --change <change-id> --request <arquivo>` recebe os quatro documentos contratuais e os insumos já gravados pelo cliente. A CLI confere o manifesto, o parecer estruturado, a matriz, os recibos de execução e os caminhos. A troca das referências ativas usa a transação da Change. O cliente informa o SHA-256 do registro anterior para uma substituição por nova tentativa na mesma revisão. As referências anteriores continuam disponíveis para auditoria.

Os documentos usam `sha256-utf8-lf-v1`. O arquivo complementar de controles integra o manifesto de artefatos por tentativa em `sha256-bytes-v1` e referencia os mesmos paths e hashes contratuais.

## Controles de processo

A CLI aceita vínculos com IDs explícitos. O formato por cláusula acrescenta `clause` com `category`, `line` e `excerpt`. `artifactRef` identifica o documento do manifesto. A linha começa em 1 após remover o BOM inicial e normalizar as quebras de linha. O trecho é literal. `taskIds` lista as referências de tarefas identificadas pelo cliente.

| Categoria | Fase |
| --- | --- |
| `spec_review` e `human_decision` | `revisao_spec` |
| `planning` | `planejamento` |
| `tests_coverage` | `implementacao` |
| `implementation_review` | `revisao_implementacao` |
| `validation_gate` | `validacao` |
| `human_delivery` | `teste_humano` |
| `final_decision` | `aceite_final` |

A CLI verifica a fase da categoria, a referência, a posição e o trecho antes de publicar o registro. Os vínculos registram a responsabilidade, o método requerido e o status `planned`. Uma citação inválida produz `MATERIALIZATION_CLAUSE_INVALID`. A aprovação da SPEC depende do gate e da decisão humana explícita vinculada ao contrato. A entrega para teste humano pode ocorrer em IMPLEMENTADA. A validação formal tem evidências próprias.

## Compatibilidade e verificações

A CLI 0.2.3 aceita o inventário de arquivos gerenciados de consumidores 0.2.2 durante o `doctor`, sem reescrever a configuração. Novos consumidores recebem o inventário com a versão instalada. O teste `test_clause_controls_require_literal_text_in_the_manifest_document` cobre o aceite de texto UTF-8 com BOM e CRLF e a recusa de uma citação adulterada.

## Política operacional separada na versão 0.2.4

A Change 10036 acrescenta o campo opcional `processPolicy: true` à solicitação de materialização. A CLI grava um registro dedicado junto ao parecer e inclui `processPolicyRef` no registro da Change. A política instalada determina estados requeridos, cobertura, segurança e autorização humana. O registro é vinculado à revisão da Change e aos hashes dos quatro documentos do cliente. O gate verifica a referência e compara o conteúdo com a política vigente. A decisão humana e as evidências continuam exigidas em suas fases. Consumidores 0.2.2 e 0.2.3 preservam a leitura de registros anteriores.
