# Pesquisa do TCC (fase 3): achados verificados e pendências

Atualizado em 05/12/2026. Tudo aqui foi conferido em página aberta nesta data. Quando houver ressalva, ela está escrita junto.

## 1. Ripple: o que é produto e o que é pesquisa

- ABB PCT880 (retificador a tiristor, 6/12/18/24 pulsos): ripple CC inferior a 1,5%, com reatores CC. https://www.abb.com/global/en/areas/renewable-power/electrolyzer-power-supplies/pct880
- ABB PCI880 (IGBT): ripple inferior a 2%, valor típico. https://www.abb.com/global/en/areas/renewable-power/electrolyzer-power-supplies/hyq-pci880
- Dynapower, chopper IGBT: ripple tipicamente inferior a 2% em plena carga, sem necessidade de filtro de ripple. https://dynapower.com/wp-content/uploads/2021/12/Chopper-Rectifier-Datasheet_Aug25_RGB.pdf
- Ressalva: são números de ficha técnica do fabricante, não medição independente.
- Pesquisa em aberto: se o ripple residual encurta a vida da pilha (Parache et al. 2022, estudo único, célula de 16 cm²).

## 2. Custo de troca da pilha

| Fonte | Valor | Observação |
|---|---|---|
| DOE Program Record 19009 (fev. 2020) | 15% do capital instalado | estimativa baseada em questionário com fabricantes, inclui valor residual da pilha antiga e instalação; intervalo de troca 7 anos (distribuído) e 10 anos (futuro) |
| DOE Hydrogen Shot, avaliação 2024 | 11% do custo instalado total | equivale a cerca de 15% do capital direto |
| LCRI (2024), citada pela Univ. de Vaasa | 31% do capital instalado | análise de eletrolisador de 20 MW |
| Banco Mundial (relatório técnico) | 30% a 60% do custo original da pilha | Electric Hydrogen reporta troca de 15% a 20% do custo instalado |

Decisão no TCC: caso-base 15% (DOE 19009), sensibilidade até 31%.
Links: https://www.hydrogen.energy.gov/pdfs/19009_h2_production_cost_pem_electrolysis_2019.pdf, https://www.energy.gov/sites/default/files/2024-12/hydrogen-shot-water-electrolysis-technology-assessment.pdf, https://documents1.worldbank.org/curated/en/099022326123011297/pdf/P506220-b45b0865-8706-4862-8792-d8cc71f84569.pdf

## 3. Dados do ONS (restrições eólicas)

- Página: https://dados.ons.org.br/dataset/restricao_coff_eolica_usi (série mensal de 2021-10 a 2026-12).
- Arquivo mensal: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/restricao_coff_eolica_tm/RESTRICAO_COFF_EOLICA_AAAA_MM.csv
- Acesso: a busca direta por script falha por CORS; funciona abrindo o link pelo Chrome (download). Cada mês tem cerca de 37 MB.
- Formato: separador ponto e vírgula, UTF-8, dados semi-horários por usina (conjunto).
- Colunas principais: nom_estado, nom_usina, nom_pontoconexao, din_instante, val_geracao, val_geracaolimitada, val_disponibilidade, val_geracaoreferencia, val_geracaonaorealizadaapurada, cod_razaorestricao (ENE, CNF, REL), num_minutos_ene, num_minutos_cnf, num_minutos_rel.
- Jan/2025: no RN há conjuntos ligados a J. CAMARA III 500 kV (11 usinas), J. CAMARA II 230 kV, J. CAMARA III 230 kV e João Câmara 269 kV (21 usinas no total nesses pontos). Maiores cortes em jan/2025 entre elas: União dos Ventos, Monte do Ronca, Cumaru, Bloco Sul.
- Pendente: escolher qual conjunto ou qual agregação vira o "cenário B" (um conjunto só, ou o ponto de conexão inteiro).

## 4. Clima (para o aprendizado do erro da previsão)

- Open-Meteo Historical Forecast API guarda previsões arquivadas de vários modelos, sem chave: https://open-meteo.com/en/docs/historical-forecast-api
- Ressalva: as fontes divergem sobre o início do arquivo (2021, 2022 ou janeiro de 2024 para execuções anteriores). Testar uma consulta real antes de depender.
- Variável de interesse: shortwave_radiation (irradiância global horizontal).

## 5. Corte de geração (contexto)

- Entre jan. e ago. de 2026, 51 dias com corte acima de 60% da produção possível (Volt Robotics com dados do ONS, via Nova Cana).
- Cerca de 95% dos cortes no Nordeste (Abeeólica, via O Povo).
- Pico de corte de 14.278 MW no Nordeste (CNN Brasil, 2026).

## 6. Pendências do TCC

- Capítulo 9 (resultados): depende de rodar a simulação com ONS, PLD (CCEE) e clima.
- PLD horário do Nordeste de 2025: ainda não baixado.
- Link do repositório: Igor faz depois.
- Referências marcadas em amarelo no texto: Tofoli, Valiyev, Schofield, Saraiva, patentes, Wood Mackenzie, McKinsey, Rakousky, Dannappel (volume), Canal Solar (títulos), MDPI Recycling (ano e título), nome do professor Adailson e da orientadora Erika.
- Tabela 2 (lista de materiais): modelos e preços.
- Confirmar nome da dupla na capa: Mário Lucas da Silva Pinheiro ou Mário Lucas Pinheiro Freire da Silva.
