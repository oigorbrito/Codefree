# OpenCode + Nomos — protocolo e auditoria inicial

Data de consulta: 2026-12-16. Estado: investigação, sem adoção. Fonte do mandato: handoff integral fornecido nesta conversa. Este documento é uma operacionalização do mandato, não um substituto das evidências.

## Escopo e isolamento

Repositório de trabalho explicitamente informado: oigorbrito/Codefree. GitHub informa fork=false; a árvore main já contém código. Nenhuma conclusão sobre a proveniência desse código foi inferida; não foi usado como baseline experimental. O registro fica em branch research/opencode-nomos-g0-g4, sem merge. Nenhum outro projeto pessoal, FineCode, Pi + Nomos ou histórico privado foi consultado. Não modificar upstream, executar inferência paga, usar credenciais pessoais de modelos ou contratar infraestrutura. O conector GitHub autorizado foi usado para ler fontes públicas e registrar este protocolo. Nenhum novo projeto ChatGPT ou novo repositório remoto foi criado.

## Hipóteses e desenho

H0: Nomos não produz benefício líquido em condições equivalentes.
H1: Nomos melhora sucesso, timeouts ou retrabalho o suficiente para justificar custo adicional.
H2: mecanismos mínimos de orientação, gestão temporal e feedback reproduzem o benefício com menor complexidade.
H3: uma distribuição reduzida preserva comportamento e resultados do motor oficial.

A: OpenCode oficial v2.4.3 headless. B: mesmo artefato e configuração, mais plugin oficial Nomos v4.39.1. C: ablação mínima apenas se B justificar. D: slim/SDK apenas se benefício e necessidade de redução forem demonstrados, comparado ao braço vencedor. Não criar fork. Não equiparar headless a build reduzida, nem SDK a menor dependência.

Antes de benchmark real: fixar modelo/provedor/revisão, esforço, ferramentas, instruções, ambiente, orçamento e política de rede; alternar ordem A/B; parear por tarefa e tentativa; manter verificador independente fora do alcance do agente; registrar exclusões e penalidades simetricamente. Fixar margens de benefício, não inferioridade, custo aceitável, tamanho amostral e parada antes de executar. Não calcular incerteza tratando tentativas de uma tarefa como independentes. GLM-5.3 é candidato preliminar de piloto pelo sinal público; não é seleção definitiva nem resultado causal. Sem autorização de orçamento não executar G5.

Métricas: sucesso, timeouts, segundos totais/sucesso, custo total/sucesso, entrada/saída/raciocínio/cache separados (ausente != zero), retrabalho, intervenções, falsos bloqueios, tamanho, dependências, manutenção e segurança. Custos de tabela não equivalem a fatura.

## Fontes e versões verificadas por consulta ao GitHub

| Fonte | Ref/commit |
|---|---|
| OpenCode | v2.4.3 = 4e517ca4987fd57daffef1b47dd16c31c165b114 |
| Nomos | v4.39.1 = ee66b7e07cc021c1cfb0ca76fb6e8770546a0ca1 |
| Arena snapshot | 44508392765d84648d3c9de8745c524813ba7eeb |
| Eval (main consultada) | 84a29789534af5b316df642be279c23c84caa2e4 |
| Adaptador customizado declarado nas submissões | gist 35b5891c43c2d28a7b67d140257e287c, revisão b8cf02a92ea11ec67cdbbb51c663264bec9b8577; conteúdo indisponível nesta sessão |

- https://github.com/anomalyco/opencode/releases/tag/v2.4.3 (publicada 2026-11-29)
- https://github.com/mgantlett/nomos/releases/tag/v4.39.1 (publicada 2026-12-01)
- https://github.com/frontier-harness-eval/arena/blob/44508392765d84648d3c9de8745c524813ba7eeb/leaderboard/data/lite.json
- https://github.com/frontier-harness-eval/eval/blob/84a29789534af5b316df642be279c23c84caa2e4/suites/baseten-eval.json
- https://github.com/mgantlett/nomos/blob/ee66b7e07cc021c1cfb0ca76fb6e8770546a0ca1/substrate/cli/templates/hooks/nomos.ts.tmpl
- https://github.com/anomalyco/opencode/issues/69918
- https://github.com/frontier-harness-eval/arena/pull/67
- https://opencode.ai/docs/cli/

### Digests publicados, não recalculados

| Artefato | Bytes | SHA-256 declarado pelo GitHub |
|---|---:|---|
| opencode-linux-x64.tar.gz | 130429864 | 1bf509e8055b00693bf14d1623fd74712a7c6c107565e2acf38044944e7535d7 |
| nomos_4.39.1_linux_amd64.deb | 8293964 | 2db0ff8dd4fecdf6d84c3bed86eda237ca679b83ba3eb2f636e320853ffcda11 |

