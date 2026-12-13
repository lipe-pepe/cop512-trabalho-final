# Parte 1: geração das interpretações

Nesta etapa, dois modelos de visão e linguagem (VLMs) recebem imagens do acervo
[VisMet](http://www.vismet.org/VisMet/) e escrevem uma nota explicando a metáfora visual de cada
uma. Na etapa seguinte, um modelo juiz compara essas notas com as dos anotadores humanos. A
visão geral do projeto está em [PROJETO.md](../PROJETO.md).

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `SemioticsUnderstadingBenchmark.ipynb` | Notebook original, feito para o Google Colab. |
| `baixar_imagens.py` | Baixa as imagens do site do VisMet para `../data/images/`. |
| `gerar_notas.py` | Versão local do notebook: gera as notas com os dois modelos. |
| `response_schema.json` | Formato das respostas definido no início do projeto. O schema usado de fato está em `gerar_notas.py`, que acrescenta o campo `version`. |
| `resultados_qwen_notes.json` | Notas geradas. É criado na primeira execução de `gerar_notas.py`. |

Os dados de entrada ficam em `../data/`: `data.json` lista as 353 imagens do VisMet com as notas humanas,
e `images/` tem 350 delas.

As imagens 169, 170 e 171 não estão mais disponíveis no site. Nenhuma delas tem nota humana,
portanto a comparação não é afetada.

## Como executar

É preciso ter o [Ollama](https://ollama.com) e o [uv](https://docs.astral.sh/uv/) instalados. O uv
instala as dependências Python automaticamente.

Se o Ollama ainda não estiver ativo, inicie-o em outro terminal com `ollama serve`. Depois, nesta
pasta:

```bash
ollama pull qwen3.5:9b
ollama pull qwen3.5:4b

python3 baixar_imagens.py            # só baixa as imagens que faltam
uv run gerar_notas.py                # os dois modelos, imagens com nota humana
```

Opções de `gerar_notas.py`:

| Opção | Efeito |
|---|---|
| `--modelo 4b` ou `--modelo 9b` | Executa só um dos modelos. |
| `--ids 5 6 7` | Processa só as imagens indicadas. |
| `--todas` | Inclui as imagens sem nota humana. |

A execução pode ser interrompida com Ctrl+C e retomada com o mesmo comando. O arquivo de
resultados é salvo a cada imagem, e as que já tiveram sucesso são puladas.

## Método

| Modelo | Janela de contexto |
|---|---|
| `qwen3.5:9b` | 32.768 tokens |
| `qwen3.5:4b` | 8.192 tokens |

Os dois usam temperatura 0,2 e seed 795452.

**O que o modelo recebe:** a imagem, o título, o ano, o país, o autor, a marca, a fonte e os textos
dentro e fora da imagem, quando existem. A nota humana e a classificação da metáfora não são
enviadas.

**O que é pedido:** identificar a metáfora visual implícita e explicar seu sentido em até
550 caracteres, respondendo em JSON. O prompt é escrito em inglês, mas não fixa o idioma da resposta.

**Falhas:** uma resposta fora do formato é pedida de novo, até três tentativas no total. Se todas
falharem, o item é salvo com `status: "error"`.

**Imagens processadas:** por padrão, as 199 que têm nota humana, pois só elas podem ser comparadas.

### Formato dos resultados

`resultados_qwen_notes.json` é uma lista com um registro por imagem e modelo:

| Campo | Significado |
|---|---|
| `status` | `success` ou `error`. |
| `imageId` | ID da imagem em `../data/data.json`. |
| `generatedNote` | Interpretação gerada ou, em caso de erro, a mensagem de falha. |
| `confidenceScore` | Confiança declarada pelo próprio modelo, de 0 a 1. |
| `version` | Modelo usado. |
| `contextWindow` | Janela de contexto usada. |

## Situação

Por falta de tempo, não foram geradas respostas para todas as 199 imagens com nota humana:

| Modelo | Respostas válidas | Com erro |
|---|---|---|
| `qwen3.5:9b` | 113 | 15 |
| `qwen3.5:4b` | 105 | 23 |

**105 imagens têm resposta válida dos dois modelos**, e só elas entram nas análises. O arquivo também
tem respostas para imagens sem nota humana, geradas com `--todas`, que não são usadas.

## Diferenças em relação ao notebook

O prompt, o schema, os modelos e os parâmetros são os mesmos. Mudam:

- **Imagens:** vêm do site do VisMet, e não do Google Drive.
- **Seleção:** o notebook processa uma faixa de IDs; o script, as imagens com nota humana.
- **Novas tentativas:** a primeira usa a seed original e as seguintes usam outra, porque repetir a
  mesma seed tende a repetir a mesma falha.

A execução salva no notebook é parcial: cobre os IDs 5 a 30 e o registro termina no ID 26 do
modelo de 9b.

## Limitações

- **Tamanho e contexto variam juntos.** O modelo maior também tem a janela maior, então uma
  diferença entre os dois não pode ser atribuída a um único fator.
- **A confiança declarada varia pouco.** Na execução salva no notebook, quase todos os valores são
  0,95, o que limita seu uso na análise.
- **O resultado pode variar entre máquinas.** Mesmo com a seed fixa, hardware e versões diferentes
  do Ollama podem gerar textos diferentes. O ideal é gerar todas as notas no mesmo ambiente.
