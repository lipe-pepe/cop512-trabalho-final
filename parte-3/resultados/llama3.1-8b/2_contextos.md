# Análise 2 (H1): anúncios contra charges e arte

Juiz: `llama3.1:8b`, prompt v3. Imagens analisadas: 105.

- 199 imagens têm referência humana; 0 foram removidas na revisão.
- **Dados incompletos:** 94 imagens ficaram fora por não terem nota nos dois modelos.
- **Revisão pendente:** 19 referências sem decisão foram mantidas.

A nota de cada imagem é a média dos dois modelos. Teste de Mann-Whitney bilateral.

| Contexto | Imagens | Mediana |
|---|---|---|
| Anúncios | 46 | 9,0 |
| Charges | 36 | 8,0 |
| Arte | 23 | 8,0 |

| Anúncios contra | Imagens | Chance de o anúncio ter nota maior | Valor-p (Holm) |
|---|---|---|---|
| Charges | 46 × 36 | 60% | p = 0,194 |
| Arte | 46 × 23 | 61% | p = 0,194 |

50% significa que não há diferença; empates contam pela metade.

**Conferência sem as referências de até 6 palavras**, que são raras nos anúncios:

| Anúncios contra | Imagens | Chance de o anúncio ter nota maior | Valor-p (Holm) |
|---|---|---|---|
| Charges | 46 × 31 | 60% | p = 0,254 |
| Arte | 46 × 21 | 61% | p = 0,254 |
