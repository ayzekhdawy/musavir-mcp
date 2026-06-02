# Mali Müşavir MCP Server 🇹🇷

Türkiye mali müşavirlik ve muhasebe sistemlerine erişim sağlayan kapsamlı MCP (Model Context Protocol) sunucusu.

## 🎯 Özellikler

### 📰 Resmi Gazete Takibi
- Günlük bültenleri otomatik çekme
- Belge arama (kanun, tebliğ, yönetmelik, sirküler)
- Mali belgeleri otomatik filtreleme
- Tarih aralığı ile arama

### 📚 Mevzuat Bilgi Sistemi
- Kanun, KHK, yönetmelik arama
- Mali mevzuat odaklı arama
- Birleştirilmiş metin erişimi
- Madde bazlı sorgulama

### 💰 GİB (Gelir İdaresi Başkanlığı)
- Vergi sirküleri arama ve getirme
- İç genelgeler
- Vergi takvimi (beyanname ve ödeme tarihleri)
- Son sirküler listesi

### 🏢 İVD (İnteraktif Vergi Dairesi)
- e-Fatura mükellef sorgulama (VKN/TCKN)
- Mükellef unvan arama
- e-İrsaliye ve e-Defter mükellef kontrolü

### 🏥 SGK (Sosyal Güvenlik Kurumu)
- SGK genelgeleri arama
- Asgari ücret bilgileri (brüt/net/saatlik/günlük)
- Prim matrahı ve oranları
- İstihdam teşvikleri listesi

### 🏭 İŞKUR
- Duyuru arama
- İstihdam teşvik programları
- Kısa çalışma ödeneği bilgileri
- İşbaşı eğitim programları

### 📋 TÜRMOB
- Sirküler arama
- Pratik bilgiler (KDV oranları, stopaj, damga vergisi)
- 2025 yılı vergi tarifeleri
- İşveren maliyet hesaplamaları

### 📖 İSMMMO (İstanbul SMMM Odası)
- Pratik bilgiler rehberleri
- Mali rehber arama
- Duyurular
- Vergi, SGK, muhasebe pratik bilgileri

## 🚀 Kurulum

### pip ile kurulum

```bash
pip install mali-musavir-mcp
```

### uvx ile çalıştırma

```bash
uvx mali-musavir-mcp
```

### Kaynak kodundan kurulum

```bash
git clone https://github.com/ishakhedevi/mali-musavir-mcp.git
cd mali-musavir-mcp
pip install -e .
```

## ⚙️ Yapılandırma

### Claude Desktop

`claude_desktop_config.json` dosyasına ekleyin:

```json
{
    "mcpServers": {
        "mali-musavir": {
            "command": "uvx",
            "args": ["mali-musavir-mcp"]
        }
    }
}
```

### Çevresel Değişkenler (Opsiyonel)

```bash
# GİB API (mükellef borç sorgulama için)
GIB_API_KEY=your_api_key
GIB_API_SECRET=your_api_secret

# İVD kimlik doğrulama (borç sorgulama için)
IVD_USERNAME=your_username
IVD_PASSWORD=your_password

# SGK Web Services
SGK_WS_USERNAME=your_username
SGK_WS_PASSWORD=your_password
```

## 🔧 MCP Araçları

| Araç | Açıklama |
|------|----------|
| `search_resmi_gazete` | Resmi Gazete'de belge arama |
| `get_daily_bulletin` | Günlük Resmi Gazete bültenleri |
| `get_recent_mali_changes` | Son N günün mali değişiklikleri |
| `search_mevzuat` | Mevzuat Bilgi Sistemi'nde arama |
| `search_tax_laws` | Mali mevzuat araması |
| `search_gib_sirkuler` | GİB sirküler arama |
| `get_tax_calendar` | Vergi takvimi bilgileri |
| `get_recent_gib_sirkuler` | Son GİB sirküleri |
| `check_efatura_taxpayer` | e-Fatura mükellef sorgulama |
| `search_efatura_taxpayers` | e-Fatura mükellef unvan arama |
| `search_sgk_genelge` | SGK genelge arama |
| `get_asgari_ucret` | Asgari ücret bilgileri |
| `get_prim_matrahi` | SGK prim matrahı ve oranları |
| `get_istihdam_tesvikleri` | İstihdam teşvikleri listesi |
| `search_iskur_duyuru` | İŞKUR duyuru arama |
| `get_iskur_tesvikleri` | İŞKUR teşvik programları |
| `search_turmob_sirkuler` | TÜRMOB sirküler arama |
| `get_turmob_pratik_bilgiler` | TÜRMOB pratik bilgileri |
| `search_ismmmo_rehber` | İSMMMO rehber arama |
| `get_ismmmo_pratik_bilgiler` | İSMMMO pratik bilgileri |
| `check_health` | Sunucu sağlık kontrolü |

