[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

# MANU 1.0.1 · 用户手册

MANU 是一款带有动态眼睛的语音助手，适用于 NanoPi NEO v1 H3 和 NanoHat OLED。Vosk 在本地识别法语指令，Gemini Live 提供在线对话。

[**下载 · PDF**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-ZH-v1.0.1.pdf)　·　[ZIP](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-v1.0.1.zip)　·　[GitHub Releases](https://github.com/s00r1/MANU/releases/tag/v1.0.1)

用四张 A4 纸纵向单面打印，缩放设为 100%。沿每页两条虚线折叠。

## 安装与更新

准备运行 Armbian Debian 13 Minimal（armv7l）的开发板、网线和至少 16 GB 的 microSD 卡。在开发板上执行以下命令。安装时可能自动重启。

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

更新前先备份个人数据和音乐。在项目目录运行 git pull --ff-only，再执行最后一条安装命令。用下方命令检查服务和音频设备。请勿公开密钥或私人日志。

```bash
systemctl is-active manu
systemctl is-enabled manu
arecord -l
aplay -l
sudo journalctl -u manu -b -n 50 --no-pager
```

## 01 · 初次使用

1. 断电后装好 NanoHat。接入 USB 麦克风和支持热点模式的无线网卡，将有源音箱接到音频插孔。
2. 接通电源，等待屏幕显示眼睛。首次使用请看第 02 栏，以后开机等设备连上 Wi-Fi 即可。
3. 说“Wesh Manu”或按 K3。等监听小点闪动后提问，说完稍停片刻。

## 02 · 连接 Wi-Fi

1. 先到 aistudio.google.com/apikey 获取可用的 Gemini 密钥。停止电台播放，再按 K1。
2. 扫描屏幕上的二维码或选择 MANU-SETUP。确认连接，即使提示无法上网也要保持连接。若未弹出设置页，请扫描连接后的新二维码或打开 http://192.168.77.1。
3. 填写家中 Wi-Fi 名称和密码，在 Conversation 中粘贴密钥。保存后按 K2，眼睛立即恢复显示，设备开始联网。

## 03 · 三个按键

1. K1 打开设置。电台播放期间，按一下将电台音量降低 10 个单位。
2. K2 退出设置并开始监听。播放电台时，按一下将音量提高 10 个单位。
3. 待机时按 K3 开始对话。工作时按 K3 可打断说话或思考、停止电台或关闭正在响的闹钟。退出设置请按 K2。

## 04 · 看懂屏幕

1. 小点闪动表示 MANU 正在听。说完自然停顿即可，也可以在末尾说“réponds”催它回答。
2. 出现眉毛表示正在思考。眼睛下方的条形图随说话声变化。如果音箱盖过你的声音，按 K3 打断。
3. 说“Stop Manu”或“Manu stop”结束对话。在 Conversation 中设置自定义停止口令后，原来的两个口令会被替换。

## 05 · 选择声音

1. 进入 K1 → Voix et volume，选择 Gemini 声音和回复语言。风格菜单下方有示例。
2. Banlieue / verlan 使用法语俚语。Franco-arabe 在法语中穿插阿拉伯语表达。可调节风格强度、性格和语调。
3. 在 Rythme et façon de parler 中选择音高、节奏和回答长度。在高级设置里调整幽默和讽刺程度。保存后按 K2。

## 06 · 调节语速

1. 回复语言、语言风格、强度、性格、语调、音高和节奏共同决定建议语速。
2. 拖动 Vitesse de parole 滑块，可在 70% 到 140% 之间调节。100% 为原始语速。听详细解释时可试试 90%。
3. 切换风格前请先保存。每种组合分别记住自己的速度，个人设置优先。电台播放速度不受影响。

## 07 · 语音档案

1. 在 Conversation 中选 Profils vocaux。征得本人同意后，到 Personnes 开始录入，在安静环境中按提示操作。
2. 无法确定身份时，MANU 可能使用访客档案。请关掉音乐，单独说一段话。必要时重新录入。
3. 每个档案可设置独立的声音和偏好。在高级设置里管理历史记录和记忆。多人交谈时请轮流发言。

## 08 · 声音与屏幕

1. 在 Audio et matériel 中选 USB 麦克风和音频插孔或 USB 输出。先调低音量。麦克风测试会回放一小段录音。
2. 拉开麦克风和音箱的距离。如果 MANU 经常自行中断，请降低增益。若声音太小，再逐渐提高。
3. 语音、电台、闹钟的音量可分别调节。在 Visage 中预览眼睛的形状、亮度、眨眼频率和表情。

## 09 · 闹钟和提醒

1. 在 Heure et réveils 中核对时区。说“Mets un minuteur de huit minutes”可设置八分钟倒计时。
2. 使用直接音频模式时，试着说“请在 2027 年 12 月 20 日上午 11 点 25 分提醒我查看文件”。确认日期、内容和重复设置。
3. 按 K3 关闭闹钟，说“Encore cinq minutes”可推迟五分钟。保持供电。重要事项请另设备用提醒。

## 10 · 电台和音乐

1. 可按电台名称、音乐类型、国家或语言查找。试试“Mets une radio de jazz au Japon”。在 Musique 中管理收藏和本地文件。
2. 播放失败时可接受其他推荐。说“Wesh Manu”，等音量降低后说“coupe la radio”，也可以按 K3 停止。
3. “Baisse ta voix”降低 MANU 的说话音量。“Baisse le son”降低当前音源音量。播放期间可用 K1 和 K2 调节。

## 11 · 联网查询

1. 请说清地点和时间。使用直接音频模式时，可以问“南特周六会下雨吗？”或询问球队的最新消息。
2. 请 MANU 说明信息来源和发布日期。搜索结果可能已经过时，也可能有误。
3. 试试“明天早上八点先播天气，再播新闻，最后播放 RTL2”。检查计划是否正确。系统会在执行时查询最新信息。

## 12 · 排查问题

1. 没有回应时，先按 K3 并测试音频。在 Diagnostic 中检查网络、密钥和额度。更换 Wi-Fi 后请重做第 02 栏。
2. 黑屏时先检查电源。重新安装 NanoHat 前务必断电。请安装人员检查服务和 I²C 总线。
3. MANU-SETUP 默认开放，附近的人能查看设置和历史记录。用完按 K2 关闭。避免提供敏感信息。

## 13 · 切换语言

1. 说“Parle en chinois”切换到中文，或说“Reviens au français”恢复法语。在 Langue de réponse 中设置默认回复语言。
2. 可以指定普通话、粤语或其他地区变体。方言的准确程度取决于 Gemini。
3. 只想翻译一句话时，可以说“把晚上好翻译成意大利语”。这样不会要求持续切换语言。

## 14 · 用中文交谈

1. Profils vocaux 在本地识别说话人并转写法语。Gemini 收到文字后可以用中文回答。
2. 如果你也要说中文，打开 K1 → Conversation → Reconnaissance → Audio direct。保存后按 K2。声音会发送到 Gemini，本地说话人识别暂停。
3. 本地指令仍使用法语。如果方言识别不好，请尝试普通话。语音停止口令无效时按 K3。

## 15 · 编排任务

1. 在 Heure et réveils 中设置时间、星期、重复方式和闹钟音量。
2. 最多可组合 12 步，包括响铃、播报消息、天气、暂停、笑话、新闻、提问、播放音乐和停止播放。
3. 先设置两分钟后的测试任务，确认能听见播报。在线语音需要联网和有效密钥。按 K3 停止闹钟。

## 16 · 项目与帮助

1. 按 K2 恢复联网后，扫描下方二维码或输入网址，查看项目和下载更新。
2. 求助时请注明版本和按键顺序。请勿附上密码、密钥或私人对话。

[https://github.com/s00r1/MANU](https://github.com/s00r1/MANU)

[MIT](LICENSE) · [CHANGELOG](CHANGELOG.md)
