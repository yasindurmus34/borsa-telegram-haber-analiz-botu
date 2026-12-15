# BIST Telegram News Digest

RSS akışlarındaki finans haberlerinin başlık ve kaynak bağlantılarını Telegram'da gösteren küçük bir Python botu. Bot haberleri kendi içinde analiz etmez, fiyat tahmini yapmaz ve yatırım tavsiyesi üretmez.

## Özellikler

- RSS ve Atom kaynaklarını okur; tek bir kaynak çalışmadığında diğerlerini kullanmaya devam eder.
- Başlıkları tekilleştirir ve kaynağın bağlantısıyla birlikte gösterir.
- Yalnızca .env içinde izin verilen Telegram sohbetine yanıt verir.
- Başlık ve bağlantı dışında haber metnini yeniden yayımlamaz.
- Python 3.11+ standart kütüphanesiyle çalışır; üçüncü taraf paket gerektirmez.

## Kurulum

1. Python 3.11 veya üzerini kurun.
2. Telegram'da BotFather ile bir bot oluşturun ve token'ı alın.
3. .env.example dosyasını .env adıyla kopyalayın. TELEGRAM_BOT_TOKEN alanını doldurun.
4. Telegram'da botunuza özel sohbetten /start gönderin.
5. Proje klasöründe python -m bistbot.chat_id komutunu çalıştırın. Yazdırılan sohbet kimliğini .env içindeki TELEGRAM_CHAT_ID alanına ekleyin.
6. RSS akışlarını RSS_FEEDS alanında virgülle ayırarak belirtin.
7. Botu başlatın:

    python -m bistbot.bot

Windows'ta isterseniz .venv oluşturabilirsiniz. .env dosyanızı veya bot token'ınızı GitHub'a yüklemeyin.

## Komutlar

- /haberler — kaynaklardan en fazla MAX_ARTICLES başlık getirir.
- /kaynaklar — yapılandırılmış kaynakların alan adlarını gösterir.
- /yardim — yardım mesajını gösterir.

Google News arama akışı .env.example içinde örnek olarak verilmiştir. İstediğiniz başka RSS/Atom URL'lerini de ekleyebilirsiniz. Akış içeriği kaynaklara aittir; kaynağın kullanım koşullarını ve atıf beklentilerini kontrol edin.

## Sınırlar

- Haberlerin doğruluğunu bağımsız olarak doğrulamaz.
- BIST verisi, teknik gösterge, sinyal, beklenti veya performans ölçümü sağlamaz.
- Ağ erişimi gerektirir; her akışın kullanılabilirliği ve yayın koşulları kaynağa bağlıdır.

## English

A small Python Telegram bot that reads configured RSS/Atom feeds and replies with headlines and source links. It does not analyze news, forecast prices, or provide investment advice. It uses only the Python 3.11+ standard library and only responds to the chat ID configured in .env.

See the setup and command sections above. Keep .env and the Telegram token out of Git.

