#!/usr/bin/env python3
"""Mali Müşavir MCP Server - Türkiye Mali Müşavirlik Araçları.

Bu MCP sunucusu, Türk mali müşavirlik ve muhasebe sistemlerine erişim sağlar:
- Resmi Gazete takibi
- Mevzuat arama
- GİB sirküler ve vergi takvimi
- İVD mükellef sorgulama
- SGK genelge ve prim bilgileri
- İŞKUR duyuru ve teşvikler
- TÜRMOB sirküler ve pratik bilgiler
- İSMMMO rehber ve duyurular

Kullanım:
    # Doğrudan çalıştırma
    python mcp_server_main.py

    # uvx ile çalıştırma
    uvx mali-musavir-mcp

    # Claude Desktop yapılandırması
    {
        "mcpServers": {
            "mali-musavir": {
                "command": "uvx",
                "args": ["mali-musavir-mcp"]
            }
        }
    }
"""

import atexit
import logging
import os
from datetime import date, datetime
from typing import Optional

from fastmcp import FastMCP

# Modül importları
from resmi_gazete_module import ResmiGazeteClient
from resmi_gazete_module.models import (
    BelgeTuru,
    ResmiGazeteSearchRequest,
)
from mevzuat_module import MevzuatClient
from mevzuat_module.models import MevzuatSearchRequest, MevzuatTuru
from gib_module import GibClient
from gib_module.models import (
    GibSirkulerSearchRequest,
    SirkulerTuru,
)
from ivd_module import IvdClient
from ivd_module.models import FaturaDogrulama
from sgk_module import SgkClient
from sgk_module.models import SgkGenelgeSearchRequest
from iskur_module import IskurClient
from iskur_module.models import IskurDuyuruSearchRequest
from turmob_module import TurmobClient
from turmob_module.models import TurmobSirkulerSearchRequest
from ismmmo_module import IsmmmoClient
from ismmmo_module.models import IsmmmoRehberSearchRequest

# Logging yapılandırması
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# FastMCP sunucusu
app = FastMCP(
    name="Mali Müşavir MCP Server",
    version="0.1.0",
)

# İstemci örnekleri
resmi_gazete_client = ResmiGazeteClient()
mevzuat_client = MevzuatClient()
gib_client = GibClient()
ivd_client = IvdClient()
sgk_client = SgkClient()
iskur_client = IskurClient()
turmob_client = TurmobClient()
ismmmo_client = IsmmmoClient()


# ============================================================
# RESMİ GAZETE ARAÇLARI
# ============================================================


