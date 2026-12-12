# Explicação do código, arquivo por arquivo

Para quem está começando. Cada parte diz: o que o arquivo faz, as fórmulas (com um exemplo de número) e o que é **valor real**, **estimativa** ou **exemplo**.

- **Real (público):** vem de fonte citada. Aqui é só a planta da EDP em Pecém (1,25 MW, 22,3 kg/h de hidrogênio) e a razão ρ de Parache et al. (2022).
- **Estimativa:** chute de ordem de grandeza, marcado no `config.py`. Troca-se quando a pesquisa (arquivo `docs/pesquisa_pendente.md`) trouxer o valor verdadeiro.
- **Exemplo:** número que aparece só para ilustrar (como os desta explicação).
- **Resultado da simulação:** número que o código calculou. Vale só enquanto as estimativas valerem.

Regra do projeto: todo valor físico mora em `simulacao/config.py`. Nenhum outro arquivo define constante física. As sementes aleatórias são fixas (`SEMENTE_GLOBAL = 20261120`), então rodar duas vezes dá o mesmo resultado.

## Visão geral do caminho dos dados

```
config.py → planta.py → buck.py → (atuadores, filtro) → perfil_solar.py → cenários, economia
                     ↘ sinais.py → medicao.py → features.py → classificador.py / goertzel.py
firmware/logica_modulo.h  ⇄  logica_modulo.py  →  ano_simulado.py  →  app/
```

## Pasta simulacao/

### config.py
Guarda todos os números. Tem três listas: `PUBLICO`, `ESTIMATIVA` e o resto (parâmetros de escolha do projeto, como o tamanho da janela de 50 ms). A função `tipo("T_EOL_ANOS")` responde "estimativa". O `resultados.json` leva essa marca de cada parâmetro. Exemplo: `LIMITE_DANO_PP = 0.10` é uma **estimativa** (hipótese de trabalho), não um valor medido.

### planta.py
Monta a planta de referência a partir dos dados públicos.

- **Lei de Faraday:** a corrente total das células vezes o número delas. Hidrogênio 22,3 kg/h = 22.300 ÷ 2,016 ÷ 3.600 = 3,07 mol/s. Cada mol de H₂ pede 2 elétrons, então N·I = 2 × 96.485 × 3,07 ≈ 593 kA. **Resultado do cálculo**, com dado público.
- Divide em 4 módulos (estimativa) de 37 células (estimativa). Cada módulo: 4 kA, cerca de 70 V, cerca de 281 kW (**estimativas** derivadas).
- `ponto_operacao(P)`: dada a potência (fração da nominal), acha corrente, tensão e razão cíclica D do conversor.

### buck.py
O conversor, resolvido no domínio da frequência.

- A chave do conversor gera uma onda quadrada. Ela é decomposta em harmônicas: o coeficiente da harmônica n é c_n = V_in·(1 − e^(−j2πnD)) ÷ (j2πn).
- Cada harmônica passa pelo indutor do buck (22 µH, **estimativa**) e se divide entre o stack e o filtro (divisor de corrente).
- **Ripple clássico do buck:** ΔI = V_saída·(1 − D) ÷ (L·f). Exemplo com os números do projeto: 70,3 V × 0,498 ÷ (22 µH × 10 kHz) = 159 A pico a pico, ou 4,0% dos 4 kA. A simulação dá 3,9% (diferença de cerca de 1,5%, porque o modelo inclui o cabo e a resistência).
- `ripple_pp_pu`, `remocao_pp`, `forma_onda`: ripple, quanto um atuador remove, forma de onda no tempo.

### validacao_tempo.py
Confere o `buck.py` por outro caminho: resolve as equações do circuito no tempo, passo a passo, até o regime. O erro entre os dois métodos é de cerca de 2 × 10⁻⁶ (**resultado da simulação**).

### atuadores/ (supercapacitor, capacitor de filme, indutor)
Cada atuador é uma classe com o mesmo formato (`base.py`): ramo elétrico, tamanho, custo, volume, perdas.

- Capacitor: impedância Zc = ESR + jω·ESL + 1/(jω·C). Em 10 kHz, ω = 62.832 rad/s. Exemplo com o filtro (5 mF, ESR 1,5 mΩ/5, ESL 15 nH/5 + 20 nH): reatância 1/(ωC) = 3,2 mΩ e reatância da indutância 1,4 mΩ. Todos os valores de ESR, ESL, preço e volume são **estimativas**.
- Supercapacitor: em 10 kHz a ESR e a ESL dominam. O banco funciona como resistência e indutância, não como capacitor.
- Indutor em série: reduz o ripple porque seu jωL cresce com a frequência.