## 📁 Proje Yapısı

```
mali-musavir-mcp/
├── mcp_server_main.py          # Ana MCP sunucu dosyası
├── app.py                       # ASGI uygulaması
├── asgi_app.py                  # Uzaktan dağıtım ASGI uygulaması
├── __main__.py                  # Paket giriş noktası
├── pyproject.toml               # Proje yapılandırması
├── Dockerfile                   # Docker imajı
├── railway.json                 # Railway dağıtım yapılandırması
├── resmi_gazete_module/         # Resmi Gazete modülü
│   ├── __init__.py
│   ├── client.py
│   └── models.py
├── mevzuat_module/              # Mevzuat modülü
│   ├── __init__.py
│   ├── client.py
│   └── models.py
├── gib_module/                  # GİB modülü
│   ├── __init__.py
│   ├── client.py
│   └── models.py
├── ivd_module/                  # İVD modülü
│   ├── __init__.py
│   ├── client.py
│   └── models.py
├── sgk_module/                  # SGK modülü
│   ├── __init__.py
│   ├── client.py
│   └── models.py
├── iskur_module/                # İŞKUR modülü
│   ├── __init__.py
│   ├── client.py
│   └── models.py
├── turmob_module/               # TÜRMOB modülü
│   ├── __init__.py
│   ├── client.py
│   └── models.py
└── ismmmo_module/               # İSMMMO modülü
    ├── __init__.py
    ├── client.py
    └── models.py
```

## 🐳 Docker ile Çalıştırma

```bash
# Docker imajı oluştur
docker build -t mali-musavir-mcp .

# Çalıştır
docker run -p 8080:8080 mali-musavir-mcp
```

## 🚀 Railway ile Dağıtım

```bash
# Railway CLI'yi kur
npm install -g @railway/cli

# Giriş yap
railway login

# Proje oluştur
railway init

# Dağıt
railway up
```

## 📝 Kullanım Örnekleri

### Resmi Gazete'de arama
```
Araç: search_resmi_gazete
Parametreler: anahtar_kelime="vergi tebliği", belge_turu="teblig"
```

### Vergi takvimi getir
```
Araç: get_tax_calendar
Parametreler: yil=2025
```

### e-Fatura mükellef sorgula
```
Araç: check_efatura_taxpayer
Parametreler: vergi_kimlik_no="1234567890"
```

### Asgari ücret bilgileri
```
Araç: get_asgari_ucret
Parametreler: yil=2025
```

### SGK prim oranları
```
Araç: get_prim_matrahi
Parametreler: yil=2025
```

### TÜRMOB pratik bilgileri
```
Araç: get_turmob_pratik_bilgiler
Parametreler: kategori="vergi"
```

## 🤝 Katkıda Bulunma

1. Bu repoyu fork edin
2. Yeni bir branch oluşturun (`git checkout -b feature/yeni-ozellik`)
3. Değişikliklerinizi commit edin (`git commit -m 'Yeni özellik eklendi'`)
4. Branch'inizi push edin (`git push origin feature/yeni-ozellik`)
5. Pull Request oluşturun

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakın.

## ⚠️ Sorumluluk Reddi

Bu araç, mali müşavirlik süreçlerinde yardımcı olmak için tasarlanmıştır. Vergi, SGK ve hukuki konularda profesyonel danışmanlık yerine geçmez. Resmi işlemler için ilgili kuruluşların resmi web sitelerini kontrol ediniz.

## 🔗 İlgili Projeler

- [yargi-mcp](https://github.com/saidsurucu/yargi-mcp) - Türk hukuk veritabanları MCP sunucusu (ilham kaynağı)
- [mevzuat-mcp](https://github.com/saidsurucu/mevzuat-mcp) - Mevzuat Bilgi Sistemi MCP sunucusu

## 📞 İletişim

- GitHub: [ishakhedevi](https://github.com/ishakhedevi)
- E-posta: ishakhedevi@gmail.com