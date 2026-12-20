[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

# MANU 1.0.1 · Kullanım kılavuzu

MANU, NanoPi NEO v1 H3 ve NanoHat OLED için hareketli gözleri olan bir sesli asistandır. Vosk, Fransızca komutları cihazda tanır. Çevrimiçi görüşmeleri Gemini Live sağlar.

[**İndir · PDF**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-TR-v1.0.1.pdf)　·　[ZIP](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-v1.0.1.zip)　·　[GitHub Releases](https://github.com/s00r1/MANU/releases/tag/v1.0.1)

Dört A4 sayfasını dikey, tek taraflı ve %100 ölçekte yazdırın. Her sayfayı iki noktalı çizgiden katlayın.

## Kurulum ve güncelleme

Armbian Debian 13 Minimal (armv7l), Ethernet bağlantısı ve en az 16 GB microSD kart hazırlayın. Komutları kart üzerinde çalıştırın. Kurulum sırasında kart yeniden başlayabilir.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Güncellemeden önce verileri ve müziği yedekleyin. Proje dizininde git pull --ff-only çalıştırıp son kurulum komutunu tekrarlayın. Hizmeti ve ses aygıtlarını kontrol edin. Özel günlükleri paylaşmayın.

```bash
systemctl is-active manu
systemctl is-enabled manu
arecord -l
aplay -l
sudo journalctl -u manu -b -n 50 --no-pager
```

## 01 · İlk adımlar

1. Güç kapalıyken NanoHat’ı takın. USB mikrofonu ve erişim noktası modunu destekleyen Wi-Fi adaptörünü bağlayın. Ses çıkışına aktif hoparlör takın.
2. Gücü açıp gözlerin görünmesini bekleyin. İlk kullanımda 02. bölümü izleyin. Sonraki açılışlarda Wi-Fi bağlantısını bekleyin.
3. “Wesh Manu” deyin veya K3’e basın. Nokta yanıp sönünce sorunuzu sorun ve kısa bir ara verin.

## 02 · Wi-Fi bağlantısı

1. Önce aistudio.google.com/apikey üzerinden uyumlu bir Gemini anahtarı alın. Radyoyu durdurup K1’e basın.
2. Ekrandaki QR kodu tarayın veya MANU-SETUP ağını seçin. İnternet olmadan bağlı kalmayı onaylayın. Ayarlar açılmazsa yeni kodu tarayın veya http://192.168.77.1 adresine gidin.
3. Ev ağının adını ve parolasını girin. Anahtarı Conversation bölümüne ekleyin. Kaydedip K2’ye basın. Bağlantı kurulurken gözler hemen geri gelir.

## 03 · Üç düğme

1. K1 ayarları açar. Radyo çalarken sesi on puan azaltır.
2. K2 ayarları kapatır ve dinlemeyi başlatır. Radyo çalarken sesi on puan artırır.
3. K3 beklemede konuşma başlatır. Etkinken yanıtı, düşünmeyi, radyoyu veya alarmı durdurur. Ayarlardan K2 ile çıkın.

## 04 · Gözleri anlamak

1. Yanıp sönen nokta MANU’nun dinlediğini gösterir. Bitirince duraklayın. Hemen yanıt almak için sona “réponds” ekleyin.
2. Kaşlar düşünme sırasında görünür. Gözlerin altındaki çubuklar sese göre hareket eder. MANU sizi duymuyorsa K3’e basın.
3. “Stop Manu” veya “Manu stop” konuşmayı bitirir. Conversation bölümünde özel bir durdurma sözü seçerseniz iki komutun da yerini alır.

## 05 · Ses seçimi

1. K1 → Voix et volume menüsünde Gemini sesini ve yanıt dilini seçin. Tarz menüsünün altındaki örneği okuyun.
2. Banlieue / verlan Fransızca argo kullanır. Franco-arabe Fransızcaya Arapça ifadeler katar. Yoğunluğu, karakteri ve tonlamayı ayarlayın.
3. Rythme et façon de parler bölümünde ses perdesini, ritmi ve yanıt uzunluğunu seçin. Gelişmiş ayarlarda mizahı ve alaycılığı düzenleyin. Kaydedip K2’ye basın.

## 06 · Konuşma hızı

1. Dil, üslup, yoğunluk, karakter, tonlama, ses perdesi ve ritim önerilen hızı belirler.
2. Vitesse de parole kaydırıcısını %70 ile %140 arasında ayarlayın. %100 özgün hızdır. Açıklamalar için %90 deneyin.
3. Tarz değiştirmeden önce kaydedin. Her bileşim kendi hızını hatırlar. Kişisel ayarlar önceliklidir. Radyo hızı değişmez.

## 07 · Ses profilleri

1. Conversation altında Profils vocaux seçin. Kişinin onayıyla Personnes bölümünde eğitimi başlatın. Sessiz bir yerde yönergeleri izleyin.
2. MANU emin değilse konuk profilini kullanabilir. Müziği kapatın ve tek başınıza konuşun. Gerekirse eğitimi tekrarlayın.
3. Her profilin sesini ve tercihlerini belirleyin. Geçmişi ve anıları gelişmiş ayarlardan yönetin. Grup içinde sırayla konuşun.

## 08 · Ses ve ekran

1. Audio et matériel altında USB mikrofonu ve ses çıkışını seçin. Düşük sesle başlayın. Mikrofon testi kısa bir kayıt yapar ve dinletir.
2. Mikrofonu hoparlörden uzaklaştırın. MANU kendi sözünü kesiyorsa kazancı azaltın. Sizi duymuyorsa yavaşça artırın.
3. Konuşma, alarm ve radyo sesini ayrı ayarlayın. Visage bölümünde göz şeklini, parlaklığı, kırpma sıklığını ve ifadeyi değiştirin.

## 09 · Alarm ve hatırlatma

1. Heure et réveils bölümünde saat dilimini doğrulayın. “Mets un minuteur de huit minutes” sekiz dakikalık sayaç başlatır.
2. Doğrudan ses modunda “20 Aralık 2027 saat 11:25’te dosyayı incelememi hatırlat” deyin. Tarihi, metni ve tekrarı doğrulayın.
3. K3 alarmı durdurur. “Encore cinq minutes” beş dakika erteler. Cihazı açık tutun. Önemli işler için yedek alarm kurun.

## 10 · Radyo ve müzik

1. Ad, tür, ülke veya dile göre istasyon isteyin. “Mets une radio de jazz au Japon” komutunu deneyin. Musique bölümünde favorileri ve dosyaları yönetin.
2. Yayın başlamazsa başka bir istasyon seçin. “Wesh Manu” deyin, ses azalınca “coupe la radio” deyin veya K3’e basın.
3. “Baisse ta voix” MANU’nun sesini, “Baisse le son” etkin kaynağın sesini azaltır. Radyoda K1 ve K2’yi kullanın.

## 11 · İnternette arama

1. Yer ve zaman belirtin. Doğrudan ses modunda “Cumartesi Nantes’ta yağmur yağacak mı?” diye sorun veya takımınızdan haber isteyin.
2. Kaynağı ve tarihi sorun. Sonuçlar eski veya hatalı olabilir.
3. “Yarın saat sekizde hava durumunu ve haberleri söyle, sonra RTL2’yi aç” deyin. Programı kontrol edin. Bilgiler çalışma anında alınır.

## 12 · Sorun giderme

1. Yanıt yoksa K3’ü ve ses testini deneyin. Diagnostic bölümünde ağı, anahtarı ve kotayı kontrol edin. Ağ değiştiyse 02. bölüme dönün.
2. Ekran karanlıksa gücü kontrol edin. NanoHat’ı yeniden takmadan önce gücü kesin. Hizmeti ve I²C bağlantısını kontrol ettirin.
3. MANU-SETUP varsayılan olarak açıktır. Yakındakiler geçmişe ve ayarlara erişebilir. K2 ile kapatın. Hassas bilgi vermeyin.

## 13 · Dil değiştirme

1. Türkçe için “Parle en turc”, Fransızcaya dönmek için “Reviens au français” deyin. Başlangıç dilini Langue de réponse bölümünde seçin.
2. İngiliz İngilizcesi veya Fas Arapçası isteyebilirsiniz. Lehçelerin doğruluğu Gemini’ye bağlıdır.
3. Tek bir çeviri için “İyi akşamlar sözünü İtalyancaya çevir” deyin. Konuşma dili kalıcı olarak değişmez.

## 14 · Türkçe konuşma

1. Profils vocaux konuşanı tanır ve Fransızcayı cihazda yazıya döker. Gemini metni alır ve Türkçe yanıt verebilir.
2. Türkçe konuşmak için K1 → Conversation → Reconnaissance → Audio direct seçin. Kaydedip K2’ye basın. Ses Gemini’ye gider ve yerel konuşmacı tanıma durur.
3. Yerel komutlar Fransızcadır. Lehçe anlaşılmıyorsa standart dili deneyin. Gerektiğinde K3’e basın.

## 15 · Görev dizisi

1. Heure et réveils bölümünde saati, günleri, tekrarı ve alarm sesini belirleyin.
2. En fazla 12 adım ekleyin. Zil, mesaj, hava durumu, bekleme, şaka, haber, soru, müzik ve durdurma seçeneklerini birleştirin.
3. İki dakika sonrasına bir deneme kurun. Sesi kontrol edin. Çevrimiçi ses için internet ve geçerli anahtar gerekir. K3 alarmı durdurur.

## 16 · Proje ve destek

1. K2’ye bastıktan sonra kodu tarayın veya adresi yazarak projeye ve güncellemelere ulaşın.
2. Yardım isterken sürümü ve bastığınız düğmeleri belirtin. Parolaları, anahtarları ve özel konuşmaları paylaşmayın.

[https://github.com/s00r1/MANU](https://github.com/s00r1/MANU)

[MIT](LICENSE) · [CHANGELOG](CHANGELOG.md)