Nenhum binário foi obtido; não confundir digest de metadata com hash verificado dos bytes. A seleção Linux x64/glibc e .deb é preliminar; plataforma final precisa corresponder ao runner.

## Auditoria do snapshot Arena

Commit do snapshot datado 2026-12-10; campo generated_at 2026-11-06 anterior às releases acima. Não interpretar generated_at como data de execução das submissões. Dataset lite v1.0.0: 25 tarefas, quatro tentativas, cinco modelos comuns. A partir dos arrays trials e trial_fields, agrupar por harness/modelo; outcome 0 sem flag = sucesso ajustado, 2 = timeout, 3 = excluído do denominador para a comparação histórica. A leitura das contagens foi feita diretamente do JSON retornado pelo GitHub, não de resultados privados.

| Modelo | OpenCode 2.2.7 sucessos ajustados/N | OpenCode 2.2.7 timeouts | Nomos sucessos ajustados/N | Nomos timeouts |
|---|---:|---:|---:|---:|
| GLM-5.3 | 67/100 | 24 | 86/99 | 3 |
| GLM-5.3-Flash | 73/100 | 16 | 87/100 | 4 |
| DeepSeek-V4.1-Flash | 89/100 | 2 | 85/100 | 0 |
| Muse Spark Open | 84/100 | 2 | 84/100 | 2 |
| Kimi-K3 | 85/100 | 8 | 86/100 | 3 |
| Total | 398/500 | 52 | 428/499 | 12 |

Bruto: baseline 405 sucessos, 7 flags em sucessos; Nomos 434 sucessos, 6 flags em sucessos, 1 outcome 3. Readme diz que logs da execução oficial v1.1 não foram publicados nem inspecionados para uso de engine; snapshot contém flags no baseline; origem das flags a esclarecer. A análise não comprova causalidade nem equivalência de condições. Diferença ajustada +6,17 pontos percentuais; sem exclusão Nomos = 428/500. Timeouts 52 vs 12, concentrados nos GLM. Nenhum resultado de custo aprovado: PR 67 aberta e não mergeada na consulta, relata omissão de reasoning tokens em Harbor, enquanto baseline usa proxy de contabilização distinto. Revalidar rollup, esquema e preços antes de monetizar.

## G1 — recuperação de configuração

Baseline publicado: suite Eval acima, CommandAgent, OpenCode 2.2.7, pacote npm verificado pelo digest da suite, provider Baseten via proxy local LiteLLM 127.0.0.1:4011/v1, esforço max e limite upstream de 131072 tokens conforme README. Comando publicado: opencode run --standalone --model=baseten/{alias} --format=json --thinking --auto -- "$(cat "$INSTRUCTION_FILE")". XDG_DATA_HOME/XDG_STATE_HOME e OPENCODE_FAKE_VCS=git configurados. Suite atual fixada para inspeção, não comprovada como revisão exata de cada trial original.

Nomos: submissões abaixo, todas mergeadas. Declaram hooks Go, NOMOS_CONTAINER_SANDBOX=1, orientação cache-estável Turn-0, verificação shell/heredoc, pacing 65%/80%, proteção read-spiral, WebSearch/WebFetch desabilitados; esforço max exceto Muse xhigh (OpenRouter não oferecia max). Adaptador customizado não equivalente por presunção ao plugin distribuído.

