# G5 — protocolo revisado: cota Plus e valor informacional

Data: 2026-12-16. Decisão explícita do usuário: usar apenas a cota incluída do ChatGPT Plus e não repetir testes externos sem objetivo claro. Este texto substitui o plano anterior de 200 execuções como compromisso automático. Nenhum benchmark real foi executado.

## Limite econômico

- Desembolso incremental autorizado: US$ 0. Sem API faturável, compra de créditos, resets pagos, recarga, novos serviços ou infraestrutura paga. Parar antes de qualquer consumo fora da cota incluída. Não utilizar créditos previamente comprados sem autorização.
- OpenCode documenta Sign in with ChatGPT para Plus/Pro: https://opencode.ai/docs/providers#chatgpt . OpenAI distingue assinatura de cobrança API: https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus . As regras de uso de cota e créditos por parceiros estão em https://help.openai.com/en/articles/12642688-chatgpt-rate-card-for-plus-and-pro-plans .
- Confirmar suporte da versão fixada v2.4.3 ao login oficial, autorização de compartilhamento da assinatura, disponibilidade do modelo e possibilidade de bloquear qualquer fallback faturável. Não assumir que a documentação atual garante comportamento de versão anterior. Não copiar tokens, credenciais ou sessões ao chat, repositório ou CI público. Não utilizar mecanismos não suportados de autenticação. O executor autenticado e isolado ainda não está disponível neste contexto.
- GLM-5.3 deixa de ser candidato operacional presumido; selecionar um modelo efetivamente disponível pela assinatura, fixar identificador, esforço e condições em ambos os braços antes de observar resultados. Não alegar equivalência com GLM ou reprodução exata da Arena.

## Regra de evidência e valor informacional

Aproveitar testes públicos primários verificáveis para a conclusão específica que sustentam. Avaliar versões, desenho, integridade, comparabilidade, métricas, limitações e transferibilidade. Não repetir G0-G4 aprovados no escopo registrado sem mudança relevante. Não reexecutar a Arena por rotina. Para cada novo teste registrar antes: decisão que pode alterar, lacuna não coberta por evidência, hipótese discriminante, menor amostra informativa, limite de cota/tempo, critérios de parada. Se a decisão não mudar com nenhum resultado plausível, não testar. Evidência inconclusiva não equivale a ausência de efeito.

## G5 — lacuna que permanece

Os resultados públicos já demonstram associação histórica e heterogeneidade entre modelos. Não isolam efeito incremental do Nomos, pois versões, adaptadores e provedores diferem; custos de reasoning estão questionados. Procurar primeiro comparações públicas verdadeiramente pareadas com a mesma versão do OpenCode, modelo e tratamento. Se satisfizerem o gate, aproveitar com rastreabilidade e limitações. Caso contrário, teste direcionado A/B somente se necessário para a decisão e se executor autenticado estiver disponível.

A = OpenCode oficial headless v2.4.3. B = mesma configuração mais plugin oficial Nomos v4.39.1. Usar modelo, revisão disponível, esforço, tarefas, ferramentas, tempo, rede, avaliador, isolamento e condições idênticos; alternar ordem e parear tarefas. Sem acesso a verificadores/soluções, sem segredos no agente. Selecionar tarefas a partir de mecanismo e lacuna identificados, não com base em resultado favorável do teste novo. Fixar seleção, amostra, limites, margens e parada antes de execução; distinguir piloto discriminante de benchmark confirmatório. O desenho de 25 tarefas x 4 tentativas x 2 braços permanece referência opcional, não obrigação. Não declarar eficácia geral a partir de piloto pequeno.

Medir sucesso, timeout, duração, retrabalho, intervenções, falsos bloqueios e consumo de cota por sucesso quando observável; registrar tokens input/output/reasoning/cache quando disponíveis. Não imputar zero a uso ausente. US$ 0 de desembolso incremental não significa custo computacional zero, nem superioridade econômica. Se a cota não for mensurável de forma atribuível, declarar a lacuna. Margens anteriores (+5 pp sucesso ou redução de timeout com não inferioridade, razão de custo 1,10) são propostas, não aprovadas; a métrica de custo monetário não é identificável pela assinatura de preço fixo. Fixar margens relevantes para cota e qualidade antes do experimento; se amostra não sustentar inferência, declarar inconclusivo.

## Estado

G0-G4: PASS no escopo documentado, sem repetição automática. G5: GAP; orçamento incremental definido como zero, evidência causal aplicável ainda insuficiente, acesso autenticado compatível e medição ainda não demonstrados. G6/G7: NOT_APPLICABLE até gatilho. G8: GAP para decisão definitiva; não prolongar se valor informacional não justificar cota. Nenhuma alteração no upstream ou merge. A decisão metodológica do usuário não autoriza extrair ou transferir credenciais de conta.
