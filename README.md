# Módulo de proteção para eletrolisador PEM (simulação)

Simulação em Python do TCC de Igor Kauã (IFRN Campus João Câmara). O texto do TCC está em `docs/tcc_projeto.md`.

## Como rodar

```
python -m pip install -r requirements.txt
python -m pytest testes          # testes de cada etapa
python rodar.py                  # resultados.json, tabelas e figuras (usa o cache do classificador)
python rodar.py --sem-cache      # refaz o classificador (alguns minutos)
python -m simulacao.ano_simulado # dados do aplicativo (app/dados)
python -m simulacao.verificar_firmware  # firmware C++ contra a lógica em Python
```

Saídas em `resultados/`: `resultados.json`, `tabelas/` (Markdown e CSV) e `figuras/` (PNG, 300 dpi).

## O que há aqui

- `simulacao/config.py`: todos os valores físicos. O que é estimativa fica marcado em `ESTIMATIVA`; o que é público, em `PUBLICO`. As sementes são fixas.
- `simulacao/planta.py`: planta de referência (EDP, Pecém): conta de Faraday, módulos, stack.
- `simulacao/buck.py`: modelo do conversor (tensão chaveada atrás do indutor, no domínio da frequência).
- `simulacao/validacao_tempo.py`: verificação independente no tempo (equações diferenciais).
- `simulacao/atuadores/`: supercapacitor passivo, capacitor de filme e indutor em série (interface comum).
- `simulacao/comparacao.py`: remoção de ripple, perdas, custo e volume; dimensionamento para a mesma remoção.
- `simulacao/perfil_solar.py`: potência de um dia (céu limpo, simplificado) e ripple pelo ponto de operação.
- `simulacao/sinais.py`, `medicao.py`, `features.py`, `classificador.py`, `validacao.py`: sinais, sensor e ADC, 9 características, 3 classificadores e validação por faixa de potência.
- `simulacao/controle.py`, `cenarios.py`: máquina de estados e os modos sempre ligado e seletivo.
- `simulacao/economia.py`: d = 1 + f_h (ρ − 1) (1 − r)^k e L = L0 / d.
- `simulacao/dados_externos.py`: lê um CSV de corrente medida (ainda sem dados reais).

## Novo foco (22/11/2026)

Filtro de capacitor de filme sempre ligado mais um módulo com ESP32, dois sensores de corrente e aplicativo web.

- `simulacao/goertzel.py`, `validacao_goertzel.py`: detector clássico e sua comparação com a IA.
- `simulacao/filtro.py`: filtro de filme, envelhecimento e estimativa da capacitância pelos dois sensores.
- `simulacao/cenario_filtro.py`: decisão no sol fraco, envelhecimento sem aviso e prejuízo evitado.
- `simulacao/logica_modulo.py`, `firmware/`: lógica do módulo em Python e em C++ (mesmas decisões, conferido por teste), e o programa do ESP32 (sem teste em hardware).
- `simulacao/ano_simulado.py`, `app/`: um ano simulado e o aplicativo web que o reproduz (abrir `app/index.html`).
- `docs/`: `projeto_sistema.md`, `app.md`, `explicacao_codigo.md`, `explicacao_testes.md`, `demonstracao_banca.md`, `uso_do_claude_code.md`.

## Aviso

Valores de custo, volume, perda dos componentes e parâmetros da planta que não são públicos são **estimativas** (ver `docs/pesquisa_pendente.md`). Os resultados valem para o modelo e para esses parâmetros, e não foram validados experimentalmente.
