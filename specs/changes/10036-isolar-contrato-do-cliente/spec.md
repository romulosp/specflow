# Requisitos e aceites r1

Responsabilidade técnica: delimitar fontes e registros do produto e do processo. Os domínios de negócio pertencem ao cliente.

RF-01: Gerar os quatro documentos com seções de produto. Remover dos modelos e instruções distribuídas nomes de agentes, estados do workflow e metas internas. Preservar exigências explícitas do cliente.
CA-01: Projeto novo gera modelos neutros. Cobertura exigida expressamente pelo cliente conserva sua fonte.

RF-02: Gerar controles de revisão, aprovação, cobertura, segurança e entrega de políticas confiáveis do framework em registro versionado separado. Vincular Change, revisão, manifesto e política. Manter matriz de produto independente.
CA-02: SPEC limpa passa pela verificação contratual. Gate detecta controle ausente, incorreto ou de outra revisão no registro técnico.

RF-03: Ler controles legados e atualizar modelos distribuídos com inventário. Preservar arquivos personalizados, documentos existentes, decisões e histórico.
CA-03: CLI abre projeto 0.2.2 ou 0.2.3. Atualização de modelo íntegro é repetível e alteração local gera conflito sem sobrescrita.