@app.tool(
    description=(
        "Resmi Gazete'de arama yapar. Kanun, tebliğ, yönetmelik, sirküler ve diğer "
        "resmi belgeleri aramak için kullanılır. Örnek: 'vergi tebliği', 'KHK', 'iş kanunu'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_resmi_gazete(
    anahtar_kelime: str,
    belge_turu: Optional[str] = None,
    baslangic_tarihi: Optional[str] = None,
    bitis_tarihi: Optional[str] = None,
    sayfa: int = 1,
) -> str:
    """Resmi Gazete'de belge arar.

    Args:
        anahtar_kelime: Aranacak anahtar kelime veya ifade.
        belge_turu: Belge türü filtresi (kanun, khk, cbk, yonetmelik, teblig, sirkuler, genelge, duyuru).
        baslangic_tarihi: Başlangıç tarihi (YYYY-MM-DD).
        bitis_tarihi: Bitiş tarihi (YYYY-MM-DD).
        sayfa: Sayfa numarası.
    """
    try:
        tur_map = {
            "kanun": BelgeTuru.KANUN,
            "khk": BelgeTuru.KANUN_HUKMUNDE_KARARNAME,
            "cbk": BelgeTuru.CUMHURBASKANLIKI_KARAR,
            "yonetmelik": BelgeTuru.YONETMELIK,
            "teblig": BelgeTuru.TEBLIG,
            "sirkuler": BelgeTuru.SIRKULER,
            "genelge": BelgeTuru.GENELGE,
            "duyuru": BelgeTuru.DUYURU,
        }

        request = ResmiGazeteSearchRequest(
            anahtar_kelime=anahtar_kelime,
            belge_turu=tur_map.get(belge_turu.lower()) if belge_turu else None,
            baslangic_tarihi=date.fromisoformat(baslangic_tarihi) if baslangic_tarihi else None,
            bitis_tarihi=date.fromisoformat(bitis_tarihi) if bitis_tarihi else None,
            sayfa=sayfa,
        )

        response = await resmi_gazete_client.search(request)

        result = f"# Resmi Gazete Arama Sonuçları\n\n"
        result += f"**Anahtar Kelime:** {response.toplam_sonuc} sonuç bulundu\n"
        result += f"**Sayfa:** {response.sayfa}/{response.toplam_sayfa}\n\n"

        for item in response.sonuclar:
            result += f"## {item.baslik}\n"
            result += f"- **Tarih:** {item.tarihi}\n"
            result += f"- **Tür:** {item.belge_turu}\n"
            if item.kurum:
                result += f"- **Kurum:** {item.kurum}\n"
            if item.detay_url:
                result += f"- **Detay:** {item.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"Resmi Gazete arama hatası: {e}")
        return f"❌ Resmi Gazete arama hatası: {str(e)}"


@app.tool(
    description=(
        "Belirli bir tarihte yayımlanan Resmi Gazete bültenlerini getirir. "
        "Günlük mevzuat değişikliklerini takip etmek için kullanılır. "
        "Örnek: '2025-01-15', 'bugün'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_daily_bulletin(tarih: Optional[str] = None) -> str:
    """Belirli bir tarihte yayımlanan Resmi Gazete bültenlerini getirir.

    Args:
        tarih: Hedef tarih (YYYY-MM-DD). Boş bırakılırsa bugünün tarihi kullanılır.
    """
    try:
        target_date = date.fromisoformat(tarih) if tarih else date.today()
        bultens = await resmi_gazete_client.get_daily_bulletin(target_date)

        result = f"# Resmi Gazete Bültenleri - {target_date.strftime('%d.%m.%Y')}\n\n"

        if not bultens:
            result += "Bu tarihte yayımlanmış bülten bulunamadı.\n"
            return result

        result += f"**Toplam:** {len(bultens)} belge\n\n"

        for item in bultens:
            result += f"## {item.baslik}\n"
            result += f"- **Sayı:** {item.sayi}\n"
            result += f"- **Tür:** {item.belge_turu}\n"
            if item.kurum:
                result += f"- **Kurum:** {item.kurum}\n"
            if item.detay_url:
                result += f"- **Detay:** {item.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"Günlük bülten hatası: {e}")
        return f"❌ Günlük bülten hatası: {str(e)}"


@app.tool(
    description=(
        "Son N gün içinde yayımlanan mali belgeleri getirir. "
        "Vergi, SGK, iş hukuku ve muhasebe ile ilgili Resmi Gazete belgelerini filtreler. "
        "Mali müşavirlerin günlük takibi için idealdir."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_recent_mali_changes(gun: int = 7) -> str:
    """Son N gün içinde yayımlanan mali belgeleri getirir.

    Args:
        gun: Geriye dönük gün sayısı (varsayılan: 7).
    """
    try:
        bultens = await resmi_gazete_client.get_recent_changes(days=gun)

        result = f"# Son {gun} Günün Mali Belgeleri\n\n"

        if not bultens:
            result += "Bu dönemde mali belge bulunamadı.\n"
            return result

        result += f"**Toplam:** {len(bultens)} mali belge\n\n"

        for item in bultens:
            result += f"## {item.baslik}\n"
            result += f"- **Tarih:** {item.tarihi}\n"
            result += f"- **Tür:** {item.belge_turu}\n"
            if item.kurum:
                result += f"- **Kurum:** {item.kurum}\n"
            if item.detay_url:
                result += f"- **Detay:** {item.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"Mali değişiklik hatası: {e}")
        return f"❌ Mali değişiklik hatası: {str(e)}"


# ============================================================
# MEVZUAT ARAÇLARI
# ============================================================


@app.tool(
    description=(
        "Mevzuat Bilgi Sistemi'nde (mevzuat.gov.tr) arama yapar. "
        "Kanun, KHK, yönetmelik, tebliğ ve diğer mevzuat metinlerini arar. "
        "Örnek: 'Gelir Vergisi Kanunu', 'Vergi Usul Kanunu', '6198 sayılı'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_mevzuat(
    anahtar_kelime: str,
    mevzuat_turu: Optional[str] = None,
    yil: Optional[int] = None,
    sayfa: int = 1,
) -> str:
    """Mevzuat Bilgi Sistemi'nde arama yapar.

    Args:
        anahtar_kelime: Aranacak anahtar kelime veya ifade.
        mevzuat_turu: Mevzuat türü filtresi (kanun, khk, cbk, yonetmelik, teblig, yonerge, genelge, butce_kanunu).
        yil: Yıl filtresi.
        sayfa: Sayfa numarası.
    """
    try:
        tur_map = {
            "kanun": MevzuatTuru.KANUN,
            "khk": MevzuatTuru.KHK,
            "cbk": MevzuatTuru.CUMHURBASKANLIKI_KARARNAME,
            "yonetmelik": MevzuatTuru.YONETMELIK,
            "teblig": MevzuatTuru.TEBLIG,
            "yonerge": MevzuatTuru.YONERGE,
            "genelge": MevzuatTuru.GENELGE,
            "butce_kanunu": MevzuatTuru.BUTCE_KANUNU,
        }

        request = MevzuatSearchRequest(
            anahtar_kelime=anahtar_kelime,
            mevzuat_turu=tur_map.get(mevzuat_turu.lower()) if mevzuat_turu else None,
            yil=yil,
            sayfa=sayfa,
        )

        response = await mevzuat_client.search(request)

        result = f"# Mevzuat Arama Sonuçları\n\n"
        result += f"**Anahtar Kelime:** {response.anahtar_kelime}\n"
        result += f"**Toplam:** {response.toplam_sonuc} sonuç\n\n"

        for item in response.sonuclar:
            baslik = item.get("baslik", "Başlık belirtilmemiş")
            result += f"## {baslik}\n"
            result += f"- **Tür:** {item.get('tur', '')}\n"
            result += f"- **Tarih:** {item.get('tarih', '')}\n"
            if item.get("url"):
                result += f"- **Detay:** {item['url']}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"Mevzuat arama hatası: {e}")
        return f"❌ Mevzuat arama hatası: {str(e)}"


@app.tool(
    description=(
        "Mali mevzuat araması yapar. Vergi, muhasebe, SGK ve iş hukuku "
        "ile ilgili mevzuat metinlerini özellikle arar. "
        "Mali müşavirlerin mevzuat takibi için optimize edilmiştir."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_tax_laws(keyword: str, sayfa: int = 1) -> str:
    """Mali mevzuat araması yapar.

    Args:
        keyword: Arama anahtar kelimesi.
        sayfa: Sayfa numarası.
    """
    try:
        response = await mevzuat_client.search_tax_laws(keyword, sayfa)

        result = f"# Mali Mevzuat Arama Sonuçları\n\n"
        result += f"**Anahtar Kelime:** {response.anahtar_kelime}\n"
        result += f"**Toplam:** {response.toplam_sonuc} sonuç\n\n"

        for item in response.sonuclar:
            baslik = item.get("baslik", "Başlık belirtilmemiş")
            result += f"## {baslik}\n"
            result += f"- **Tür:** {item.get('tur', '')}\n"
            result += f"- **Tarih:** {item.get('tarih', '')}\n"
            if item.get("url"):
                result += f"- **Detay:** {item['url']}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"Mali mevzuat arama hatası: {e}")
        return f"❌ Mali mevzuat arama hatası: {str(e)}"


# ============================================================
# GİB ARAÇLARI
# ============================================================


@app.tool(
    description=(
        "GİB (Gelir İdaresi Başkanlığı) sirkülerlerinde arama yapar. "
        "Vergi sirküleri, iç genelgeler ve tebliğler arasından arama yapabilirsiniz. "
        "Örnek: 'KDV sirküleri', 'stopaj', 'beyanname'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_gib_sirkuler(
    anahtar_kelime: str,
    sirkuler_turu: Optional[str] = None,
    yil: Optional[int] = None,
    sayfa: int = 1,
) -> str:
    """GİB sirkülerlerinde arama yapar.

    Args:
        anahtar_kelime: Aranacak anahtar kelime veya ifade.
        sirkuler_turu: Sirküler türü (vergi_sirkuleri, ic_genelge, duyuru, teblig).
        yil: Yıl filtresi.
        sayfa: Sayfa numarası.
    """
    try:
        tur_map = {
            "vergi_sirkuleri": SirkulerTuru.VERGI_SIRKULERI,
            "ic_genelge": SirkulerTuru.ICGENELGE,
            "duyuru": SirkulerTuru.DUYURU,
            "teblig": SirkulerTuru.TEBLIG,
        }

        request = GibSirkulerSearchRequest(
            anahtar_kelime=anahtar_kelime,
            sirkuler_turu=tur_map.get(sirkuler_turu.lower()) if sirkuler_turu else None,
            yil=yil,
            sayfa=sayfa,
        )

        response = await gib_client.search_sirkuler(request)

        result = f"# GİB Sirküler Arama Sonuçları\n\n"
        result += f"**Toplam:** {response.toplam_sonuc} sonuç\n\n"

        for item in response.sonuclar:
            result += f"## {item.baslik}\n"
            if item.sirkuler_no:
                result += f"- **Sirküler No:** {item.sirkuler_no}\n"
            if item.tarih:
                result += f"- **Tarih:** {item.tarih}\n"
            result += f"- **Tür:** {item.turu}\n"
            if item.detay_url:
                result += f"- **Detay:** {item.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"GİB sirküler arama hatası: {e}")
        return f"❌ GİB sirküler arama hatası: {str(e)}"


@app.tool(
    description=(
        "Vergi takvimi bilgilerini getirir. Beyanname verme ve ödeme "
        "son tarihlerini gösterir. Mali müşavirlerin takip etmesi gereken "
        "tüm vergi dönemlerini içerir."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_tax_calendar(yil: Optional[int] = None) -> str:
    """Vergi takvimi bilgilerini getirir.

    Args:
        yil: Yıl (boş bırakılırsa cari yıl).
    """
    try:
        donemler = await gib_client.get_tax_calendar(yil)

        target_yil = yil or date.today().year
        result = f"# {target_yil} Yılı Vergi Takvimi\n\n"

        for donem in donemler:
            result += f"## {donem.ay} {donem.yil}\n\n"
            for oge in donem.ogeler:
                result += f"- **{oge.vergi_turu}**\n"
                result += f"  - Beyanname: {oge.beyanname_tarihi.strftime('%d.%m.%Y')}\n"
                result += f"  - Ödeme: {oge.odeme_tarihi.strftime('%d.%m.%Y')}\n"
                if oge.aciklama:
                    result += f"  - Not: {oge.aciklama}\n"
                if oge.mukellef_turu != "genel":
                    result += f"  - Mükellef Türü: {oge.mukellef_turu}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"Vergi takvimi hatası: {e}")
        return f"❌ Vergi takvimi hatası: {str(e)}"


@app.tool(
    description=(
        "Son yayımlanan GİB sirkülerlerini getirir. "
        "Vergi sirküleri ve iç genelgelerin güncel listesini sunar."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_recent_gib_sirkuler(limit: int = 10) -> str:
    """Son yayımlanan GİB sirkülerlerini getirir.

    Args:
        limit: Maksimum sirküler sayısı (varsayılan: 10).
    """
    try:
        sirkulerler = await gib_client.get_recent_sirkuler(limit)

        result = f"# Son {limit} GİB Sirküleri\n\n"

        for s in sirkulerler:
            result += f"## {s.baslik}\n"
            if s.sirkuler_no:
                result += f"- **Sirküler No:** {s.sirkuler_no}\n"
            if s.tarih:
                result += f"- **Tarih:** {s.tarih}\n"
            if s.detay_url:
                result += f"- **Detay:** {s.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"Son sirküler hatası: {e}")
        return f"❌ Son sirküler hatası: {str(e)}"


# ============================================================
# İVD ARAÇLARI
# ============================================================


@app.tool(
    description=(
        "Vergi Kimlik Numarası (VKN/TCKN) ile e-Fatura mükellef sorgulaması yapar. "
        "Bir kişinin veya kuruluşun e-Fatura, e-İrsaliye ve e-Defter mükellefiyetini kontrol eder. "
        "Örnek: '1234567890' (10 haneli VKN) veya '12345678901' (11 haneli TCKN)"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def check_efatura_taxpayer(vergi_kimlik_no: str) -> str:
    """e-Fatura mükellef sorgulaması yapar.

    Args:
        vergi_kimlik_no: Vergi Kimlik Numarası (10 haneli VKN veya 11 haneli TCKN).
    """
    try:
        result = await ivd_client.check_efatura_taxpayer(vergi_kimlik_no)

        output = f"# e-Fatura Mükellef Sorgulama\n\n"
        output += f"**VKN/TCKN:** {result.vergi_kimlik_no}\n"

        if result.unvan:
            output += f"**Unvan:** {result.unvan}\n"
        if result.adi:
            output += f"**Ad:** {result.adi}\n"
        if result.soyadi:
            output += f"**Soyad:** {result.soyadi}\n"
        if result.vergi_dairesi:
            output += f"**Vergi Dairesi:** {result.vergi_dairesi}\n"
        if result.il:
            output += f"**İl:** {result.il}\n"
        if result.ilce:
            output += f"**İlçe:** {result.ilce}\n"
        if result.nace_kodu:
            output += f"**NACE Kodu:** {result.nace_kodu}\n"

        output += f"\n## Mükellefiyet Durumu\n"
        output += f"- **e-Fatura Mükellefi:** {'✅ Evet' if result.efatura_mukellef else '❌ Hayır'}\n"
        output += f"- **e-İrsaliye Mükellefi:** {'✅ Evet' if result.eirsaliye_mukellef else '❌ Hayır'}\n"
        output += f"- **e-Defter Mükellefi:** {'✅ Evet' if result.edefter_mukellef else '❌ Hayır'}\n"

        return output

    except Exception as e:
        logger.error(f"e-Fatura sorgulama hatası: {e}")
        return f"❌ e-Fatura sorgulama hatası: {str(e)}"


@app.tool(
    description=(
        "e-Fatura mükellefleri arasında unvan ile arama yapar. "
        "Bir şirket adına göre e-Fatura mükellefi olup olmadığını doğrular. "
        "Örnek: 'ABC Muhasebe', 'Koç Holding'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_efatura_taxpayers(unvan: str, il: Optional[str] = None) -> str:
    """e-Fatura mükellefleri arasında arama yapar.

    Args:
        unvan: Mükellef unvanında aranacak ifade.
        il: İl filtresi (opsiyonel).
    """
    try:
        results = await ivd_client.search_efatura_taxpayers(unvan, il)

        result = f"# e-Fatura Mükellef Arama Sonuçları\n\n"
        result += f"**Arama:** {unvan}"
        if il:
            result += f" (İl: {il})"
        result += f"\n**Toplam:** {len(results)} sonuç\n\n"

        for m in results:
            result += f"## {m.unvan or 'Bilinmiyor'}\n"
            result += f"- **VKN:** {m.vergi_kimlik_no}\n"
            if m.vergi_dairesi:
                result += f"- **Vergi Dairesi:** {m.vergi_dairesi}\n"
            if m.il:
                result += f"- **İl:** {m.il}\n"
            result += f"- **e-Fatura:** {'✅' if m.efatura_mukellef else '❌'}\n"
            result += f"- **e-İrsaliye:** {'✅' if m.eirsaliye_mukellef else '❌'}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"e-Fatura arama hatası: {e}")
        return f"❌ e-Fatura arama hatası: {str(e)}"


# ============================================================
# SGK ARAÇLARI
# ============================================================


@app.tool(
    description=(
        "SGK (Sosyal Güvenlik Kurumu) genelgelerinde arama yapar. "
        "SGK genelgeleri, işveren duyuruları ve prim değişikliklerini arar. "
        "Örnek: 'asgari ücret', 'prim matrahı', 'işveren'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_sgk_genelge(
    anahtar_kelime: str,
    yil: Optional[int] = None,
    sayfa: int = 1,
) -> str:
    """SGK genelgelerinde arama yapar.

    Args:
        anahtar_kelime: Aranacak anahtar kelime veya ifade.
        yil: Yıl filtresi.
        sayfa: Sayfa numarası.
    """
    try:
        request = SgkGenelgeSearchRequest(
            anahtar_kelime=anahtar_kelime,
            yil=yil,
            sayfa=sayfa,
        )

        response = await sgk_client.search_genelge(request)

        result = f"# SGK Genelge Arama Sonuçları\n\n"
        result += f"**Toplam:** {response.toplam_sonuc} sonuç\n\n"

        for item in response.sonuclar:
            result += f"## {item.baslik}\n"
            if item.genelge_no:
                result += f"- **Genelge No:** {item.genelge_no}\n"
            if item.tarih:
                result += f"- **Tarih:** {item.tarih}\n"
            if item.konu:
                result += f"- **Konu:** {item.konu}\n"
            if item.detay_url:
                result += f"- **Detay:** {item.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"SGK genelge arama hatası: {e}")
        return f"❌ SGK genelge arama hatası: {str(e)}"


@app.tool(
    description=(
        "Asgari ücret bilgilerini getirir. Brüt/net asgari ücret, "
        "saatlik/günlük ücret ve dönem bilgilerini içerir. "
        "Bordro hesaplamaları için temel veri kaynağıdır."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_asgari_ucret(yil: Optional[int] = None) -> str:
    """Asgari ücret bilgilerini getirir.

    Args:
        yil: Yıl (boş bırakılırsa cari yıl).
    """
    try:
        data = await sgk_client.get_asgari_ucret(yil)

        result = f"# Asgari Ücret Bilgileri - {data.yil}\n\n"
        result += f"| Özellik | Tutar |\n|---------|-------|\n"
        result += f"| Aylık Brüt | {data.aylik_brut:,.2f} TL |\n"
        result += f"| Aylık Net | {data.aylik_net:,.2f} TL |\n"
        result += f"| Saatlik Brüt | {data.saatlik_brut:,.2f} TL |\n"
        result += f"| Günlük Brüt | {data.gunluk_brut:,.2f} TL |\n"
        result += f"\n**Dönem:** {data.donem}\n"

        return result

    except Exception as e:
        logger.error(f"Asgari ücret hatası: {e}")
        return f"❌ Asgari ücret hatası: {str(e)}"


@app.tool(
    description=(
        "SGK prim matrahı ve oran bilgilerini getirir. "
        "İşçi/işveren SGK prim oranları, işsizlik sigortası oranları "
        "ve prim matrahı sınırlarını içerir. "
        "Bordro hesaplamaları için kritik veri kaynağıdır."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_prim_matrahi(yil: Optional[int] = None) -> str:
    """SGK prim matrahı ve oran bilgilerini getirir.

    Args:
        yil: Yıl (boş bırakılırsa cari yıl).
    """
    try:
        data = await sgk_client.get_prim_matrahi(yil)

        result = f"# SGK Prim Matrahı ve Oranları - {data.yil}\n\n"
        result += f"## Prim Matrahı Sınırları\n\n"
        result += f"| Özellik | Tutar |\n|---------|-------|\n"
        result += f"| Asgari Prim Matrahı | {data.asgari_prim_matrahi:,.2f} TL |\n"
        result += f"| Üst Sınır Prim Matrahı | {data.ust_sinir_prim_matrahi:,.2f} TL |\n"
        result += f"\n## Prim Oranları\n\n"
        result += f"| Prim Türü | Oran |\n|-----------|------|\n"
        result += f"| SGK İşçi Primi | %{data.sgk_isci_premi} |\n"
        result += f"| SGK İşveren Primi | %{data.sgk_isveren_premi} |\n"
        result += f"| İşsizlik İşçi Primi | %{data.issizlik_isci_premi} |\n"
        result += f"| İşsizlik İşveren Primi | %{data.issizlik_isveren_premi} |\n"

        return result

    except Exception as e:
        logger.error(f"Prim matrahı hatası: {e}")
        return f"❌ Prim matrahı hatası: {str(e)}"


@app.tool(
    description=(
        "Güncel istihdam teşviklerini listeler. "
        "İşbaşı eğitim programı, genç istihdamı teşviği, kısa çalışma ödeneği "
        "ve SGK prim teşvikleri gibi programları içerir."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_istihdam_tesvikleri() -> str:
    """Güncel istihdam teşviklerini listeler."""
    try:
        tesvikler = await sgk_client.get_istihdam_tesvikleri()

        result = "# Güncel İstihdam Teşvikleri\n\n"

        for t in tesvikler:
            result += f"## {t.baslik}\n\n"
            result += f"{t.aciklama}\n\n"
            if t.destek_orani:
                result += f"- **Destek Oranı:** %{t.destek_orani}\n"
            if t.sure:
                result += f"- **Süre:** {t.sure}\n"
            if t.baslangic_tarihi and t.bitis_tarihi:
                result += f"- **Geçerlilik:** {t.baslangic_tarihi} - {t.bitis_tarihi}\n"
            if t.kosullar:
                result += f"\n**Koşullar:**\n"
                for k in t.kosullar:
                    result += f"- {k}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"İstihdam teşvik hatası: {e}")
        return f"❌ İstihdam teşvik hatası: {str(e)}"


# ============================================================
# İŞKUR ARAÇLARI
# ============================================================


@app.tool(
    description=(
        "İŞKUR duyurularında arama yapar. "
        "İstihdam teşvikleri, kısa çalışma ödeneği ve işbaşı eğitim programları "
        "hakkındaki duyuruları arar. "
        "Örnek: 'istihdam teşvik', 'kısa çalışma', 'işbaşı eğitim'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_iskur_duyuru(
    anahtar_kelime: str,
    kategori: Optional[str] = None,
    sayfa: int = 1,
) -> str:
    """İŞKUR duyurularında arama yapar.

    Args:
        anahtar_kelime: Aranacak anahtar kelime veya ifade.
        kategori: Duyuru kategorisi (teşvik, istihdam, eğitim).
        sayfa: Sayfa numarası.
    """
    try:
        request = IskurDuyuruSearchRequest(
            anahtar_kelime=anahtar_kelime,
            kategori=kategori,
            sayfa=sayfa,
        )

        response = await iskur_client.search_duyurular(request)

        result = f"# İŞKUR Duyuru Arama Sonuçları\n\n"
        result += f"**Toplam:** {response.toplam_sonuc} sonuç\n\n"

        for item in response.sonuclar:
            result += f"## {item.baslik}\n"
            if item.tarih:
                result += f"- **Tarih:** {item.tarih}\n"
            if item.kategori:
                result += f"- **Kategori:** {item.kategori}\n"
            if item.ozet:
                result += f"- **Özet:** {item.ozet}\n"
            if item.detay_url:
                result += f"- **Detay:** {item.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"İŞKUR duyuru arama hatası: {e}")
        return f"❌ İŞKUR duyuru arama hatası: {str(e)}"


@app.tool(
    description=(
        "İŞKUR istihdam teşvik programlarını getirir. "
        "İşbaşı eğitim programı, toplum yararına çalışma, "
        "genç istihdamı teşviği gibi programları listeler."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_iskur_tesvikleri() -> str:
    """İŞKUR istihdam teşvik programlarını getirir."""
    try:
        tesvikler = await iskur_client.get_istihdam_tesvikleri()

        result = "# İŞKUR İstihdam Teşvik Programları\n\n"

        for t in tesvikler:
            result += f"## {t.baslik}\n\n"
            result += f"{t.aciklama}\n\n"
            if t.destek_orani:
                result += f"- **Destek Oranı:** %{t.destek_orani}\n"
            if t.sure:
                result += f"- **Süre:** {t.sure}\n"
            if t.hedef_grup:
                result += f"- **Hedef Grup:** {t.hedef_grup}\n"
            if t.baslangic_tarihi and t.bitis_tarihi:
                result += f"- **Geçerlilik:** {t.baslangic_tarihi} - {t.bitis_tarihi}\n"
            if t.basvuru_kosullari:
                result += f"\n**Başvuru Koşulları:**\n"
                for k in t.basvuru_kosullari:
                    result += f"- {k}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"İŞKUR teşvik hatası: {e}")
        return f"❌ İŞKUR teşvik hatası: {str(e)}"


# ============================================================
# TÜRMOB ARAÇLARI
# ============================================================


@app.tool(
    description=(
        "TÜRMOB sirkülerlerinde arama yapar. "
        "Mali müşavirler için yayımlanan sirküler, genelge ve duyuruları arar. "
        "Örnek: 'muhasebe', 'denetim', 'finansal tablo'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_turmob_sirkuler(
    anahtar_kelime: str,
    yil: Optional[int] = None,
    sayfa: int = 1,
) -> str:
    """TÜRMOB sirkülerlerinde arama yapar.

    Args:
        anahtar_kelime: Aranacak anahtar kelime veya ifade.
        yil: Yıl filtresi.
        sayfa: Sayfa numarası.
    """
    try:
        request = TurmobSirkulerSearchRequest(
            anahtar_kelime=anahtar_kelime,
            yil=yil,
            sayfa=sayfa,
        )

        response = await turmob_client.search_sirkuler(request)

        result = f"# TÜRMOB Sirküler Arama Sonuçları\n\n"
        result += f"**Toplam:** {response.toplam_sonuc} sonuç\n\n"

        for item in response.sonuclar:
            result += f"## {item.baslik}\n"
            if item.sirkuler_no:
                result += f"- **Sirküler No:** {item.sirkuler_no}\n"
            if item.tarih:
                result += f"- **Tarih:** {item.tarih}\n"
            if item.konu:
                result += f"- **Konu:** {item.konu}\n"
            if item.detay_url:
                result += f"- **Detay:** {item.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"TÜRMOB sirküler arama hatası: {e}")
        return f"❌ TÜRMOB sirküler arama hatası: {str(e)}"


@app.tool(
    description=(
        "TÜRMOB pratik bilgilerini getirir. "
        "KDV oranları, stopaj oranları, damga vergisi, asgari geçim indirimi "
        "gibi mali müşavirlerin günlük ihtiyaç duyduğu pratik hesaplama bilgilerini sunar. "
        "Kategori: vergi, sgk, muhasebe, kdv, stopaj, damga_vergisi"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_turmob_pratik_bilgiler(
    kategori: Optional[str] = None,
) -> str:
    """TÜRMOB pratik bilgilerini getirir.

    Args:
        kategori: Kategori filtresi (vergi, sgk, muhasebe, kdv, stopaj, damga_vergisi).
    """
    try:
        bilgiler = await turmob_client.get_pratik_bilgiler(kategori)

        result = "# TÜRMOB Pratik Bilgiler\n\n"

        for b in bilgiler:
            result += f"{b.icerik}\n\n---\n\n"

        return result

    except Exception as e:
        logger.error(f"TÜRMOB pratik bilgi hatası: {e}")
        return f"❌ TÜRMOB pratik bilgi hatası: {str(e)}"


# ============================================================
# İSMMMO ARAÇLARI
# ============================================================


@app.tool(
    description=(
        "İSMMMO (İstanbul SMMM Odası) rehberlerinde arama yapar. "
        "Pratik bilgiler kitapçıkları, mali rehberler ve mevzuat açıklamaları arasından arama yapar. "
        "Örnek: 'beyanname', 'KDV', 'geçici vergi'"
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def search_ismmmo_rehber(
    anahtar_kelime: str,
    kategori: Optional[str] = None,
    yil: Optional[int] = None,
    sayfa: int = 1,
) -> str:
    """İSMMMO rehberlerinde arama yapar.

    Args:
        anahtar_kelime: Aranacak anahtar kelime veya ifade.
        kategori: Kategori filtresi (vergi, sgk, muhasebe, kdv, vb.).
        yil: Yıl filtresi.
        sayfa: Sayfa numarası.
    """
    try:
        request = IsmmmoRehberSearchRequest(
            anahtar_kelime=anahtar_kelime,
            kategori=kategori,
            yil=yil,
            sayfa=sayfa,
        )

        response = await ismmmo_client.search_rehber(request)

        result = f"# İSMMMO Rehber Arama Sonuçları\n\n"
        result += f"**Toplam:** {response.toplam_sonuc} sonuç\n\n"

        for item in response.sonuclar:
            result += f"## {item.baslik}\n"
            result += f"- **Kategori:** {item.kategori}\n"
            if item.yil:
                result += f"- **Yıl:** {item.yil}\n"
            if item.ozet:
                result += f"- **Özet:** {item.ozet}\n"
            if item.detay_url:
                result += f"- **Detay:** {item.detay_url}\n"
            result += "\n"

        return result

    except Exception as e:
        logger.error(f"İSMMMO rehber arama hatası: {e}")
        return f"❌ İSMMMO rehber arama hatası: {str(e)}"


@app.tool(
    description=(
        "İSMMMO pratik bilgilerini getirir. "
        "Mali müşavirler için hazırlanmış pratik bilgiler kitapçıklarına erişim sağlar. "
        "Vergi, SGK, muhasebe ve iş hukuku pratik bilgilerini içerir."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": True,
        "idempotentHint": True,
    },
)
async def get_ismmmo_pratik_bilgiler(
    kategori: Optional[str] = None,
) -> str:
    """İSMMMO pratik bilgilerini getirir.

    Args:
        kategori: Kategori filtresi (vergi, sgk, muhasebe, vb.).
    """
    try:
        bilgiler = await ismmmo_client.get_pratik_bilgiler(kategori)

        result = "# İSMMMO Pratik Bilgiler\n\n"

        for b in bilgiler:
            result += f"## {b.baslik}\n\n"
            result += f"**Kategori:** {b.kategori}\n"
            if b.yil:
                result += f"**Yıl:** {b.yil}\n"
            if b.ozet:
                result += f"\n{b.ozet}\n"
            if b.icerik:
                result += f"\n{b.icerik}\n"
            result += "\n---\n\n"

        return result

    except Exception as e:
        logger.error(f"İSMMMO pratik bilgi hatası: {e}")
        return f"❌ İSMMMO pratik bilgi hatası: {str(e)}"


# ============================================================
# SAĞLIK KONTROLÜ
# ============================================================


@app.tool(
    description=(
        "Mali Müşavir MCP sunucusunun sağlık durumunu kontrol eder. "
        "Tüm veri kaynaklarının erişilebilirliğini test eder."
    ),
    annotations={
        "readOnlyHint": True,
        "openWorldHint": False,
        "idempotentHint": True,
    },
)
async def check_health() -> str:
    """Sunucu sağlık kontrolünü gerçekleştirir."""
    results = {}

    # Her kaynağın erişilebilirliğini kontrol et
    sources = {
        "Resmi Gazete": resmi_gazete_client,
        "Mevzuat": mevzuat_client,
        "GİB": gib_client,
        "İVD": ivd_client,
        "SGK": sgk_client,
        "İŞKUR": iskur_client,
        "TÜRMOB": turmob_client,
        "İSMMMO": ismmmo_client,
    }

    for name, client in sources.items():
        try:
            # Basit bir HTTP bağlantı testi
            response = await client.http_client.get("/")
            status = "✅ Erişilebilir" if response.status_code < 500 else "❌ Hata"
            results[name] = f"{status} (HTTP {response.status_code})"
        except Exception as e:
            results[name] = f"❌ Bağlantı hatası: {str(e)[:50]}"

    result = "# Mali Müşavir MCP Sağlık Kontrolü\n\n"
    result += f"**Tarih:** {date.today().strftime('%d.%m.%Y')}\n"
    result += f"**Saat:** {datetime.now().strftime('%H:%M:%S')}\n\n"

    for name, status in results.items():
        result += f"- **{name}**: {status}\n"

    return result


# ============================================================
# TEMİZLİK VE BAŞLATMA
# ============================================================


async def perform_cleanup():
    """Tüm HTTP istemcilerini kapatır."""
    clients = [
        resmi_gazete_client,
        mevzuat_client,
        gib_client,
        ivd_client,
        sgk_client,
        iskur_client,
        turmob_client,
        ismmmo_client,
    ]

    for client in clients:
        try:
            await client.close()
        except Exception as e:
            logger.warning(f"İstemci kapatma hatası: {e}")


atexit.register(lambda: __import__("asyncio").run(perform_cleanup()))


def main():
    """Ana giriş noktası."""
    logger.info("Mali Müşavir MCP Server başlatılıyor...")
    app.run()


if __name__ == "__main__":
    main()