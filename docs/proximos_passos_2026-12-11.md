# Próximos passos (a partir de 11/12/2026)

Escrito para: o Igor. Ordem combinada. Cada item diz quem precisa agir.

## Agora (depende do Igor)

1. **Mandar o prompt de pesquisa ao agente do Igor** (`docs/prompt_tegani_unidade.md`) e trazer a resposta: a unidade do custo de partida no Tegani et al. (2026) é por célula ou por pilha?
2. **Decidir o CLAUDE.md:** substituir, acrescentar no fim ou guardar em arquivo separado (pergunta em `DECISOES.md`).
3. **Explicar a melhoria da IA que quer** e **enviar a foto da identidade visual** da interface da IA.

## Depois que o Igor responder

4. **Se a unidade for por célula:** manter os 150 µV e confirmar a fonte no texto. Se for por pilha: trocar a premissa em `controlador/premissas.py` (com a fonte), rodar a malha e as anuais de novo, e atualizar todos os números do texto e dos registros.
5. **Construir a IA (item 4 do plano):** o assistente começa pela melhoria que o Igor descrever e depois ajusta a interface da IA (painel `painel/ia.html`) com a identidade visual enviada.
6. **Atualizar o diário** (`docs/diario_de_mudancas.md`) com o que for decidido e feito.

## Pendente, sem depender de ninguém

7. **Sensibilidade completa das falhas:** feita em 15 e 50 µV (registro `docs/registro_2026-12-11/`). Se a unidade for por pilha, é preciso refazer com o valor novo.
8. **Eventos de falha na IA:** a IA precisa responder à falha de sensor e de CLP (hoje só o controlador responde). Entra junto com a construção da IA.
9. **3D da planta:** o Igor faz o artefato; o assistente conecta quando chegar.
10. **Integração do tanque com a decisão:** não é prioridade, porque o H₂ é consumo interno e o tanque fica fora da decisão (decisão do Igor, 10/12).

## Já feito (para não repetir)

- Malha completa com cenários A e B, eventos de nuvem, corte, PLD, falhas de sensor e de CLP.
- Tanque corrigido (conta por contador de horas).
- Histerese corrigida (não fura o limite de segurança).
- Sensibilidade do custo de partida (150, 50 e 15 µV) nos anos e nas falhas.
- Subida dos programas com espera de 30 s e erro explícito.
- Suíte de testes: 237 passaram (11/12), **só com os programas da malha no ar**. Sem eles, 16 testes de integração falham por conexão recusada. Para rodar: `python -m malha.subir_tudo subir`, depois `python -m pytest testes -q`, depois `python -m malha.subir_tudo parar`.

Contexto completo: `docs/contexto_completo_2026-12-11.md`.

Escrito para: o Igor.
