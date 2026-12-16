# CODEFREE — instalação interativa inicial

Linux x86-64 com glibc, Bash, curl, Git, tar, dpkg-deb e utilitários GNU. Não requer NPM, PyPI, sudo nem checkout dos submódulos. A versão inicial é uma distribuição local do OpenCode 2.4.3 + Nomos 4.39.1, não uma execução de benchmark.

```sh
curl -fL https://raw.githubusercontent.com/oigorbrito/Codefree/implementation/arena-reference/install.sh -o /tmp/codefree-install.sh && bash /tmp/codefree-install.sh
```

Abra um diretório de trabalho confiável e execute `~/.local/bin/codefree` (ou `codefree` se ~/.local/bin estiver no PATH). Dentro da interface original do OpenCode, use /connect → OpenAI → Sign in with ChatGPT, depois /models e selecione um modelo da assinatura Plus. Não informe chave de API, não habilite créditos extras e interrompa quando a cota acabar. O login é feito no navegador do usuário; não compartilhe tokens. O launcher não realiza inferência automaticamente. A política local restringe o catálogo ao provedor OpenAI e o ambiente deixa de herdar as chaves listadas no launcher, mas não é uma garantia de faturamento: configurações de projetos/administrador e escolhas feitas pelo usuário podem alterar o comportamento. Use um diretório confiável e confira a conta antes de enviar uma tarefa.

O instalador verifica SHA-256 dos dois binários e identidade do hook upstream. Instala em ~/.local/share/codefree/releases e ~/.local/bin/codefree; mantém perfil próprio em ~/.local/share/codefree/profile. Não sobrescreve instalação existente. Não configura automaticamente o shell. Não requer espaço de 32 GB. A interface local usa o hook oficial user-scope; a configuração mantém hard-deny de websearch/webfetch. Não declara NOMOS_CONTAINER_SANDBOX=1 no host e não cria prazo fictício para uma sessão interativa.

**Escopo e limite:** o adaptador original Python, a configuração Arena e os submódulos em reference/ permanecem intactos. Este launcher interativo não passa pelo Harbor, não reproduz o ambiente Runta, nem garante a mesma governança temporal, isolamento ou desempenho do benchmark. É uma entrada de uso local, não uma substituição validada da arquitetura experimental. O gate I5 exige autenticação Plus e tarefa real; não é fechado por instalação ou --codefree-check. I6 permanece aberto. Nenhuma inferência paga ou benchmark adicional foi autorizado.

Para uma verificação de instalação sem inferência: `~/.local/bin/codefree --codefree-check`.

## Modo contêiner local (candidato, separado)

O launcher `reference/local/codefree-container` utiliza os binários instalados sem reinstalação; exige Docker Linux x86-64 e o perfil existente. O modo `--check` não usa modelo; `--stats` lê estatísticas do projeto no contêiner. `run --reuse-profile SECONDS PROMPT` exige autorização explícita para montar o perfil existente, verifica localmente uma credencial OpenAI OAuth ativa e usa GPT-6 Luna. Execute apenas em uma pasta dedicada e descartável de confiança, com outras sessões fechadas. O contêiner monta somente a pasta atual, binários (somente leitura) e perfil; tem rootfs somente leitura, usuário não root, nenhuma capacidade adicional e não monta o socket Docker. A rede bridge permanece disponível para autenticação/inferência. O perfil contém credenciais e dados locais; este modo não isola esses dados do processo do agente. Não use projetos/configurações não confiáveis, chaves API ou créditos extras. O modo host permanece inalterado. O transporte local não é Harbor e não deve ser usado para alegar equivalência histórica. Ver INCIDENT-LATITUDE.md.

A execução `run` apresenta duração do CLI e estatísticas automaticamente ao terminar normalmente, sem solicitar comandos intermediários. Em timeout as estatísticas podem não estar disponíveis. Uma política Nomos externa somente leitura protege os caminhos do perfil e binários nas chamadas de ferramentas; ela não substitui isolamento OS do perfil.