### comparacao.py
`avaliar` mede remoção de ripple, perdas e custo de um atuador. `dimensionar_para_alvo` acha o menor tamanho que remove 80% (comparação justa entre os três). **Resultado da simulação:** supercapacitor 13 strings, filme 5 unidades, indutor 88,8 µH.

### filtro.py (novo)
O filtro de filme, o envelhecimento e a estimativa de capacitância com dois sensores.

- **Envelhecimento (estimativa):** C(t) ÷ C₀ = 1 − 0,05·(t ÷ T_EOL)². Exemplo: com T_EOL = 5 anos, no ano 5 a capacitância é 95%.
- **Atenuação medida pelos dois sensores:** razão = |Zc ÷ (Zc + Zs)|, onde Zs é a impedância do stack com o cabo. Com o filtro novo, 0,158: só 15,8% do ripple chega ao stack. Quando a capacitância cai, a razão sobe (cerca de 2% por 1% de perda).
- **Estimativa da capacitância:** inverte essa relação por tabela. A classe `Instalacao` sorteia os erros de uma instalação real (impedância do stack ±20%, ganho dos sensores). A calibração na instalação (medir a razão com o filtro novo) cancela o erro fixo de ganho.
- **Ripple no stack com o filtro velho:** tabela (capacitância × potência) interpolada.

### goertzel.py (novo)
O detector clássico. Goertzel é um jeito de medir a energia de **uma** frequência, sem calcular a FFT inteira, com uma conta de recorrência por amostra: s[n] = x[n] + 2cos(2πk/N)·s[n−1] − s[n−2]. A energia é s₁² + s₂² − 2cos(2πk/N)·s₁s₂.

- Aqui se mede um banco de 25 frequências em torno de 10 kHz (±2%) e soma-se a energia. A amplitude é 2·√(energia) ÷ N.
- Para uma onda triangular de pico a pico A, a fundamental tem amplitude 4A ÷ π². Então pp = a·π² ÷ 4. Exemplo: amplitude 0,0405 corresponde a 10% pico a pico (o limite de dano).
- Não treina nada. O limite é o próprio limite de dano.

### validacao_goertzel.py (novo)
Testa o Goertzel nas mesmas janelas e condições dos outros classificadores, com ruído de 0%, 0,2%, 0,5%, 1% e 2%. **Resultado da simulação:** F1 de 0,95 em todos os níveis de ruído.

### sinais.py, medicao.py, features.py
- `sinais.py` gera as janelas de corrente das 5 classes (estável, triangular 10 kHz, triangular 1 kHz, senoidal 300 Hz, misto 10 kHz + 120 Hz). As classes nocivas usam a forma de onda do `buck.py`. As outras são ideais. Os parâmetros de baixa frequência (amplitudes, 1 kHz, 300 Hz) são **hipóteses de trabalho**.
- `medicao.py` aplica a cadeia de medição: banda do sensor, ruído, erro de ganho, amostragem e resolução do ADC (16 bits).
- `features.py` extrai as 9 características de cada janela (amplitude relativa, RMS, frequência dominante, centroide, razão H3/H1, fator de crista e três faixas de energia).

### classificador.py e validacao.py
Os três classificadores: SVM, floresta aleatória e regra simples por limiar. O `validacao.py` monta os experimentos (teste padrão 70/15/15, faixa de potência não vista, ruído alto). O teste padrão é fácil (tipo certo em 100% das janelas) e não prova nada sozinho. O que vale é a **vantagem sobre a regra simples nas condições difíceis**. **Resultados da simulação:** com faixa não vista, F1 de 0,84 (SVM), 0,93 (floresta) e 0,70 (regra); com ruído de 2%, SVM 0,00, floresta 0,61 e regra 0,26.

### controle.py
A máquina de estados da versão 1 do módulo: persistência (liga com N = 3 janelas seguidas, desliga com M = 10) e histerese de limiar (liga em 10%, desliga abaixo de 8%). Evita ficar ligando e desligando perto do limite.

### perfil_solar.py
Perfil de potência do dia (**estimativa**: seno elevado a 1,2 entre 5h30 e 17h42, campo de 3 MWp) e ripple em cada ponto de operação. O ripple relativo cresce com 1/potência. **Resultado da simulação:** 3,9% na potência nominal e 15,9% na mínima (20%). Só o nascer e o pôr do sol passam de 10% (cerca de 0,63 h por dia, f_h = 5,7%).

### cenarios.py
Simula um dia com cada atuador em dois modos (sempre ligado e seletivo). Conta cobertura, manobras e energia perdida. O seletivo só liga quando o detector manda.

