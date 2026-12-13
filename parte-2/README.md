# Parte 2: avaliação pelo juiz

Nesta etapa, um modelo de linguagem, o **juiz**, compara cada interpretação gerada na parte 1 com a
nota escrita pelos anotadores humanos do VisMet e dá uma nota de 1 a 10 para o quanto as duas
expressam a mesma interpretação. A visão geral do projeto está em [README principal](../README.md).

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `avaliar_notas.py` | Script do juiz, com o prompt atual (v3). |
| `resultados_juiz.json` | Notas dadas pelos juízes. |
| `AJUSTE_DO_PROMPT.md` | Como o prompt foi ajustado e por que a v3 foi escolhida, com os cálculos. |
| `prompts-anteriores/` | Prompts das versões v1 e v2. |
| `avaliacao-humana/` | Planilhas com as notas dadas por duas pessoas a 13 pares, usadas no ajuste do prompt, e a chave que liga cada linha ao par avaliado. |

## Como executar

É preciso ter o [Ollama](https://ollama.com) ativo e o [uv](https://docs.astral.sh/uv/) instalado.
Nesta pasta:

```bash
ollama pull llama3.1:8b
ollama pull gemma3:12b

uv run avaliar_notas.py                      # juiz principal
uv run avaliar_notas.py --juiz gemma3:12b    # segundo juiz
```

| Opção | Efeito |
|---|---|
| `--juiz MODELO` | Modelo do Ollama usado como juiz. Padrão: `llama3.1:8b`. |
| `--ids 5 6 7` | Avalia só as imagens indicadas. |
| `--limite 20` | Avalia no máximo 20 pares pendentes. |

- **Rode um juiz de cada vez.** Cada execução lê o arquivo de resultados no início e o regrava inteiro,
  então duas execuções simultâneas apagariam o trabalho uma da outra.
- A execução pode ser interrompida com Ctrl+C e retomada com o mesmo comando. O arquivo é salvo a cada
  par, e os pares já avaliados pelo mesmo juiz, com a mesma versão do prompt, são pulados.
- Se uma nota da parte 1 for gerada de novo, o texto muda, e o par é avaliado outra vez.

## Método

### O que é avaliado

Só as respostas da parte 1 com `status: "success"` de imagens que têm nota humana. Cada resposta forma
um **par** com a nota humana da mesma imagem, e cada par é avaliado numa conversa nova, sem acesso aos
outros.

### Como o juiz chega à nota

O juiz recebe a nota humana (**referência**) e a resposta do Qwen (**candidata**) e preenche, nesta ordem,
os campos de um JSON:

1. a metáfora principal da referência e o trecho da candidata que a expressa;
2. se a metáfora coincide: `yes`, `partial` ou `no`;
3. o sentido da referência e o trecho da candidata que o expressa;
4. se o sentido coincide: `yes`, `partial`, `no` ou `not_stated` (a referência não diz o sentido);
5. uma justificativa e a nota de 1 a 10.

Pedir os trechos antes da nota obriga o juiz a apontar onde está cada coincidência, o que permite
conferir a avaliação.

O código transforma as duas respostas numa faixa de nota. `yes` vale 2 pontos, `partial` vale 1 e `no`
vale 0:

| Soma | Situação | Nota |
|---|---|---|
| 4 | Metáfora e sentido coincidem | 9-10 |
| 3 | Um coincide, o outro em parte | 7-8 |
| 2 | Só um coincide, ou os dois em parte | 5-6 |
| 1 | Só um, e em parte | 3-4 |
| 0 | Nenhum coincide | 1-2 |

- Se a referência não diz o sentido, os pontos da metáfora contam em dobro: a nota fica em 9-10, 5-6
  ou 1-2.
- Se a nota do juiz sai da faixa, o código a leva ao limite mais próximo. A nota original fica em
  `rawScore`, e a ajustada, em `score`.
- Conteúdo a mais na candidata não baixa a nota, a menos que contradiga a referência.

### Parâmetros

| Parâmetro | Valor |
|---|---|
| Temperatura | 0 |
| Seed | 795452, somada ao número da tentativa |
| Janela de contexto | 4.096 tokens |
| Tentativas | até 3 por par; se todas vierem fora do formato, o par não é salvo e é tentado de novo na próxima execução |

## Os juízes

| Juiz | Papel | Por quê |
|---|---|---|
| **Llama 3.1 8B** | Principal | Família diferente do Qwen, para evitar que o juiz favoreça textos parecidos com os seus. Foi o que ficou mais perto das notas humanas. |
| **Gemma 3 12B** | Segundo juiz | Outra família, para conferir se as conclusões dependem do juiz. |

Os dois foram comparados com as notas humanas nos 13 pares do ajuste do prompt:

| Juiz | Diferença média para a média humana | Viés | Pares com até 1 ponto de diferença |
|---|---|---|---|
| Llama 3.1 8B | 1,23 | +0,23 | 8 de 13 |
| Gemma 3 12B | 1,85 | +1,62 | 6 de 13 |

O Gemma é mais generoso: dá 10 sempre que metáfora e sentido coincidem, onde o Llama dá 9. Os dois
juízes põem a nota na mesma faixa em 24 dos 34 pares do piloto. As medidas estão explicadas em
[AJUSTE_DO_PROMPT.md](AJUSTE_DO_PROMPT.md).

## Formato dos resultados

`resultados_juiz.json` é uma lista com um registro por par, juiz e versão do prompt:

| Campo | Significado |
|---|---|
| `imageId`, `version`, `contextWindow` | Imagem e modelo da parte 1 que gerou a resposta. |
| `humanNote`, `generatedNote` | Referência e resposta comparadas. |
| `judge` | Modelo usado como juiz. |
| `promptVersion` | Versão do prompt. Registros sem este campo são da v1. |
| `referenceMetaphor`, `metaphorEvidence`, `metaphorMatch` | Metáfora da referência, trecho da resposta e se coincidem. |
| `referenceMeaning`, `meaningEvidence`, `meaningMatch` | O mesmo para o sentido. |
| `justification` | Justificativa do juiz. |
| `score` | Nota usada nas análises, já dentro da faixa. |
| `rawScore` | Nota original do juiz. |

O arquivo também guarda os resultados da v1 e da v2 do prompt, de 20 pares, usados no ajuste. As
análises da parte 3 usam só a v3.

## Limitações

- **A confiabilidade do juiz foi medida em poucos pares.** A avaliação humana cobre 13 pares, os mesmos
  usados para ajustar o prompt. Não houve validação com pares independentes.
- **Há erros conhecidos:** em alguns pares, o juiz dá 9 a respostas que perdem a metáfora ou o sentido,
  porque afirma uma coincidência que não está na resposta.
- **O juiz usa pouco a escala:** na prática, quase só uma nota por faixa (o Llama, quase só notas ímpares).
