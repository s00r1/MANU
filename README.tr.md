[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · Bir bakış, bir ses, üç düğme](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-TR-v1.0.4.pdf"><b>Kılavuzu indir · A4 PDF</b></a>　·　
  <a href="#installation">Kurulum</a>　·　
  <a href="#voix">Ses ve konuşma hızı</a>　·　
  <a href="#aide">Sorun giderme</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="Sürüm 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="Allwinner H3 işlemci" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Python testleri" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · Asistanın adı, ses profilleri ve YouTube

[**Kullanım kılavuzunu indir (PDF)**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-TR-v1.0.4.pdf) · [Çevrimiçi oku](docs/guides/MANU-Guide-TR-v1.0.4.pdf) · [MANU’yu indir (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [Tüm kılavuzlar (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [1.0.4 sürümü](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

**K1 → Conversation** bölümünde MANU’nun adını değiştirebilir, öncelikli ortak talimatlar belirleyebilir ve MANU’nun son istekte kimi tanıdığını görebilirsin. YouTube’dan şarkı dinlemek için şarkının ve sanatçının adını söyle.

**“Wesh Manu, yarın saat sekizde Nantes’ın hava durumunu söyle, sonra radyoyu aç.”**

MANU, **NanoPi NEO v1 H3** için Fransızca konuşan bir sesli asistandır. NanoHat OLED ona ifadeli gözler kazandırır. Dinlerken bir nokta yanıp söner, düşünürken kaşları kalkar ve konuşurken ses dalgası hareket eder. Kurulumdan sonra telefonun cebinde kalabilir.

Vosk, uyandırma ifadesini ve yerel komutları cihazda tanır. Çevrimiçi sohbet ve seslendirme için Gemini Live kullanılır. İnternet ve uyumlu bir anahtar gerekir.

> **MANU hazır mı?** [Üç düğmeyle](#boutons) başla. MANU’yu hediye mi edeceksin? [Cep kılavuzunu](docs/guides/MANU-Guide-TR-v1.0.4.pdf) dikey A4’e tek taraflı, %100 ölçekte yazdır. Her yaprağı kesmeden iki kesikli çizgiden katla. 16. bölümde deponun QR kodu ve tam adresi var. Yaprakları açarak 16 bölümü soldan sağa oku.

<a id="boutons"></a>
## Üç düğme

| Düğme | Günlük kullanım | Radyo veya YouTube çalarken |
|:---:|---|---|
| **K1** | Sohbeti bitirir ve ayarları açar | Ses −10 puan |
| **K2** | Ayarları kapatır, Wi-Fi’a yeniden bağlanır ve dinlemeye başlar | Ses +10 puan |
| **K3** | Beklemedeyken sohbet başlatır, etkin sohbeti veya alarmı durdurur | Çalmayı durdurur |

**Konuşmak için** “Wesh Manu” de veya K3’e bas. Dinleme noktasını bekle. Doğal bir duraklama yeterli. Gerekirse “réponds” diyerek bitir. Durdurmak için **“Stop Manu”** veya **“Manu stop”** de. K1’de belirlediğin özel ifade ikisinin de yerini alır. MANU kısa bir yanıttan sonra yaklaşık bir saniye, yarım kalan cümlede en fazla 2,2 saniye bekler. Audio direct, [Gemini’nin konuşma sonunu algılama özelliğini](https://aistudio.google.com/docs/live-api/capabilities) kullanır. Gürültü veya yankı varsa K3 doğrudan cihazda çalışır.

> Tam okuma için “Metnin tamamını son kelimeye kadar oku” de. MANU’nun bitirmesini bekle veya K3 ile durdur. İstersen sorunun sonunda “réponds” diyebilirsin. Bağlantı kesilirse devam etmek için son duyduğun bölümü belirt.

### Deneyebileceğin istekler

| Konu | MANU’ya söyle… |
|---|---|
| Sohbet | “Gelgiti on yaşındaymışım gibi anlat.” |
| Kişisel hafıza | “En sevdiğim radyonun FIP olduğunu hatırla.” |
| Zamanlayıcı | “Sekiz dakikalık zamanlayıcı kur.” |
| Tarihli hatırlatma | “20 Aralık 2027 saat 11.25’te ziyaret dosyasına dönmemi hatırlat.” |
| Alarm | “Yarın yedide uyandır.” Ardından “Beş dakika daha.” |
| Arama | “FC Nantes hakkındaki son haberleri bul. Yazılar ne zaman yayımlandı?” |
| Hava durumu | “Pazar sabahı Marsilya’da yağmur yağacak mı?” |
| Dünya radyoları | “Fransızca rap çalan bir radyo aç” veya “Japonya’dan caz yayını bul.” |
| Ses | “Sesini kıs.” “İngilizce konuş.” “Fransızca-Arapça moduna geç.” |
| Gözler | “Bana göz kırp.” |

Radyo çalarken “Wesh Manu” de, sesin kısılmasını bekle ve yedi saniye içinde komut ver. “Baisse le son” etkin kaynağın sesini, “Baisse ta voix” MANU’nun yanıt sesini kısar. Yayın açılmazsa önerilen bir istasyonu veya başka bir türü dene.

**YouTube’da belirli bir şarkıyı dinlemek için** Fransızca “Fais-moi écouter Papaoutai de Stromae sur YouTube” de. MANU tek bir şarkı çaldıktan sonra bekleme moduna döner. K1 müziğin sesini kısar, K2 açar, K3 ise çalmayı durdurur. Cihazdaki Fransızca konuşma tanıma sistemi şarkının adını yanlış anlarsa Gemini’nin **Audio direct** modunu deneyebilirsin.

MANU zaten kuruluysa kaynak kodunu güncelle ve `yt-dlp` ile `mpv` kurulumu için `sudo bash install.sh` komutunu yeniden çalıştır. Dinlemek için internet bağlantısı gerekir. MANU, kişisel bir hesapla oturum açmadan arama terimlerini YouTube’a gönderir. Herkese açık videoların sesini internet üzerinden çalar ve şarkının bir kopyasını cihazda tutmaz. Bazı videolar oynatılamayabilir.

<a id="installation"></a>
## Yeni bir karta kurulum

### 1 · Donanımı hazırla

| Bileşen | Hedef yapılandırma |
|---|---|
| Kart | Birinci nesil FriendlyELEC NanoPi NEO, Allwinner H3, 32 bit ARM |
| Sistem | Armbian Debian 13 Trixie Minimal, `armv7l` mimarisi |
| Ekran | I²C0 üzerinde SSD1306 ve K1, K2, K3 düğmeleri bulunan NanoHat OLED |
| Ses | USB mikrofon ve 3,5 mm çıkışa bağlı aktif hoparlör veya ALSA uyumlu aygıtlar |
| Ağ | Kurulum için Ethernet ve `nl80211` erişim noktası modunu destekleyen Linux Wi-Fi adaptörü |
| Diğer | Kararlı güç kaynağı, en az 16 GB microSD kart, tarayıcılı telefon |

[NanoPi NEO H3](https://armbian.com/boards/nanopineo) imajını indir ve [Armbian başlangıç kılavuzunu](https://docs.armbian.com/User-Guide_Getting-Started/) izle. Güç kesikken NanoHat’ı tak. Ethernet, mikrofon ve adaptörü bağla, ardından güç ver. Armbian kurulumunu konsoldan veya SSH ile tamamla.

### 2 · Yazılımı kur

`uname -m` çıktısının `armv7l` olduğunu ve `cat /etc/os-release` çıktısında Debian 13 yazdığını doğrula. Betik kart modelini de kontrol eder. I²C ve analog ses kodeğini etkinleştirmek için NanoPi’yi yeniden başlatabilir.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Betik bağımlılıkları kurar, `/opt/manu/venv` içinde Python ortamı oluşturur, Vosk modellerini indirir ve [manu.service](manu.service) hizmetini etkinleştirir. Açılıştan sonra `systemctl is-active manu` ile kontrol et.

### 3 · Telefondan bağlan

1. İnternet bağlantısını kesmeden önce [Google AI Studio’dan Gemini anahtarı](https://aistudio.google.com/apikey) al. Hesabının Live modeli kotalarını ve koşullarını kontrol et.
2. Radyo veya YouTube’dan bir şarkı çalıyorsa K3 ile durdur. **K1** düğmesine bas. Portal hazır olduğunda gözlerin yerine QR kodu gelir. Telefonla tara, **MANU-SETUP** bağlantısını onayla ve internet olmasa da bağlı kal. Ağı Wi-Fi ayarlarından da seçebilirsin. Ağ hemen görünmezse Wi-Fi listesini yenile. MANU-SETUP ağını başka bir kanalda yeniden başlatmak için K1’e tekrar bas.
3. NanoPi iki kodu da çevrimdışı üretir. Ağ listesi açılırsa **MANU-SETUP** ağını seç. Bağlandıktan sonra portal bildirimini aç veya ikinci QR kodunu tara. Tarayıcıya **[http://192.168.77.1](http://192.168.77.1)** adresini de yazabilirsin.
4. Wi-Fi bilgilerini gir. **Conversation** bölümünü aç, anahtarı ekle ve **Enregistrer les réglages** seçeneğini seç.
5. **K2** düğmesine bas. QR kodu kaybolur, gözler geri gelir ve MANU Wi-Fi ağına bağlanır. “Quelle heure est-il ?” diye sor.

> [!WARNING]
> Yerel portal varsayılan olarak parolasız ve kodsuz açılır. Kapsama alanındaki herkes geçmişi okuyup ayarları değiştirebilir. Özel bir ortamda kullan ve işin bitince K2 ile kapat. Anahtarları, yedekleri veya yapılandırma dosyalarını asla yayımlama.

<a id="voix"></a>
## Sana uygun konuşma hızı

**K1 → Voix et volume** altında önce konuşma tarzını ve karakteri seç. **Vitesse de parole** seçimine göre değişir. Hızı **%70 ile %140** arasında birer puan ayarlayabilirsin. Başka bir bileşime geçmeden kaydet.

| Fransızca konuşma tarzı | Tonlama | Karakter | Önerilen hız¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ Yoğunluk “Très marqué”, ses perdesi “Grave”, ritim “Variable et naturel” iken. Dil, konuşma tarzı, yoğunluk, ses perdesi, ritim, tonlama ve karakter bir bileşim oluşturur. İlkini %95 yaparsan diğer ikisinin hızı korunur. Aynı yedi seçeneği seçtiğinde %95 geri gelir.

**%100** özgün süreyi korur. [Ses motoru](manu/tempo.py) libsonic ile ses perdesini koruyarak süreyi değiştirir. Yanıtları, duyuruları ve selamlamaları işler. Radyo ve alarm sesleri aynı hızda kalır. Gemini’nin duraklamaları ve telaffuzu yanıttan yanıta değişebilir.

### Sesle dil değiştirme

> **Sen** · Arapça konuş.<br>
> **Sen** · Şimdi Fas Arapçası konuş.<br>
> **Sen** · Bugün nasılsın?<br>
> **Sen** · Fransızcaya dön.

Değişiklik geçerli sohbet boyunca sürer. Başlangıç dilini K1’de **Langue de réponse** ile seç. Menü dışındaki lehçeleri de isteyebilirsin. Kelime dağarcığı ve yöresel doğruluk değişebilir. “Bu kelimeyi İngilizceye çevir” tek seferlik bir istektir. **Franco-arabe** temel dil olarak Fransızcayı korur.

- **Fransızca soru sormak** · Profils vocaux açık kalsın. MANU Fransızcayı yazıya döker ve seçtiğin dilde yanıt verebilir.
- **Başka dilde de konuşmak** · Conversation altında Audio direct seç, kaydet ve K2’ye bas. Mikrofon sesi Gemini’ye gider ve sohbet boyunca yerel konuşmacı tanıma duraklar.

### Gelişmiş ayarlar

- **Personnalité** · 24 konuşma tarzı, 22 tonlama ve 23 karakter. Mizah, alaycılık, sıcaklık, enerji, merak, girişkenlik, empati, resmiyet ve şakacılığı ayarla.
- **Personnes** · **K1 → Conversation → Nouvelle personne** alanına kişinin adını gir, kaydet ve **K2** düğmesine bas. Kişi sesli onay verir ve MANU’nun söylediği üç Fransızca cümleyi tekrarlar. **Profils vocaux** her Fransızca isteği cihazda yazıya döker ve metni Gemini’ye gönderir. Ses belirsizse misafir modu kullanılır. Özel anılar grup konuşmasından ayrı tutulur. Fransızca “Crée-moi un profil” veya “Apprends ma voix” de. MANU önce sesini tanıyıp tanımadığını kontrol eder. Adın zaten kayıtlıysa **Profils** bölümünde adını seçip **Enregistrer la voix au prochain K2** kutusunu işaretle. Kaydet ve **K2** tuşuna bas. İkinci bir profil açmadan sesini yeniden kaydedebilirsin.
- **Conversation** · **Nom de l’assistant** alanında Manu adını **Léo** olarak değiştir ve kaydet. Ekrandaki uyandırma ve durdurma komutlarını kontrol edip K2’ye bas. Varsayılan olarak uyandırmak için “Wesh Léo” veya “Léo”, durdurmak için “Stop Léo” veya “Léo stop” diyebilirsin. Özel komutlar ilgili seçeneklerin yerini alır. **Instructions personnalisées pour tous** alanındaki talimatlar karakter ayarlarından ve kişisel talimatlardan önce gelir.
- **Audio et matériel** · Mikrofon ve hoparlörü dene. Kazanç, gürültü eşiği ve ses düzeylerini ayarla. Jak çıkışı aktif hoparlör gerektirir. USB kablosu yalnızca güç sağlıyor olabilir.
- **Visage** · Gözleri önizle, şekli, ifadeyi, göz kırpmayı ve parlaklığı ayarla.
- **Musique** · İstasyonları ve yerel dosyaları ayarla. Ad, dil, tür ve ülkeye göre arama Radio Browser’a ve yayınların kullanılabilirliğine bağlıdır.
- **Heure et réveils** · Saat dilimi, saat, tarih, tekrar ve eylemleri kontrol et. Duyuru, hava durumu, haber, müzik, bekleme ve durdurma ile en fazla 12 adımı birleştir. Onaydan sonra her planı doğrula.
- **Diagnostic** · Aygıtları, ağı, depolamayı ve hizmet durumunu denetle. Hata olursa yedek anahtarlar devreye girebilir. Ortak kotalar geçerlidir.

## Yerel özellikler

| NanoPi üzerinde | İnternet ile |
|---|---|
| OLED gözler, düğmeler ve K1 portalı | Gemini Live sohbeti ve sesi |
| Uyandırma algılama ve yerel komutlar | Arama, haberler ve hava durumu |
| Saat, alarm tetikleme ve zil sesleri | Tetikleme anında üretilen duyurular |
| Karttaki dosyaları oynatma | Radyo istasyonlarını ve YouTube şarkılarını arama ve dinleme |

Yerleşik açık aramalar ek anahtar gerektirmez. Sağlayıcılar ilgili arama terimlerini alır. Kapsam, güncellik ve erişilebilirlik değişir. Kaynakları sor ve önemli bilgileri doğrula. Kritik işler için ayrı bir alarm kur.

<a id="aide"></a>
## Sorun giderme

| Belirti | İlk kontrol |
|---|---|
| Portal açılmıyor | K3 ile çalmayı durdur, K1’e bas, MANU-SETUP ağına bağlan ve 02. bölümdeki HTTP adresini aç. |
| Uyanmıyor | K3’ü dene, USB mikrofonu test et, uyandırma ifadesini ve kazancı kontrol et. |
| Sesim tanınmıyor | **Profils vocaux** modunda MANU’yu uyandırdıktan sonra tam bir cümle söyle. Son kontrolün sonucunu görmek için **K1 → Conversation** bölümünü yeniden aç. Hâlâ misafir modundaysan sessiz bir yerde tek başına tekrar dene veya **Voir ou réapprendre les voix** seçeneğini seç. |
| YouTube şarkısı çalmıyor | İnternet bağlantısını kontrol et, şarkının ve sanatçının adını söyle veya şarkının başka bir sürümünü dene. |
| Yanıt kesiliyor | Mikrofonu hoparlörden uzaklaştır. Yankı kesintiye yol açıyorsa kazancı düşür. |
| İlk kelime eksik | Hoparlörün bekleme modunu kontrol et. MANU jak çıkışını açarken yaklaşık 908 ms sessizlik ekler. |
| Beklenmedik hız | Etkin profili ve yedi seçimi kontrol et. Kartta `dpkg -s libsonic0` çalıştır. |
| Siyah ekran | Hizmeti kontrol et, montajı incelemeden önce gücü kes. Veri yolunu `i2cdetect -y 0` ile dene. |
| Çevrimiçi sohbet yok | Wi-Fi, sistem tarihi, anahtar ve Live modelinin kullanılabilirliğini kontrol et. |

<details>
<summary><b>Kartta tanılama komutları</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

Paylaşmadan önce günlükleri inceleyip özel bilgileri gizle. Hizmet hata sonrası otomatik yeniden başlar. [Başlangıç denetimi](scripts/bootcheck.py) kurulu kopyayı çalıştırmadan önce doğrular.

</details>

## Güncelleme ve katkıda bulunma

Ethernet bağlıyken kartta klonlanan klasörde önce `git pull --ff-only` ardından `sudo bash install.sh` çalıştır. `settings.json` varsa betik ayarları `/var/backups/manu` içine yedekler. Modeller ve müzik dahil değildir. Medyanın özel bir kopyasını sakla.

| Yol | İşlev |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | Başlatma, düğmeler ve yerel tanıma |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | Sohbet, kesintiler ve ses akışı |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | Sesli talimatlar, tarzlar ve tercihlerin devralınması |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | Mobil portal ve gelişmiş ayarlar |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | Arama ve medya |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | Planlama ve eylem dizileri |
| `/var/lib/manu` | Özel veriler, modeller ve müzik |

Linux’ta test için `libsonic0` kur ve depo kökünde şu kontrolleri çalıştır.

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

[Test paketi](.github/workflows/tests.yml) diğer kontrollerin yanı sıra hızın hatırlanmasını ve işlenen sinyallerin süresi ile perdesini doğrular. Cihaz üzerinde mikrofonu, jak çıkışını ve ekranı da dene.

---

**MANU** · Geliştiren [s00r1](https://github.com/s00r1) · [MIT lisansı](LICENSE) · [Değişiklik geçmişi](CHANGELOG.md)

Depo lisansı proje kodunu ve belgelerini kapsar. Bağımlılıklar, indirilen modeller, dış hizmetler ve radyo yayınları kendi koşullarına tabidir.
