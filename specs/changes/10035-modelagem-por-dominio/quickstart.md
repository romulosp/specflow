# Teste humano — modelagem por domínio, 10035 r1

Estado: IMPLEMENTADA; cenários humanos abaixo ainda não executados. O pacote é local e não representa a versão publicada no PyPI.

## Preparação no Windows

Pré-requisito: Python 3.11 ou superior com `venv` e `pip`. No PowerShell, a partir da raiz deste repositório, escolha um nome de diretório de teste que ainda não exista. Os comandos abaixo criam somente arquivos locais nesse diretório:

```powershell
$teste = 'specs/changes/10035-modelagem-por-dominio/evidence/teste-humano-local'
if (Test-Path $teste) { throw 'Escolha outro diretório de teste ainda inexistente.' }
python -m venv "$teste/venv"
& "$teste/venv/Scripts/python.exe" -m pip install --no-index specs/changes/10035-modelagem-por-dominio/evidence/build/specflow_cli-0.2.1-py3-none-any.whl
& "$teste/venv/Scripts/specflow.exe" --version
& "$teste/venv/Scripts/specflow.exe" init "$teste/consumidor" --integration codex --integration copilot
& "$teste/venv/Scripts/specflow.exe" nova-change 'Pedidos e estoque' --project "$teste/consumidor"
```

Resultado esperado: versão `0.2.1`, `init: prepared`, `nova-change: prepared` e Change `00001-pedidos-e-estoque`. O wheel tem SHA-256 `0565e78677ce50864cc8bad549144c7d56033f133915cc76f31bf462d62f1bcf`. A preparação foi repetida em ambiente isolado em 14/11/2026. O terminal prepara arquivos; não executa o agente nem aprova a Change.

## Cenários para observar

1. **CA01:** abra `$teste/consumidor/docs/modelagem/EXEMPLOS.md`. Confira os dois domínios Pedidos e Estoque, seus invariantes e o contrato de reserva; confira também o domínio único justificado e a demanda técnica sem domínio inventado. Esperado: responsabilidades e limites claros.
2. **CA02:** no mesmo arquivo, confira o vínculo entre critérios, componentes e testes; compare o achado sobre `GestorGeral` com a justificativa para `ConfirmarPedido`. Esperado: regras independentes separadas e orquestração fina aceita com justificativa. São exemplos, não uma análise automática.
3. **CA03:** abra `specs/changes/00001-pedidos-e-estoque/spec.md` e `DESIGN.md` dentro do consumidor. Esperado: rascunhos com orientações de domínio e pendências, sem domínios ou aprovação inventados. Confira também `specs/templates/` e as instruções instaladas para Codex e Copilot. A vinculação de hashes e sua invalidação são verificadas pelos testes automatizados, não por este roteiro visual.
4. **CA04:** acrescente uma linha identificável ao `spec.md` gerado e execute novamente o mesmo comando `init` acima. Esperado: a linha e a configuração do consumidor permanecem. A existência dos arquivos de integração não comprova descoberta ou invocação nos editores.
5. **CA05:** consulte [entrega e inventário](delivery.md) e [cobertura](coverage/coverage.json). Esperado: evidências de testes e cobertura documentadas; não há resultado humano implícito.

Para cada cenário, relate o resultado observado, inclusive qualquer erro. Os cenários permanecem pendentes até seu relato; não constituem revisão formal ou aceite final.
