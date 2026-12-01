<div align="center">

# GenoPath

**Ruang kerja analisis variasi genetik berbasis FASTQ**

Menghubungkan data sequencing, reference genome, workflow bioinformatika, dan hasil analisis dalam satu aplikasi web.

</div>

---

## Tentang GenoPath

GenoPath adalah aplikasi bioinformatika berbasis web untuk membantu pengguna menjalankan dan meninjau analisis variasi genetik dari data sequencing berformat FASTQ. Aplikasi mengintegrasikan proses preprocessing, alignment terhadap reference genome, pemrosesan alignment, dan variant calling melalui workflow Nextflow.

GenoPath dirancang untuk mahasiswa, akademisi, dan peneliti yang membutuhkan alur kerja analisis varian DNA melalui antarmuka web, tanpa harus mengelola setiap tahapan pipeline secara manual melalui command line.

## Fitur

- **Autentikasi pengguna** untuk registrasi, login, dan pengelolaan sesi.
- **Unggah FASTQ** dengan validasi format dan batas ukuran berkas.
- **Konfigurasi analisis** untuk memilih reference genome, nama analisis, ploidy, dan ambang kualitas.
- **Pemantauan job** untuk melihat status analisis yang sedang berjalan maupun yang telah selesai.
- **Ringkasan hasil** yang menampilkan jumlah dan distribusi tipe varian.
- **Eksplorasi varian** melalui tabel dengan filter dan pagination.
- **Visualisasi hasil** untuk membantu meninjau distribusi varian berdasarkan posisi dan kualitas.
- **Ekspor hasil** dalam format VCF dan CSV.
- **FASTQ demo** yang disediakan sesuai reference yang dipilih, apabila aset demo tersedia pada server.

## Alur Analisis

GenoPath menggunakan workflow Nextflow DSL2 untuk mengatur tahapan analisis. Implementasi pipeline saat ini menerima data **single-end FASTQ**.

```mermaid
flowchart TD
    A["Unggah single-end FASTQ"] --> B["Validasi FASTQ"]
    B --> C["fastp: quality control dan preprocessing"]
    C --> D["Alignment ke reference genome dengan Bowtie2"]
    D --> E["SAMtools: sorting dan indexing BAM"]
    E --> F["BCFtools: mpileup dan variant calling"]
    F --> G["Filtering berdasarkan QUAL dan depth"]
    G --> H["Penyimpanan hasil analisis"]
    H --> I["Ringkasan, tabel, dan visualisasi"]
    I --> J["Ekspor VCF atau CSV"]
```

Secara ringkas, tahapan pipeline meliputi:

1. **Validasi input** untuk memeriksa berkas FASTQ sebelum diproses.
2. **Quality control** menggunakan `fastp`.
3. **Alignment** menggunakan Bowtie2 terhadap indeks reference yang telah disiapkan.
4. **Pemrosesan alignment** menggunakan SAMtools untuk sorting, pemeriksaan, dan indexing BAM.
5. **Variant calling** menggunakan BCFtools melalui `mpileup` dan `call`.
6. **Filtering** berdasarkan nilai QUAL dan read depth.
7. **Penyajian hasil** melalui ringkasan, tabel varian, visualisasi, serta ekspor VCF dan CSV.

Pipeline menggunakan reference FASTA dan indeks Bowtie2 yang disiapkan oleh operator. GenoPath tidak membangun indeks reference secara otomatis ketika job dijalankan.

## Reference Genome

Aplikasi menyediakan dua reference demo berikut.

