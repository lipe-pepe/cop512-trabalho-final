# Avaliação de interpretações de metáforas visuais com LLM como juiz

Trabalho final da disciplina COP512, Tecnologias Cognitivas (UFRJ). Alunos: _Aline Capucho_ e _Felipe Pêpe_.

## Objetivo

Medir **o quão bem modelos de visão e linguagem (VLMs) interpretam metáforas visuais**. Dois modelos
Qwen recebem imagens do acervo [VisMet](http://www.vismet.org/VisMet/) e escrevem uma interpretação da
metáfora de cada uma. Outro modelo, o **juiz**, compara cada interpretação com a escrita por anotadores
humanos no próprio VisMet e dá uma nota de 1 a 10.

O estudo responde a três perguntas, definidas antes de rodar as análises:

1. **Quão bem os modelos interpretam?** Distribuição e mediana das notas.
2. **H1:** os modelos interpretam melhor anúncios do que charges ou arte.
3. **H2:** o Qwen 9b interpreta melhor que o Qwen 4b.

## Etapas

```
data/  ──►  parte-1: geração  ──►  parte-2: juiz  ──►  parte-3: análises
imagens     Qwen 9b e 4b           Llama 3.1 8B         três análises
e notas     interpretam            e Gemma 3 12B        estatísticas
humanas     cada imagem            dão notas de 1 a 10
```

| Etapa | O que faz | Documento |
|---|---|---|
| **Parte 1: geração** | Os modelos `qwen3.5:9b` (janela de 32.768 tokens) e `qwen3.5:4b` (8.192 tokens) recebem a imagem e seus metadados, sem a nota humana, e escrevem uma interpretação da metáfora. | [parte-1/README.md](parte-1/README.md) |
| **Parte 2: juiz** | O juiz confere se a metáfora e o sentido da resposta coincidem com os da nota humana e dá uma nota de 1 a 10. O prompt foi ajustado em três versões e conferido com notas dadas por duas pessoas. | [parte-2/README.md](parte-2/README.md) e [parte-2/AJUSTE_DO_PROMPT.md](parte-2/AJUSTE_DO_PROMPT.md) |
| **Parte 3: análises** | Três scripts, um por pergunta, com testes estatísticos e gráficos. | [parte-3/RESULTADOS.md](parte-3/RESULTADOS.md) |

Tudo roda localmente, com o [Ollama](https://ollama.com), numa GPU de 6 GB. Os scripts são em Python e
rodam com o [uv](https://docs.astral.sh/uv/), que instala as dependências.

## Estrutura

```
README.md                   este documento
data/
  data.json                 353 imagens do VisMet, com classificação e notas humanas
  images/                   350 das imagens (3 não estão mais disponíveis no site)
referencias/                artigo de referência (PUB)
parte-1/                    geração das interpretações com os Qwen
  gerar_notas.py, baixar_imagens.py
  resultados_qwen_notes.json
parte-2/                    avaliação pelo juiz
  avaliar_notas.py, prompts anteriores, avaliação humana
  resultados_juiz.json
parte-3/                    análises
  analise_1_distribuicao.py, analise_2_contextos.py, analise_3_modelos.py, comum.py
  referencias_para_revisar.csv
  resultados/               resumos e gráficos, um diretório por juiz
```

## Como reproduzir

Cada etapa lê os resultados da anterior e pula o que já foi feito, então pode ser interrompida e
retomada. Os comandos são rodados dentro da pasta de cada parte:

```bash
# parte-1
uv run gerar_notas.py

# parte-2 (um juiz de cada vez)
uv run avaliar_notas.py
uv run avaliar_notas.py --juiz gemma3:12b

# parte-3 (repita com --juiz gemma3:12b)
uv run analise_1_distribuicao.py
uv run analise_2_contextos.py
uv run analise_3_modelos.py
```

## Dados

- O VisMet tem 353 imagens, classificadas por contexto (anúncio, charge ou arte), tipo de metáfora e
  outros critérios. **Só 199 têm a nota humana** (`metadata.notes`) que serve de referência.
- As notas humanas são curtas (mediana de cerca de 11 palavras), e algumas são só um rótulo, como
  "nations are people".
- **As análises usam 105 imagens**, as que têm resposta válida dos dois Qwen: 46 anúncios, 36 charges e
  23 de arte. Não deu tempo de gerar as respostas para as 199. Como não é uma amostra aleatória, os
  resultados valem para essas imagens, e não para todo o VisMet.

## Principais decisões

| Decisão | Motivo |
|---|---|
| Comparar dois Qwen de tamanhos e janelas de contexto diferentes. | Permite testar se o modelo maior interpreta melhor (H2). Como tamanho e janela variam juntos, uma diferença não poderia ser atribuída a um só fator. |
| O juiz não é um Qwen. | Juízes tendem a favorecer textos parecidos com os que eles mesmos escreveriam. |
| Dois juízes: **Llama 3.1 8B** (principal) e **Gemma 3 12B**. | O segundo juiz mostra se as conclusões dependem do juiz. O Llama ficou mais perto das notas humanas no ajuste do prompt. |
| Nota de 1 a 10, definida pela conferência da metáfora e do sentido. | Mede se as duas notas expressam a mesma interpretação, e não se os textos se parecem. |
| Prompt do juiz na versão v3. | Teve o menor erro e o viés mais próximo de zero em relação às notas humanas. |
| Avaliação humana só nos 13 pares do ajuste do prompt. | Falta de tempo. Fica como limitação: a confiabilidade do juiz não foi verificada com pares independentes. |
| As três análises foram definidas antes de rodar. | Evita escolher a análise conforme o resultado. |

## Resultados em resumo

- Os dois Qwen acertam a metáfora e o sentido em mais da metade das imagens. A mediana é 9 com o Llama
  e 10 com o Gemma.
- **H1 não se confirma:** os anúncios têm notas um pouco maiores, mas sem significância estatística com
  o juiz principal.
- **H2 não se confirma:** o 9b e o 4b empatam na maioria das imagens, sem diferença mensurável.

Os testes, os cálculos e as limitações estão em [parte-3/RESULTADOS.md](parte-3/RESULTADOS.md).

## Referência

Sravanthi et al. (2024), *PUB: A Pragmatics Understanding Benchmark for Assessing LLMs' Pragmatics
Capabilities*, Findings of ACL 2024 ([referencias/2024.findings-acl.719.pdf](referencias/2024.findings-acl.719.pdf)).
O PUB avalia compreensão pragmática, incluindo linguagem figurada, com questões de múltipla escolha.
Aqui as respostas são abertas, por isso é preciso um juiz para avaliá-las.
