# Auditoria e gate confiavel

O agente usa a capacidade security-audit local para analisar o codigo atual, registrar scope, artifacts, findings, checks e limitacoes em security-audit.json.
Execute specflow validar --change ID. A rotina confiavel instalada grava security-gate.json sob lock; nao executa scanner/comandos do JSON ou script importado do consumidor.
O script verificar_seguranca.py e uma entrada explicita que encaminha a essa CLI via PATH, sem shell. Requer specflow instalado e no PATH; falha de localizacao/execucao mantem pendente.
Qualquer achado aberto, inclusive info/low, auditoria/check incompleto/antigo ou erro bloqueia. Gate 0 e necessario, mas nao basta sem binding atual e revisao tecnica.
Registro de seguranca referenciado por change.securityRefs: schemaVersion, id, targetManifest, auditRef/gateRef, auditDigest/gateDigest, exitCode/status/findingRefs e evidenceManifest cobrindo todos os evidenceRefs de checks/findings com role=evidence e perfil de bytes.
Depois da execucao, o executor da auditoria registra o binding dos artefatos realmente analisados, sem fabricar passed. Repita validar para conferir os vinculos; ele nao os reescreve para esconder evidencia antiga.
PDF e opcional e nao satisfaz o gate. Recursos externos nao configurados permanecem inativos, sem substituir auditoria ou cobertura por um resultado ficticio.

Novos registros ficam em evidence/security/; caminhos legados permanecem validos. Se ambos existirem ha conflito.
