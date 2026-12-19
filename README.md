# Noru LCD Studio

Controle pela interface gráfica ou pelo terminal a tela USB HONGTAI do seu water cooler no Linux. A versão **v0.4.2** reproduz vídeos MP4, GIFs animados e imagens PNG diretamente pelo USB.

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

## Instalação no CachyOS

```sh
sudo pacman -S --needed git python python-pip ffmpeg
git clone -b gui-v0.4.2 https://github.com/NoruDaiki/noru-lcd-studio.git
cd noru-lcd-studio
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Se você já clonou o projeto, execute apenas os dois últimos comandos na raiz do repositório. Os exemplos funcionam no Fish e no Bash sem ativar o ambiente virtual.

## Acesso USB

No CachyOS com systemd-logind, abra um terminal na sessão gráfica local como usuário comum. Libere a tela no VirtualBox e feche outros controladores. Execute uma vez, a partir da raiz do projeto, com a tela conectada.

```sh
.venv/bin/python main.py info
sh udev/install.sh
```

O instalador detecta a porta, verifica a regra e chama `sudo` para instalar o arquivo em `/etc/udev/rules.d/`, recarregar as regras e reprocessar o dispositivo. Ele confere se o usuário tem leitura e escrita na porta. Uma regra diferente com o mesmo nome interrompe a instalação.

A [regra udev](udev/70-noru-lcd.rules) usa `uaccess` para conceder acesso ao usuário da sessão local ativa em portas ttyACM do modelo USB `33c3:7792`. A permissão acompanha as reconexões. A regra não cobre sessões remotas sem sessão local ativa. Veja a [ArchWiki](https://wiki.archlinux.org/title/Udev#Allowing_regular_users_to_use_devices).

Para remover a regra, execute `sudo rm /etc/udev/rules.d/70-noru-lcd.rules`, depois `sudo udevadm control --reload-rules` e reinicie o computador.

## Interface gráfica opcional

Com o ambiente virtual criado, execute na raiz desta versão do projeto.

```sh
.venv/bin/python -m pip install -r requirements-gui.txt
.venv/bin/python studio.py
```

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

A interface usa PySide6 Essentials. Para usar somente a linha de comando, mantenha a instalação básica. Feche o reprodutor de terminal antes de acessar a tela pela interface.

## Primeiro uso pelo terminal

Libere o USB no VirtualBox se a máquina virtual estiver usando a tela. Conecte apenas um painel compatível por vez.

```sh
.venv/bin/python noru_lcd.py info
.venv/bin/python noru_lcd.py test
```

O primeiro comando consulta modelo, resolução e firmware. O segundo envia um quadro com três faixas coloridas e uma seta branca no topo.

## Reprodução

Coloque seus arquivos em [media/](media/) ou use um caminho absoluto. Substitua os nomes de exemplo pelos nomes reais. Execute um comando por vez.

```sh
.venv/bin/python noru_lcd.py play "media/meu video.mp4" --fps 15
.venv/bin/python noru_lcd.py play media/animacao.gif --fps 10
.venv/bin/python noru_lcd.py play media/imagem.png --fps 1
```

A opção `--fps` aceita valores inteiros de 1 a 30 e usa 10 por padrão. Se houver travamentos, reduza a taxa. O conteúdo pessoal de `media/` fica fora do Git.

## Diagnóstico

| Sintoma | O que verificar |
| --- | --- |
| Tela ausente ou duplicada | Rode `.venv/bin/python main.py info` para identificar o primeiro dispositivo USB sem abrir a porta. Confira também a captura pela VM. |
| Permission denied | Confira a porta indicada pelo programa com `ls -l /dev/ttyACM0`, ajustando o número. Consulte seus grupos com `id -nG`. |
| Arquivo ausente | Confira a pasta com `ls -lh media/`. Use aspas em caminhos com espaços. |
| Sem resposta ou porta ocupada | Encerre outros programas que acessam o painel e tente novamente. |

Se o acesso falhar, execute `sh udev/install.sh` na sessão gráfica local e confira a saída. Se necessário, reinicie o computador e repita o comando `info` sem sudo.

## Desenvolvimento

- [noru_lcd.py](noru_lcd.py) é a entrada da CLI. Confira a versão com `.venv/bin/python noru_lcd.py --version`.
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
