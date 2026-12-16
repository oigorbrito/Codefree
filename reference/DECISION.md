# Arquitetura de referência do CODEFREE

Decisão do usuário: reproduzir primeiro a arquitetura empiricamente demonstrada pela FrontierHarness Arena; nenhuma simplificação sem evidência de paridade. Preferências não são evidências. Não repetir benchmarks externos sem objetivo decisório. Desembolso incremental US$ 0, somente cota Plus, sem credenciais no CI.

A configuração observada é OpenCode 2.4.3 + Nomos 4.39.1, com adapter Harbor customizado, container hooks, orientação Turn-0, verificação shell/heredoc, pacing 65/80, proteção read-spiral e web tools desabilitadas. O modelo/provider original não é GPT Plus: a troca é restrição econômica do usuário, não reprodução literal de desempenho. A arquitetura do agente e a configuração do provedor devem ser distinguidas.

A árvore principal do CODEFREE contém OpenCode declarado 2.5.1. Não substituir main nem presumir equivalência. A branch de implementação incorpora gitlinks dos dois upstreams fixados e plugin oficial byte a byte. Nenhum código upstream alterado. Não afirmar clone local ou build a partir dos fontes antes de verificação.

O adapter Gist exato ainda não foi recuperado. Não substituir por adapter inventado. Os parâmetros de configuração locais são uma materialização parcial baseada nas notas publicadas e docs versionadas, não certificação de reprodução integral. A configuração mínima presente não replica todos os prompts, budgets e opções do adapter. Nenhum agente deve receber acesso ao avaliador. Os gates G0-G4 já aprovados são evidência contratual, não teste do produto.

Próxima condição de aceite: recuperar adapter fixado e confirmar sua proveniência; materializar fontes; validar montagem/versões e configuração integrada; só executar tarefa real com autenticação Plus oficialmente habilitada em executor privado. G5 não exige repetir a Arena para escolher a referência; exige evidência adicional somente quando a decisão o requer. G6/G7 não iniciados. G8 escolha de arquitetura inicial concluída; paridade e adoção definitiva não demonstradas.
