# VividCore Reply Agent

[English](README.md) | **Türkçe**

Seçili X (Twitter) hesaplarının yeni tweetlerini çeker, her biri için Claude ile bir reply önerisi üretir ve onay için dashboard'a düşürür. Reply'ı sen kopyalayıp X'te elle atarsın; sistem hiçbir şeyi otomatik göndermez.

## Nasıl çalışır?

```mermaid
flowchart LR
    X[X API] -->|yeni tweetler| S[scraper.py]
    S --> A[agent.py]
    A -->|embedding| O[OpenAI]
    A <-->|benzer örnekler| DB[(Supabase + pgvector)]
    A -->|tweet + örnekler + web search| C[Claude]
    C -->|öneri: pending| DB
    DB <--> API[api.py]
    API <--> D[Dashboard]
    D -->|kopyala ve elle gönder| X2[X]
```

| Dosya | Görevi |
| --- | --- |
| `scraper.py` | Hesapların işlenmemiş son tweetini bulur |
| `agent.py` | Benzer örnekleri arar, Claude'a reply yazdırır |
| `api.py` | Dashboard'un bağlandığı FastAPI backend |
| `dashboard/` | React + Vite arayüzü |
| `schema.sql` | Supabase tabloları ve arama fonksiyonu |
| `seed_examples.py` | 90 örnek reply'ı veritabanına yükler |

## Kurulum (Windows)

**1. Programlar.** PowerShell'de çalıştır, sonra pencereyi kapatıp yeniden aç:

```powershell
winget install Python.Python.3.13
winget install OpenJS.NodeJS.LTS
winget install Git.Git
```

**2. Kurulum.** `kur.bat` dosyasına çift tıkla. Paketleri kurar, `.env` dosyasını oluşturup Not Defteri'nde açar.

**3. Key'ler.** `.env` içini doldur:

| Değişken | Nereden |
| --- | --- |
| `BRAND_HANDLE` | Reply'ları yazacak X hesabının adı (örn. `@your_handle`) |
| `SUPABASE_URL`, `SUPABASE_KEY` | Supabase proje ayarları (secret key) |
| `OPENAI_API_KEY` | platform.openai.com |
| `ANTHROPIC_API_KEY` | platform.claude.com |
| `TWITTER_*` | console.x.com |

**4. Veritabanı (sadece yeni bir Supabase projesinde).** `schema.sql` dosyasını SQL Editor'da çalıştır, ardından:

```powershell
venv\Scripts\python seed_examples.py
```

## Kullanım

- `baslat.bat`: API'yi ve dashboard'u açar (http://localhost:3000)
- `tara.bat`: yeni tweetleri çeker ve reply önerisi üretir

Taranan hesaplar `scraper.py` içindeki `TIER1` listesinde, reply'ların tonu `agent.py` içindeki prompt'ta.

## Güvenlik

`.env` git'e girmez; key'leri koda veya commit'e yazma. API yalnızca bu bilgisayardan erişilebilir (`127.0.0.1`), kimlik doğrulaması yoktur, internete açma.
