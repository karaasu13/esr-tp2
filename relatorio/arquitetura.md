# Arquitetura

O sistema entrega vídeo através de uma rede overlay construída por aplicações executadas nos
computadores do cenário. A rede IP e os routers encaminham os datagramas entre máquinas; por
cima, os nós OTT mantêm ligações lógicas entre si e escolhem por que vizinho encaminhar cada
fluxo. Assim, os caminhos do vídeo podem diferir dos caminhos escolhidos pelos routers.

## Componentes

O **bootstrapper** fornece apenas a configuração inicial do overlay. A partir de um ficheiro
JSON com os endereços, identificadores e ligações, responde ao registo de cada nó com o seu
identificador e a lista dos seus vizinhos. Não participa na escolha de rotas nem no
encaminhamento do vídeo. Depois do registo, cada nó mantém informação apenas sobre os seus
vizinhos.

Cada **nó OTT** executa o plano de controlo e o encaminhamento dos dados. Usa UDP para falar
com o bootstrapper e com os vizinhos, partilhando uma porta por omissão (5000). O controlo
inclui a descoberta e monitorização de vizinhos, os anúncios de rotas e os pedidos de
subscrição a fluxos. Os pacotes de vídeo seguem sem retransmissão: cada nó encaminha uma
cópia para cada destino ativo, e deixa de pedir o fluxo ao pai quando já não tem destinos.

Os **servidores de vídeo** e os **players** são processos separados dos nós OTT. Um servidor
envia os pacotes RTP de cada vídeo por UDP local para o nó OTT da mesma máquina; no destino,
o nó entrega os pacotes RTP recebidos ao player local. O conteúdo RTP não é alterado durante
o encaminhamento pelo overlay. Esta separação permite que o mesmo nó OTT sirva de origem,
encaminhe fluxos ou entregue vídeo a um cliente.

## Organização de um fluxo

Cada fluxo é identificado pelo par (servidor, vídeo). Os servidores anunciam os vídeos
disponíveis; cada nó mantém uma rota por servidor e seleciona um vizinho como pai. O custo da
rota agrega medidas das ligações e o número de saltos, e é propagado nos anúncios. A fórmula
do custo está em revisão; por isso, esta secção descreve a função da métrica sem fixar os seus
pesos.

Quando um cliente pede um vídeo, o pedido percorre a rota inversa até ao servidor. Cada nó
regista o vizinho de origem do pedido como destino do fluxo e propaga o pedido ao pai apenas
quando passa a precisar desse fluxo. Se vários destinos partilharem um troço do caminho, esse
troço transporta uma única cópia do vídeo. Quando um destino desiste, o pedido é renovado
periodicamente enquanto necessário; ao sair o último destino, o nó liberta o fluxo a montante.

O cenário 3 é o principal cenário de avaliação da arquitetura: contém 13 nós OTT — dois
servidores, seis nós intermédios e cinco clientes — sobre uma rede de oito routers. Os
servidores anunciam os mesmos dois vídeos e cada cliente tem dois vizinhos overlay possíveis,
permitindo caminhos alternativos. Os routers pertencem ao underlay e não são nós do overlay.

```text
Servidor de vídeo ──UDP local──▶ Nó OTT de origem
                                      │
                          overlay de nós OTT
                                      │
Player ◀──────────────UDP local── Nó OTT do cliente
```

O cenário 2, mais pequeno, contém um servidor, três nós intermédios e dois clientes. A
topologia, os endereços e as ligações overlay de cada cenário estão especificados em
[`docs/enderecos.md`](../docs/enderecos.md); o funcionamento das mensagens e das rotas está em
[`docs/protocolo.md`](../docs/protocolo.md).
