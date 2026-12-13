# Ajuste do prompt do juiz

Este documento explica como chegamos ao prompt usado pelo modelo juiz e quais cálculos
sustentam a escolha. **Decisão: usar a v3.**

O juiz (Llama 3.1 8B) compara a interpretação gerada por um Qwen com a nota humana do VisMet e
dá uma nota de 1 a 10 para o quanto as duas expressam a mesma interpretação da metáfora.

## Resumo

- Testamos três versões do prompt. A v1 era generosa, a v2 ficou severa demais e a v3 ficou
  equilibrada.
- Duas pessoas avaliaram 13 pares com a mesma regra do juiz. A v3 ficou, em média, a 1,5 e a
  1,3 ponto de cada uma. Entre si, as duas pessoas ficaram a 1,1 ponto.
- A amostra é pequena. Ela serve para escolher o prompt, mas não para provar que o juiz é
  confiável. Isso depende da validação final, com pares novos.

## O que fizemos

1. **Rodamos a v1 em 20 pares** e lemos as justificativas.
2. **Escrevemos a v2** para corrigir a generosidade e a rodamos nos mesmos 20 pares.
3. **Escrevemos a v3** para corrigir a severidade da v2 e a rodamos nos mesmos 20 pares e em
   mais 14 que não tinham servido para ajustar o prompt.
4. **Avaliamos à mão** 13 desses 34 pares e comparamos as notas com as do juiz.

Nas três versões, o modelo, a temperatura (0) e os pares foram os mesmos. Cada par é avaliado em
uma conversa nova, sem acesso aos outros.

## As três versões

| Versão | O que pede ao juiz | Média nos 20 pares | Problema observado |
|---|---|---|---|
| v1 | Justificativa e nota, com uma escala de 1 a 10 | 8,5 | Aceita respostas do mesmo tema com outra metáfora. 18 das 20 notas são 8 ou mais |
| v2 | Confere metáfora e sentido antes da nota; o código limita a nota máxima | 4,2 | Só reconhece a metáfora quando ela é explícita e reprova respostas corretas |
| v3 | Copia o trecho que expressa a metáfora e o sentido, confere cada um e dá a nota | 7,8 | Às vezes afirma uma coincidência que não está na resposta |

**Exemplo (imagem 13, Qwen 9b).** A referência diz que o rádio é um mendigo. A resposta diz que
ele imita um morador de rua pedindo ajuda. A v1 deu 8. A v2 deu 1, por não ver "nenhuma
metáfora". A v3 reconheceu "mimicking a homeless person" e deu 7.

O prompt da v3 está em `avaliar_notas.py`. Os anteriores estão em `prompts-anteriores/`.

### Como a v3 chega à nota

O juiz responde "sim", "em parte" ou "não" para a metáfora e para o sentido. Cada resposta vale
2, 1 ou 0 pontos, e a soma define a faixa:

| Soma | Situação | Nota |
|---|---|---|
| 4 | Os dois coincidem | 9-10 |
| 3 | Um coincide, o outro em parte | 7-8 |
| 2 | Só um coincide, ou os dois em parte | 5-6 |
| 1 | Só um, e em parte | 3-4 |
| 0 | Nenhum coincide | 1-2 |

Se a referência só traz a metáfora, os pontos da metáfora contam em dobro. Se o juiz dá uma nota
fora da faixa, o código a leva ao limite mais próximo e guarda a original em `rawScore`. Isso
ocorreu em 5 dos 34 pares.

## Avaliação humana

- Duas pessoas preencheram planilhas separadas, com a mesma tabela de notas usada pela v3.
- Os 34 pares foram embaralhados, e as planilhas não mostravam a nota do juiz nem o modelo.
- Para caber no tempo disponível, cada pessoa avaliou os 13 primeiros. Como a ordem era
  aleatória, eles formam uma amostra aleatória dos 34.

| Par | Imagem | Modelo | Pessoa 1 | Pessoa 2 | Média humana | v1 | v2 | v3 |
|---|---|---|---|---|---|---|---|---|
| 1 | 7 | 9b | 9 | 6 | 7,5 | 9 | 1 | 7 |
| 2 | 8 | 9b | 5 | 4 | 4,5 | 8 | 1 | 1 |
| 3 | 17 | 4b | 3 | 3 | 3,0 | – | – | 1 |
| 4 | 6 | 9b | 3 | 5 | 4,0 | 5 | 1 | 6 |
| 5 | 24 | 9b | 10 | 9 | 9,5 | – | – | 9 |
| 6 | 12 | 9b | 8 | 8 | 8,0 | 9 | 4 | 9 |
| 7 | 21 | 9b | 8 | 8 | 8,0 | – | – | 9 |
| 8 | 5 | 4b | 9 | 9 | 9,0 | 9 | 4 | 9 |
| 9 | 23 | 4b | 7 | 6 | 6,5 | – | – | 9 |
| 10 | 24 | 4b | 8 | 7 | 7,5 | – | – | 9 |
| 11 | 19 | 9b | 7 | 5 | 6,0 | – | – | 7 |
| 12 | 5 | 9b | 8 | 9 | 8,5 | 9 | 7 | 9 |
| 13 | 1 | 4b | 8 | 10 | 9,0 | 10 | 9 | 9 |

