# CLAUDE.md - Mali Müşavir MCP Server

## Proje Hakkında
Türkiye mali müşavirlik ve muhasebe sistemlerine erişim sağlayan MCP sunucusu.
yargi-mcp projesinden ilham alınarak oluşturulmuştur.

## Mimari
- **FastMCP** framework'ü kullanılır
- Her veri kaynağı için ayrı modül (`*_module/`)
- Her modül: `__init__.py`, `client.py`, `models.py`
- `mcp_server_main.py` tüm modülleri birleştirir ve MCP araçlarını tanımlar

## Veri Kaynakları
1. Resmi Gazete (resmigazete.gov.tr)
2. Mevzuat Bilgi Sistemi (mevzuat.gov.tr)
3. GİB (gib.gov.tr)
4. İVD (ivd.gib.gov.tr)
5. Vergi Takvimi (gib.gov.tr)
6. SGK (sgk.gov.tr)
7. İŞKUR (iskur.gov.tr)
8. TÜRMOB (turmob.org.tr)
9. İSMMMO (ismmmo.org.tr)

## Kod Stili
- Python 3.11+ uyumlu
- Type hints kullanılır
- Pydantic modelleri veri doğrulama için
- Async/await pattern (httpx AsyncClient)
- Logging standart `logging` modülü ile
- Docstring'ler Türkçe ve İngilizce

## MCP Araç Kuralları
- Tüm araçlar `readOnlyHint: True` ve `openWorldHint: True` kullanır
- Hata yönetimi try/except ile yapılır
- Fallback statik veriler web scraping başarısız olduğunda kullanılır
- Markdown formatında yanıt döndürülür

## Test
```bash
python -m pytest tests/
```

## Dağıtım
- Docker: `docker build -t mali-musavir-mcp .`
- Railway: `railway up`
- pip: `pip install -e .`