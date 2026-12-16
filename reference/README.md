# CODEFREE — arquitetura de referência Arena

**Decisão**: preservar a arquitetura demonstrada pela Arena; não simplificar sem evidência de paridade. Consulte DECISION.md e manifest.json.

## Conteúdo versionado
- `opencode/`: submódulo oficial OpenCode 2.4.3.
- `nomos/`: submódulo oficial Nomos 4.39.1.
- `adapter/nomos_opencode.py`: adapter Harbor original recuperado e copiado sem alterações (Gist e SHA-256 em manifest.json).
- `adapter/public-job-configs.json`: campos não sensíveis dos cinco jobs públicos originais, recuperados pelo método publicado da Arena.
- `plugin/nomos.ts`: template upstream íntegro.
- `bootstrap.sh`: instala os binários oficiais verificados, sem inferência.
- `prepare-workspace.sh` e `opencode.json`: fixture preliminar de montagem (não usar como substituto do adapter original).
- `adapter/check_contract.py`: valida contrato de configuração com Harbor candidato.

`git submodule update --init reference/opencode reference/nomos` materializa os fontes. `bash reference/bootstrap.sh` instala os binários oficiais. A instalação real da Arena é `nomos hook install --user --opencode` no XDG_CONFIG_HOME criado pelo Harbor, com as variáveis NOMOS_CONTAINER_SANDBOX=1, NOMOS_BUDGET_WARN_PCT=65, NOMOS_BUDGET_CRIT_PCT=80 e NOMOS_BUDGET_SECONDS derivado do orçamento efetivo da tarefa. A política hard-deny de websearch/webfetch é gerada pelo Harbor, não substituída pelas permissões do fixture preliminar.

## Evidências
- https://github.com/oigorbrito/Codefree/actions/runs/49881024974 : clones e montagem verificados; recuperação Gist.
- https://github.com/oigorbrito/Codefree/actions/runs/49881771696 : cinco configurações originais recuperadas; adapter sem alterações com Harbor 0.27.0 (candidato compatível, não comprovado como revisão histórica exata); instalação user-scope real em container offline, plugin byte a byte idêntico ao template.

O dataset original é FrontierHarness Lite com digest no manifest, ambiente Runta, provedor OpenRouter, 4 tentativas. Não repetir benchmark. A restrição Plus exige uma diferença deliberada de provedor; não assumir paridade. Não executar inferência paga ou usar credenciais no CI. A revisão histórica exata do Harbor não consta dos campos recuperados; o candidato está identificado e não representa prova histórica. A execução completa com o adapter e o login oficial Plus continuam etapas distintas.

## Execução integrada demonstrada

Run https://github.com/oigorbrito/Codefree/actions/runs/49882262658 completou com sucesso uma tarefa sintética usando Harbor real, adapter original, binários fixados e verificador. Veja STATUS.md. O script reference/adapter/check_harbor_trial.py é o teste de montagem ponta a ponta; não é launcher de produção. O login Plus e execução real permanecem pendentes. O teste não autoriza uso do provedor real do benchmark.