Os pares com "–" são dos 14 novos, que só foram avaliados com a v3.

## Cálculos

Usamos duas medidas:

- **Diferença média absoluta:** a distância entre duas notas, sem considerar o sinal, em média.
  Mostra o tamanho do erro. Quanto menor, melhor.

  `média de |nota A − nota B|`

- **Viés:** a mesma média, mas com o sinal. Mostra a direção do erro: positivo é generoso,
  negativo é severo, e perto de zero é equilibrado.

  `média de (nota do juiz − média humana)`

No par 2, por exemplo, a v3 deu 1 e a média humana é 4,5. A diferença absoluta é 3,5, e a
contribuição para o viés é −3,5.

### Comparação entre as versões

Só 7 dos 13 pares foram avaliados pelas três versões (1, 2, 4, 6, 8, 12 e 13). A comparação é com
a média humana:

| Versão | Diferença média absoluta | Viés |
|---|---|---|
| v1 | 8,5 / 7 = 1,21 | +8,5 / 7 = +1,21 |
| v2 | 23,5 / 7 = 3,36 | −23,5 / 7 = −3,36 |
| v3 | 7,5 / 7 = **1,07** | −0,5 / 7 = **−0,07** |

### A v3 em comparação com as pessoas

Com os 13 pares:

| Comparação | Diferença média absoluta | Pares com até 1 ponto de diferença |
|---|---|---|
| Pessoa 1 × pessoa 2 | 14 / 13 = 1,08 | 9 de 13 |
| v3 × pessoa 1 | 19 / 13 = 1,46 | 8 de 13 |
| v3 × pessoa 2 | 17 / 13 = 1,31 | 8 de 13 |

A concordância entre as pessoas serve de referência: não se espera que o juiz concorde com elas
mais do que elas concordam entre si.

Contra a média humana, a v3 tem diferença de 16 / 13 = 1,23 e viés de +3 / 13 = +0,23. Nos 6 pares
que não serviram para ajustar o prompt, os valores são um pouco piores: 8,5 / 6 = 1,42 e
+3,5 / 6 = +0,58.

## Por que a v3

- **v2 descartada:** erra cerca de três vezes mais que as outras.
- **v3 em vez da v1:** as duas têm diferença absoluta parecida (1,07 e 1,21), e 7 pares não bastam
  para dizer que a v3 acerta mais. O que pesou foi:
  - **viés:** nesses pares, a v1 nunca dá menos que a média humana, enquanto a v3 fica perto de
    zero. Um juiz generoso faria os Qwen parecerem melhores do que são;
  - **transparência:** a v3 registra o trecho que justifica cada coincidência, o que permite
    conferir a nota;
  - **consistência:** na imagem 4, as duas respostas cometem o mesmo erro. A v1 deu 5 e 8, e a v3
    deu 5 às duas.

## Limitações

- **Amostra pequena:** 13 pares, e só 7 na comparação entre as versões. Os 7 vêm dos pares usados
  para ajustar o prompt.
- **Erros conhecidos fora da amostra:** em três pares (imagens 10 e 16 do 9b e 18 do 4b), a v3 deu
  9 a respostas que parecem perder a metáfora ou o sentido. Elas não estão entre os 13 avaliados.
- **Pouca variação:** a v3 deu 9 a 23 dos 34 pares e nunca deu 10.
- **Avaliação não totalmente cega:** uma das pessoas já tinha visto parte das notas do juiz
  durante o ajuste.
- **Ajuste assistido por IA:** a leitura que orientou a v2 e a v3 foi feita com o Claude. As notas
  humanas só entraram na conferência final.

## Depois do ajuste

- O Gemma 3 12B foi rodado com a v3 nos mesmos pares e comparado com o Llama. O Llama ficou mais
  perto das notas humanas e é o juiz principal. A comparação está no [README](README.md#os-juízes).
- Não houve validação com pares novos: a avaliação humana ficou restrita a estes 13 pares.
