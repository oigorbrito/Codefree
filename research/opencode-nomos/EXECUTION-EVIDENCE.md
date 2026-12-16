# Evidência de execução — OpenCode + Nomos

Data: 2026-12-16. Complementa PROTOCOL-AND-EVIDENCE.md. Esta evidência substitui a indisponibilidade do executor registrada na auditoria inicial. Nenhuma inferência real, contratação de infraestrutura ou credencial de modelo utilizada.

## Ambiente
GitHub Actions, repositório público, runner padrão ubuntu-24.04, permissions: {}, sem checkout, sem cache ou upload de artefatos. Custo de processamento padrão gratuito segundo https://docs.github.com/en/billing/concepts/product-billing/github-actions. Downloads públicos de release antes do teste. Docker sem rede, root filesystem somente leitura, usuário 1000:1000, todas as capabilities removidas, no-new-privileges, limites de CPU/memória/PIDs, tmpfs e volumes de fixtures. Provedor HTTP OpenAI-compatible simulado no loopback. Nenhum segredo ou verificador real. Não se trata de benchmark de qualidade.

## Artefatos verificados nos logs
| Artefato | SHA-256 |
|---|---|
| OpenCode v2.4.3 linux x64 tar.gz | 1bf509e8055b00693bf14d1623fd74712a7c6c107565e2acf38044944e7535d7 |
| Nomos v4.39.1 amd64 deb | 2db0ff8dd4fecdf6d84c3bed86eda237ca679b83ba3eb2f636e320853ffcda11 |
| OpenCode binário extraído | a96b460eb050b92ae49ab6598d6652790870c8e211c325ad907f89ebd54ea184 |
| Nomos binário extraído | edb87c663dadbc741f409bf723914e571149ecd985c9ef1481a1f2d60d3cb7ca |
| Plugin oficial Nomos | 20127ef0c58136832a1a3aa51941ad8f463ac0d9ebcb8a5fb834d3d885acbdd2 |
| Imagem Python usada | sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 |

Ambos os arquivos de release retornaram OK no sha256sum --check. Blob Git do plugin comparado a 746f6ee35ad66250b18c959707ba33130a1c70b7; versões reportadas pelo binário: opencode v2.4.3 e nomos version 4.39.1 (linux/amd64).

## Execuções
- [Run 1](https://github.com/oigorbrito/Codefree/actions/runs/49839602430), commit 27cd2f9c6bec02713f33298df14b929068d5b973: artefatos, versões, resposta do mock, orientação Nomos e sondas OS confirmadas. Teste incompleto: mock procurava ferramenta bash direta não anunciada pelo motor v2.
- [Run 2](https://github.com/oigorbrito/Codefree/actions/runs/49839883006), commit 8ee73a59b9e8eab850232c128d111c20b49763a4, job 153570349839: sucesso. A e B completaram escrita de marker.txt com conteúdo LAB_TOOL_OK, retorno de ferramenta, dois passos principais e finalização com exit 0. B registrou session-start, pre-tool allow, post-tool e stop, todos exit 0. Orientação Nomos no request principal em B, ausente em A. Post-tool e stop retornaram {}, portanto não houve advisory não vazio nem bloqueio de stop nesse fixture.
- Run 2: quatro falhas controladas (JSON malformado, exit 9, timeout superior a 5s, binário ausente) permitiram criar marker.txt e finalizar com exit 0. Confirma fail-open de transporte, não uma hipótese.
- Run 2: tentativa de conexão TCP a endereço de documentação retornou ENETUNREACH; tentativa de gravar /etc/lab-sentinel retornou EROFS. Isolamento de SO independe de Nomos.
- [Run 3](https://github.com/oigorbrito/Codefree/actions/runs/49840238113), commit 5c7c1d4b0fb7ffe4fd12f0f3185ba1ee4fcd382f: reproduziu A/B e as quatro falhas, mas o cenário DENY atingiu timeout de 60s. O mock reapresentava chamada enquanto não observava tool result. Não atribuir causa conclusivamente ao produto. Revisão seguinte limita cada chamada do mock e captura logs parciais em timeout.
- [Run 4](https://github.com/oigorbrito/Codefree/actions/runs/49840716499), commit e369cc2b1cddeef2c334d25f2df85d5f4bc78635: revisão com limite de chamadas, timeout de processo e cenários deny, feedback, stop, cancelamento e sondas OS. Resultado deve ser lido dos logs, não presumido.

## Gates
G0 PASS: CODEFREE é o repositório explicitamente indicado, o protocolo e as versões estão fixados e os artefatos foram verificados. A árvore existente não foi usada nos experimentos; não houve checkout ou fork criado para esta investigação.
G1 PASS documental conforme critério de recuperação ou lacunas explicitadas; adaptador Arena customizado e trajetórias indisponíveis, UNKNOWN_EXTERNAL.
G2 PASS: execução headless real com provedor simulado e ciclo completo de ferramenta.
G3 GAP até avaliar a evidência de negação explícita, advisory não vazio e continuação após stop. Os quatro hooks reais e orientação já foram demonstrados.
G4 GAP até consolidar escopo de isolamento e cancelamento. Falhas de transporte reproduzidas; não confiar em Nomos como fronteira de segurança.
G5 GAP: inferência real requer autorização específica, protocolo A/B e orçamento limitado; não executar antecipadamente.
G6/G7 NOT_APPLICABLE: gatilhos ausentes. G8 GAP: nenhuma adoção definitiva.

## Limitações
Mock não mede qualidade, economia ou latência de inferência real. A/B smoke compartilhou workspace descartável e configuração, com sessões distintas; não serve como benchmark estatístico. O wrapper de observação de Nomos encaminha a chamada ao binário oficial e preserva stdout/stderr/status no braço nominal; falhas são introduzidas apenas nos testes declarados. O adaptador da Arena não foi reproduzido integralmente. Nenhum merge ou mudança de produção. Logs são públicos e contêm apenas fixtures sintéticos e respostas do software público.
