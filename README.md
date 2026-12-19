# Noru LCD Studio

Controle pela interface gráfica ou pelo terminal a tela USB HONGTAI do seu water cooler no Linux. A versão **v0.5.1** reproduz vídeos MP4, GIFs animados e imagens PNG diretamente pelo USB.

O FFmpeg redimensiona a mídia sem distorcer a imagem e adiciona bordas quando necessário. O controlador envia quadros JPEG em tempo real. **Mantenha o processo aberto durante a reprodução.** Use `Ctrl+C` para parar.

## Hardware testado

| Componente | Configuração validada |
| --- | --- |
| Sistema | CachyOS |
| Painel | HONGTAI MONITOR · D133-ILI6485-7.0inch-hor |
| USB | `33c3:7792` · CDC ACM |
| Resolução | 1024 × 600 |
| Firmware | 3.6 |

O controlador consulta a resolução ao conectar. A reprodução exige uma versão identificável acima de 2.8. A compatibilidade com outros modelos e firmwares ainda precisa ser testada.

## Instalar no CachyOS ou Arch Linux

Feche a versão anterior, inclusive na bandeja. Execute como usuário comum numa sessão gráfica local. O sistema precisa de acesso à internet, Git, sudo e pacman.

```sh
git clone --branch stable https://github.com/NoruDaiki/noru-lcd-studio.git noru-lcd-app
cd noru-lcd-app
bash install.sh
```

Se já clonou o projeto, basta entrar na pasta do clone, executar `git fetch origin`, `git switch stable` e `bash install.sh`. Se o Git apontar alterações locais, preserve-as antes de trocar de branch.

O instalador usa sudo para instalar ferramentas, registrar o pacote e aplicar o acesso USB. Confira as confirmações do pacman. O makepkg monta o pacote em uma pasta temporária e solicita as dependências, incluindo PySide6, Pillow, pySerial e FFmpeg. A instalação é do sistema, com preferências separadas para cada usuário.

Abra **Noru LCD Studio** pelo menu de aplicativos. Não é preciso ativar uma venv ou manter um terminal aberto. O programa usa os arquivos em `/usr/lib/noru-lcd-studio`. Preserve a pasta antiga se ela contiver mídias que você usa.

### Acesso ao painel e preferências

A regra instalada em `/usr/lib/udev/rules.d/70-noru-lcd.rules` usa uaccess para o usuário da sessão local ativa e o USB 33c3:7792. O instalador preserva a regra anterior em `/etc/udev/rules.d/`, que tem prioridade. Você pode instalar sem a tela conectada. Se o acesso não for imediato, reinicie a sessão ou o computador. Libere o dispositivo no VirtualBox.

O instalador mantém a mídia e as preferências do usuário atual. Se a inicialização automática já estava habilitada, ele passa a apontá-la para o aplicativo instalado. Para outros usuários, reative a opção na interface instalada se necessário.

### Atualizar ou remover

