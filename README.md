# Market Sentiment Web App

Aplikasi web berbasis Flask untuk memantau sentimen pasar valuta asing dan emas secara real-time berdasarkan analisis berita finansial.

Aplikasi mengagregasi berita pasar terkini untuk berbagai pasangan mata uang utama, menghitung skor polaritas sentimen, dan menyajikannya dalam bentuk persentase probabilitas arah pergerakan harga.

![Preview Aplikasi](docs/screenshots/preview.png)

## Fitur Utama

- Pemantauan sentimen untuk 8 pasangan mata uang utama: XAUUSD, EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, NZDUSD, dan USDCHF.
- Kalkulasi rasio persentase Buy, Sell, dan Sideways.
- Ticker berita finansial terkini dengan tautan artikel sumber.
- Pembaruan otomatis (auto-refresh) berkala.
- Antarmuka responsif bertema gelap yang dioptimalkan untuk desktop maupun perangkat seluler.

![Detail Tampilan](docs/screenshots/detail.png)

## Instalasi

### Prasyarat

- Python 3.8 atau lebih baru
- pip

### Langkah Pemasangan

1. Clone repositori:
   ```bash
   git clone https://github.com/IlhamXkyo/sentimen-forex-web.git
   cd sentimen-forex-web
   ```

2. Buat dan aktifkan virtual environment:
   ```bash
   python -m venv venv
   # Di Windows:
   venv\Scripts\activate
   # Di Linux/macOS:
   source venv/bin/activate
   ```

3. Pasang paket dependensi:
   ```bash
   pip install -r requirements.txt
   ```

4. Konfigurasi API Key:
   Salin berkas konfigurasi lingkungan dan masukkan kunci API Alpha Vantage:
   ```bash
   cp .env.example .env
   ```
   Isi parameter `ALPHA_VANTAGE_KEY` di dalam berkas `.env`.

5. Jalankan server aplikasi:
   ```bash
   python app.py
   ```
   Buka peramban di `http://localhost:5000`.

## Struktur Direktori

```text
sentimen-forex-web/
├── docs/
│   └── screenshots/     # Tangkapan layar antarmuka aplikasi
├── templates/           # Berkas template Jinja2 HTML
├── .env.example         # Template variabel lingkungan
├── .gitignore           # Konfigurasi pengabaian file Git
├── app.py               # Server Flask utama dan penanganan rute
├── LICENSE              # Lisensi open source MIT
├── README.md            # Dokumentasi proyek
└── requirements.txt     # Daftar dependensi Python
```

## Batasan dan Transparansi Data

- **Harga simulasi**: `get_current_price()` menghasilkan angka acak di sekitar harga dasar statis untuk tampilan dashboard (bukan harga live broker). API menandai ini dengan `price_source: "simulated"`.
- **Fallback sentimen**: Jika kunci Alpha Vantage tidak diisi (`demo`) atau terkena rate limit, endpoint mengembalikan nilai default `40/35/25` dengan penanda `sentiment_source: "simulated_fallback"` di API dan antarmuka.
- Aplikasi ini membutuhkan server Flask lokal (`python app.py`) dan tidak dijalankan sebagai situs statis GitHub Pages.
- Mode debug Flask nonaktif secara default (`FLASK_DEBUG=false`) dan server mengikat ke `127.0.0.1` demi keamanan lokal.

## Pengujian

```bash
python -m unittest discover -s tests -v
```

## Lisensi

Didistribusikan di bawah lisensi MIT. Lihat berkas `LICENSE` untuk informasi lebih lanjut.
