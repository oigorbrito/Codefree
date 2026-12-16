# G0–G4 — revalidação dos logs de CI, 2026-12-16

Escopo: apenas CODEFREE, branch research/opencode-nomos-g0-g4, versões oficiais já fixadas no protocolo. Foram encontrados cinco runs preexistentes da própria branch; não se atribui a sua criação a esta sessão. Análise direta dos logs, não apenas do status do job.

## Evidências

- [Run 49840716499](https://github.com/oigorbrito/Codefree/actions/runs/49840716499), [job 153573286893](https://github.com/oigorbrito/Codefree/actions/runs/49840716499/job/153573286893), commit e369cc2b1cddeef2c334d25f2df85d5f4bc78635: arquivos TAR.GZ e DEB passaram sha256sum; template passou git hash-object conforme workflow. OpenCode --version = v2.4.3, Nomos --version = 4.39.1 (linux/amd64). A executou ferramenta, escreveu marcador sintético, retornou resultado ao mock, emitiu eventos JSON, encerrou rc 0. B fez o mesmo, com orientação e hooks session-start/pre-tool/post-tool/stop. DENY protegeu arquivo artificial de verificação e produziu deny explícito, mas atingiu watchdog (-9, 115 requests). FEEDBACK injetou AST Radar na saída vista pelo mock, mas atingiu watchdog (-9, 116 requests). STOP produziu continuação sintética e terminou rc 0 (5 requests). Cancelamento de chamada mock em curso rc 143, grupo de processos ausente. Rede externa inacessível; escrita em /etc bloqueada; sentinela sintética do host não montada/inacessível. Falhas malformed, nonzero, timeout, missing permitiram escrita e término rc 0; três primeiras preservaram outros hooks. Não interpretar sucesso global do job como cumprimento de todos os critérios de encerramento. A/B contratos não medem capacidade de engenharia.
- [Run 49841177432](https://github.com/oigorbrito/Codefree/actions/runs/49841177432), [job 153574941092](https://github.com/oigorbrito/Codefree/actions/runs/49841177432/job/153574941092), commit d01fb4a967210c3c3c9bbbc130b4793e967b26b1: hashes, baseline, isolamento de rede, cancelamento passaram novamente; braço B completou sem orientação nem hooks, deny falso, feedback falso, stop falso. Job falhou. O arquivo artificial montado gravável foi alterado; nenhum verificador real foi exposto. Falhas de transporte nesse run não são testes válidos do plugin porque não se observou ativação do plugin.

## Diagnóstico e correção

Os logs de stop da revisão bem-sucedida apontam dois fatores de confusão: trace.jsonl dentro do workspace referenciava o caminho artificial do verificador e disparava anti-snooping; o fixture Go continha escapes de quebra de linha e seguia inválido após reparo. Revisão posterior moveu trace e wrapper a /tmp, mudou HOME/XDG e corrigiu escapes; não isolou as variáveis. Hipótese: wrapper não executável em tmpfs ou descoberta do plugin alterada. Não comprovada como causa única.

Commit 527547210b8212c5b816be971a10466a30050790: restaurados HOME/XDG da revisão funcional, trace fora do workspace, tmpfs exec explícito, check de execução do wrapper, registro explícito de falhas de transporte; mantidos critérios mais estritos de término e reparo. Run ainda não observado quando consultado; não declarar executado ou PASS com base no commit. Scripts alternativos probe.py e run-free.sh foram adicionados nesta sessão, mas não executados; não substituem a revisão de CI nem seus resultados. Executor local atual não resolve DNS github.com e unshare -n retorna EPERM. Runner padrão em repositório público tem computação gratuita conforme https://docs.github.com/en/billing/concepts/product-billing/github-actions; sem caches, upload de artefatos ou inferência paga introduzidos. Nenhum merge.

## Gates reavaliados

G0 PASS para a branch/lab designado, fontes fixadas e verificação dos artefatos comprovada nos logs. Repositório já existente foi designado pelo usuário; proveniência da árvore main não auditada; baseline veio dos releases, sem executar código main.
G1 PASS documental; lacunas externas permanecem.
G2 PASS: contrato headless real e cancelamento demonstrados em CI.
G3 GAP: mecanismos observados na revisão anterior, mas regressão posterior e loops DENY/FEEDBACK impedem confirmar contrato estável. Correção preparada, ainda sem log de execução.
G4 GAP: isolamento básico e cancelamento observados; evidência de fail-open de transporte, não garantia de contenção de todos os caminhos. Fixture de verificador gravável foi usado somente para observar decisão do plugin, nunca no benchmark real; faltam revalidação em integração ativa, comprovação de limpeza/persistência e configuração de verificador independente não acessível.
G5 GAP: autorização explícita de orçamento pendente, após G3/G4. Não executar modelo pago.
G6/G7 NOT_APPLICABLE.
G8 GAP: nenhum benefício causal ou econômico demonstrado.

Próximo teste: obter log do commit 527547210b8212c5b816be971a10466a30050790. Se não disparar, não fabricar execução. Sem evidência, não avançar G5. Corrigir somente fixtures/runner, não upstream. Se integração não estabilizar após teste discriminante, encerrar ou restringir Nomos sem benchmark pago, documentando impossibilidade de cumprir gates.
