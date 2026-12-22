[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · 一双眼睛，一种声音，三个按键](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-ZH-v1.0.4.pdf"><b>下载使用手册 · A4 PDF</b></a>　·　
  <a href="#installation">安装</a>　·　
  <a href="#voix">语音与语速</a>　·　
  <a href="#aide">故障排查</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="版本 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="全志 H3 处理器" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Python 测试" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · 助手名称、声纹档案与 YouTube

[**下载使用手册（PDF）**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-ZH-v1.0.4.pdf) · [在线阅读](docs/guides/MANU-Guide-ZH-v1.0.4.pdf) · [下载 MANU（ZIP）](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [全部手册（ZIP）](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [1.0.4 发行版](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

在 **K1 → Conversation** 中，你可以给 MANU 改名、设置优先执行的通用指令，还能查看 MANU 上次把说话人识别成了谁。要听 YouTube 上的歌曲，说出歌名和歌手即可。

**“Wesh Manu，明早八点告诉我南特的天气，然后打开收音机。”**

MANU 是为 **NanoPi NEO v1 H3** 打造的法语语音伙伴。NanoHat OLED 上有一双会表达情绪的眼睛。倾听时小圆点跳动，思考时眉毛扬起，说话时波形随声音起伏。设置完成后，手机就可以放回口袋了。

Vosk 在设备上识别唤醒词和本地指令。在线对话和语音合成使用 Gemini Live，需要联网并提供兼容的 API 密钥。

> **已经配置好了？** 先了解[三个按键](#boutons)。如果要把 MANU 送给别人，请将[口袋手册](docs/guides/MANU-Guide-ZH-v1.0.4.pdf)按 100% 原尺寸用 A4 纸纵向单面打印。每张沿两条虚线折叠，无需裁剪。第 16 栏印有仓库二维码和完整网址。展开各页，从左到右阅读全部 16 栏。

<a id="boutons"></a>
## 三个按键

| 按键 | 日常使用 | 播放电台或 YouTube 音乐时 |
|:---:|---|---|
| **K1** | 结束对话，打开设置 | 音量降低 10 点 |
| **K2** | 关闭设置，重新连接 Wi-Fi 并开始倾听 | 音量提高 10 点 |
| **K3** | 待机时开始对话，对话或闹铃进行时将其停止 | 停止播放 |

**开始说话前**，说“Wesh Manu”或按 K3，等待倾听圆点出现。自然停顿即可，也可以在末尾说“réponds”。说 **“Stop Manu”** 或 **“Manu stop”** 结束对话。在 K1 中设置的自定义停止口令会替代这两种说法。短答后 MANU 等待约 1 秒，句子未说完时最多等 2.2 秒。Audio direct 采用 [Gemini 的语音结束检测](https://aistudio.google.com/docs/live-api/capabilities)。环境嘈杂或有回声时，可直接按 K3。

> 如需完整朗读，请说“把全文读完，直到最后一个字”。等待 MANU 读完，或按 K3 中断。你可以在问题末尾说“réponds”，这条口令是可选的。如果连接中断，请说明最后听到的片段，让 MANU 接着读。

### 试试这些说法

| 主题 | 对 MANU 说…… |
|---|---|
| 对话 | “把我当成十岁的小孩，讲讲潮汐。” |
| 个人记忆 | “记住我最喜欢的电台是 FIP。” |
| 计时器 | “倒计时八分钟。” |
| 指定日期提醒 | “2027 年 12 月 20 日 11 点 25 分，提醒我继续处理访问档案。” |
| 闹钟 | “明天早上七点叫醒我。”然后说“再睡五分钟。” |
| 搜索 | “查一下南特足球俱乐部的最新消息。报道是什么时候发布的？” |
| 天气 | “马赛周日上午会下雨吗？” |
| 全球电台 | “播放法语说唱电台”或“找一个日本爵士乐电台。” |
| 语音 | “小声点。”“说英语。”“切换到法语和阿拉伯语混合模式。” |
| 眼睛 | “向我眨眨眼。” |

播放电台时说“Wesh Manu”，等音量降低后，在七秒内发出指令。“Baisse le son”降低当前音源的音量，“Baisse ta voix”降低 MANU 回答时的音量。播放源不可用时，可试试推荐的电台或换一种音乐风格。

**想听 YouTube 上的某首歌时**，请用法语说“Fais-moi écouter Papaoutai de Stromae sur YouTube”。MANU 只播放一首歌，播完后回到待机状态。按 K1 调低音乐音量，按 K2 调高音量，按 K3 停止播放。如果本地法语语音识别把歌名听错了，可以试试 Gemini 的 **Audio direct** 模式。

如果已经安装了 MANU，请先更新源代码，再次运行 `sudo bash install.sh` 以安装 `yt-dlp` 和 `mpv`。播放需要联网。MANU 会将搜索词发送给 YouTube，无需登录个人账号。设备在线播放公开视频的音频，不会保留歌曲文件。部分视频可能无法播放。

<a id="installation"></a>
## 在新开发板上安装

### 1 · 准备硬件

| 组件 | 目标配置 |
|---|---|
| 开发板 | 第一代 FriendlyELEC NanoPi NEO，全志 H3，32 位 ARM |
| 系统 | Armbian Debian 13 Trixie Minimal，`armv7l` 架构 |
| 显示屏 | NanoHat OLED，SSD1306 接 I²C0，带 K1、K2、K3 按键 |
| 音频 | USB 麦克风和接入 3.5 毫米插孔的有源音箱，或兼容 ALSA 的设备 |
| 网络 | 安装时使用以太网，另备支持 `nl80211` 热点模式的 Linux 无线网卡 |
| 其他 | 稳定电源、至少 16 GB 的 microSD 卡、带浏览器的手机 |

下载 [NanoPi NEO H3](https://armbian.com/boards/nanopineo) 镜像并参阅 [Armbian 入门指南](https://docs.armbian.com/User-Guide_Getting-Started/)。断电时装上 NanoHat，连接以太网、麦克风和网卡后再通电。通过控制台或 SSH 完成 Armbian 设置。

### 2 · 安装软件

确认 `uname -m` 返回 `armv7l`，`cat /etc/os-release` 显示 Debian 13。脚本还会检查板型，可能会重启 NanoPi 以启用 I²C 和模拟音频编解码器。

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

脚本会安装依赖项，在 `/opt/manu/venv` 创建 Python 环境，下载 Vosk 模型并启用 [manu.service](manu.service)。启动后运行 `systemctl is-active manu` 检查状态。

### 3 · 用手机连接

1. 断网前，先从 [Google AI Studio 获取 Gemini 密钥](https://aistudio.google.com/apikey)。检查账号的 Live 模型配额和使用条款。
2. 如果正在播放电台或 YouTube 音乐，先按 K3 停止播放。再按 **K1**。配置页面就绪后，二维码会替代眼睛。用手机扫描，确认连接 **MANU-SETUP**，即使没有互联网也保持连接。也可以在 Wi-Fi 设置中手动选择。 如果网络迟迟没有出现，请刷新 Wi-Fi 列表。再次按 K1 可在其他信道重新启动 MANU-SETUP。
3. 两个二维码都由 NanoPi 离线生成。如果看到网络列表，请选择 **MANU-SETUP**。连接后点击登录通知或扫描第二个二维码，也可以在浏览器中输入 **[http://192.168.77.1](http://192.168.77.1)**。
4. 填入 Wi-Fi 信息，打开 **Conversation**，粘贴密钥并选择 **Enregistrer les réglages**。
5. 按 **K2**。二维码消失，眼睛重新出现，MANU 接入你的 Wi-Fi。试着问“Quelle heure est-il ?”。

> [!WARNING]
> 附近的设备默认无需密码或验证码就能访问配置页面。信号范围内的任何人都能查看历史记录和修改设置。请在私密环境中使用，完成后按 K2 关闭。切勿公开密钥、备份或配置文件。

<a id="voix"></a>
## 调整语速

进入 **K1 → Voix et volume**，先选语言风格和角色。**Vitesse de parole** 会随之变化。可在 **70% 至 140%** 之间按 1 个百分点微调。切换组合前请保存。

| 法语风格 | 语调 | 角色 | 建议语速¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ 强度为“Très marqué”，音高为“Grave”，节奏为“Variable et naturel”。语言、语体、强度、音高、节奏、语调和角色构成一个组合。将第一组设为 95% 不影响另外两组。重新选中相同的七项设置即可恢复 95%。

**100%** 保持原始时长。[音频引擎](manu/tempo.py)使用 libsonic 改变时长并保持音高。它会处理回答、播报和问候。电台和闹铃音的速度不变。Gemini 每次回答的停顿和发音可能不同。

### 用语音切换语言

> **你** · 说阿拉伯语。<br>
> **你** · 现在说摩洛哥阿拉伯语。<br>
> **你** · 你今天怎么样？<br>
> **你** · 切回法语。

切换仅对当前对话有效。在 K1 中使用 **Langue de réponse** 设置初始语言。也可请求菜单外的方言，词汇和地域特征的准确性可能不同。“把这个词翻译成英语”仅要求翻译一次。**Franco-arabe** 仍以法语为主。

- **用法语提问** · 保留 Profils vocaux。MANU 转写法语，并可用所选语言回答。
- **也想用其他语言提问** · 在 Conversation 下选 Audio direct，保存并按 K2。麦克风音频将发送给 Gemini，对话时暂停本地说话人识别。

### 高级设置

- **Personnalité** · 24 种语体、22 种语调和 23 个角色。可调整幽默、讽刺、亲切感、活力、好奇心、主动性、同理心、正式程度和俏皮程度。
- **Personnes** · 在 **K1 → Conversation → Nouvelle personne** 中输入姓名，保存后按 **K2**。本人需口头同意，然后跟着 MANU 复述三句法语。**Profils vocaux** 在设备上将每次法语提问转为文字，再将文字发送给 Gemini。无法确定说话人时使用访客模式。私人记忆与群聊分开保存。 用法语说“Crée-moi un profil”或“Apprends ma voix”。MANU 会先检查能否认出你的声音。 若姓名已存在，请在 **Profils** 中选中该姓名，勾选 **Enregistrer la voix au prochain K2**。保存后按 **K2**，即可重新录入声音，避免重复创建档案。
- **Conversation** · 在 **Nom de l’assistant** 中将 Manu 改成 **Léo** 并保存。检查页面显示的唤醒词和停止口令，然后按 K2。默认情况下，说“Wesh Léo”或“Léo”可唤醒助手，说“Stop Léo”或“Léo stop”可让助手停止。自定义口令会替换相应的默认说法。**Instructions personnalisées pour tous** 中的通用指令优先于角色设定和个人指令。
- **Audio et matériel** · 测试麦克风和扬声器。调整增益、噪声门限和各项音量。音频插孔需要有源音箱。USB 线可能只负责供电。
- **Visage** · 预览眼睛，调整形状、表情、眨眼和亮度。
- **Musique** · 配置电台和本地文件。按名称、语言、风格和国家搜索取决于 Radio Browser 和播放源的可用性。
- **Heure et réveils** · 核对时区、时间、日期、重复和操作。可组合最多 12 步，包括播报、天气、新闻、音乐、暂停和停止。确认后复核每项计划。
- **Diagnostic** · 查看设备、网络、存储和服务状态。出错时可切换备用密钥。共享配额仍然适用。

## 离线可用的功能

| NanoPi 本地 | 需要互联网 |
|---|---|
| OLED 眼睛、按键和 K1 配置页面 | Gemini Live 对话和语音 |
| 唤醒检测和本地指令 | 搜索、新闻和天气 |
| 时钟、闹钟触发和铃声 | 触发时生成的播报 |
| 播放设备上的文件 | 搜索并在线播放电台和 YouTube 歌曲 |

内置公共搜索无需额外密钥。服务商会收到相关搜索词。覆盖范围、时效和可用性各异。请索取来源并核实重要信息。重要事项请另设备用闹钟。

<a id="aide"></a>
## 故障排查

| 现象 | 优先检查 |
|---|---|
| 打不开配置页面 | 按 K3 停止播放，按 K1，连接 MANU-SETUP，然后打开手册第 02 栏中的 HTTP 地址。 |
| 无法唤醒 | 试按 K3，测试 USB 麦克风并检查唤醒词和增益。 |
| 无法识别说话人 | 在 **Profils vocaux** 模式下唤醒 MANU，然后说一句完整的话。重新打开 **K1 → Conversation** 查看上次的识别结果。如果仍显示为访客，请独自在安静的地方重试，或选择 **Voir ou réapprendre les voix**。 |
| 无法播放 YouTube 歌曲 | 检查网络连接，说明歌名和歌手，或尝试播放这首歌的其他版本。 |
| 回答中断 | 让麦克风远离音箱。若回声导致中断，请降低增益。 |
| 第一个词缺失 | 检查音箱的待机功能。MANU 打开音频插孔时会插入约 908 毫秒的静音。 |
| 语速不对 | 核对当前个人配置和七项设置。在板上运行 `dpkg -s libsonic0`。 |
| 黑屏 | 先检查服务，再断电检查安装。使用 `i2cdetect -y 0` 测试总线。 |
| 无法在线对话 | 检查 Wi-Fi、系统日期、密钥和 Live 模型的可用性。 |

<details>
<summary><b>在开发板上运行的诊断命令</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

分享日志前请检查并隐去私人数据。服务故障后会自动重启。[启动检查](scripts/bootcheck.py)会在运行前验证已安装的副本。

</details>

## 更新与贡献

连接以太网后，在开发板的仓库克隆目录中依次执行 `git pull --ff-only` 和 `sudo bash install.sh`。若存在 `settings.json`，脚本会将设置备份到 `/var/backups/manu`。不含模型和音乐。请单独保存个人媒体副本。

| 路径 | 用途 |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | 启动、按键和本地识别 |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | 对话、中断和音频流 |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | 语音指令、风格和偏好继承 |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | 移动配置页面和高级设置 |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | 搜索和媒体 |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | 计划和操作序列 |
| `/var/lib/manu` | 私人数据、模型和音乐 |

在 Linux 上测试时，请安装 `libsonic0` 并在仓库根目录执行以下检查。

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

[测试套件](.github/workflows/tests.yml)会检查语速记忆以及处理后信号的时长和音高等。请在实机上测试麦克风、音频插孔和显示屏。

---

**MANU** · 项目作者 [s00r1](https://github.com/s00r1) · [MIT 许可证](LICENSE) · [更新记录](CHANGELOG.md)

仓库许可证适用于项目代码和文档。依赖项、下载的模型、外部服务和电台流各自遵循其原有条款。
