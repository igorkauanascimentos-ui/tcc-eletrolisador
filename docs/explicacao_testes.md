# O que cada grupo de testes confere

Um teste é um pedaço de código que roda uma parte da simulação com uma entrada conhecida e confere se a resposta é a esperada. Se alguém mudar uma fórmula e quebrar algo, o teste falha e avisa. Os testes ficam na pasta `testes/`. Há 118 testes em 14 arquivos.

Para rodar todos: `python -m pytest testes -q` (leva cerca de 3 a 4 minutos). Para rodar um arquivo só: `python -m pytest testes/test_i_goertzel.py -q`.

Um teste passar **não prova** que o modelo representa a planta real. Prova que o código faz o que o texto do TCC diz que ele faz. A prova de que o modelo vale para a planta real só viria de medição.

| Arquivo | Testes | O que confere, em linguagem simples |
|---|---|---|
| `test_a_conversor.py` | 10 | **O conversor e a planta.** A conta de Faraday dá a escala da planta (cerca de 593 kA de células vezes corrente). O ripple do modelo bate com a fórmula clássica do buck (ΔI = V·(1−D)/(L·f)). Os casos-limite funcionam (sem atuador não remove nada; fonte de corrente ideal). O cálculo no domínio da frequência bate com uma simulação independente no tempo, passo a passo. |
| `test_b_atuadores.py` | 10 | **Supercapacitor, capacitor de filme e indutor.** Dimensionamento na escala da planta, corrente de surto ao conectar (com e sem pré-carga), perda de espera, mais tamanho remove mais ripple, a remoção fica entre 0 e 100%, o indutor só perde energia com corrente contínua, e o dimensionamento "justo" realmente atinge os 80% de remoção. |
| `test_c_perfil.py` | 8 | **O dia solar.** Forma do dia, o ripple relativo cresce quando a potência cai, os eventos nocivos só aparecem em baixa potência, nada opera abaixo da potência mínima, e o ripple do dia confere com o modelo no ponto de operação. |
| `test_d_classificador.py` | 14 | **Sinais, medição e classificadores.** As 9 características de um sinal conhecido; o sensor e o ADC (ruído, ganho, taxa, banda) fazem o que devem; a janela da classe nociva tem pico em 10 kHz; a geração é reproduzível (semente fixa); a faixa de teste nunca aparece no treino; SVM, floresta e regra aprendem. |
| `test_e_controle.py` | 17 | **A máquina de estados e o dia.** Persistência (N e M), histerese de limiar, atraso de entrada igual a N janelas, cobertura por duração do evento igual à conta analítica, modo sempre ligado cobre tudo sem manobras, modo seletivo liga menos e cobre quase tudo. |
| `test_f_economia.py` | 9 | **A economia.** Reproduz a Tabela 3 do TCC, confere ρ = 96,6/19,7 e a vida de 43.153 h, os limites da fórmula, a ordem dos expoentes, e que sem exposição não há economia. |
| `test_g_exportacao.py` | 7 | **As saídas.** O `resultados.json` não tem NaN, tem as seções obrigatórias, as estimativas estão marcadas como estimativa, as figuras e tabelas existem. |
| `test_h_dados_externos.py` | 2 | **Leitura de corrente medida.** Um CSV de exemplo passa por todo o caminho do classificador. Serve para quando houver dado real. |
| `test_i_goertzel.py` | 7 | **O detector clássico.** O Goertzel dá o mesmo que a FFT; mede a amplitude de um tom em qualquer ponto do banco de ±2%; uma triangular de 10% pico a pico fica no limite; rejeita 1 kHz e 300 Hz e aceita o sinal misto; um único bin perde um tom deslocado (por isso o banco); aguenta ruído de 2%; a versão rápida (matriz) é igual à recursão do firmware. |
| `test_j_filtro.py` | 8 | **O filtro de filme e os dois sensores.** O envelhecimento chega a 5% de perda na idade prevista; a atenuação sobe quando a capacitância cai; a atenuação confere com o modelo completo de harmônicas; o ripple do stack confere com a comparação de atuadores; um filtro quase sem capacitância pode amplificar o ripple (ressonância); a estimativa da capacitância é exata sem erros e erra menos de 1,5 ponto percentual perto do limite de troca. |
| `test_k_cenario_filtro.py` | 7 | **Decisão no sol fraco, envelhecimento e prejuízo.** A dose de dano confere com o modelo da economia; esperar perde hidrogênio e ganha vida; com filtro novo as três políticas dão o mesmo; o filtro que envelhece sem aviso perde vida; o alerta vem anos antes do ripple perigoso; o prejuízo evitado tem faixa coerente. |
| `test_l_ano.py` | 5 | **O ano para o app.** O ano com troca tem aviso, troca e manutenção na ordem certa e 30 dias de atraso; a estimativa acompanha o valor real; o ano ignorado chega ao ripple perigoso e à espera; o prejuízo acumulado só cresce; os arquivos do app existem. |
| `test_m_firmware.py` | 6 | **O firmware em C++.** O programa é compilado e roda 1.010 janelas junto com a lógica em Python; as decisões (ripple nocivo, comando, estado do filtro) são iguais em todas as janelas; as medidas diferem menos de 0,1%; o roteiro passa por espera e troca; o arquivo de parâmetros do firmware está em dia com o `config.py`. |
| `test_n_laboratorio.py` | 8 | **O laboratório do site.** O JavaScript do site (`app/lab_modelo.js`) roda no Node.js e é comparado com o Python em 12 combinações de capacitância e potência: mesmo ripple, mesmas correntes dos sensores, mesma razão e mesma capacitância estimada (tolerância 1e-9); a razão sensor 2 ÷ sensor 1 é a atenuação do filtro; a ressonância aparece; as fórmulas do livro ficam perto do modelo; o arquivo de dados do site está em dia com o `resultados.json`; e a grade do Python bate com o site. Precisa do Node.js (sem ele o teste é pulado). |

## O que os testes não cobrem (para você saber antes que a banca pergunte)

- O firmware **não foi testado no ESP32**, só compilado e rodado no computador. A leitura do ADC, o Wi-Fi e o MQTT não têm teste.
- O desenho e o visual do site (app) foram conferidos por capturas de tela, não por teste automático. O cálculo do laboratório tem teste (acima), a interface não.
- Nada foi comparado com corrente medida de um eletrolisador real. O CSV de exemplo é sintético.
- Os valores em reais não têm teste de "estar certo": só de estarem coerentes entre si, porque dependem de estimativas.