| PR | Modelo | Head SHA | Job público |
|---|---|---|---|
| [18](https://github.com/frontier-harness-eval/arena/pull/18) | GLM-5.3-Flash | 2599547e75d8112763a3be654e30850d538fabef | https://hub.harborframework.com/jobs/3f06f645-b652-44b0-b011-925f7528ad3a |
| [19](https://github.com/frontier-harness-eval/arena/pull/19) | DeepSeek | b1549d8ab5dd06930cbf8fbfffc966b17276caf0 | https://hub.harborframework.com/jobs/cf22353b-655f-49ff-881f-4a21b15a1638 |
| [20](https://github.com/frontier-harness-eval/arena/pull/20) | GLM-5.3 | 737ddff9d9ec06566f6328dfae4f23f1384485f8 | https://hub.harborframework.com/jobs/a20ece3c-93f0-4368-a971-d466cc743dab |
| [21](https://github.com/frontier-harness-eval/arena/pull/21) | Muse | d87a3c9fad22a75c223f69554f65aab660c34cc3 | https://hub.harborframework.com/jobs/6d522989-7c2a-42ca-9dc7-7717039bd41d |
| [22](https://github.com/frontier-harness-eval/arena/pull/22) | Kimi | f46a6f5b24d3afa564e9170aa367ec110bad0d68 | https://hub.harborframework.com/jobs/6da37374-640b-415a-b789-d1fcebae701a |

Lacunas: https://gist.github.com/mgantlett/35b5891c43c2d28a7b67d140257e287c/b8cf02a92ea11ec67cdbbb51c663264bec9b8577 e raw inacessíveis; primeiro job Harbor testado inacessível. Trajetórias, provider exato por modelo, flags CLI completas, conteúdo e parâmetros do adaptador, prompts, orçamento por tarefa, revisão original do avaliador e equivalência de verificadores não comprovados. As configurações recuperadas são declarações públicas e código da suite, não uma reprodução.

## G2–G4 — análise estática e plano de testes

No ambiente desta sessão: node v22.16.0, Go, Git 2.47.3, unshare presentes; opencode, nomos, bun e docker ausentes no PATH. curl GitHub falhou com DNS. Não foi executado nenhum binário dos dois produtos. Nenhum gasto. O acesso textual por conector não transfere binários para o executor. Não usar execução remota que possa gerar custos sem autorização.

A documentação oficial descreve run não interativo e standalone como servidor privado; não é isolamento de SO. O template oficial Nomos v4.39.1 contém spawnSync com timeout 5000 ms. Erro, exit não zero, stdout ausente ou JSON inválido retornam null. pre-tool só lança erro para decision=deny explícito: risco fail-open de transporte. Orientação vazia pode ser cacheada para sessão. No v2: session context, execute.before, execute.after (completed), experimental.idle e synthetic para pedido de continuação. Isso não prova integração funcional ou cumprimento de deny/stop.

Testes a executar com artefatos verificados em ambiente descartável, sem segredos, sem saída de rede, permitindo apenas provedor mock no loopback:
- G2: modelo simulado com resposta simples, chamada de ferramenta inofensiva, retorno e finalização; validar JSON, ordem, exit code, timeout/cancelamento e ausência de egress.
- G3: plugin real e binário real; captura observável de orientação antes da primeira chamada, pre-tool allow e deny sem efeito colateral, advisory post-tool visível ao provedor, idle/stop com synthetic e término limitado. Não substituir produto por mock; somente provedor modelado.
- G4: subprocesso Nomos ausente, saída inválida, timeout e nonzero; medir comportamento real. Testar bloqueio de rede também via shell e linguagem, escrita fora do workspace, leitura de sentinelas artificiais, persistência e cancelamento de descendentes. Sem segredos reais; isolamento no SO independente do plugin. Testes devem provar ausência de efeito colateral e registrar logs. Não confundir prova de contrato com capacidade de resolver tarefas.

Issue 69918 está aberta, proposta de slim; relata arquivo linux-x64 130,4 MB e binário descomprimido 276 MB, estimativa de remoção de 97 MB (web UI, iroh, bytecode). São medições e estimativas do autor, não medições deste lab. Não desenvolver slim antes do gatilho de G7.

## Gates

| Gate | Estado | Evidência ou bloqueio |
|---|---|---|
| G0 | GAP | Ref e digests declarados; registro em branch do repositório de trabalho; bytes não verificados, independência da árvore não demonstrada. |
| G1 | PASS (documental) | Configuração pública parcial recuperada, lacunas explicitadas conforme critério; adaptador/trajectórias UNKNOWN_EXTERNAL. Não implica reprodução. |
| G2 | GAP | Executáveis ausentes, download indisponível; mock não executado. |
| G3 | GAP | Template inspecionado, plugin real não executado. |
| G4 | GAP | Risco estático identificado, isolamento/falhas não demonstrados. |
| G5 | GAP | Dependente de G2–G4 e autorização específica de orçamento. |
| G6 | NOT_APPLICABLE | Nenhuma vantagem A/B causal demonstrada. |
| G7 | NOT_APPLICABLE | Nenhuma vantagem e necessidade de redução demonstradas. |
| G8 | GAP | Evidência insuficiente para adoção/rejeição definitiva. |

## Decisão provisória

Não adotar, abandonar ou simplificar Nomos com base nesta associação histórica. Preservar configuração oficial para a investigação, não como decisão arquitetural. Se B não comprovar vantagem material, abandonar/restringir Nomos; se C reproduzir o benefício dentro das margens com menor custo total, preferir C; se B vencer, preservar integração oficial antes de adaptar; se D não reduzir complexidade materialmente ou não preservar resultados, manter oficial. Encerrar quando nova informação não alterar decisão relevante. Nenhum merge, execução paga ou implantação.
