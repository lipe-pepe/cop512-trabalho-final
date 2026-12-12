# Avaliação de interpretações de metáforas visuais com LLM como juiz

Documento vivo com o contexto do projeto e as decisões tomadas até aqui.

## Contexto

Modelos de visão e linguagem (VLMs) recebem imagens do acervo **VisMet** e geram uma
interpretação da metáfora visual de cada imagem. O objetivo do estudo é **medir o quão bem
esses modelos interpretam metáforas visuais**, comparando a interpretação gerada com a nota
escrita por anotadores humanos no próprio VisMet.

A comparação é feita por outra LLM, que atua como juiz (*LLM as a judge*) e roda localmente.

### Artigo de referência

Sravanthi et al. (2024), *PUB: A Pragmatics Understanding Benchmark for Assessing LLMs'
Pragmatics Capabilities*, Findings of ACL 2024 (`2024.findings-acl.719.pdf`).

O PUB avalia pragmática (implicatura, pressuposição, referência e dêixis, incluindo linguagem
figurada) em formato de múltipla escolha, com:

- acurácia;
- consistência das respostas quando a ordem das opções muda (PPA);
- concordância entre humanos e modelos em relação ao gabarito (coeficiente φ).

O PUB não usa juiz. Aqui as respostas são abertas, por isso precisamos de um juiz, mas as
três ideias acima podem ser adaptadas: nota binária correta/incorreta, consistência do juiz e
concordância entre juiz e humano.

## Dados

### Imagens e referências: `data.json`

- 353 imagens do VisMet.
- Cada imagem tem uma classificação: `content_conceptualization` (Novel/Conventional),
  `context`, `content_expression` (With/Without Symbols), `expression_realization`
  (Fusion/Replacement/Juxtaposition) e `linguistic_expression`.
- A referência humana está em `metadata.notes`.

Observações importantes:

- **Só 199 das 353 imagens têm `notes` preenchidas.** As outras 154 não têm referência e não
  entram na comparação.
- **As `notes` são curtas:** a mediana é de ~11 palavras, e várias são só um rótulo, como
  "nations are people" ou "Idiom: stab someone in the back".

### Respostas dos modelos: `response_schema.json`

Cada resposta segue o schema com `status`, `imageId`, `generatedNote` (até 600 caracteres) e
`confidenceScore` (0 a 1). O texto comparado com `metadata.notes` é o `generatedNote`.

Como a `generatedNote` costuma ser mais longa que a referência, o juiz deve avaliar **se a
interpretação gerada cobre o que a referência diz**. Conteúdo a mais não deve ser punido,
a menos que contradiga a referência.

## Decisões

| # | Decisão | Motivo |
|---|---------|--------|
| D1 | O foco do estudo é medir o quão bem VLMs interpretam metáforas visuais. A comparação entre os dois modelos também é feita, como segunda hipótese (D10). | Definido pela dupla. |
| D2 | As respostas vêm de **dois modelos Qwen** com janelas de contexto diferentes. | Definido pelo usuário. |
| D3 | O juiz **não** será um Qwen. | Juízes tendem a favorecer textos parecidos com os que eles mesmos produziriam (viés de autopreferência), o que inflaria as notas. |
| D4 | O juiz principal é o **Llama 3.1 8B Instruct**, rodando localmente via Ollama. | Família diferente do Qwen, bom em seguir instruções e gerar JSON, cabe na GPU disponível (6 GB) quando quantizado. |
| D5 | Haverá um **segundo juiz** de outra família (diferente de Llama e de Qwen), usado como checagem de robustez. | Mostra se as conclusões dependem de um juiz específico, mede a confiabilidade das notas pela concordância entre os juízes e aponta casos ambíguos. O custo é baixo porque tudo roda localmente. |
| D6 | Haverá **validação humana**: cerca de 50 respostas avaliadas à mão com a mesma rubrica, sem ver as notas do juiz antes. | Dois juízes concordando não provam que estão certos. A comparação com um humano é o que dá validade às notas. |
| D7 | O juiz dá uma **nota de 1 a 10** para o quanto as duas notas expressam a mesma interpretação. Substitui o veredito categórico (Correto, Parcial, Incorreto, Contraditório) escolhido antes. | Pedido da dupla. A nota mede equivalência de interpretação, não semelhança de texto nem confiança do modelo. |
| D8 | O prompt do juiz é a **v3**. | Nos pares avaliados por duas pessoas, teve o menor erro e o viés mais próximo de zero. Também registra o trecho que justifica cada coincidência. Ver `parte-2/AJUSTE_DO_PROMPT.md`. |
| D9 | O **juiz principal será escolhido pelo piloto**: o que mais concordar com as notas humanas, entre o Llama 3.1 8B (D4) e o Gemma 3. | O Llama às vezes afirma coincidências que não estão na resposta. |
| D10 | As análises são **três**: distribuição das notas, H1 (contexto) e H2 (modelos). Foram definidas antes da execução completa. | Evita escolher a análise conforme o resultado. Ver "Análises". |

### Nota do juiz (D7 e D8)

O juiz confere duas coisas separadamente, a **metáfora** (a mesma comparação) e o **sentido**
(a mesma mensagem), e responde "sim", "em parte" ou "não" para cada uma. Isso define a faixa:

| Metáfora e sentido | Nota |
|---|---|
| Os dois coincidem | 9-10 |
| Um coincide, o outro em parte | 7-8 |
| Só um coincide, ou os dois em parte | 5-6 |
| Só um, e em parte | 3-4 |
| Nenhum coincide | 1-2 |

