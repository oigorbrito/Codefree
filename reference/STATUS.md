# Estado da implementação da referência — 2026-12-16

Branch implementation/arena-reference, sem merge em main. Regra do usuário: preservar arquitetura da Arena e simplificar somente com evidência de paridade. Desembolso incremental autorizado US$ 0; nenhum modelo real usado.

## Implementação efetiva

- OpenCode 2.4.3 e Nomos 4.39.1 em submódulos Git, commits e SHA-256 dos binários em manifest.json.
- Plugin oficial preservado byte a byte.
- Adapter original nomos_opencode.py, recuperado do Gist fixado, sem alteração, SHA-256 d7fb4c96797438f9cbb9e8b6044e3f7315cefb6720ba14347f686b7f04d77d17.
- Cinco configurações públicas originais recuperadas, incluindo dataset digest, modelo OpenRouter, Runta, tentativas, concorrência e armazenamento. Revisão histórica exata do Harbor permanece UNKNOWN_EXTERNAL.
- Harbor 0.27.0 (96c86af3bc6d7e92f21fc771d21273be4714c8e9) candidato compatível validado. Não afirmar equivalência ao ambiente histórico Runta.

## Gates de implementação

| Gate | Estado | Evidência |
|---|---|---|
| I0 Decisão de referência | PASS | DECISION.md |
| I1 Componentes e fontes materializados | PASS | run 49881024974 |
| I2 Adapter original e configurações públicas recuperados | PASS | runs 49881024974, 49881771696 |
| I3 Instalação pelo adapter original, user scope, pacing e políticas | PASS | run 49881771696 |
| I4 Execução integrada ponta a ponta | PASS (sintético, Harbor candidato) | run 49882262658 |
| I5 Execução real local e autenticação Plus | OBSERVED_PASS (execução); OAuth não verificado independentemente | Logs e stats do usuário: GPT-6 Luna, tarefa real anterior concluída, US$0 registrado. Ver INCIDENT-LATITUDE.md. |
| I6 Fidelidade histórica integral | GAP | Harbor histórico não identificado; Runta original e modelos OpenRouter não reproduzidos sob restrição Plus |

### Evidência I4
https://github.com/oigorbrito/Codefree/actions/runs/49882262658 ; job 153720737988, commit c354cac0e2ced3fd6416e64fd25cd049da2ce7ea, completed/success. TRIAL_EXCEPTION None; TRIAL_REWARD 1.0; ORIGINAL_ADAPTER_HARBOR_TRIAL_OK {"reward":1,"model":"synthetic","agent":{"name":"nomos-opencode-v2","version":"2.4.3","model_name":"openai/fixture-target","extra":{"substrate":"nomos","nomos_version":"v4.39.1","container_sandbox":true,"nomos_budget_sec":120}},"requests":5}. Uma tarefa sintética do fixture oficial Harbor, adaptada para glibc e rede no-network. Harbor executou o adapter original, binários exatos, modelo HTTP local sintético; verificador avaliou o artefato; trajetória ATIF identificou agente e substrato. Não mede qualidade GPT nem reproduz benchmark Arena. A tarefa foi escolhida para validar o encadeamento novo (não para repetir G0-G4 ou benchmark externo).

## Gates de investigação anteriores
G0–G4 PASS nos escopos já documentados. G5 original (benchmark A/B real) GAP; a decisão do usuário elimina sua necessidade como pré-condição para implementar a referência, mas não constitui aprovação empírica de causalidade, custo ou paridade. G6/G7 NOT_APPLICABLE até referência estabelecida e proposta justificada de redução. G8 PASS para decisão inicial de arquitetura, não para adoção de simplificações ou prova de superioridade econômica. Sem fork customizado, sem alteração upstream e sem merge em main.

A primeira definição ampla dos triggers fez CI de montagem repetir automaticamente em commits de recuperação do adapter e configuração; foi restringida em b673fed2631c4dfe11d89d87b1a8c26c5eb818f9. As novas execuções dirigidas verificaram diferenças concretas (adapter user-scope e Harbor ponta a ponta). Não repetir benchmarks externos, não transformar o smoke test em prova de capacidade e não substituir OpenRouter por GPT alegando que os resultados são equivalentes.

## Incidente posterior de entrega local

Ver [INCIDENT-LATITUDE.md](INCIDENT-LATITUDE.md) para diagnóstico, correção candidata e gates R0–R3. O modo host não corresponde à política do adapter Arena. Nenhuma alteração no adapter original, plugin, submódulos ou testes publicados.

**Atualização:** R0 PASS_SOURCE; R1 PASS (entrega com adapter original e verificador Latitude, provider sintético, CI 49894025752); R2 PASS_SETUP (launcher Docker, sem inferência); R3 GAP_LOCAL_AUTH. I6 GAP_EXTERNAL. Nenhum benchmark real repetido e nenhum merge em main. O transporte local permanece separado do adapter histórico.
