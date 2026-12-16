# G5/G8 — auditoria de evidências existentes, 2026-12-16

Mandato: US$ 0 de desembolso incremental, somente cota Plus, não repetir experimentos sem objetivo discriminante. Nenhum novo teste de inferência nem repetição G0–G4.

## Nova evidência: correção da Arena

PR https://github.com/frontier-harness-eval/arena/pull/67 agora fechada e merged; merged_at 2026-12-16T18:09:26Z, merge commit 15d64b647bca41303c6641d3a38fe9600e4423a1. Consultado código e snapshot no merge commit. Em leaderboard/scripts/build-submissions.mjs, blob 58ba92b36946f4a0fb7be3956b2f1ea36884f18b, listCost retorna null para adaptadores afetados sem reasoning_tokens. Em leaderboard/data/lite.json nesse mesmo commit, 500/500 registros Nomos sem cost_usd e 500/500 baseline OpenCode 2.2.7 com custo numérico. A correção evita imputação zero, mas não recupera custo real do Nomos. Não usar custo histórico para G5/G8. Fontes:
- https://github.com/frontier-harness-eval/arena/blob/15d64b647bca41303c6641d3a38fe9600e4423a1/leaderboard/scripts/build-submissions.mjs
- https://github.com/frontier-harness-eval/arena/blob/15d64b647bca41303c6641d3a38fe9600e4423a1/leaderboard/data/lite.json

## Reanálise descritiva sem inferência

Fonte: snapshot histórico fixado 44508392765d84648d3c9de8745c524813ba7eeb. Filtrar harnesses opencode-2.2.7 e nomos, 25 tarefas x 4 tentativas por modelo e braço. Sucesso = outcome 0 sem flag; outcome 3 permanece no denominador como não sucesso nesta sensibilidade; timeout = outcome 2 (não inclui outcome 3). Agregar diferenças dentro de tarefa (B-A sucesso; A-B timeout), reamostrar 25 tarefas inteiras com reposição, 10.000 replicações/modelo, LCG seed inicial 20261216, a=1664525, c=1013904223, mod=2^32; percentis empíricos índices 250 e 9749 em vetor ordenado, ordem de modelos do JSON. IC exploratório bilateral 95%, sem correção multiplicidade. Pareamento por tarefa, não por seed de execução. Sem causalidade devido a versões, configurações e provedores diferentes.

| Modelo | Delta sucesso pp [IC] | Redução timeout pp [IC] | Tarefas vitória/empate/derrota |
|---|---|---|---|
| GLM-5.3 | +19 [9,31] | 21 [12,31] | 15/8/2 |
| GLM-5.3-Flash | +14 [3,26] | 12 [2,24] | 8/15/2 |
| DeepSeek | -4 [-11,1] | 2 [0,5] | 1/21/3 |
| Muse | 0 [-12,11] | 0 [-6,6] | 6/15/4 |
| Kimi | +1 [-10,14] | 5 [-4,17] | 3/17/5 |

Sinal concentrado na família GLM. A diferença não autoriza atribuir ganho ao Nomos nem extrapolar a GPT; sem necessidade de repetir Arena completa. O tratamento outcome 3 como falha é diferente do denominador histórico 499; por isso GLM +19 pp em vez de +19,9.

## Evidências complementares

- https://github.com/TraceLite-AI/TraceTrial-Bench (seção Community runs): 95 tarefas e 190 execuções retidas, Claude Code com/sem Nomos. Mantenedores verificaram checksums e recalcularam médias publicadas, sem reexecutar/reavaliar; dois pares com tempos diferentes e dois scorecards com itens fora da rubrica. Nomos reporta 44,89 -> 48,78 escore geral, 55 -> 45 falhas atribuídas ao harness. Útil para hipótese de governança/contexto, não comparação OpenCode + GPT. Não repetir esse estudo.
- https://github.com/mgantlett/nomos/blob/ee66b7e07cc021c1cfb0ca76fb6e8770546a0ca1/README.md : autor reporta 108 episódios (54 por braço) com modelos abertos, Nomos 4.13.1, ganho em tarefas brownfield. Teste referenciado https://github.com/mgantlett/nomos/blob/ee66b7e07cc021c1cfb0ca76fb6e8770546a0ca1/substrate/cli/cleanroom_obligation_polyglot_stress_test.go (blob 89c1c9ba9497bb28d33035b57d714af4838475e5) sem chamada LLM, cria fixtures e valida regras determinísticas. Não constitui reprodução dos 108 episódios. Relatório D-11 inacessível na consulta; não validar a alegação econômica. Não confundir ausência de evidência recuperável com prova de inexistência.
- Busca pública dirigida não localizou estudo que isole OpenCode 2.4.3 +/− Nomos 4.39.1 com modelo GPT da assinatura e comparação econômica aplicável.

## Compatibilidade Plus confirmada documentalmente para a versão fixada

https://github.com/anomalyco/opencode/blob/4e517ca4987fd57daffef1b47dd16c31c165b114/services/site/src/docs/content/providers.mdx#L31-L38 (blob 643e0ae6ddefe6228c52127a9df1c033c252e95a): instruções de Sign in with ChatGPT, /connect e /models para Plus/Pro. Não é evidência de login executado.
https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites : a opção de compartilhar plano com app é separada do login; uso de créditos após cota só se permitido; Settings > Usage permite limitar app e revisar uso. Não houve sessão autenticada acessível nem permissão de usar créditos. Não transferir credenciais para CI público. A etapa restante é login oficial no executor privado do usuário, autorização do uso da cota e desativação de uso de créditos. Este ChatGPT não tem como delegar a própria sessão ao CLI.

## Decisão

G0–G4 mantidos PASS no escopo já demonstrado. G5 GAP: sem evidência A/B causal e econômica transferível à combinação proposta e sem executor autenticado. G6/G7 NOT_APPLICABLE. G8: parecer provisório de não adoção definitiva; gate final GAP se exigir decisão empírica de eficácia. Não declarar H0 provada. Não repetir benchmarks alheios. Se acesso Plus oficial disponível, único objetivo do novo A/B é discriminar benefício incremental no modelo realmente disponível, com verificador independente e menor desenho justificado. Se nenhum acesso ou benefício informacional suficiente, interromper sem ampliar infraestrutura ou gastar. Sem novos experimentos, sem uso de credenciais, sem merge.
