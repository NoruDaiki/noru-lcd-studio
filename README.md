# Noru LCD Studio

Escolha uma imagem, um GIF ou um vídeo no Linux e veja a prévia antes de enviar a mídia para a tela HONGTAI do seu water cooler. **Depois da instalação, você pode trocar a mídia pelo menu de aplicativos, sem abrir o terminal.**

[Instalar no CachyOS ou Arch Linux](#instalar-no-cachyos-ou-arch-linux) · [Código da versão estável](https://github.com/NoruDaiki/noru-lcd-studio/tree/stable) · [Histórico de versões](https://github.com/NoruDaiki/noru-lcd-studio/blob/stable/CHANGELOG.md)

> A versão gráfica **v0.5.1** está na branch **[stable](https://github.com/NoruDaiki/noru-lcd-studio/tree/stable)**. A branch `main` ainda contém o código da versão antiga para terminal. Use a `stable` para instalar ou desenvolver a interface.

## Como trocar a mídia

1. Abra **Noru LCD Studio** pelo menu de aplicativos. Se ele já estiver na bandeja, escolha **Mostrar janela**.
2. Se houver uma mídia em reprodução ou em pausa, clique em **Parar**. Isso libera os controles de edição e a porta USB.
3. Clique em **Abrir mídia…** e escolha um arquivo em qualquer pasta. A prévia mostra o primeiro quadro. Você pode usar MP4, GIF, PNG ou JPEG.
4. Ajuste a orientação pelas setas de **Rotação** e escolha a taxa de quadros. Para fotos, 1 FPS é suficiente. Para vídeos, experimente 15 ou 30 FPS.
5. Clique em **Reproduzir**. Para continuar exibindo a mídia enquanto usa o computador, minimize a janela ou clique em **Ocultar na bandeja**.

**No primeiro uso**, clique em **Consultar tela** para conferir o modelo, a resolução e o firmware. A prévia funciona mesmo sem o painel conectado.

### Controles da janela

| Controle | O que acontece |
| --- | --- |
| **Rotação** | Cada clique gira 90° para a esquerda ou para a direita. O ângulo entre as setas mostra 0°, 90°, 180° ou 270°. |
| **Pausar** e **Retomar** | O aplicativo mantém o quadro atual a 1 FPS e retoma a reprodução do mesmo ponto. |
| **Parar** | Encerra a transmissão. No painel testado, a tela fica preta após alguns segundos. |
| **Ocultar na bandeja** | A transmissão continua em segundo plano. O menu do ícone permite mostrar a janela, pausar, retomar, parar ou sair. |
| **Reproduzir ao entrar no sistema** | No próximo login, inicia a última mídia desde o começo, com a rotação e os FPS salvos. |

O aplicativo preserva a proporção e pode acrescentar bordas pretas. Girar a mídia não altera o arquivo original. Para mudar a rotação ou os FPS durante a reprodução, clique em **Parar**, faça o ajuste e clique em **Reproduzir**.

**Fechar a janela encerra a transmissão.** Se o ambiente gráfico não oferecer bandeja, use a minimização normal. O painel recebe os quadros em tempo real, por isso o aplicativo precisa continuar em execução.

## Preferências e início automático

O aplicativo salva o caminho da última mídia, a rotação e os FPS. Ao abrir a janela manualmente, você vê a prévia. Para reproduzir automaticamente, marque **Reproduzir ao entrar no sistema**. A opção começa desativada e continua valendo mesmo depois de clicar em **Parar**.

Mantenha o arquivo no local escolhido. Se você mover ou renomear a mídia, selecione-a novamente em **Abrir mídia…**. Para desativar a reprodução no login, desmarque a opção.

## Instalar no CachyOS ou Arch Linux

Feche a versão anterior, inclusive na bandeja. Execute como usuário comum numa sessão gráfica local. O sistema precisa de acesso à internet, Git, sudo e pacman.

```sh
git clone --branch stable https://github.com/NoruDaiki/noru-lcd-studio.git noru-lcd-app
cd noru-lcd-app
bash install.sh
```

Se você já tem um clone do repositório, salve suas alterações locais e execute estes comandos na pasta do projeto.

```sh
git fetch origin
git switch stable
git pull --ff-only origin stable
bash install.sh
```

O instalador usa sudo para instalar ferramentas, registrar o pacote e aplicar o acesso USB. Confira as confirmações do pacman. O makepkg monta o pacote em uma pasta temporária e solicita as dependências, incluindo PySide6, Pillow, pySerial e FFmpeg. A instalação é do sistema, com preferências separadas para cada usuário.

Abra **Noru LCD Studio** pelo menu de aplicativos. Não é preciso ativar uma venv ou manter um terminal aberto. O programa usa os arquivos em `/usr/lib/noru-lcd-studio`. Preserve a pasta antiga se ela contiver mídias que você usa.

### Acesso ao painel e preferências

A regra instalada em `/usr/lib/udev/rules.d/70-noru-lcd.rules` usa uaccess para o usuário da sessão local ativa e o USB 33c3:7792. O instalador preserva a regra anterior em `/etc/udev/rules.d/`, que tem prioridade. Você pode instalar sem a tela conectada. Se o acesso não for imediato, reinicie a sessão ou o computador. Libere o dispositivo no VirtualBox.

O instalador preserva as preferências do usuário atual. Se a inicialização automática já estava habilitada, ele passa a apontá-la para o aplicativo instalado. Para outros usuários, reative a opção na interface instalada se necessário.

### Atualizar ou remover

Feche o aplicativo antes de atualizar. Rode `noru-lcd-studio-update` como usuário comum. Ele consulta a branch [stable](https://github.com/NoruDaiki/noru-lcd-studio/tree/stable) no GitHub, compara a revisão, mostra o commit e pede confirmação antes de executar o novo instalador. A atualização é manual.

Para remover, execute `noru-lcd-studio-uninstall`. O comando utiliza `pacman -R` e remove a inicialização automática do usuário atual quando ela aponta para o aplicativo instalado. Suas mídias, configurações, dependências e regras USB anteriores em `/etc` permanecem. A regra fornecida pelo pacote sai com ele.

## Hardware testado

| Componente | Configuração validada |
| --- | --- |
| Sistema | CachyOS |
| Painel | HONGTAI MONITOR · D133-ILI6485-7.0inch-hor |
| USB | `33c3:7792` · CDC ACM |
| Resolução | 1024 × 600 |
| Firmware | 3.6 |

O controlador consulta a resolução ao conectar. A reprodução exige uma versão identificável acima de 2.8. A compatibilidade com outros modelos e firmwares ainda precisa ser testada.

## Solução de problemas

| Sintoma | Como resolver |
| --- | --- |
| **Abrir mídia…** ou as setas estão desativados | Clique em **Parar**. Se a prévia estiver carregando, aguarde a conclusão. |
| A tela fica preta depois de fechar a janela | Abra o aplicativo, clique em **Reproduzir** e minimize a janela. |
| O painel não aparece | Libere o USB no VirtualBox, conecte apenas um painel compatível e clique em **Consultar tela**. |
| Porta ocupada ou erro 11 | Pare a reprodução pela bandeja. **Pausar** mantém a porta ocupada. Encerre outros reprodutores que usam o painel. |
| A mídia anterior não abre | Confira se o arquivo ainda está acessível e selecione-o novamente. |

<details>
<summary>Diagnóstico USB e reprodução opcional pelo terminal</summary>

Use a porta indicada pelo aplicativo no lugar de `/dev/ttyACM0` se o número for diferente. Para identificar quem está usando a porta, execute `fuser -v /dev/ttyACM0`. Se houver erro de permissão, confira `ls -l /dev/ttyACM0` e a regra descrita em [Acesso ao painel e preferências](#acesso-ao-painel-e-preferências).

Com a reprodução gráfica parada, execute um comando por vez como usuário comum. `info` consulta o painel e `test` envia o padrão de cores. Para interromper uma reprodução iniciada pelo terminal, pressione **Ctrl+C**.

```sh
noru-lcd info
noru-lcd test
noru-lcd play "media/meu video.mp4" --fps 15 --rotate 90
noru-lcd play media/animacao.gif --fps 10
noru-lcd play media/imagem.png --fps 1
```

Substitua os caminhos pelos arquivos locais. A opção `--fps` aceita valores de 1 a 30. A opção `--rotate` aceita 0, 90, 180 ou 270 graus no sentido horário.

</details>

<details>
<summary>Desenvolvimento e testes</summary>

Na branch [stable](https://github.com/NoruDaiki/noru-lcd-studio/tree/stable), use Python com venv, pip e FFmpeg para executar o projeto sem instalar o pacote.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-gui.txt
.venv/bin/python studio.py
```

A [interface gráfica](https://github.com/NoruDaiki/noru-lcd-studio/blob/stable/studio.py) e o [cliente de terminal](https://github.com/NoruDaiki/noru-lcd-studio/blob/stable/noru_lcd.py) compartilham os [módulos de controle](https://github.com/NoruDaiki/noru-lcd-studio/tree/stable/controller). Os testes usam uma porta simulada. Para validar a montagem do pacote, instale também desktop-file-utils e udevadm.

```sh
.venv/bin/python -m unittest discover -s tests -v
PATH=".venv/bin:$PATH" bash tests/package.sh
```

As preferências ficam normalmente em `~/.config/Noru/LCDStudio.conf` e a entrada de login em `~/.config/autostart/noru-lcd-studio.desktop`. O aplicativo respeita `XDG_CONFIG_HOME`.

</details>

## Referências e créditos

A implementação em Python usa a [documentação do protocolo HONGTAI de dinoyoshi](https://github.com/dinoyoshi/serial-lcd-panel-client/blob/main/docs/PROTOCOL.md). O [ProFlow Display v4 de sonosonoxt](https://github.com/sonosonoxt/proflow-display-v4) também serviu de referência para o suporte a Linux.

[Licença MIT](https://github.com/NoruDaiki/noru-lcd-studio/blob/stable/LICENSE)
