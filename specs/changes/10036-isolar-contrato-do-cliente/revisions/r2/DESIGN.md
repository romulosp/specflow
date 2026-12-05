# Design da CLI SpecFlow 0.2.4

A geração usa os quatro modelos de produto do pacote. O contrato e a sua matriz são entradas da materialização. O cliente da CLI pode optar pelo protocolo de política separada com processPolicy=true.

O materializador calcula o registro de política com os estados requeridos, o piso e a meta de cobertura e as regras de autorização humana e segurança do pacote instalado. Grava o registro ao lado do parecer da tentativa, com o sufixo -process-policy.json. O campo processPolicyRef liga a Change ao registro. São mantidos o manifesto do contrato, a identidade e os dados de versão e digest da política.

O gate avalia o vínculo e o conteúdo da política a partir de SPEC_APROVADA. Os diagnósticos são PROCESS_POLICY_SCOPE, PROCESS_POLICY_MISSING e PROCESS_POLICY_DIVERGED. A decisão humana e a prova técnica são verificadas nos registros próprios.

A atualização explícita usa a transação da CLI e o inventário de arquivos gerenciados. A verificação de integridade precede a escrita. A versão do inventário é distinta da versão da política.
