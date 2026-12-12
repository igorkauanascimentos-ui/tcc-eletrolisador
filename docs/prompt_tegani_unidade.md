# Prompt para o agente de pesquisa: conferir o PDF do Tegani et al. (2026) (versão 3, 11/12/2026)

Cole o texto abaixo no seu agente de pesquisa (fora deste computador).

---

Preciso conferir números em um artigo, lendo o PDF inteiro. Artigo: Tegani, I.; Afghoul, H.; Alharbi, S. S.; Alharbi, S. S.; Tegani, S.; Kraa, O. (2026). *Degradation-Aware Stochastic Scheduling of Multi-Stack Power-to-X Plants Under Joint Renewable and Electricity Price Uncertainty*. Energies 19(10), 2482. DOI 10.3390/en19102482.

Atenção: na sua leitura anterior, a ferramenta analisou só cerca de 100 mil de 530 mil caracteres, até a Seção 2.4. Por isso, leia o texto integral, incluindo as tabelas, e diga se conseguiu. Se a tabela for imagem, descreva o conteúdo que você consegue ler nela.

Quero saber, com citação exata (página, seção, equação ou tabela) e frase copiada:

1. **Seção 2.2:** a frase que define P_min = 0,15 P_nom. Ela diz se o valor é por pilha (stack), por módulo ou para a planta toda?
2. **Seção 2.3, Eq. (6):** a frase e o valor de μ em p̃ = 0,15. Qual é o multiplicador exato e em que condição de carga ele vale?
3. **Seção 2.3, Eq. (8):** a frase que define d_load^ref (6 × 10⁻⁶ V/h) e a frase que define o termo de partida e parada (1,5 × 10⁻⁴ V por partida e parada). Para o termo de partida, diga se o artigo declara a base: célula, pilha ou módulo. Copie a frase exata que responde.
4. **Tabela 1:** se a Tabela 1 existe nesse artigo e o que ela contém. Procuro o valor de carga mínima e a base dele.
5. **Tabela 5:** o valor de d_idle^ref (2,5 × 10⁻⁶ V/h) e a unidade declarada na tabela.
6. **Tensão de referência do fim de vida:** se o artigo define V_nom e V_eol (ou valores equivalentes) e se declara a base (célula ou pilha).

Regras:
- Se algo não estiver no artigo, diga isso claramente. Não deduza nem complete com outra fonte.
- Não me dê resumo no lugar do texto. Se a ferramenta só devolver resumo, diga isso.
- Responda em português.
- Informe o DOI ou link do PDF que você leu.

---

Quando você trouxer a resposta, eu atualizo `controlador/premissas.py` (só para valores confirmados no artigo), `docs/limitacoes.md`, o diário de mudanças e a pendência em `DECISOES.md`.
