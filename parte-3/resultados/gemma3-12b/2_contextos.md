# Análise 2 (H1): anúncios contra charges e arte

Juiz: `gemma3:12b`, prompt v3. Imagens analisadas: 105.

- 199 imagens têm referência humana; 0 foram removidas na revisão.
- **Dados incompletos:** 94 imagens ficaram fora por não terem nota nos dois modelos.
- **Revisão pendente:** 19 referências sem decisão foram mantidas.

A nota de cada imagem é a média dos dois modelos. Teste de Mann-Whitney bilateral.

| Contexto | Imagens | Mediana |
|---|---|---|
| Anúncios | 46 | 10,0 |
| Charges | 36 | 9,8 |
| Arte | 23 | 8,5 |

| Anúncios contra | Imagens | Chance de o anúncio ter nota maior | Valor-p (Holm) |
|---|---|---|---|
| Charges | 46 × 36 | 59% | p = 0,113 |
| Arte | 46 × 23 | 67% | p = 0,028 |

50% significa que não há diferença; empates contam pela metade.

**Conferência sem as referências de até 6 palavras**, que são raras nos anúncios:

| Anúncios contra | Imagens | Chance de o anúncio ter nota maior | Valor-p (Holm) |
|---|---|---|---|
| Charges | 46 × 31 | 59% | p = 0,128 |
| Arte | 46 × 21 | 65% | p = 0,056 |
