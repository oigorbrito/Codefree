# Incidente de entrega local — Latitude 01-interval-merge

## Evidência observada (usuário, 2026-12-16)

O CLI real executou OpenAI gpt-6-luna. A tentativa de patch no tronco foi negada pelo hook oficial ("Hermetic Worktree Violation (Law 3)"). O agente criou SUB-3, corrigiu a função e executou os seis testes originais com sucesso na worktree. Nomos verify falhou em 40/42; após docstring, o commit/sync foi negado em 41/42, pois a suíte original está na raiz e não no pacote src. Nenhuma evidência de alteração entregue ao diretório original. O resultado de entrega é incompleto; o relatório independente e os tokens/tempo dessa sessão não foram fornecidos. Uma tarefa real anterior e stats com US$0,00 e modelo openai/gpt-6-luna corroboram operação local, não verificam independentemente a credencial ou faturamento.

## Causa

O adapter original reference/adapter/nomos_opencode.py, método _runtime_env, define NOMOS_CONTAINER_SANDBOX=1. Nomos fixado em ee66b7e07cc021c1cfb0ca76fb6e8770546a0ca1, substrate/cli/hookcmd/cmd_hook.go, dispatchPreToolHook, seleciona EvaluateContainerPreToolHookWithProfile em vez de EvaluatePreToolHookWithProfile nesse modo; cmd_hook_pre.go, evaluateWorktreeBoundary, exige worktree no modo local. O instalador interativo explicitamente remove NOMOS_CONTAINER_SANDBOX. Portanto a diferença de política é deliberada e explicada, não um defeito na solução JS. Nunca ativar essa flag no host; não mudar as leis, a suíte ou a versão dos componentes para forçar aprovação.

## Correção candidata e gates

- I5 execução real: OBSERVED_PASS, relato e logs do usuário; OAuth Plus não verificado independentemente, US$0 registrado não é prova de faturamento ou consumo de cota.
- I6 fidelidade histórica: GAP_EXTERNAL, revisão original Harbor, Runta e provider original não reproduzidos.
- R0 causa identificada: PASS_SOURCE. Adapter e hook upstream preservados.
- R1 regressão de entrega original: PASS (sintético, CI 49894025752). Novo workflow arena-latitude-regression usa o adapter original, Harbor candidato, Node e binários fixados, rede desligada, prompt e três arquivos originais verificados por Git blob hash. O modelo HTTP sintético fornece a edição, não mede desempenho de modelo; o verificador independente exige os seis testes na raiz, testes e package.json intactos, sem worktrees.
- R2 modo local contêiner: PASS_SETUP (CI 49894025752); execução autenticada ainda candidata. reference/local/codefree-container é um transporte local separado, não substitui o adapter original nem prova paridade. CI verifica instalação/contêiner/hook sem inferência. O uso real requer Docker Linux no WSL, perfil OAuth existente, projeto confiável e autorização explícita de montagem do perfil. Não herda chaves do host. A verificação de OAuth ocorre no contêiner; nenhuma credencial impressa. A rede bridge é necessária para o provedor; não é isolamento de rede/segredos. Somente uso em tarefa descartável.
- R3 confirmação ponta a ponta pelo Plus no modo contêiner: GAP_LOCAL_AUTH, não executar sem acesso e autorização; nenhuma inferência real nesta regressão.

A implementação não pretende eliminar a governança interativa. O modo host permanece inalterado e não é o modo de benchmark Arena. Não há conclusão de custo/velocidade comparativa a partir do provider sintético.

## Execução CI 49893221687

Preparação, hashes dos arquivos originais e teste `--check` em Docker: PASS. A regressão Harbor falhou antes de iniciar o agente: a imagem Python slim não continha Git, exigido para reproduzir o estado inicial observado. Corrigido para usar a mesma imagem Node Bookworm pinada já validada pelo transporte local, com Git e Python3 verificados antes da execução. Não houve inferência real ou resultado de qualidade. A revisão também protege `/profile` e `/codefree-bin` com política externa Nomos read-only (defesa adicional por hook, não isolamento OS) e emite stats no mesmo comando após execução normal.

## Execução CI 49893574976

O transporte local atualizado passou novamente em Docker. O adapter original executou o prompt original, fez edit diretamente em /workspace/src/intervals.js, sem worktree, e o verificador original preservado retornou TRIAL_EXCEPTION None e TRIAL_REWARD {'reward': 1.0}. A trajetória registra Nomos 4.39.1, OpenCode 2.4.3, container_sandbox=true e orçamento 120s. O gate de entrega do artefato foi comprovado. O workflow completo ficou vermelho porque o provider HTTP sintético recebeu chamadas auxiliares de título/resumo (seletor gpt-6-luna local, sem acesso ao provedor real) e tentativa de selecionar webfetch ausente em chamadas sem as ferramentas esperadas. A regressão exige zero erros de fixture, portanto não declaramos CI verde. Corrigido somente o simulador de requisições auxiliares, mantendo prompt, código, testes, adapter e critérios intactos; a prova anterior de hard-deny webfetch continua válida. Nenhum consumo Plus.

## Execução CI 49894025752 — concluída com sucesso

Commit 3e49996cd6a9449138cd65b5ccd1b850a4e0ef5c; job 153762336192. `CONTAINER_CHECK_OK (no inference)`, `TRIAL_EXCEPTION None`, `TRIAL_REWARD {'reward': 1.0}`, `LATITUDE_ORIGINAL_ADAPTER_DELIVERY_PASS` com modelo sintético, seis requisições locais, Nomos 4.39.1, OpenCode 2.4.3, container_sandbox=true, nomos_budget_sec=120. Sem erros de fixture; verificador na raiz com os seis testes, sem worktrees, sem modificação da suíte original. R1 PASS; R2 PASS apenas de setup; R3 GAP_LOCAL_AUTH. Não inferir métricas reais de tokens, latência ou eficiência. Nenhum consumo Plus. https://github.com/oigorbrito/Codefree/actions/runs/49894025752
