[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · 눈빛 하나, 목소리 하나, 버튼 세 개](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-KO-v1.0.4.pdf"><b>사용 설명서 다운로드 · A4 PDF</b></a>　·　
  <a href="#installation">설치</a>　·　
  <a href="#voix">목소리와 말하기 속도</a>　·　
  <a href="#aide">문제 해결</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="버전 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="Allwinner H3 프로세서" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Python 테스트" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · 비서 이름, 음성 프로필 및 YouTube

[**사용 설명서 다운로드(PDF)**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-KO-v1.0.4.pdf) · [온라인에서 읽기](docs/guides/MANU-Guide-KO-v1.0.4.pdf) · [MANU 다운로드(ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [모든 설명서(ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [1.0.4 릴리스](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

**K1 → Conversation**에서 MANU의 이름을 바꾸고 우선 적용할 공통 지침을 설정할 수 있습니다. 마지막 요청에서 누구의 목소리로 인식했는지도 확인할 수 있습니다. YouTube에서 음악을 들으려면 곡명과 가수 이름을 말하세요.

**“Wesh Manu, 내일 아침 여덟 시에 낭트 날씨를 알려 주고 라디오를 켜 줘.”**

MANU는 **NanoPi NEO v1 H3**에서 동작하는 프랑스어 음성 비서입니다. NanoHat OLED에 표정이 풍부한 두 눈이 나타납니다. 들을 때는 작은 점이 깜박이고, 생각할 때는 눈썹이 올라가며, 말할 때는 목소리에 맞춰 파형이 움직입니다. 설정을 마치면 휴대폰은 주머니에 넣어 두세요.

Vosk가 기기에서 호출 문구와 로컬 명령을 인식합니다. 온라인 대화와 음성 합성에는 Gemini Live를 사용하며 인터넷과 호환되는 API 키가 필요합니다.

> **설정을 마쳤나요?** [버튼 세 개](#boutons)부터 살펴보세요. MANU를 선물한다면 [휴대용 설명서](docs/guides/MANU-Guide-KO-v1.0.4.pdf)를 A4 세로 방향으로 100% 크기에 맞춰 단면 인쇄하세요. 자르지 말고 각 장의 점선 두 곳을 따라 접으세요. 16번 칸에는 저장소 QR 코드와 전체 주소가 있습니다. 각 장을 펼쳐 16개 칸을 왼쪽에서 오른쪽으로 읽으세요.

<a id="boutons"></a>
## 버튼 세 개

| 버튼 | 평상시 | 라디오 또는 YouTube 재생 중 |
|:---:|---|---|
| **K1** | 대화를 끝내고 설정 열기 | 음량 10단계 낮추기 |
| **K2** | 설정을 닫고 Wi-Fi에 다시 연결해 듣기 시작 | 음량 10단계 높이기 |
| **K3** | 대기 중에는 대화 시작, 대화나 알람이 진행 중이면 중지 | 재생 중지 |

**말을 걸려면** “Wesh Manu”라고 하거나 K3을 누르세요. 듣기 표시가 나타나면 말하세요. 자연스럽게 잠시 쉬면 됩니다. 필요하면 마지막에 “réponds”라고 하세요. 멈추려면 **“Stop Manu”** 또는 **“Manu stop”**이라고 하세요. K1에서 중지 문구를 지정하면 두 표현을 모두 대체합니다. MANU는 짧은 답변 뒤에는 약 1초, 문장이 끝나지 않았을 때는 최대 2.2초 기다립니다. Audio direct는 [Gemini의 발화 종료 감지](https://aistudio.google.com/docs/live-api/capabilities)를 사용합니다. 소음이나 울림이 있으면 K3으로 기기를 직접 제어하세요.

> 끝까지 들으려면 “마지막 단어까지 글 전체를 읽어 줘”라고 하세요. MANU가 끝낼 때까지 기다리거나 K3으로 중지하세요. “réponds”는 질문 끝에 선택적으로 붙이는 사용자 명령입니다. 연결이 끊기면 마지막으로 들은 부분을 알려 주고 이어서 읽어 달라고 하세요.

### 이렇게 말해 보세요

| 주제 | MANU에게 할 말 |
|---|---|
| 대화 | “내가 열 살이라고 생각하고 밀물과 썰물을 설명해 줘.” |
| 개인 기억 | “내가 가장 좋아하는 방송국은 FIP라고 기억해 줘.” |
| 타이머 | “8분 타이머를 맞춰 줘.” |
| 날짜 지정 알림 | “2027년 12월 20일 11시 25분에 방문 기록 서류를 다시 확인하라고 알려 줘.” |
| 알람 | “내일 아침 일곱 시에 깨워 줘.” 이어서 “5분만 더.” |
| 검색 | “FC 낭트의 최신 소식을 찾아 줘. 기사들은 언제 나왔어?” |
| 날씨 | “일요일 아침 마르세유에 비가 올까?” |
| 세계 라디오 | “프랑스어 랩 방송을 틀어 줘” 또는 “일본 재즈 방송을 찾아 줘.” |
| 목소리 | “조금 작게 말해 줘.” “영어로 말해 줘.” “프랑스어와 아랍어를 섞어 말해 줘.” |
| 눈 | “윙크해 줘.” |

라디오 재생 중 “Wesh Manu”라고 말하고 음량이 낮아지면 7초 안에 명령하세요. “Baisse le son”은 현재 재생 중인 소리의 음량을, “Baisse ta voix”는 MANU의 답변 음량을 낮춥니다. 재생이 안 되면 추천 방송국이나 다른 장르를 선택하세요.

**YouTube에서 특정 곡을 들으려면** 프랑스어로 “Fais-moi écouter Papaoutai de Stromae sur YouTube”라고 말하세요. MANU는 한 곡만 재생한 뒤 대기 모드로 돌아갑니다. K1은 음악 음량을 낮추고 K2는 높이며 K3는 재생을 멈춥니다. 기기의 프랑스어 음성 인식 기능이 곡명을 잘못 알아들으면 Gemini의 **Audio direct** 모드를 사용해 보세요.

MANU가 이미 설치되어 있다면 소스 코드를 업데이트한 다음 `sudo bash install.sh` 명령을 다시 실행해 `yt-dlp` 및 `mpv`를 설치하세요. 재생하려면 인터넷 연결이 필요합니다. MANU는 개인 계정에 로그인하지 않고 YouTube에 검색어를 전송합니다. 공개 동영상의 오디오를 스트리밍하며 음악 파일을 따로 보관하지 않습니다. 일부 동영상은 재생할 수 없습니다.

<a id="installation"></a>
## 새 보드에 설치하기

### 1 · 하드웨어 준비

| 구성 요소 | 권장 사양 |
|---|---|
| 보드 | 1세대 FriendlyELEC NanoPi NEO, Allwinner H3, 32비트 ARM |
| 시스템 | Armbian Debian 13 Trixie Minimal, `armv7l` 아키텍처 |
| 화면 | I²C0에 연결된 SSD1306과 K1, K2, K3 버튼이 있는 NanoHat OLED |
| 오디오 | USB 마이크와 3.5mm 잭에 연결하는 앰프 내장 스피커 또는 ALSA 호환 장치 |
| 네트워크 | 설치용 이더넷과 `nl80211` 액세스 포인트 모드를 지원하는 Linux Wi-Fi 어댑터 |
| 기타 | 안정적인 전원 공급 장치, 16GB 이상 microSD 카드, 브라우저가 있는 휴대폰 |

[NanoPi NEO H3](https://armbian.com/boards/nanopineo) 이미지를 다운로드하고 [Armbian 시작 안내서](https://docs.armbian.com/User-Guide_Getting-Started/)를 따르세요. 전원을 분리한 상태에서 NanoHat을 장착하세요. 이더넷, 마이크, 어댑터를 연결한 뒤 전원을 켜세요. 콘솔 또는 SSH에서 Armbian 설정을 마치세요.

### 2 · 소프트웨어 설치

`uname -m` 결과가 `armv7l`이고 `cat /etc/os-release`에 Debian 13이 표시되는지 확인하세요. 스크립트가 보드 모델도 확인합니다. I²C와 아날로그 코덱을 활성화하려고 NanoPi를 재부팅할 수 있습니다.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

스크립트가 의존 패키지를 설치하고 `/opt/manu/venv`에 Python 환경을 만든 뒤 Vosk 모델을 내려받고 [manu.service](manu.service)를 활성화합니다. 부팅 후 `systemctl is-active manu`로 확인하세요.

### 3 · 휴대폰으로 연결

1. 인터넷을 끊기 전에 [Google AI Studio에서 Gemini 키를 발급](https://aistudio.google.com/apikey)받으세요. 계정에 적용되는 Live 모델의 할당량과 약관을 확인하세요.
2. 라디오나 YouTube 음악이 재생 중이면 K3을 눌러 멈추세요. **K1**을 누르세요. 포털이 준비되면 눈 대신 QR 코드가 표시됩니다. 휴대폰으로 스캔하고 **MANU-SETUP** 연결을 승인한 다음 인터넷이 없어도 연결을 유지하세요. Wi-Fi 설정에서 직접 선택해도 됩니다. 네트워크가 바로 나타나지 않으면 Wi-Fi 목록을 새로 고치세요. K1을 다시 누르면 다른 채널에서 MANU-SETUP을 재시작합니다.
3. NanoPi가 두 코드를 모두 오프라인으로 생성합니다. 네트워크 목록이 나타나면 **MANU-SETUP**을 선택하세요. 연결 후 포털 알림을 열거나 두 번째 QR 코드를 스캔하세요. 브라우저에 **[http://192.168.77.1](http://192.168.77.1)**을 입력해도 됩니다.
4. Wi-Fi 정보를 입력하세요. **Conversation**을 열고 키를 추가한 다음 **Enregistrer les réglages**를 선택하세요.
5. **K2**를 누르세요. QR 코드가 사라지고 눈이 돌아오며 MANU가 Wi-Fi에 연결됩니다. “Quelle heure est-il ?”이라고 물어보세요.

> [!WARNING]
> 기본적으로 주변에서 암호나 인증 코드 없이 설정 포털을 열 수 있습니다. 신호 범위 안의 누구나 기록을 읽고 설정을 변경할 수 있습니다. 사적인 공간에서 사용하고 끝나면 K2로 닫으세요. 키, 백업, 설정 파일을 공개하지 마세요.

<a id="voix"></a>
## 나에게 맞는 말하기 속도

**K1 → Voix et volume**에서 먼저 말투와 캐릭터를 선택하세요. **Vitesse de parole**이 선택에 따라 바뀝니다. **70~140%** 범위에서 1%포인트씩 조절할 수 있습니다. 조합을 바꾸기 전에 저장하세요.

| 프랑스어 말투 | 억양 | 캐릭터 | 권장 속도¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ 강도 “Très marqué”, 음높이 “Grave”, 리듬 “Variable et naturel”일 때의 값입니다. 언어, 말투, 강도, 음높이, 리듬, 억양, 캐릭터가 한 조합입니다. 첫 번째를 95%로 설정해도 다른 두 조합은 기존 속도를 유지합니다. 같은 일곱 항목을 다시 선택하면 95%로 돌아갑니다.

**100%**는 원래 재생 시간입니다. [오디오 엔진](manu/tempo.py)은 libsonic으로 음높이를 유지하면서 길이를 바꿉니다. 답변, 안내, 인사말에 적용됩니다. 라디오와 알람음은 원래 속도로 재생됩니다. Gemini의 쉬는 간격과 발음은 답변마다 다를 수 있습니다.

### 음성으로 언어 바꾸기

> **사용자** · 아랍어로 말해 줘.<br>
> **사용자** · 이제 모로코 아랍어로 말해 줘.<br>
> **사용자** · 오늘 기분 어때?<br>
> **사용자** · 다시 프랑스어로 말해 줘.

변경은 현재 대화에만 적용됩니다. 시작 언어는 K1의 **Langue de réponse**에서 설정하세요. 메뉴에 없는 방언도 요청할 수 있으나 어휘와 지역별 표현의 정확도는 다를 수 있습니다. “이 단어를 영어로 번역해 줘”는 일회성 번역 요청입니다. **Franco-arabe**는 프랑스어를 기본으로 합니다.

- **프랑스어로 질문하기** · Profils vocaux를 유지하세요. MANU가 프랑스어를 텍스트로 옮기고 선택한 언어로 답할 수 있습니다.
- **다른 언어로도 질문하기** · Conversation에서 Audio direct를 선택해 저장하고 K2를 누르세요. 마이크 음성이 Gemini로 전송되며 대화 중에는 로컬 화자 식별이 일시 중지됩니다.

### 고급 설정

- **Personnalité** · 말투 24종, 억양 22종, 캐릭터 23종이 있습니다. 유머, 빈정거림, 친근함, 활력, 호기심, 적극성, 공감, 격식, 장난기를 조절하세요.
- **Personnes** · **K1 → Conversation → Nouvelle personne**에 이름을 입력하고 저장한 다음 **K2**를 누르세요. 본인이 음성으로 동의한 뒤 MANU가 들려주는 프랑스어 문장 세 개를 따라 말합니다. **Profils vocaux** 모드에서는 기기가 매번 프랑스어 질문을 글로 옮겨 Gemini에 보냅니다. 화자가 불확실하면 게스트로 처리합니다. 개인 기억은 그룹 대화와 분리됩니다. 프랑스어로 “Crée-moi un profil” 또는 “Apprends ma voix”라고 말하세요. MANU가 먼저 등록된 목소리인지 확인합니다. 이미 등록된 이름이라면 **Profils**에서 이름을 선택하고 **Enregistrer la voix au prochain K2**를 체크하세요. 저장 후 **K2**를 누르면 새 프로필을 만들지 않고 목소리를 다시 등록할 수 있습니다.
- **Conversation** · **Nom de l’assistant**에서 이름을 Manu에서 **Léo**로 바꾸고 저장하세요. 표시된 호출 및 중지 문구를 확인한 후 K2를 누르세요. 기본 설정에서는 “Wesh Léo” 또는 “Léo”로 호출하고 “Stop Léo” 또는 “Léo stop”으로 중지합니다. 문구를 직접 지정하면 해당 기본 표현을 대체합니다. **Instructions personnalisées pour tous**에 입력한 지침은 캐릭터 설정 및 개인별 지침보다 우선합니다.
- **Audio et matériel** · 마이크와 스피커를 테스트하고 게인, 노이즈 게이트, 음량을 조절하세요. 잭에는 앰프 내장 스피커가 필요합니다. USB 케이블은 전원만 공급할 수도 있습니다.
- **Visage** · 눈을 미리 보고 모양, 표정, 깜박임, 밝기를 조절하세요.
- **Musique** · 방송국과 로컬 파일을 설정하세요. 이름, 언어, 장르, 국가별 검색은 Radio Browser와 방송 스트림의 가용성에 따라 달라집니다.
- **Heure et réveils** · 시간대, 시각, 날짜, 반복과 동작을 확인하세요. 안내, 날씨, 뉴스, 음악, 일시 정지, 중지를 최대 12단계로 조합하세요. 확인 후 각 일정을 다시 점검하세요.
- **Diagnostic** · 장치, 네트워크, 저장 공간과 서비스 상태를 확인하세요. 오류 시 예비 키로 전환할 수 있습니다. 공유 할당량은 계속 적용됩니다.

## 로컬에서 가능한 기능

| NanoPi에서 | 인터넷 연결 시 |
|---|---|
| OLED 눈, 버튼, K1 포털 | Gemini Live 대화와 음성 |
| 호출 감지 및 로컬 명령 | 검색, 뉴스, 날씨 |
| 시계, 알람 작동 및 알람음 | 알람 시점에 생성되는 안내 |
| 보드에 저장된 파일 재생 | 라디오 방송국과 YouTube 음악 검색 및 스트리밍 |

내장 공개 검색에는 추가 키가 필요 없습니다. 제공업체에 관련 검색어가 전달됩니다. 검색 범위, 최신성, 가용성은 다를 수 있습니다. 출처를 요청하고 중요한 정보는 확인하세요. 중요한 일정에는 별도 알람도 설정하세요.

<a id="aide"></a>
## 문제 해결

| 증상 | 먼저 확인할 사항 |
|---|---|
| 포털이 열리지 않음 | K3으로 재생을 멈추고 K1을 누른 뒤 MANU-SETUP에 연결하고 설명서 02번 칸의 HTTP 주소를 여세요. |
| 호출에 반응하지 않음 | K3을 누르고 USB 마이크, 호출 문구와 게인을 확인하세요. |
| 목소리를 알아보지 못함 | **Profils vocaux** 모드에서 MANU를 호출한 뒤 완전한 문장 하나를 말하세요. **K1 → Conversation**을 다시 열어 마지막 인식 결과를 확인하세요. 계속 게스트로 표시되면 조용한 곳에서 혼자 다시 말하거나 **Voir ou réapprendre les voix**를 선택하세요. |
| YouTube 음악 재생 불가 | 인터넷 연결을 확인하고 곡명과 가수 이름을 정확히 말하거나 다른 버전의 곡을 요청하세요. |
| 답변이 끊김 | 마이크와 스피커를 떨어뜨리세요. 울림이 원인이면 게인을 낮추세요. |
| 첫 단어가 잘림 | 스피커 대기 모드를 확인하세요. MANU는 잭을 열 때 약 908ms의 무음을 넣습니다. |
| 예상과 다른 속도 | 현재 프로필과 일곱 설정을 확인하세요. 보드에서 `dpkg -s libsonic0`을 실행하세요. |
| 검은 화면 | 서비스를 확인한 후 전원을 분리하고 장착 상태를 점검하세요. `i2cdetect -y 0`으로 버스를 테스트하세요. |
| 온라인 대화 불가 | Wi-Fi, 시스템 날짜, 키와 Live 모델 사용 가능 여부를 확인하세요. |

<details>
<summary><b>보드에서 실행하는 진단 명령</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

공유 전 로그를 검토하고 개인 정보를 가리세요. 서비스는 오류 발생 후 자동으로 재시작합니다. [시작 검사](scripts/bootcheck.py)가 실행 전에 설치된 사본을 확인합니다.

</details>

## 업데이트와 기여

이더넷을 연결한 상태로 보드의 복제된 폴더에서 `git pull --ff-only` 다음에 `sudo bash install.sh`를 실행하세요. `settings.json`이 있으면 설정이 `/var/backups/manu`에 백업됩니다. 모델과 음악은 제외됩니다. 미디어 파일은 따로 보관하세요.

| 경로 | 역할 |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | 시작, 버튼 및 로컬 인식 |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | 대화, 중단 및 오디오 스트리밍 |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | 음성 지시, 스타일 및 기본 설정 상속 |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | 모바일 포털 및 고급 설정 |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | 검색 및 미디어 |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | 일정 및 연속 동작 |
| `/var/lib/manu` | 개인 데이터, 모델 및 음악 |

Linux에서 테스트하려면 `libsonic0`을 설치하고 저장소 루트에서 다음 검사를 실행하세요.

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

[테스트 모음](.github/workflows/tests.yml)은 속도 기억과 처리한 신호의 길이 및 음높이 등을 확인합니다. 실제 기기에서 마이크, 잭, 화면도 테스트하세요.

---

**MANU** · 제작자 [s00r1](https://github.com/s00r1) · [MIT 라이선스](LICENSE) · [변경 기록](CHANGELOG.md)

저장소 라이선스는 프로젝트 코드와 문서에 적용됩니다. 의존 패키지, 다운로드한 모델, 외부 서비스와 라디오 스트림에는 각각의 약관이 적용됩니다.