| Organisme | Reference | Accession | Ploidy default |
|---|---|---|---:|
| *Escherichia coli* K-12 MG1655 | RefSeq | [`NC_000913.3`](https://www.ncbi.nlm.nih.gov/nuccore/NC_000913.3) | 1 |
| *Allium sativum* | Garlic.V2, kandidat reference turunan SLAF | [`GCA_014155895.2`](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_014155895.2/) | 2 |

Ploidy default mengikuti reference yang dipilih. Parameter ploidy tetap dapat disesuaikan oleh pengguna pada konfigurasi analisis.

**Catatan reference bawang putih:** Garlic.V2 yang digunakan GenoPath merupakan reference kandidat berbasis sekuens SLAF-derived, bukan representasi full genome *Allium sativum*. Hasil analisis perlu ditafsirkan sesuai cakupan dan karakteristik reference tersebut.

## Contoh Hasil Analisis

Berikut contoh job biologis yang telah dijalankan pada lingkungan demo GenoPath.

| Analisis | Reference | Ploidy | Hasil |
|---|---|---:|---:|
| *E. coli* K-12 MG1655 | NC_000913.3 | 1 | 0 varian lolos filter |
| Kandidat SLAF *A. sativum* | Garlic.V2 / GCA_014155895.2 | 2 | 1.417 varian |

Pada analisis *E. coli*, terdapat empat record pada raw VCF, tetapi tidak ada yang lolos filter depth minimum yang digunakan. Dengan demikian, angka nol menunjukkan **tidak ada varian yang lolos filter pada konfigurasi tersebut**, bukan bukti bahwa sampel tidak memiliki variasi biologis.

Angka hasil di atas merupakan keluaran job yang telah dijalankan, bukan data sintetis. Hasil tersebut merupakan contoh penggunaan aplikasi dan tidak dengan sendirinya menjadi validasi menyeluruh atas akurasi biologis reference atau pipeline.

## Teknologi

| Komponen | Teknologi |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend API | Python, FastAPI |
| Database | PostgreSQL, SQLAlchemy |
| Migrasi database | Alembic |
| Autentikasi | JWT dan Argon2 password hashing |
| Workflow orchestration | Nextflow DSL2 |
| Quality control | fastp |
| Alignment | Bowtie2 |
| BAM processing | SAMtools |
| Variant calling | BCFtools |

## Struktur Repository

```text
kelompok-01/
├── app/                  # Backend FastAPI, API, model, dan layanan
├── docs/                 # Dokumentasi teknis pendukung
├── frontend/             # Aplikasi web React dan TypeScript
├── migrations/           # Migrasi skema database Alembic
├── pipeline/             # Workflow Nextflow
├── scripts/              # Script pendukung dan utilitas
├── tests/                # Pengujian backend
├── pyproject.toml        # Konfigurasi dan dependency Python
├── requirements.txt     # Daftar dependency backend
└── README.md
```

## Menjalankan Aplikasi untuk Pengembangan

Panduan berikut menjelaskan fondasi pengembangan lokal. Menjalankan antarmuka dan API tidak otomatis menyiapkan reference genome, indeks Bowtie2, atau runtime analisis biologis.

### Prasyarat

- Git
- Python 3.11 atau lebih baru
- PostgreSQL
- Node.js dan npm yang kompatibel dengan Vite pada `frontend/package.json`
- Reference FASTA dan indeks Bowtie2 yang sesuai apabila akan menjalankan analisis biologis
- Nextflow dan executable bioinformatika yang dibutuhkan pipeline untuk eksekusi analisis

### 1. Clone repository

```bash
git clone https://github.com/Pembangunan-Perangkat-Lunak-BIF-IPB/kelompok-01.git
cd kelompok-01
```

### 2. Siapkan backend

Buat virtual environment dan instal dependency:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

Siapkan database PostgreSQL khusus untuk instalasi lokal. Setelah database dan kredensial dibuat, atur variabel lingkungan backend. Minimal, backend membutuhkan:

```dotenv
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE
GENOPATH_JWT_SECRET=GANTI_DENGAN_SECRET_ACAK_YANG_KUAT
```

`GENOPATH_JWT_SECRET` harus berupa secret acak yang kuat dan tidak boleh dibagikan atau dimasukkan ke repository. Jangan menggunakan contoh nilai atau kredensial produksi.

Jalankan migrasi pada database lokal yang telah disiapkan:

```bash
python -m alembic upgrade head
```

**Penting:** migrasi ditujukan untuk skema yang sesuai dengan riwayat Alembic proyek. Database yang sudah berisi data atau berasal dari versi GenoPath sebelumnya perlu diaudit terlebih dahulu. Jangan menjalankan migrasi pada database bersama atau database produksi tanpa rencana migrasi dan backup yang telah ditinjau.

Jalankan backend:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Dokumentasi API tersedia pada:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

### 3. Siapkan frontend

Buka terminal baru:

```bash
cd frontend
npm ci
npm run dev
```

Vite menjalankan frontend pada port `3000`. Konfigurasi pengembangan meneruskan request dengan prefix `/api` ke backend lokal pada `127.0.0.1:8000`.

Buka alamat yang ditampilkan oleh Vite di terminal.

### 4. Konfigurasi eksekusi pipeline biologis

Eksekusi pipeline dinonaktifkan secara default. Untuk menjalankan analisis biologis, operator perlu menyiapkan dan mengonfigurasi:

- Reference FASTA untuk setiap reference genome.
- Enam berkas indeks Bowtie2 yang sesuai dengan FASTA masing-masing.
- Nextflow versi `24.10.0` atau lebih baru.
- Executable `fastp`, `bowtie2`, `bowtie2-inspect`, `samtools`, dan `bcftools`.
- Alignment adapter yang digunakan oleh workflow.
- Direktori penyimpanan input, reference, dan output pipeline.
- Parameter pipeline dan batas sumber daya yang sesuai dengan kapasitas mesin.

Konfigurasi backend menggunakan variabel `GENOPATH_` yang didefinisikan pada `app/core/config.py`. Variabel penting untuk runtime pipeline meliputi `GENOPATH_PIPELINE_ENABLED`, `GENOPATH_REFERENCE_ROOT`, `GENOPATH_PIPELINE_ROOT`, `GENOPATH_PIPELINE_NEXTFLOW_EXECUTABLE`, `GENOPATH_PIPELINE_FASTP_EXECUTABLE`, `GENOPATH_PIPELINE_SAMTOOLS_EXECUTABLE`, `GENOPATH_PIPELINE_BCFTOOLS_EXECUTABLE`, `GENOPATH_PIPELINE_ALIGNMENT_STRATEGY`, dan `GENOPATH_PIPELINE_ALIGNMENT_ADAPTER`. Untuk strategi Bowtie2, `GENOPATH_PIPELINE_BOWTIE2_EXECUTABLE` dan `GENOPATH_PIPELINE_BOWTIE2_INSPECT_EXECUTABLE` juga harus menunjuk executable yang tersedia. Indeks Bowtie2 harus sesuai dengan reference yang dipilih.

Pipeline menggunakan profil Nextflow `local`. Eksekusi biologis saat ini membatasi jumlah thread job hingga empat. Gate eksekusi harus dibuka secara sadar setelah seluruh input, executable, indeks, dan kapasitas runtime diverifikasi. Jangan mengaktifkan mode sintetis sebagai pengganti validasi analisis biologis.

Aset reference dan FASTQ demo disimpan terpisah dari source code dan tidak otomatis tersedia setelah clone repository. Pastikan file yang dibutuhkan telah ditempatkan pada struktur direktori yang sesuai dengan metadata reference di database. FASTQ demo hanya dapat diunduh jika aset terkait tersedia pada server.

## Batasan dan Catatan Penggunaan

- **Input saat ini single-end FASTQ.** Paired-end FASTQ belum menjadi kemampuan aplikasi.
- Batas maksimum unggahan yang dikonfigurasi backend adalah 90 MiB per berkas. Untuk FASTQ terkompresi, batas ukuran hasil dekompresi dan validasi sumber daya juga berlaku.
- Reference Garlic.V2 merupakan kandidat reference berbasis SLAF-derived, bukan full genome *Allium sativum*.
- Reference FASTA, indeks Bowtie2, dan FASTQ demo merupakan aset runtime yang perlu disiapkan terpisah dari source code.
- Eksekusi job menggunakan background task dalam proses aplikasi. Ini bukan sistem antrean job terdistribusi yang tahan terhadap restart server.
- Hasil variant calling bergantung pada kualitas FASTQ, reference, parameter, dan konfigurasi pipeline. Hasil perlu ditafsirkan dalam konteks tersebut.
- GenoPath merupakan perangkat lunak analisis bioinformatika untuk eksplorasi data, bukan perangkat diagnosis klinis.


## Tim Pengembang

GenoPath dikembangkan sebagai proyek praktikum Bioinformatika IPB University.

<div align="center">
  <img src="frontend/src/assets/teampic.png" alt="Tim pengembang GenoPath" width="760">
  <p><em>Tim pengembang GenoPath</em></p>
</div>

| Kontributor | NIM |Peran |
|---|---|---|
| Roni Andripan | G0401241005 |Software Tester |
| Fajar Dhuha Zafran | G0401241009| Back-End Developer |
| Rafif Alfarrel Nugroho | G0401241015 | Project Manager |
| Azril Ilham Fajrian | G0401241020 | Front-End Developer |
| Aldo Rafiz Aprilian | G0401241051 | System Analyst |

## Referensi

1. NCBI RefSeq. *Escherichia coli* str. K-12 substr. MG1655, accession [`NC_000913.3`](https://www.ncbi.nlm.nih.gov/nuccore/NC_000913.3).
2. NCBI Assembly. *Allium sativum*, Garlic.V2, accession [`GCA_014155895.2`](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_014155895.2/).
3. Yang et al. (2024). “Revealing the Genetic Diversity and Population Structure of Garlic Resource Cultivars and Screening of Core Cultivars Based on Specific Length Amplified Fragment Sequencing (SLAF-Seq).” *Genes*, 15(9), 1135. [https://doi.org/10.3390/genes15091135](https://doi.org/10.3390/genes15091135).

## Lisensi

GenoPath dilisensikan di bawah [MIT License](LICENSE).

Copyright (c) 2026 GenoPath Contributors.

Lisensi ini berlaku untuk kode sumber GenoPath. Dataset, reference genome, dependency, dan aset pihak ketiga tetap mengikuti ketentuan lisensi atau penggunaan dari masing-masing sumber.