Feche o aplicativo antes de atualizar. Rode `noru-lcd-studio-update` como usuário comum. Ele consulta a branch [stable](https://github.com/NoruDaiki/noru-lcd-studio/tree/stable) no GitHub, compara a revisão, mostra o commit e pede confirmação antes de executar o novo instalador. A atualização é manual.

Para remover, execute `noru-lcd-studio-uninstall`. O comando utiliza `pacman -R` e remove a inicialização automática do usuário atual quando ela aponta para o aplicativo instalado. Suas mídias, configurações, dependências e regras USB anteriores em `/etc` permanecem. A regra fornecida pelo pacote sai com ele.

## Interface gráfica

A partir da v0.5.1, abrir novamente pelo menu solicita a exibição da janela existente na mesma sessão. A inicialização automática duplicada é ignorada. A primeira atualização exige fechar as janelas antigas, inclusive na bandeja. O terminal e outros aplicativos ainda precisam liberar a porta antes de iniciar outra reprodução.

1. Clique em **Consultar tela** para conferir o modelo, o firmware e a resolução.
2. Use **Abrir mídia** para ver o primeiro quadro localmente. A prévia funciona mesmo sem o painel e assume 1024 × 600 até a consulta.
3. Escolha a **Rotação** e confira a prévia. Ajuste a taxa de 1 a 30 FPS e clique em **Reproduzir**. A prévia acompanha os quadros enviados ao LCD.
4. **Pausar** mantém o último quadro no painel a 1 FPS. **Retomar** continua do ponto de pausa. **Parar** libera a porta e permite trocar de arquivo. O painel testado fica preto alguns segundos depois.
5. Minimize a janela ou clique em **Ocultar na bandeja** para continuar transmitindo. O menu do ícone permite mostrar a janela, pausar, retomar, parar e sair. Sem bandeja compatível, use a minimização normal. O botão de fechar encerra o aplicativo.

### Rotação da mídia

Use as setas curvas ao lado do ângulo para girar a mídia 90° por clique à esquerda ou à direita. O valor central mostra o ângulo atual. Escolha **0°** para a orientação original, **90°** para girar à direita, **180°** para virar de cabeça para baixo ou **270°** para girar à esquerda. Se estiver reproduzindo ou em pausa, clique em **Parar**, ajuste o ângulo e clique em **Reproduzir**.

A rotação é aplicada antes do redimensionamento, sem modificar o arquivo. A proporção é preservada, com bordas pretas quando necessário. O ângulo da interface fica salvo para as próximas mídias e para a reprodução automática. No terminal, use `--rotate 90` após o caminho do arquivo. O padrão da linha de comando é 0°.

### Mídia e login

A interface salva o caminho local da mídia e os FPS em QSettings (normalmente em `~/.config/Noru/LCDStudio.conf`). Ao abrir manualmente, ela mostra uma prévia. Imagens PNG e JPEG estáticas são codificadas uma vez e reutilizadas durante a transmissão.

Para iniciar a reprodução no login gráfico, escolha uma mídia e marque **Reproduzir ao entrar no sistema**. A opção vem desativada. No próximo login, a mídia começa do início, na bandeja se disponível. Se o arquivo não existir ou a tela estiver inacessível, a janela mostra o problema.

Desmarque a opção para remover a entrada XDG `~/.config/autostart/noru-lcd-studio.desktop`. Se mover o projeto ou a venv, desmarque e marque novamente na nova instalação. O aplicativo usa XDG_CONFIG_HOME quando definido. A opção de login continua ativa mesmo depois de clicar em **Parar**.

Feche o reprodutor de terminal antes de acessar a tela pela interface.

## Primeiro uso pelo terminal

Libere o USB no VirtualBox se a máquina virtual estiver usando a tela. Conecte apenas um painel compatível por vez.

```sh
noru-lcd info
noru-lcd test
```

O primeiro comando consulta modelo, resolução e firmware. O segundo envia um quadro com três faixas coloridas e uma seta branca no topo.

## Reprodução

Coloque seus arquivos em [media/](media/) ou use um caminho absoluto. Substitua os nomes de exemplo pelos nomes reais. Execute um comando por vez.

```sh
noru-lcd play "media/meu video.mp4" --fps 15
noru-lcd play media/animacao.gif --fps 10
noru-lcd play media/imagem.png --fps 1
```

A opção `--fps` aceita valores inteiros de 1 a 30 e usa 10 por padrão. Se houver travamentos, reduza a taxa. O conteúdo pessoal de `media/` fica fora do Git.

## Diagnóstico

| Sintoma | O que verificar |
| --- | --- |
| Tela ausente ou duplicada | Confira o USB 33c3:7792 com `lsusb`. Confira também a captura pela VM. |
| Permission denied | Confira a porta indicada pelo programa com `ls -l /dev/ttyACM0`, ajustando o número. Consulte seus grupos com `id -nG`. |
| Arquivo ausente | Confira a pasta com `ls -lh media/`. Use aspas em caminhos com espaços. |
| Porta ocupada ou erro 11 | Abra o Noru pela bandeja e clique em **Parar**. **Pausar** mantém a porta em uso. Confira também o reprodutor de terminal. Para identificar quem usa a porta, rode `fuser -v /dev/ttyACM0` com o caminho indicado pelo aplicativo. |
| Sem resposta | Confira se o VirtualBox liberou a tela e tente novamente. |

No aplicativo instalado, use `noru-lcd info` sem sudo. O script `udev/install.sh` é uma alternativa para quem usa apenas a versão em desenvolvimento.

## Desenvolvimento

Para executar a partir do repositório sem instalar o pacote, use Python com venv, pip e FFmpeg. O comando `bash tests/package.sh` opcional valida a montagem em uma pasta temporária com desktop-file-utils e udevadm.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-gui.txt
.venv/bin/python studio.py
```

- [noru_lcd.py](noru_lcd.py) é a entrada da CLI. Confira a versão com `noru-lcd --version`.
- [device](controller/device.py) seleciona o painel e abre a porta serial.
- [protocol](controller/protocol.py) consulta o painel e monta os pacotes.
- [media](controller/media.py) gera os quadros JPEG com FFmpeg e Pillow.
- [player](controller/player.py) valida o firmware e controla a transmissão.
- [main.py](main.py) usa [controller/device.py](controller/device.py) para o diagnóstico USB inicial.
- [tests/](tests/) verifica o protocolo com uma porta simulada, sem exigir o painel.
- [docs/images/](docs/images/) recebe capturas para a documentação.

```sh
.venv/bin/python -m unittest discover -s tests -v
```

## Referências e créditos

A implementação em Python usa a [documentação do protocolo HONGTAI de dinoyoshi](https://github.com/dinoyoshi/serial-lcd-panel-client/blob/main/docs/PROTOCOL.md). O [ProFlow Display v4 de sonosonoxt](https://github.com/sonosonoxt/proflow-display-v4) também serviu de referência para o suporte a Linux.

[Histórico de versões](CHANGELOG.md) · [Licença MIT](LICENSE)
