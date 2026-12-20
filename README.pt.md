[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

# MANU 1.0.1 · Manual do utilizador

O MANU é um assistente de voz com olhos animados para NanoPi NEO v1 H3 e NanoHat OLED. O Vosk reconhece comandos locais em francês. As conversas online usam o Gemini Live.

[**Transferir · PDF**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-PT-v1.0.1.pdf)　·　[ZIP](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-v1.0.1.zip)　·　[GitHub Releases](https://github.com/s00r1/MANU/releases/tag/v1.0.1)

Imprima quatro folhas A4 na vertical, só de um lado, a 100%. Dobre cada folha pelas duas linhas pontilhadas.

## Instalar ou atualizar

Use Armbian Debian 13 Minimal (armv7l), Ethernet e um cartão microSD de pelo menos 16 GB. Execute os comandos na placa. A instalação pode reiniciá-la.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Antes de atualizar, faça uma cópia dos dados e da música. Execute git pull --ff-only na pasta do projeto e repita o último comando. Verifique o serviço e o áudio. Não publique registos privados.

```bash
systemctl is-active manu
systemctl is-enabled manu
arecord -l
aplay -l
sudo journalctl -u manu -b -n 50 --no-pager
```

## 01 · Primeiros passos

1. Com a placa desligada, monte o NanoHat. Ligue o microfone USB e o adaptador Wi-Fi com modo de ponto de acesso. Ligue uma coluna amplificada à saída de áudio.
2. Ligue a alimentação e espere pelos olhos. Na primeira vez, siga o painel 02. Depois basta aguardar a ligação Wi-Fi.
3. Diga «Wesh Manu» ou prima K3. Espere pelo ponto de escuta, faça a pergunta e dê uma pausa.

## 02 · Configurar o Wi-Fi

1. Obtenha uma chave Gemini compatível em aistudio.google.com/apikey. Desligue a rádio e prima K1.
2. Leia o código QR do ecrã ou escolha MANU-SETUP. Aceite a ligação sem Internet. Se a página não abrir, leia o novo QR ou visite http://192.168.77.1.
3. Introduza o nome e a palavra-passe da rede. Adicione a chave em Conversation. Guarde e prima K2. Os olhos voltam enquanto o Wi-Fi se liga.

## 03 · Os três botões

1. K1 abre as definições. Com a rádio ligada, reduz o volume em dez pontos.
2. K2 fecha as definições e ativa a escuta. Com a rádio ligada, aumenta o volume em dez pontos.
3. K3 inicia uma conversa em repouso ou interrompe a fala, o processamento, a rádio ou o alarme. Saia das definições com K2.

## 04 · Entender o olhar

1. O ponto a piscar indica que o MANU está a ouvir. Faça uma pausa no fim ou diga «réponds» para pedir a resposta de imediato.
2. As sobrancelhas indicam que está a pensar. As barras acompanham a voz. Se não o ouvir, use K3.
3. «Stop Manu» ou «Manu stop» termina a conversa. Uma frase de paragem personalizada em Conversation substitui ambas.

## 05 · Escolher a voz

1. Em K1 → Voix et volume escolha a voz Gemini e o idioma da resposta. Leia o exemplo de estilo.
2. Banlieue / verlan usa calão francês. Franco-arabe mistura francês e expressões árabes. Ajuste intensidade, personalidade e entoação.
3. Em Rythme et façon de parler escolha altura, ritmo e extensão das respostas. Nas opções avançadas regule humor e sarcasmo. Guarde e prima K2.

## 06 · Velocidade da fala

1. Idioma, registo, intensidade, personalidade, entoação, altura e ritmo definem a velocidade sugerida.
2. Ajuste Vitesse de parole entre 70 e 140%. A 100% mantém a velocidade original. Experimente 90% para explicações.
3. Guarde antes de mudar de estilo. Cada combinação memoriza o seu valor. O perfil individual tem prioridade. A velocidade da rádio mantém-se.

## 07 · Perfis de voz

1. Em Conversation escolha Profils vocaux. Com o consentimento da pessoa, inicie a aprendizagem em Personnes e siga as instruções num local calmo.
2. Em caso de dúvida, o MANU pode usar o perfil de convidado. Desligue a música, fale sozinho e repita o treino se necessário.
3. Personalize a voz e as preferências. Faça a gestão do histórico e das memórias nas opções avançadas. Em grupo, falem à vez.

## 08 · Som e ecrã

1. Em Audio et matériel selecione o microfone USB e a saída de áudio. Comece com volume baixo. O teste reproduz uma gravação curta.
2. Afaste a coluna do microfone. Se o MANU se interromper, reduza o ganho. Aumente-o aos poucos se a sua voz estiver baixa.
3. Ajuste os volumes da voz, da rádio e dos alarmes em separado. Em Visage altere a forma dos olhos, o brilho, o piscar e a expressão.

## 09 · Alarmes e lembretes

1. Confirme o fuso horário em Heure et réveils. «Mets un minuteur de huit minutes» inicia uma contagem de oito minutos.
2. Em áudio direto, diga «Lembra-me de rever o processo a 20 de dezembro de 2027 às 11:25». Confirme data, mensagem e repetições.
3. K3 para o alarme. «Encore cinq minutes» adia-o. Mantenha a placa ligada e use um segundo alarme para compromissos importantes.

## 10 · Rádio e música

1. Peça uma estação por nome, género, país ou idioma. Experimente «Mets une radio de jazz au Japon». Em Musique pode gerir favoritos e ficheiros locais.
2. Se a emissão falhar, aceite outra estação. Diga «Wesh Manu», espere que o volume baixe e diga «coupe la radio» ou prima K3.
3. «Baisse ta voix» baixa a voz do MANU. «Baisse le son» baixa o som da fonte ativa. Use K1 e K2 durante a emissão.

## 11 · Pesquisar na Internet

1. Indique local e data. Em áudio direto pergunte «Vai chover no sábado em Nantes?» ou peça notícias da sua equipa.
2. Peça a fonte e a data. Os dados podem estar desatualizados ou incorretos.
3. Experimente «Amanhã às oito diz-me a previsão do tempo e as notícias e depois liga a RTL2». Confirme o horário. A pesquisa é feita à hora marcada.

## 12 · Resolver problemas

1. Sem resposta? Teste K3 e o áudio. Em Diagnostic verifique rede, chave e quota. Se mudou de rede, siga o painel 02.
2. Ecrã preto? Verifique a alimentação. Desligue-a antes de reposicionar o NanoHat. Peça para verificar o serviço e o barramento I²C.
3. A rede MANU-SETUP está aberta por predefinição. Pessoas próximas podem aceder ao histórico e às definições. Feche-a com K2. Evite dados sensíveis.

## 13 · Mudar de idioma

1. Diga «Parle en portugais» ou «Reviens au français». Escolha o idioma inicial em Langue de réponse.
2. Peça português do Brasil com «Passe en portugais du Brésil». A qualidade dos dialetos depende do Gemini.
3. Para uma tradução pontual, peça «Traduz boa noite para italiano». A conversa continua no mesmo idioma.

## 14 · Falar em português

1. Profils vocaux reconhece a pessoa e transcreve o francês na placa. O Gemini recebe texto e pode responder em português.
2. Para falar português, selecione K1 → Conversation → Reconnaissance → Audio direct. Guarde e prima K2. O áudio segue para o Gemini e a identificação local fica suspensa.
3. Os comandos locais continuam em francês. Se a variante não funcionar, tente o idioma padrão. Pode interromper com K3.

## 15 · Criar uma rotina

1. Em Heure et réveils escolha hora, dias, repetição e volume do alarme.
2. Combine até 12 ações, incluindo sinal, mensagem, previsão do tempo, pausa, piada, notícias, pergunta, música e paragem da reprodução.
3. Teste um alarme para daqui a dois minutos. Confirme se é audível. A voz online exige Internet e uma chave válida. K3 para o alarme.

## 16 · Projeto e apoio

1. Após premir K2, leia o código ou escreva o endereço para abrir o projeto e obter atualizações.
2. Ao pedir ajuda, indique a versão e os botões usados. Omita chaves, palavras-passe e conversas privadas.

[https://github.com/s00r1/MANU](https://github.com/s00r1/MANU)

[MIT](LICENSE) · [CHANGELOG](CHANGELOG.md)
