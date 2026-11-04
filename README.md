[README.md](https://github.com/user-attachments/files/34362317/README.md)
# BIST 100 Telegram Haber & Beklenti Botu

Haber kaynaklarını (Google News, Bloomberg HT, AA…) sürekli tarar, her haberi **Gemini** ile BIST 100'e etkisi
açısından analiz eder ve önemli olanları Telegram'dan anında bildirir. Ayrıca endeks verisiyle (Yahoo Finance)
birleştirip **yükseliş/düşüş beklentisi** üretir.

> ⚠️ Hiçbir sistem piyasa yönünü kesin bilemez. Bot "hata payını azaltmak" için aşağıdaki önlemleri alır
> ama çıktılar **yatırım tavsiyesi değildir**; kendi `/dogruluk` istatistiğini tutar, kararı bu orana göre verin.

## Kurulum

1. **Telegram botu:** Telegram'da `@BotFather` → `/newbot` → token'ı kopyalayın.
2. **Gemini anahtarı:** https://aistudio.google.com/apikey
3. `.env.example` dosyasını `.env` olarak kopyalayıp `TELEGRAM_BOT_TOKEN` ve `GEMINI_API_KEY` alanlarını doldurun.
4. Botu başlatın: `start_bot.bat` (çökerse kendiliğinden yeniden başlar).
5. Telegram'da botunuza `/start` yazın → bot **chat id**'nizi söyler → `.env` içindeki `TELEGRAM_CHAT_ID`'ye yazıp
   botu yeniden başlatın. (Bundan sonra bot yalnızca sizin sohbetinize cevap verir.)

Bilgisayar açılışında otomatik başlatmak için `start_bot.bat` kısayolunu `shell:startup` klasörüne koyabilirsiniz.
Bot yalnızca bilgisayar açıkken ve internet varken çalışır; 7/24 için bir sunucu/VPS'te çalıştırın.

## Komutlar
`/beklenti` `/piyasa` `/haberler` `/dogruluk` `/durum` `/yardim`

## Ne zaman mesaj gelir?
| Mesaj | Koşul |
|---|---|
| 🟢/🔴 Haber uyarısı | Gemini: etki ≥ 3/5, güven ≥ %65, BIST ilgisi ≥ %55, söylenti değil, haber ≤ 90 dk önce |
| 📊 Bülten | Hafta içi 09:45, 13:00, 18:15 (TSİ) |
| 📊 Beklenti değişti | Yön net biçimde değişirse (histerezisli) |
| 📈 Fiyat şoku | Endeks önceki kapanışa göre ±%1, 2, 3, 5'i geçerse (gün başına bir kez) |
| ⚠️ Sistem uyarısı | Bir görev 5 kez üst üste başarısız olur / Gemini çalışmaz |

## Hata payını azaltan önlemler
- **Çoklu doğrulama:** Aynı haber farklı kaynaklarda tekilleştirilir; farklı kaynak sayısı beklenti ağırlığını artırır.
- **Katı eşikler:** Uyarı için etki + güven + ilgi eşiklerinin hepsi sağlanmalı; söylenti/kulis haberleri uyarı üretmez.
- **Uydurmayı engelleme:** Model yalnızca verilen metne dayanır, çıktı şema ile zorlanır ve kod tarafında doğrulanır;
  geçersiz çıktı kabul edilmez.
- **Bayat haber engeli:** 90 dakikadan eski haberler için anlık uyarı gitmez, beklentide zamanla etkisi azalır.
- **Çelişki tespiti:** Haber ve teknik sinyaller çelişirse sinyal gücü düşürülür.
- **Dayanıklılık:** Her kaynak/görev bağımsız hata yakalar, yeniden dener, Telegram 429/ağ hatalarında geri çekilir;
  Gemini kapalıysa haberler 5 denemeye kadar bekletilir, sonra zayıf analize düşer (zayıf analiz asla uyarı üretmez).
- **Ölçüm:** Gönderilen her beklenti ≥4 saat sonraki gerçek fiyatla karşılaştırılır → `/dogruluk`.

## Test

```
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Notlar
- Seans saatleri 10:00–18:00 varsayılır; resmi tatiller dikkate alınmaz (tatilde fiyat verisi güncellenmez, bot bunu yok sayar).
- Eşikler ve aralıklar `.env` ile ayarlanabilir (`.env.example`).
- Günlükler: `logs/bot.log`, veritabanı: `data/bot.sqlite3`.
