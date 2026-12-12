# Passos (reestruturado)

Escrito para: o Igor, para acompanhar a ordem de trabalho. Cada passo termina com algo que dá para conferir.

## Hoje

**Passo 1. Fechar o ScadaBR (tela do CLP).**
- Você confere a caixa de confirmação aberta no navegador. Se ela falar em excluir ou desligar a fonte "CLP demonstração", clica em Cancelar.
- Depois, adicionamos os pontos de medição (sol, tensão, corrente, H₂, consumo) no ScadaBR.
- Pronto quando: a tela mostra os valores mudando.

**Passo 2. Separar cada peça da malha em um programa próprio.** Cada um roda sozinho, com a sua entrada e saída:
- **Planta (verdade física):** sol, pilhas, produção de H₂. Não é lida pelo CLP.
- **Sensores:** um programa por tipo, cada um lendo a planta e entregando o valor com erro e atraso típicos. Lista na seção de sensores abaixo.
- **Conversor/retificador ("atualizador" na sua fala):** converte a energia para a pilha, com eficiência de 94,61%.
- **Placa solar (usina):** gera conforme o sol, com o modelo calibrado com o SAM.
- **CLP:** recebe os sensores, confere os limites e aplica os pedidos nas pilhas.
- **Eletrolisador (pilhas A e BC):** produz H₂ conforme a carga aplicada.
- Pronto quando: cada programa tem os seus testes e roda sozinho.

**Passo 3. Calibrar os valores com as pesquisas.** Cada número vem de uma fonte: TCC, Silva (2024), Tegani (2026), ONS, CCEE, Open-Meteo, SAM. Os que não têm fonte ficam marcados como estimativa.
- Pronto quando: a tabela de parâmetros mostra a origem de cada um.

**Passo 4. Aprimorar a IA (fim do dia).**
- A IA lê o CLP e compara com a internet (previsão do tempo, preço).
- Painel próprio da IA, com logo, mostrando o que chega, de onde chega e a decisão com o motivo.
- Pronto quando: a IA roda sozinha, separada da malha, com o painel dela.

## Depois (próximos dias)

**Passo 5. Integrar tudo na malha.** Cada programa conversando com o próximo, pelo CLP.

**Passo 6. Simulação A e simulação B.** Eventos (nuvem, corte, preço, falha de sensor) rodados na malha inteira.

**Passo 7. Interface final**, com o 3D ilustrativo, a malha, e o painel da IA dentro dela.

## Lista de sensores (cada um é um programa)

| Sensor | Mede | Fonte do valor |
|---|---|---|
| Irradiação | sol e nuvem | Open-Meteo, SAM |
| Corrente e tensão, por pilha | eletricidade da pilha | Silva (2024) |
| Potência da usina | energia total | SAM |
| Temperatura da pilha | aquecimento | Tegani (2026) |
| Pressão | sistema | estimativa |
| Condutividade da água | qualidade da água | estimativa |
| Pureza do H₂ no O₂ | segurança e qualidade | estimativa |
| Vazão e nível do H₂ | produção e tanque | Silva (2024) |
| Temperatura e umidade do ambiente | ambiente | Open-Meteo |
| Preço (PLD) | mercado | CCEE |
| Corte do ONS | cenário B | ONS |

Os sensores de segurança (vazamento e chama) não entram na decisão da IA.
