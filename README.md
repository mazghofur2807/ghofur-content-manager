# 🏢 Kantor Agent AI — Tim Sosmed Otomatis

Kantor berisi "karyawan" (agent AI berbasis Claude), masing-masing punya tugas sendiri:

| Karyawan | Jabatan | Tugas |
|---|---|---|
| Bu Direktur | Office Manager | Mengatur alur kerja seluruh tim |
| Budi | Content Strategist | Menyusun angle, pesan utama, audiens, nada |
| Sari | Copywriter | Menulis caption per platform |
| Dimas | Visual Designer | Membuat brief visual/gambar per platform |
| Rani | Hashtag & SEO | Memilih hashtag |
| Maya | QA & Compliance | Cek batas karakter & kata terlarang |
| Tono | Scheduler | Menentukan jam posting terbaik (WIB) |
| Andi / Citra / Eko / Fajar / Gita / Hana | Specialist Facebook / Instagram / LinkedIn / X / TikTok / YouTube | Upload ke platform masing-masing |
| Wulan | Analyst | Membuat laporan akhir |

## Cara pakai

```bash
pip install -r requirements.txt
cp .env.example .env        # isi ANTHROPIC_API_KEY dan token sosmed

# Simulasi (aman, tidak upload):
python main.py --topic "tips hemat listrik di rumah" --brand "Rumah Hemat"

# Pilih platform:
python main.py --topic "..." --platforms instagram,x,linkedin

# Upload sungguhan:
python main.py --topic "..." --publish
```

Tanpa `ANTHROPIC_API_KEY`, kantor tetap jalan dalam **mode MOCK** (pakai template) sehingga
alurnya bisa dites dulu. Hasil tersimpan di `output/<waktu>/posts.json` dan `report.md`.

## Status integrasi upload

- Facebook Page, Instagram (butuh `IMAGE_URL` publik), LinkedIn, X: sudah ada kode API.
- TikTok & YouTube: kerangka saja (butuh video + OAuth/approval) — isi di `office/uploaders.py`.
- Default selalu **dry-run**; upload nyata hanya dengan `--publish`.
- Jadwal dari Tono hanya dicatat. Untuk posting otomatis sesuai jam, jalankan lewat cron/Task Scheduler.

## Menambah karyawan

Buat kelas turunan `Agent` di `office/employees.py` (set `name`, `role`, `system`), lalu panggil
dari `Manager.run()` di `office/manager.py`.

Patuhi aturan tiap platform dan jangan spam; Anda bertanggung jawab atas konten yang diposting.
