# Resultado da pesquisa sobre filtros multirressonantes e ripple em eletrolisadores (11/12/2026)

Registro do que o agente de pesquisa do Igor trouxe. Todo item abaixo está marcado com o que foi lido: **resumo** (não conferido no texto integral) ou **parcial**. Nada aqui entra no texto do TCC sem conferência no original.

Escrito para: o Igor, para o ajuste do texto final.

## 1. Resposta direta

Não foi encontrado nenhum trabalho brasileiro (tese, dissertação ou artigo) sobre **filtros com vários ramos LC sintonizados em frequências diferentes, aplicados ao ripple de corrente contínua de eletrolisadores**. A busca não tem acesso a bases como SciELO, IEEE Xplore ou Scopus, então a cobertura é limitada. Pode haver material em anais (CBA, SBSE, COBEP/SPEC) que não apareceu.

## 2. Literatura brasileira vizinha

- **Filtros multissintonizados no lado CA** (harmônicos da rede): Nardi (2016, UTFPR); Perez Alvarez (2016, UNESP Ilha Solteira); Leite (2013, UFPA). **Resumo.** Tratam de qualidade de energia no ponto de acoplamento, não de ripple CC.
- **Falso cognato:** Queiroz, IEEE TCAS-I 53(4), 2006, DOI 10.1109/TCSI.2005.859619. "Multiple resonance networks", mas sobre transferência de energia entre capacitores e indutores (bobina de Tesla). Não citar como se fosse sobre ripple. **Resumo.**
- **Redução de ripple por topologia de conversor (entrelaçamento):**
  - Alves (UFC, 2026): conversor full-bridge com braços em paralelo e PWM intercalada para eletrolisadores. **Parcial** (resumo e sumário).
  - Santiago (UFC, 2026): tese com conversores SEPIC-ZETA multi-braços. Relata ondulação com frequência seis vezes a de comutação e eficiência de 98,16% em bancada de 480 V/250 V. **Resumo.**
  - Sousa (UFC Sobral, 2025): modelo de eletrolisador alcalino para dimensionar um buck de baixo ripple. **Resumo.**
  - Rech, Orlando, Kirsten, Coelho (UFSC, 2025), Eletrônica de Potência, DOI 10.18618/REP.e202559: buck intercalado para hidrogênio com MPPT. **Resumo.**

## 3. Efeito do ripple em eletrolisadores (literatura internacional, para citar o problema)

- Buitendach et al., Results in Engineering 10:100216, 2021, DOI 10.1016/j.rineng.2021.100216. Efeito do ripple na eficiência de PEM. **Resumo.**
- Parache et al., Membranes 12(2):109, 2022, DOI 10.3390/membranes12020109. Ripple do conversor e degradação de PEM. Base científica do TCC. **Resumo.** Os números do TCC (96,6 e 19,7 µV/h) precisam ser conferidos no texto integral.
- Puranen et al., IET Renewable Power Generation 18(S1):4480-4496, 2024, DOI 10.1049/rpg2.13155. Impedância de célula PEM sob qualidade de energia ruim. **Resumo.**
- Koponen et al., IEEE TPEL, 2019, DOI 10.1109/TPEL.2018.2876636. Topologia do conversor e consumo específico em alcalinos. Trata de retificador a tiristor versus transistor, não de filtros. **Resumo.**

## 4. Filtros multissintonizados no lado CA de sistemas renováveis e HVDC

Linha ativa internacional (LCL com traps, multi-tuned, HVDC), aplicada à rede, não a eletrolisadores. Referências citadas pelo agente sem DOI localizado ou sem leitura integral: trabalho coreano sobre filtro multissintonizado para PV trifásico (koreascience.kr); artigos da Aalborg University sobre amortecimento de filtros LCL com traps (vbn.aau.dk); uma patente de projeto de filtro multissintonizado para HVDC. **Não lidos integralmente.**

## 5. Planta do Pecém

- **Dissertação de Edenizio Oliveira da Silva** (UFC, Fortaleza, 2024), "Avaliação da eficiência de uma planta industrial de produção de hidrogênio verde de média escala". Planta no CIPP, usina fotovoltaica de cerca de 3 MWp, eletrolisador de 1,2 MW, eficiência global de 61,70% e eletrolisador PEM com 73,67%. **Parcial** (cerca de metade do texto, de 256 mil caracteres).
- No trabalho, a planta usa "retificadores controlados de 12 pulsos" com "filtros de harmônicos e DC Choke, para atenuação de ripple de saída". Citado de passagem, sem projeto nem análise. **Este ponto é útil para o TCC:** a planta real já tem um indutor de alisamento (DC choke) na saída. Isso precisa ser conferido no texto integral antes de usar.
- A EDP aparece como operadora em apresentações (EDP e GESEL/UFRJ, 2023), não no artigo acadêmico. Essas apresentações não são revisadas por pares.
- Não foi encontrado relatório técnico público sobre ripple ou fonte de alimentação da planta. O documento "Desenvolvimento de Roadmap e Projeto Piloto de H2" é institucional e sem conteúdo técnico de eletrônica de potência.

## 6. Conclusão para o trabalho

- **Não reivindicar a técnica** de filtro multirressonante para ripple de eletrolisador. Ela existe no lado CA, e o Brasil resolve o problema do lado CC por entrelaçamento.
- **Lacuna possível, a confirmar:** a decisão de quando ativar uma correção de ripple, por cálculo com evidências, dentro de um controlador supervisório. Não foi encontrado trabalho que trate disso. A afirmação só pode ser feita como "não encontramos na busca", com a data e o alcance da busca.
- **Referências para o problema do ripple:** Parache (2022), Buitendach (2021) e Puranen (2024), depois de conferidas no original.
