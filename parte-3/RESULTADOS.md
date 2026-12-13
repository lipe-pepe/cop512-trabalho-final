# Resultados

Este relatório apresenta a análise dos resultados: quais testes foram feitos, como cada número foi
calculado e o que se pode concluir. O experimento é descrito nos outros documentos: a visão geral em
[README principal](../README.md), a geração das respostas em [parte-1](../parte-1/README.md) e o juiz em
[parte-2](../parte-2/README.md).

## Resumo

| Pergunta | Resultado |
|---|---|
| **1. Quão bem os modelos interpretam?** | Bem, na maioria das imagens: a mediana é 9 com o Llama e 10 com o Gemma, nos dois Qwen. Mais da metade das respostas acerta a metáfora e o sentido, e menos de 10% erra os dois. |
| **H1. Anúncios são interpretados melhor que charges e arte?** | Há uma tendência a favor dos anúncios nos dois juízes, mas **sem evidência estatística suficiente**. Só um dos quatro testes principais é significativo, e ele deixa de ser na conferência. |
| **H2. O Qwen 9b vai melhor que o Qwen 4b?** | **Não há sinal de diferença.** Os dois empatam em cerca de 63% das imagens, e no resto cada um ganha mais ou menos o mesmo número de vezes. |

## 1. Dados analisados

Cada uma das **105 imagens** tem uma resposta do Qwen 9b e uma do Qwen 4b. Cada resposta recebeu uma
nota de 1 a 10 de dois juízes: o **Llama 3.1 8B**, que é o juiz principal, e o **Gemma 3 12B**, usado para
conferir se as conclusões dependem do juiz.

| Contexto | Imagens |
|---|---|
| Anúncios | 46 |
| Charges | 36 |
| Arte | 23 |
| **Total** | **105** |

A nota tem cinco faixas: 9-10 quando a metáfora e o sentido coincidem com a referência humana, e 1-2
quando nenhum dos dois coincide.