### economia.py
- **Taxa de desgaste:** d = 1 + f_h·(ρ − 1)·(1 − r)^k, e vida L = L₀ ÷ d.
- ρ = 96,6 ÷ 19,7 = 4,904 (**real**, de Parache et al.). L₀ = 60.000 h, CAPEX US$ 1.400/kW, câmbio 5,5 e tarifa R$ 0,30/kWh são **estimativas**.
- Exemplo: f_h = 5,7%, sem módulo (r = 0): d = 1 + 0,057 × 3,904 = 1,223, vida de 49.060 h. Com filtro que remove 80% (r = 0,8): d = 1,045, vida de 57.400 h.
- O expoente k (1; 0,5; 2) mostra como o resultado muda se o dano não for proporcional ao ripple que sobra.

### cenario_filtro.py (novo)
- **Decisão no sol fraco:** compara três políticas (manter, modo mínimo, espera) para cada estado do filtro: hidrogênio perdido por dia, vida do eletrolisador e custo por ano. Hidrogênio ∝ corrente (Faraday); preço **estimativa** (R$ 22/kg).
- **Envelhecimento:** quatro cenários ao longo dos anos (sem filtro, filtro ideal, envelhece e ninguém percebe, módulo avisa e filtro é trocado 30 dias depois do alerta).
- **Prejuízo evitado por ano** na planta, com faixa de preços.
- Hipótese: horas em espera continuam contando como horas de vida (conservador). O "modo mínimo" depende de uma hipótese (**estimativa**): metade do dano de ripple permanece com a corrente baixa.

### logica_modulo.py (novo)
A lógica de decisão do módulo em Python: mede (Goertzel), faz média, aplica histerese, estima a capacitância, define o estado do filtro (ok, aviso, troca) e o comando (normal, mínimo, espera). É a **referência do firmware**.

### gerar_firmware.py e verificar_firmware.py (novos)
O primeiro escreve `firmware/parametros.h` com os valores do `config.py`. O segundo compila o firmware com o compilador `ziglang` (instalado por pip) e confere janela a janela que ele decide igual ao Python (1.010 janelas, 0 diferenças).

### ano_simulado.py (novo)
Simula um ano minuto a minuto, passando cada minuto pela `logica_modulo.py`, com o envelhecimento do filtro e a troca. Gera `app/dados/ano_simulado.json` e `.js`. A variação sazonal é uma **estimativa**.

### exportar.py, exportar_projeto.py, figuras.py, figuras_projeto.py
Reúnem os resultados no `resultados/resultados.json`, 15 tabelas (`resultados/tabelas`, em `.md` e `.csv`) e 16 figuras (`resultados/figuras`). O `resultados.json` marca cada parâmetro como estimativa ou público.

### dados_externos.py
Lê um CSV de corrente medida (colunas de tempo e corrente) e passa pelo mesmo caminho de classificação. Serve para quando houver dado real. Hoje só roda com CSV sintético de teste.

## Pasta firmware/
- `logica_modulo.h`: a lógica em C++ (mesmas contas do Python).
- `parametros.h`: **gerado**; não editar à mão.
- `modulo_esp32/modulo_esp32.ino`: o programa da placa (leitura dos ADCs, MQTT, relés). **Sem teste em hardware.**
- `teste/teste_equivalencia.cpp`: roda a lógica no computador para a comparação.

## Pasta app/
Site único com três partes (Planta, Laboratório, Monitoramento): `index.html`, `estilo.css`, `app.js` (monitoramento), `lab_modelo.js` (o cálculo do laboratório, as mesmas equações do Python), `lab.js` (a interface do laboratório e a navegação), `dados/` e `servidor_demo.py`. Detalhes em `docs/app.md`.

### simulacao/exportar_laboratorio.py
Gera os parâmetros do site a partir do `config.py` e uma grade de conferência calculada pelo Python (101 capacitâncias × 17 potências, com a mesma `buck.py`, `atuadores/filme.py` e `filtro.py`). Grava a seção `laboratorio` do `resultados.json` e a cópia `app/dados/laboratorio.js`. O teste `testes/test_n_laboratorio.py` compara o JavaScript com o Python.

## Pasta testes/
Ver `docs/explicacao_testes.md`.

## Pasta resultados/
Saídas da simulação. Não editar à mão; rode `python rodar.py`.

## Como rodar
- Tudo: `python rodar.py` (cerca de 1,5 minuto com cache; o cache fica em `resultados/cache`; `--sem-cache` refaz o classificador e leva alguns minutos).
- Testes: `python -m pytest testes -q`.
- Firmware contra Python: `python -m simulacao.verificar_firmware`.
- Dados do app: `python -m simulacao.ano_simulado`.
