# Histórico de versões

## v0.5.1

- Reabre a janela existente ao iniciar novamente o aplicativo na mesma sessão.
- Repete brevemente a tentativa de abrir a porta serial ocupada, mantendo o acesso exclusivo.
- Mostra como identificar o processo que mantém a porta em uso.

## v0.5.0

- Pacote Arch Linux e CachyOS com dependências, lançador gráfico e regra udev.
- Ícone SVG próprio para menu, janela e bandeja.
- Migração da inicialização automática e manutenção das preferências.
- Comandos de terminal para controle do painel, atualização via GitHub e desinstalação.

## v0.4.2

- Dois botões com setas curvas substituem o seletor de rotação. Cada clique gira 90° na direção escolhida.
- O ângulo atual aparece entre as setas. Cliques rápidos acumulam a rotação enquanto a prévia carrega.

## v0.4.1

- Rotação de imagens, GIFs e vídeos em 0°, 90°, 180° ou 270° na prévia e no painel.
- Preferência de orientação salva na interface e opção `--rotate` no terminal.

## v0.4.0

- Pausa com retransmissão do último quadro a 1 FPS e retomada do mesmo fluxo.
- Minimização para a bandeja e controles no menu do ícone quando disponíveis.
- Restauração do arquivo e dos FPS. Reprodução opcional no login gráfico via XDG.
- Reutilização do JPEG e do pacote serial de imagens estáticas PNG e JPEG.

## v0.3.0

- Interface gráfica opcional em PySide6 com consulta do painel, escolha de mídia, prévia e controle de FPS.
- Reprodução em segundo plano enquanto a janela está aberta. Parar e fechar encerram a transmissão.
- Testes da interface com FFmpeg e porta simulada. Validação física da interface pendente.

## v0.2.0

- Regra udev para o usuário local ativo e instalador com detecção da porta USB.
- Separação da CLI, conexão serial, protocolo, conversão e reprodução.
- Novo comando `--version`, mensagem de permissão e verificação do arquivo antes de abrir a porta.
- Testes de seleção do painel e acesso negado.

## v0.1.0

Primeira versão de terminal validada no CachyOS com o painel D133-ILI6485-7.0inch-hor e firmware 3.6.

- Detecção USB e consulta de modelo, resolução e firmware.
- Padrão de teste para conferir cores e orientação.
- Reprodução contínua de MP4, GIF e PNG com proporção preservada.
- Seleção de 1 a 30 FPS. A taxa efetiva depende da mídia e do hardware.
