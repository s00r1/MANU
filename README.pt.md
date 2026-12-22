[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · Um olhar, uma voz, três botões](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-PT-v1.0.4.pdf"><b>Baixar o manual · PDF A4</b></a>　·　
  <a href="#installation">Instalação</a>　·　
  <a href="#voix">Voz e velocidade</a>　·　
  <a href="#aide">Solução de problemas</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="Versão 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="Processador Allwinner H3" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Testes Python" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · Nome do assistente, perfis de voz e YouTube

[**Baixar o manual do usuário (PDF)**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-PT-v1.0.4.pdf) · [Ler online](docs/guides/MANU-Guide-PT-v1.0.4.pdf) · [Baixar MANU (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [Todos os manuais (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [Versão 1.0.4](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

Em **K1 → Conversation**, você pode mudar o nome do MANU, definir instruções comuns que têm prioridade e ver quem o MANU reconheceu no último pedido. Para ouvir uma música no YouTube, diga o título e o nome do artista.

**“Wesh Manu, amanhã às oito me diga como vai estar o tempo em Nantes e depois ligue o rádio.”**

MANU é um assistente de voz francófono para o **NanoPi NEO v1 H3**. O NanoHat OLED dá a ele olhos expressivos. Um ponto pulsa enquanto ele escuta, as sobrancelhas se levantam quando pensa e uma onda acompanha a voz. Depois da configuração, o celular pode ficar no bolso.

O Vosk reconhece a frase de ativação e os comandos locais na própria placa. A conversa online e a síntese de voz usam o Gemini Live e exigem internet e uma chave compatível.

> **Já configurou o MANU?** Comece pelos [três botões](#boutons). Vai dar o MANU de presente? Imprima o [guia de bolso](docs/guides/MANU-Guide-PT-v1.0.4.pdf) em A4 vertical, só na frente, em escala de 100%. Dobre cada folha nas duas linhas pontilhadas sem cortar. O quadro 16 traz o código QR e o endereço completo do repositório. Abra cada folha e leia os 16 quadros da esquerda para a direita.

<a id="boutons"></a>
## Os três botões

| Botão | Uso diário | Durante a reprodução de rádio ou do YouTube |
|:---:|---|---|
| **K1** | Encerra a conversa e abre as configurações | Volume −10 pontos |
| **K2** | Fecha as configurações, reconecta ao Wi-Fi e começa a escutar | Volume +10 pontos |
| **K3** | Inicia uma conversa em espera ou interrompe a conversa ou o alarme em andamento | Interrompe a reprodução |

**Para falar**, diga “Wesh Manu” ou pressione K3. Espere aparecer o ponto de escuta. Basta uma pausa natural. Se necessário, termine com “réponds”. Para parar, diga **“Stop Manu”** ou **“Manu stop”**. Uma frase personalizada em K1 substitui as duas. O MANU espera cerca de um segundo após uma resposta curta e até 2,2 segundos se a frase ficar incompleta. Audio direct usa a [detecção de fim de fala do Gemini](https://aistudio.google.com/docs/live-api/capabilities). Em caso de ruído ou eco, K3 atua diretamente no aparelho.

> Para uma leitura completa, peça “Leia o texto inteiro até a última palavra”. Deixe o MANU terminar ou interrompa com K3. O comando opcional “réponds” vai no fim da sua pergunta. Se a conexão cair, indique o último trecho que ouviu para retomar.

### Experimente estas frases

| Tema | Peça ao MANU… |
|---|---|
| Conversa | “Explique as marés como se eu tivesse dez anos.” |
| Memória pessoal | “Lembre que minha rádio favorita é a FIP.” |
| Temporizador | “Marque oito minutos.” |
| Lembrete com data | “Em 20 de dezembro de 2027, às 11h25, me lembre de retomar o dossiê das visitas.” |
| Despertador | “Me acorde amanhã às sete.” Depois, “Mais cinco minutos.” |
| Pesquisa | “Procure as últimas notícias do FC Nantes. Quando os artigos foram publicados?” |
| Tempo | “Vai chover em Marselha no domingo de manhã?” |
| Rádios do mundo | “Coloque uma rádio de rap francês” ou “Procure jazz no Japão.” |
| Voz | “Fale mais baixo.” “Fale inglês.” “Ative o modo franco-árabe.” |
| Olhos | “Dê uma piscadinha.” |

Com o rádio ligado, diga “Wesh Manu”, espere o volume baixar e dê o comando em até sete segundos. “Baisse le son” reduz o volume da fonte ativa. “Baisse ta voix” reduz o das respostas. Se a transmissão falhar, experimente uma estação sugerida ou outro gênero.

**Para ouvir uma música específica no YouTube**, diga em francês “Fais-moi écouter Papaoutai de Stromae sur YouTube”. O MANU toca uma única música e volta ao modo de espera. K1 diminui o volume da música, K2 aumenta e K3 interrompe a reprodução. Se o reconhecimento de voz local em francês não entender bem o título, experimente o modo **Audio direct** do Gemini.

Se você já instalou o MANU, atualize o código e execute `sudo bash install.sh` novamente para instalar `yt-dlp` e `mpv`. A reprodução requer conexão com a internet. O MANU envia os termos de pesquisa ao YouTube sem fazer login em uma conta pessoal. Ele reproduz o áudio de vídeos públicos por streaming sem guardar uma cópia da música. Alguns vídeos não estão disponíveis.

<a id="installation"></a>
## Instalação em uma placa nova

### 1 · Separe o equipamento

| Componente | Configuração prevista |
|---|---|
| Placa | FriendlyELEC NanoPi NEO de primeira geração, Allwinner H3, ARM de 32 bits |
| Sistema | Armbian Debian 13 Trixie Minimal, arquitetura `armv7l` |
| Tela | NanoHat OLED com SSD1306 no I²C0 e botões K1, K2 e K3 |
| Áudio | Microfone USB e caixa de som amplificada na saída de 3,5 mm ou dispositivos ALSA compatíveis |
| Rede | Ethernet para instalar e adaptador Wi-Fi Linux com modo de ponto de acesso `nl80211` |
| Outros | Fonte estável, microSD de pelo menos 16 GB e celular com navegador |

Baixe a imagem do [NanoPi NEO H3](https://armbian.com/boards/nanopineo) e siga o [guia inicial do Armbian](https://docs.armbian.com/User-Guide_Getting-Started/). Encaixe o NanoHat com a alimentação desligada. Conecte Ethernet, microfone e adaptador e ligue a placa. Conclua a configuração do Armbian pelo console ou SSH.

### 2 · Instale o software

Verifique se `uname -m` retorna `armv7l` e `cat /etc/os-release` mostra Debian 13. O script também verifica o modelo da placa e pode reiniciar o NanoPi para ativar o I²C e o codec analógico.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

O script instala as dependências, cria o ambiente Python em `/opt/manu/venv`, baixa os modelos Vosk e ativa [manu.service](manu.service). Após a inicialização, confira com `systemctl is-active manu`.

### 3 · Conecte pelo celular

1. Antes de ficar offline, obtenha uma [chave Gemini no Google AI Studio](https://aistudio.google.com/apikey). Confira as cotas e os termos do modelo Live para sua conta.
2. Se o rádio ou uma música do YouTube estiver tocando, interrompa a reprodução com K3. Pressione **K1**. Quando o portal estiver pronto, um código QR substituirá os olhos. Escaneie com o celular, confirme **MANU-SETUP** e mantenha a conexão mesmo sem internet. Também é possível escolher a rede nas configurações de Wi-Fi. Se a rede demorar a aparecer, atualize a lista de Wi-Fi. Pressione K1 de novo para reiniciar MANU-SETUP em outro canal.
3. O NanoPi gera os dois códigos offline. Se aparecer uma lista de redes, escolha **MANU-SETUP**. Após conectar, abra a notificação do portal ou escaneie o segundo código QR. Outra opção é digitar **[http://192.168.77.1](http://192.168.77.1)** no navegador.
4. Informe os dados do Wi-Fi. Abra **Conversation**, insira a chave e selecione **Enregistrer les réglages**.
5. Pressione **K2**. O código QR desaparece, os olhos voltam e o MANU se conecta ao Wi-Fi. Experimente “Quelle heure est-il ?”.

> [!WARNING]
> Por padrão, o portal local fica aberto sem senha ou código. Qualquer pessoa ao alcance pode ler o histórico e mudar configurações. Use em um ambiente privado e feche com K2 ao terminar. Nunca publique chaves, backups ou arquivos de configuração.

<a id="voix"></a>
## Uma voz no seu ritmo

Em **K1 → Voix et volume**, escolha primeiro o estilo de linguagem e o personagem. **Vitesse de parole** acompanha a escolha. Ajuste de **70 a 140%** em passos de um ponto percentual. Salve antes de trocar de combinação.

| Registro em francês | Entonação | Personagem | Velocidade sugerida¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ Com intensidade “Très marqué”, tom “Grave” e ritmo “Variable et naturel”. Idioma, registro, intensidade, tom, ritmo, entonação e personagem formam uma combinação. Ajuste a primeira para 95% e as outras duas manterão suas velocidades. Repita as sete escolhas para recuperar os 95%.

**100%** mantém a duração original. [O mecanismo de áudio](manu/tempo.py) usa libsonic para alterar a duração preservando o tom. Processa respostas, anúncios e saudações. Rádio e toques de alarme mantêm a velocidade. As pausas e a dicção do Gemini variam entre respostas.

### Mudar de idioma por voz

> **Você** · Fale árabe.<br>
> **Você** · Agora fale árabe marroquino.<br>
> **Você** · Como você está hoje?<br>
> **Você** · Volte ao francês.

A mudança vale durante a conversa atual. Defina o idioma inicial em **Langue de réponse** em K1. É possível pedir uma variante fora do menu, mas o vocabulário e a precisão regional variam. “Traduza esta palavra para o inglês” pede uma única tradução. **Franco-arabe** mantém o francês como base.

- **Perguntas em francês** · Mantenha Profils vocaux. O MANU transcreve o francês e pode responder no idioma escolhido.
- **Falar também em outro idioma** · Em Conversation escolha Audio direct, salve e pressione K2. O áudio do microfone vai para o Gemini e a identificação local de quem fala fica suspensa durante a conversa.

### Configurações avançadas

- **Personnalité** · 24 registros, 22 entonações e 23 personagens. Ajuste humor, sarcasmo, cordialidade, energia, curiosidade, iniciativa, empatia, formalidade e descontração.
- **Personnes** · Digite um nome em **K1 → Conversation → Nouvelle personne**, salve e pressione **K2**. A pessoa dá o consentimento por voz e repete as três frases em francês que o MANU propõe. **Profils vocaux** transcreve cada pedido em francês no aparelho e envia o texto ao Gemini. Em caso de dúvida, usa o modo convidado. As memórias privadas ficam separadas da conversa em grupo. Diz em francês «Crée-moi un profil» ou «Apprends ma voix». O MANU verifica primeiro se reconhece a tua voz. Se o teu nome já existir, seleciona-o em **Profils** e marca **Enregistrer la voix au prochain K2**. Guarda e prime **K2** para voltar a registar a tua voz sem duplicar o perfil.
- **Conversation** · Em **Nom de l’assistant**, troque Manu por **Léo** e salve. Confira as frases de ativação e de parada exibidas e pressione K2. Por padrão, diga “Wesh Léo” ou “Léo” para ativar o assistente e “Stop Léo” ou “Léo stop” para interrompê-lo. As frases personalizadas substituem as variantes correspondentes. As orientações em **Instructions personnalisées pour tous** têm prioridade sobre a personalidade e as instruções individuais.
- **Audio et matériel** · Teste microfone e caixa de som. Ajuste ganho, limiar de ruído e volumes. A saída de áudio exige caixa amplificada. O cabo USB pode servir apenas para alimentação.
- **Visage** · Visualize os olhos e ajuste formato, expressão, piscadas e brilho.
- **Musique** · Configure estações e arquivos locais. A busca por nome, idioma, gênero e país depende do Radio Browser e das transmissões disponíveis.
- **Heure et réveils** · Confira fuso horário, hora, data, repetições e ações. Combine até 12 etapas com avisos, previsão do tempo, notícias, música, pausas e parada. Revise cada agendamento após a confirmação.
- **Diagnostic** · Confira dispositivos, rede, armazenamento e estado do serviço. Chaves de reserva podem assumir em caso de erro. As cotas compartilhadas continuam valendo.

## O que funciona localmente

| No NanoPi | Com internet |
|---|---|
| Olhos OLED, botões e portal K1 | Conversa e voz do Gemini Live |
| Detecção de ativação e comandos locais | Busca, notícias e previsão do tempo |
| Relógio, disparo e toques de alarme | Avisos gerados no momento do disparo |
| Reprodução de arquivos da placa | Busca e reprodução de estações de rádio e músicas do YouTube |

As buscas públicas integradas dispensam chaves adicionais. Os provedores recebem os termos de pesquisa relevantes. Cobertura, atualização e disponibilidade variam. Peça as fontes e confira informações importantes. Use outro alarme para compromissos críticos.

<a id="aide"></a>
## Solução de problemas

| Sintoma | Primeira verificação |
|---|---|
| Portal indisponível | Interrompa a reprodução com K3, pressione K1, conecte-se à rede MANU-SETUP e abra o endereço HTTP do quadro 02. |
| Não responde à ativação | Tente K3, teste o microfone USB e confira a frase de ativação e o ganho. |
| Voz não reconhecida | No modo **Profils vocaux**, diga uma frase completa depois de ativar o MANU. Volte a **K1 → Conversation** para ver o resultado da última verificação. Se continuar no modo convidado, tente de novo a sós em um lugar silencioso ou selecione **Voir ou réapprendre les voix**. |
| Música indisponível no YouTube | Confira a conexão com a internet, informe o título e o artista ou tente outra versão da música. |
| Resposta interrompida | Afaste o microfone da caixa de som. Reduza o ganho se houver interrupções por eco. |
| Primeira palavra cortada | Confira o modo de espera da caixa de som. O MANU insere cerca de 908 ms de silêncio ao abrir a saída de áudio. |
| Velocidade inesperada | Confira o perfil ativo e as sete escolhas. Execute `dpkg -s libsonic0` na placa. |
| Tela preta | Verifique o serviço e desligue a alimentação antes de conferir a montagem. Teste o barramento com `i2cdetect -y 0`. |
| Sem conversa online | Confira Wi-Fi, data do sistema, chave e disponibilidade do modelo Live. |

<details>
<summary><b>Comandos de diagnóstico na placa</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

Revise os registros e oculte dados privados antes de compartilhar. O serviço reinicia automaticamente após falhas. [A verificação de inicialização](scripts/bootcheck.py) valida a cópia instalada antes da execução.

</details>

## Atualizar e contribuir

Com Ethernet disponível, execute `git pull --ff-only` e depois `sudo bash install.sh` na pasta clonada na placa. Se `settings.json` existir, o script salva as configurações em `/var/backups/manu`. Modelos e músicas ficam de fora. Guarde uma cópia privada das suas mídias.

| Caminho | Função |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | Inicialização, botões e reconhecimento local |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | Conversa, interrupções e transmissão de áudio |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | Instruções de voz, estilos e herança de preferências |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | Portal móvel e configurações avançadas |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | Busca e mídia |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | Agendamento e sequências de ações |
| `/var/lib/manu` | Dados privados, modelos e músicas |

Para testar no Linux, instale `libsonic0` e execute estas verificações na raiz do repositório.

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

[A suíte de testes](.github/workflows/tests.yml) verifica, entre outros aspectos, a memória de velocidade, a duração e o tom dos sinais processados. Teste também microfone, saída de áudio e tela no aparelho.

---

**MANU** · Projeto de [s00r1](https://github.com/s00r1) · [Licença MIT](LICENSE) · [Histórico de alterações](CHANGELOG.md)

A licença do repositório cobre o código e a documentação do projeto. Dependências, modelos baixados, serviços externos e transmissões de rádio seguem seus próprios termos.