Antes das análises, as referências humanas que talvez não fossem interpretações (por exemplo, "Year
uncertain") foram listadas em `referencias_para_revisar.csv`. Só duas delas são de imagens analisadas
(202 e 243), e as duas foram mantidas. As análises excluiriam as marcadas como `remover`.

## 2. Conceitos usados nos testes

### Mediana

É o valor do meio quando as notas são ordenadas. Usamos a mediana, e não a média, porque a nota é
**ordinal**: um 9 é melhor que um 7, mas a distância entre 7 e 9 não é necessariamente a mesma que
entre 3 e 5. Pelo mesmo motivo, os testes usam a **ordem** das notas, e não os valores.

### Hipótese nula e valor-p

Cada teste parte de uma **hipótese nula**, a de que não há diferença entre os grupos comparados.
O **valor-p** responde a esta pergunta:

> Se não houvesse diferença nenhuma, qual seria a probabilidade de, só por acaso, observarmos
> uma diferença tão grande quanto a que vimos, ou maior?

- **p pequeno**: seria raro ver essa diferença só por acaso. Então rejeitamos a hipótese nula e dizemos
  que a diferença é **estatisticamente significativa**.
- **p grande**: a diferença observada é compatível com o acaso. Isso **não prova que os grupos são
  iguais**, só que os dados não bastam para afirmar que são diferentes.

O valor-p não mede o tamanho da diferença. Por isso, cada teste vem acompanhado de uma medida de
efeito.

### O limite de 0,05 e o falso positivo

O valor-p só vira uma decisão quando escolhemos um limite, chamado **nível de significância (α)**.
Usamos o limite convencional, **α = 0,05**: a diferença é considerada significativa quando p < 0,05.

Esse limite define quanto risco de erro aceitamos. Se a hipótese nula for verdadeira, ou seja, se **não
houver diferença nenhuma**, o acaso ainda produz um p abaixo de 0,05 em 5% das vezes. Em cada uma dessas
vezes, declararíamos uma diferença que não existe: um **falso positivo**. Escolher α = 0,05 é aceitar esse
risco de 5% em cada teste. Os 5% não são uma propriedade do teste, e sim do limite que escolhemos.

### Escore z

Os dois testes calculam uma estatística (U ou W) e comparam com o valor que ela teria se não houvesse
diferença. Para saber se a distância entre os dois é grande, ela é medida em **desvios-padrão**, que
indicam quanto a estatística varia só por acaso:

`z = (valor observado − valor esperado sem diferença) / desvio-padrão`

Sem diferença entre os grupos, z segue aproximadamente a **distribuição normal**: fica entre −1 e +1 em
cerca de 68% das vezes e entre **−1,96 e +1,96 em 95% das vezes**. Por isso, |z| > 1,96 corresponde a
p < 0,05 num teste bilateral. O sinal de z mostra a direção da diferença.

### Teste bilateral

Os testes são **bilaterais**: procuram diferença nas duas direções. Por exemplo, se a arte tivesse
notas maiores que os anúncios, o teste também detectaria. Isso evita favorecer a hipótese.

## 3. Análise 1: quão bem os modelos interpretam

**Como foi feita:** para cada modelo, contamos quantas imagens receberam cada nota e calculamos a mediana.
Não há teste estatístico, só a descrição dos resultados.

### Resultados com o Llama (juiz principal)

![Quantidade de imagens por nota, juiz Llama](resultados/llama3.1-8b/1_distribuicao.png)

| Modelo | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mediana | Média |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen 4b | 9 | 0 | 2 | 0 | 8 | 0 | 22 | 0 | 64 | 0 | 9 | 7,5 |
| Qwen 9b | 6 | 0 | 4 | 5 | 3 | 1 | 29 | 0 | 57 | 0 | 9 | 7,4 |

### Resultados com o Gemma

![Quantidade de imagens por nota, juiz Gemma](resultados/gemma3-12b/1_distribuicao.png)

| Modelo | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mediana | Média |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen 4b | 4 | 0 | 0 | 2 | 0 | 11 | 16 | 4 | 1 | 67 | 10 | 8,6 |
| Qwen 9b | 2 | 1 | 0 | 5 | 0 | 4 | 18 | 6 | 0 | 69 | 10 | 8,7 |

### Leitura

| | Llama, 4b | Llama, 9b | Gemma, 4b | Gemma, 9b |
|---|---|---|---|---|
| Metáfora e sentido corretos (9-10) | 61% | 54% | 65% | 66% |
| Nenhum dos dois (1-2) | 9% | 6% | 4% | 3% |

- Os dois Qwen acertam a metáfora e o sentido em mais da metade das imagens.
- **O Gemma dá notas mais altas que o Llama**, em média 1,1 ponto a mais no 4b e 1,3 no 9b. Por isso,
  as notas de um juiz não podem ser comparadas com as do outro, só as conclusões.
- **Os juízes quase não usam a escala inteira.** O Llama dá praticamente só notas ímpares (1, 3, 5, 7 e 9),
  e o Gemma, quase só 6, 7 e 10. Na prática, a nota funciona como uma escala de cinco faixas.
- **As notas se concentram no topo** (efeito teto). Isso deixa pouco espaço para diferenças entre grupos
  e dificulta as duas hipóteses.
- Os dois juízes colocam a mesma resposta na mesma faixa em cerca de 60% das imagens (65 de 105 no 4b e
  62 de 105 no 9b). A correlação de Spearman entre eles é 0,54 no 4b e 0,51 no 9b: eles concordam sobre
  quais respostas são melhores, mas de forma moderada.

## 4. Análise 2 (H1): anúncios contra charges e arte

**Hipótese:** os modelos interpretam melhor anúncios do que charges ou arte.

### Como foi feita

1. **Nota de cada imagem:** a média das notas dos dois Qwen. Assim, cada imagem entra uma vez só, e as
   observações são independentes.
2. **Duas comparações:** anúncios contra charges e anúncios contra arte, com o teste de Mann-Whitney.
3. **Correção de Holm** nos dois valores-p, porque fizemos dois testes.
4. **Conferência:** repetimos tudo sem as referências de até 6 palavras, que costumam ser só um rótulo
   (por exemplo, "nations are people") e são raras nos anúncios.

### O teste de Mann-Whitney

Compara dois grupos **independentes** (imagens diferentes) sem supor que as notas seguem uma distribuição
normal. Ele responde: as notas de um grupo tendem a ficar acima das do outro?

#### Os postos

O teste não usa as notas em si, só a **ordem** delas. Juntamos as notas dos dois grupos numa lista só,
ordenamos da menor para a maior e trocamos cada nota pela sua **posição** nessa lista, chamada **posto**.
A menor nota recebe o posto 1, a seguinte o 2, e assim por diante. Notas iguais recebem a média das
posições que ocupam.

Exemplo com três anúncios (notas 9, 9 e 7) e duas charges (notas 5 e 9):

| Nota ordenada | 5 | 7 | 9 | 9 | 9 |
|---|---|---|---|---|---|
| Grupo | charge | anúncio | anúncio | anúncio | charge |
| Posição | 1 | 2 | 3 | 4 | 5 |
| **Posto** | **1** | **2** | **4** | **4** | **4** |

As três notas 9 ocupam as posições 3, 4 e 5, então cada uma recebe o posto (3 + 4 + 5) / 3 = 4.

**O que os postos definem:** somando os postos de um grupo, vemos se ele fica mais no alto ou mais no
baixo da lista. Se os grupos não fossem diferentes, os anúncios estariam espalhados ao acaso pela lista,
e o posto médio deles seria o posto médio geral. Se os anúncios tendem a ter notas maiores, eles ocupam
as posições de cima, e a soma dos postos fica maior que o esperado.

Usar postos em vez das notas tem duas vantagens: não supõe que a distância entre 7 e 9 seja a mesma que
entre 3 e 5, e uma nota muito baixa não pesa mais do que uma nota apenas baixa.

#### Passo a passo, com os números do Llama (anúncios contra charges)

1. Juntamos as 46 notas de anúncios e as 36 de charges e calculamos os postos das 82 notas.
2. **Soma dos postos dos anúncios: R = 2.076,5**, ou seja, um posto médio de 2.076,5 / 46 = 45,1. Se não
   houvesse diferença, o posto médio seria o do meio da lista, (82 + 1) / 2 = 41,5. Os anúncios ficam um
   pouco acima do meio.
3. A **estatística U** é a mesma informação numa escala mais fácil de ler: o número de pares
   (anúncio, charge) em que o anúncio tem nota maior, com os empates valendo meio:

   `U = R − n₁(n₁ + 1)/2 = 2.076,5 − 46 × 47 / 2 = 2.076,5 − 1.081 = 995,5`

   O termo n₁(n₁ + 1)/2 é a menor soma de postos possível para os anúncios, a que eles teriam se
   ocupassem as 46 últimas posições.
4. **Medida de efeito**, a chance de um anúncio ter nota maior que uma charge sorteada:

   `U / (n₁ × n₂) = 995,5 / (46 × 36) = 995,5 / 1.656 = 60%`

   50% seria nenhuma diferença, e 100% seria todo anúncio acima de toda charge.
5. **z e valor-p.** Sem diferença, os anúncios ganhariam metade dos pares, ou seja, U ficaria em torno de
   1.656 / 2 = **828**. Só pelo acaso, U varia em torno de 828 com desvio-padrão de **100,7**, já corrigido
   para os empates. Então:

   `z = (995,5 − 828 − 0,5) / 100,7 = 1,66`

   O 0,5 é a correção de continuidade, um pequeno ajuste porque U só assume valores em passos de 0,5.

#### Como interpretar z = 1,66

- **O sinal positivo** indica que os anúncios ficaram acima das charges.
- **O valor 1,66** indica que os anúncios ganharam 1,66 desvio-padrão a mais de pares do que ganhariam se
  não houvesse diferença.
- **É pouco para descartar o acaso.** Sem diferença entre os grupos, um |z| de 1,66 ou mais ainda aparece
  em cerca de **9,7%** das vezes, ou seja, em uma de cada dez amostras. Esse é o valor-p: **p = 0,097**.
  Para ser significativo, z precisaria passar de 1,96, que corresponde a p = 0,05.

### A correção de Holm

Cada teste aceita 5% de risco de falso positivo, como explicado na seção 2. O problema é que esse risco
**se acumula** quando fazemos vários testes. Com dois testes, a chance de pelo menos um deles dar um falso
positivo, quando não há diferença nenhuma, é:

`1 − (1 − 0,05)² = 1 − 0,95 × 0,95 = 1 − 0,9025 = 0,0975`, ou seja, quase **10%**, e não 5%.

Com 20 testes, seria 64%. Quanto mais testes, mais fácil "achar" alguma diferença só por acaso.

A forma mais simples de evitar isso é a **correção de Bonferroni**: dividir o limite pelo número de testes.
Com dois testes, cada p precisa ficar abaixo de 0,05 / 2 = 0,025. Assim, o risco somado volta a ser no
máximo 5%. É o mesmo que multiplicar cada p por 2 e comparar com 0,05.

A **correção de Holm** garante o mesmo risco máximo de 5%, mas é menos rigorosa. Ela confere os testes em
ordem, do menor p para o maior:

1. o menor p é comparado com 0,05 / 2 = 0,025, como no Bonferroni;
2. se ele passar, o segundo p é comparado com 0,05 / 1 = 0,05. A ideia é que um dos dois efeitos já se
   mostrou real, então resta só um teste em que pode haver falso positivo;
3. se o menor p não passar, nenhum dos dois é significativo.

Nas tabelas, mostramos o **p corrigido**, que já inclui essa multiplicação e pode ser comparado
diretamente com 0,05:

- **Llama:** o menor p é 0,097, que vezes 2 dá **0,194**, maior que 0,05. Não é significativo, então o
  segundo também não é. O segundo, 0,120 × 1, aparece como 0,194, porque o p corrigido de um teste não
  pode ficar abaixo do de um teste anterior.
- **Gemma:** o menor p é 0,014, que vezes 2 dá **0,028**, menor que 0,05. É significativo. O segundo,
  0,113 × 1 = **0,113**, não é.

### Resultados

![Notas por contexto, juiz Llama](resultados/llama3.1-8b/2_contextos.png)

![Notas por contexto, juiz Gemma](resultados/gemma3-12b/2_contextos.png)

**Notas por contexto** (nota da imagem = média dos dois Qwen):

| Contexto | Imagens | Mediana (Llama) | Média (Llama) | Mediana (Gemma) | Média (Gemma) |
|---|---|---|---|---|---|
| Anúncios | 46 | 9,0 | 7,9 | 10,0 | 9,2 |
| Charges | 36 | 8,0 | 7,0 | 9,8 | 8,2 |
| Arte | 23 | 8,0 | 7,3 | 8,5 | 8,3 |

**Testes:**

| Juiz | Anúncios contra | U | z | p | p (Holm) | Chance de o anúncio ter nota maior |
|---|---|---|---|---|---|---|
| Llama | Charges (46 × 36) | 995,5 | 1,66 | 0,097 | 0,194 | 60% |
| Llama | Arte (46 × 23) | 644,5 | 1,55 | 0,120 | 0,194 | 61% |
| Gemma | Charges (46 × 36) | 981,0 | 1,58 | 0,113 | 0,113 | 59% |
| Gemma | Arte (46 × 23) | 706,0 | 2,45 | 0,014 | **0,028** | 67% |

**Conferência sem as referências de até 6 palavras:**

| Juiz | Anúncios contra | Imagens | p (Holm) | Chance de o anúncio ter nota maior |
|---|---|---|---|---|
| Llama | Charges | 46 × 31 | 0,254 | 60% |
| Llama | Arte | 46 × 21 | 0,254 | 61% |
| Gemma | Charges | 46 × 31 | 0,128 | 59% |
| Gemma | Arte | 46 × 21 | 0,056 | 65% |

### Por que só um teste é significativo

**A diferença é parecida nos quatro testes, mas só em um ela é grande o bastante para este tamanho de
amostra.** Em três testes, os anúncios ganham de 59% a 61% dos pares, e z fica entre 1,55 e 1,66: os
valores-p ficam entre 0,10 e 0,12, acima de 0,05 **mesmo antes da correção**. No teste do Gemma contra a
arte, os anúncios ganham 67% dos pares, z chega a 2,45, e o p fica abaixo de 0,05 mesmo depois de
multiplicado por 2.

O efeito é maior nesse teste porque o Gemma separa mais os grupos. Ele dá 10 a quase todos os anúncios
(mediana 10,0), mas não às respostas sobre arte (mediana 8,5). Com o Llama, que dá no máximo 9, a
diferença entre anúncios e arte é menor (61%).

Esse resultado é frágil por três motivos:

- **não se repete com o juiz principal**, o Llama;
- **deixa de ser significativo na conferência** (p = 0,056), quando saem duas imagens de arte com
  referência curta;
- **a arte é o menor grupo** (23 imagens), e nele cada imagem pesa mais no resultado.

**O tamanho da amostra também explica os outros três resultados.** z cresce com a raiz quadrada do número
de imagens. Com o dobro de imagens e a mesma chance de 60%, o z do Llama contra as charges passaria de
1,66 para cerca de 1,66 × √2 ≈ 2,3, o que seria significativo. A falta de significância não mostra que
os contextos são iguais: mostra que 105 imagens não bastam para distinguir uma diferença desse tamanho
do acaso.

### Leitura

- **A direção é a mesma em todos os testes:** os anúncios têm nota maior em 59% a 67% das comparações.
- **Conclusão: a H1 não se confirma.** Há uma tendência a favor dos anúncios, mas os dados não bastam
  para afirmar que ela não é acaso. O único teste significativo é do segundo juiz e não resiste à
  conferência.
- **Mesmo que fosse significativo, não daria para dizer por quê.** Todos os anúncios do VisMet têm texto
  na imagem, contra 26 das 95 charges e 2 das 54 imagens de arte, e as referências dos anúncios costumam
  ser mais completas. A análise não separa o efeito do contexto do efeito do texto.

## 5. Análise 3 (H2): Qwen 9b contra Qwen 4b

**Hipótese:** o Qwen 9b interpreta melhor que o Qwen 4b.

### Como foi feita

Os dois modelos responderam às **mesmas** 105 imagens, então as notas vêm em pares. Para cada imagem,
calculamos a diferença `d = nota do 9b − nota do 4b` e aplicamos o teste de Wilcoxon pareado.

### O teste de Wilcoxon pareado

Compara duas medidas feitas nas mesmas unidades (aqui, as mesmas imagens). Como cada imagem é comparada
com ela mesma, a dificuldade própria da imagem não atrapalha. Ele responde: as diferenças tendem a ser
positivas ou negativas?

**Passo a passo, com os números do Llama:**

1. Calculamos a diferença em cada imagem. Em **67 imagens d = 0** (empate). Os empates não dizem qual
   modelo é melhor e saem do teste, que fica com **n = 38** imagens.
2. Ordenamos as 38 diferenças pelo tamanho, sem o sinal, e calculamos os postos.
3. Somamos os postos das diferenças positivas (9b melhor), **W₊ = 355**, e das negativas (4b melhor),
   **W₋ = 386**. A soma de todos os postos é sempre `n(n + 1)/2 = 741`.
4. Se não houvesse diferença, cada soma ficaria em torno de `n(n + 1)/4 = 370,5`, com desvio-padrão de 66,8,
   já corrigido para os empates. A estatística do teste é a menor das duas somas, T = 355:

   `z = (355 − 370,5) / 66,8 = −0,23`

5. Pela distribuição normal, o valor-p bilateral é **p = 0,817**.

### Resultados

![Qual modelo recebeu a maior nota, juiz Llama](resultados/llama3.1-8b/3_modelos.png)

![Qual modelo recebeu a maior nota, juiz Gemma](resultados/gemma3-12b/3_modelos.png)

| Juiz | 9b melhor | Empate | 4b melhor | Diferença média (9b − 4b) | W₊ | W₋ | z | p |
|---|---|---|---|---|---|---|---|---|
| Llama | 19 | 67 | 19 | −0,10 | 355 | 386 | −0,23 | 0,817 |
| Gemma | 23 | 65 | 17 | +0,10 | 440,5 | 379,5 | −0,41 | 0,678 |

### Leitura

- **A H2 não se confirma.** Os dois modelos empatam em cerca de 63% das imagens, e nas outras cada um
  ganha mais ou menos o mesmo número de vezes. A diferença média é de 0,1 ponto, e os juízes discordam
  até sobre o sinal dela.
- Por causa do efeito teto e dos muitos empates, o resultado **não prova que os modelos são
  equivalentes**. O que se pode dizer é que, nestas imagens, o modelo maior não trouxe ganho mensurável.
- Os modelos diferem no tamanho e na janela de contexto. Se houvesse diferença, não daria para atribuí-la
  a um só desses fatores.

## 6. Limitações da análise

- **Amostra não aleatória:** as 105 imagens são as que deu tempo de gerar, e não um sorteio. Os resultados
  valem para elas, não para todo o VisMet.
- **Confiabilidade do juiz:** a avaliação humana serviu para ajustar o prompt, e não houve validação com
  pares independentes. A confiabilidade das notas do juiz não foi verificada fora do piloto.
- **Os juízes concordam só moderadamente** (mesma faixa em cerca de 60% das imagens). As conclusões são as
  mesmas com os dois, mas as notas individuais são ruidosas.
- **Efeito teto e escala curta:** com as notas concentradas em 9-10 e só cinco faixas usadas na prática,
  os testes têm pouco poder para detectar diferenças pequenas.
- **Confusão na H1:** contexto, presença de texto e completude da referência andam juntos.
- **Referências revisadas depois dos resultados:** as referências das imagens 202 e 243 estavam em dúvida
  e foram mantidas depois que os resultados já tinham sido vistos. Como foram mantidas, as análises não
  mudaram.

## 7. Como reproduzir

Na pasta `parte-3`:

```bash
uv run analise_1_distribuicao.py
uv run analise_2_contextos.py
uv run analise_3_modelos.py
uv run analise_1_distribuicao.py --juiz gemma3:12b
uv run analise_2_contextos.py --juiz gemma3:12b
uv run analise_3_modelos.py --juiz gemma3:12b
```

Os resumos e gráficos são gravados em `resultados/llama3.1-8b/` e `resultados/gemma3-12b/`. Os testes
usam o scipy 1.18 (`mannwhitneyu` e `wilcoxon`, com as opções padrão). Os valores de R, W₊, W₋ e z deste
relatório foram calculados à parte, com as mesmas fórmulas, e reproduzem os valores-p do scipy.