- Se a referência só traz a metáfora, sem sentido, conta só a metáfora: 9-10, 5-6 ou 1-2.
- Se a nota do juiz sai da faixa, o código a ajusta para o limite mais próximo. A nota original
  fica em `rawScore`, e a ajustada, em `score`.
- Conteúdo a mais na resposta não baixa a nota, a menos que contradiga a referência.

### Piloto do prompt

Três versões foram testadas com o Llama 3.1 8B nos mesmos 20 pares:

| Versão | Média | O que se observou |
|---|---|---|
| v1 | 8,5 | Generosa: aceita respostas do mesmo tema com outra metáfora. |
| v2 | 4,2 | Severa demais: reprova respostas corretas. Descartada. |
| v3 | 7,8 | Escolhida. Sem tendência clara a subir ou baixar as notas, mais fácil de conferir e mais consistente. |

A v3 também foi testada em outros 14 pares, que não serviram para ajustar o prompt. Limitações
conhecidas: o Llama às vezes inventa coincidências e quase só usa a nota 9 (23 de 34 pares).
Duas pessoas avaliaram 13 dos 34 pares: a v3 ficou a 1,5 e a 1,3 ponto delas, em média, e as duas
ficaram a 1,1 ponto entre si. Os cálculos estão em `parte-2/AJUSTE_DO_PROMPT.md`.

## Análises

Cada análise tem um script na `parte-3`, que gera um resumo e um gráfico. A leitura dos dados fica em
`comum.py`, para que os três usem as mesmas imagens.

| Análise | Como é feita | Gráfico | Script |
|---|---|---|---|
| **1. Quão bem os modelos interpretam?** | Quantidade de imagens por nota e mediana de cada modelo | Barras com a quantidade de cada nota | `analise_1_distribuicao.py` |
| **H1. Os modelos interpretam melhor anúncios do que charges ou arte** | Nota média dos dois modelos por imagem. Mann-Whitney: anúncios × charges e anúncios × arte, com correção de Holm | Barras por faixa de nota, uma por contexto | `analise_2_contextos.py` |
| **H2. O Qwen 9b vai melhor que o Qwen 4b** | Mesmas imagens nos dois modelos. Wilcoxon pareado | Em quantas imagens cada um vai melhor, ou empate | `analise_3_modelos.py` |

- Os testes são bilaterais: também mostram se o resultado for o contrário do esperado.
- Só entram imagens com nota nos dois modelos. Referências marcadas como "remover" em
  `parte-3/referencias_para_revisar.csv` ficam fora.
- **Cuidado ao interpretar a H1.** A explicação esperada é que o texto dos anúncios dá contexto
  ao modelo, mas a análise não separa esse efeito de outros: todos os 50 anúncios têm texto, e só
  2 das 54 imagens de arte têm. As referências dos anúncios também são mais completas. Por isso,
  a H1 é repetida sem as referências de até 6 palavras, como conferência.
- **Cuidado ao interpretar a H2.** Os modelos diferem no tamanho e na janela de contexto, então a
  diferença não pode ser atribuída a um só desses fatores.

## Antes da execução final

- [ ] **Remover as referências que não são interpretações.** Preencher a coluna `decisao` de
  `parte-3/referencias_para_revisar.csv` com `manter` ou `remover` nas 19 linhas, antes de ver os
  resultados. As análises excluem as marcadas como `remover`.

## Plano de trabalho

### Parte 1: limpeza das referências (primeira tarefa da implementação)

Classificar as 199 imagens com `notes` preenchidas pelo tipo de nota:

| Tipo | Exemplos | Tratamento |
|---|---|---|
| A. Mapeamento específico | "Remote control is gun", "Stalin is an executioner" | Mantém. |
| B. Metáfora conceitual genérica | "Conventional metaphor: people are plants", "bad is down" | Mantém, com cuidado: o juiz verifica se a resposta é um exemplo desse padrão. |
| C. Não é interpretação | "Year uncertain", "Perhaps not a metaphor", "Familiar symbol: map" | Remove. |

- A limpeza é **pelo conteúdo, não pelo tamanho**: das 58 notas com até 6 palavras, 36 são de
  metáforas convencionais, e um corte por tamanho distorceria a comparação convencional × nova.
- O tipo da nota (A ou B) fica registrado como variável, para uma análise de sensibilidade
  (os resultados mudam sem o tipo B?).
- Claude faz uma primeira classificação, e o usuário revisa. **Situação:** as notas do tipo C foram
  listadas em `parte-3/referencias_para_revisar.csv` (14 sugeridas para remoção e 5 em dúvida) e
  aguardam revisão. A separação entre A e B ainda não foi feita.

### Demais etapas

1. Piloto do prompt com o Llama. **Feito** (ver "Piloto do prompt").
2. Notas humanas em 13 dos 34 pares do piloto, dadas por duas pessoas em separado
   (`parte-2/avaliacao-humana/`). **Feito.**
3. Rodar o Gemma 3 nos mesmos 34 pares, com a v3, e escolher o juiz principal (D9). A partir
   daqui, prompt e juiz não mudam mais.
4. Validação humana de ~50 pares **que não estejam no piloto**.
5. Execução completa com os dois juízes.
6. Análise estatística com os três scripts da `parte-3`.

## Em aberto

- **Segundo juiz:** testar o Gemma 3 12B. Se não rodar na máquina disponível, usar o Gemma 3 4B.
- **Métricas:** definir como medir a concordância entre juiz e humano (kappa ponderado,
  Spearman) e como resumir as notas de 1 a 10.
- **Linguagem do pipeline:** a proposta é Python (Ollama, pandas, scipy, statsmodels), ainda
  não confirmada.
- **Modelos geradores:** quais versões exatas do Qwen e quais janelas de contexto.
