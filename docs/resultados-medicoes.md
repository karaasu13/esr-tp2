# Resultados das medições: direto e overlay

Comparação entre a entrega direta (sem overlay) e a entrega pelo overlay no cenário 3 do CORE,
com S1 a servir o vídeo 0 e um, dois ou três clientes. Os resultados diretos são a referência
sem overlay, recolhida em 17/11/2026. Os resultados com overlay foram recolhidos em 05/12/2026,
com a versão atual do programa, que usa HELLO único. Em ambas as campanhas, não foi aplicado
atraso nem perda artificial.

Como as campanhas foram realizadas em datas diferentes, os valores representam as medições de
cada modo, mas não constituem uma comparação simultânea controlada.

## Débito à saída do S1

Débito médio de transmissão na interface `eth0` do S1:

| Clientes | Direto, sem overlay (17/11) | Overlay atual (05/12) | Variação do overlay |
|---:|---:|---:|---:|
| 1 | 1307,5 kbit/s | 1399,8 kbit/s | +7,1% |
| 2 | 2642,4 kbit/s | 1365,6 kbit/s | −48,3% |
| 3 | 4014,7 kbit/s | 2628,7 kbit/s | −34,5% |

Com um cliente, o débito medido com overlay foi 7,1% superior ao direto. Com dois e três
clientes, foi respetivamente 48,3% e 34,5% inferior. Os logs atuais do S1 mostram o destino
`13` com um e dois clientes, e os destinos `13` e `20` com três clientes.

## Receção e qualidade do vídeo

Para as configurações com vários clientes, os intervalos mostram o mínimo e o máximo entre os
clientes. A perda foi 0% em todos os casos.

| Clientes | Modo | Débito recebido (kbit/s) | Atraso médio (ms) | Atraso p95 (ms) | Jitter (ms) | Frames/s | Primeiro frame |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Direto | 1249 | 2,31 | 4,12 | 0,77 | 18,7 | 2,10 s |
| 1 | Overlay | 1359 | 2,17 | 3,18 | 0,41 | 19,2 | 8,51 s |
| 2 | Direto | 1251–1262 | 2,39–2,47 | 4,59–4,62 | 0,71–0,72 | 18,7 | 2,04–2,25 s |
| 2 | Overlay | 1331–1341 | 2,32–2,74 | 3,49–3,93 | 0,43–0,48 | 19,2 | 8,00–8,01 s |
| 3 | Direto | 1260–1300 | 2,18–2,33 | 4,35–4,61 | 1,03–1,15 | 18,8 | 2,02–2,06 s |
| 3 | Overlay | 1276–1322 | 2,54–3,10 | 3,88–4,53 | 0,40–0,51 | 19,2 | 6,47–8,01 s |

Em ambas as campanhas, não foram registados frames perdidos, repetidos ou fora de ordem, nem
cortes. Na campanha atual de overlay, a frequência observada foi 19,2 frames/s para todos os
clientes. O primeiro frame chegou mais tarde nessa campanha: 6,47–8,51 s, contra 2,02–2,25 s
na referência direta.

O atraso foi estimado pela diferença entre a hora de envio contida no timestamp RTP e a hora
de chegada. Como os nós do CORE partilham o relógio do computador, esta estimativa aplica-se
ao ambiente emulado e não pressupõe relógios sincronizados numa rede real.

## Ficheiros de resultados

Os resumos diretos estão em `docs/medicoes/cenario3-direto-{1,2,3}cli/`; os resumos atuais do
overlay estão em `docs/medicoes/cenario3-overlay-{1,2,3}cli/`. Os CSV, logs completos e medições
por segundo estão em `logs/medicoes/` na máquina onde os testes foram executados; `logs/` não é
versionada.

As instruções de medição estão em [`testes.md`](testes.md). Para os testes funcionais pendentes,
consultar [`testes-pendentes.md`](testes-pendentes.md).
