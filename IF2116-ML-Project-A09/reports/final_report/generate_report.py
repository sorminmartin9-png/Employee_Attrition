"""Generate the Indonesian final report from the project's saved experiment outputs."""
from __future__ import annotations

import csv
import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = Path(__file__).resolve().parent
PDF_PATH = REPORT_DIR / "laporan_final.pdf"
TABLES = ROOT / "results" / "tables"
EVALUATION = ROOT / "results" / "evaluation"
FIGURES = ROOT / "results" / "figures"

INK = "#172238"
MUTED = "#58677b"
ACCENT = "#2257a5"
PALE = "#edf3fb"
GRID = "#d7dfeb"
GREEN = "#55a86b"
LAYOUT_BOTTOM: dict[int, float] = {}
CURRENT_PAGE = 0

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titleweight": "bold",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def read_csv(name: str) -> list[dict[str, str]]:
    with (TABLES / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def new_page(pdf: PdfPages, page: int, heading: str | None = None):
    global CURRENT_PAGE
    CURRENT_PAGE = page
    LAYOUT_BOTTOM[page] = 1.0
    fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
    ax = fig.add_axes([0.075, 0.065, 0.85, 0.87])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    if heading:
        ax.text(0, 1.025, "IF2116  /  W09  /  A09", fontsize=8, color=MUTED,
                transform=ax.transAxes, va="top")
        ax.text(1, 1.025, heading, fontsize=8, color=MUTED, ha="right",
                transform=ax.transAxes, va="top")
        ax.plot([0, 1], [1.005, 1.005], color=GRID, lw=0.8, transform=ax.transAxes, clip_on=False)
        fig.text(0.925, 0.035, f"{page:02d}", ha="right", fontsize=8, color=MUTED)
    return fig, ax


def section(ax, number: int, title: str, y: float, subtitle: str | None = None) -> float:
    ax.text(0, y, f"{number:02d}", fontsize=10, weight="bold", color=ACCENT,
            transform=ax.transAxes, va="top")
    ax.text(0.055, y, title, fontsize=15, weight="bold", color=INK,
            transform=ax.transAxes, va="top")
    y -= 0.042
    ax.plot([0.055, 0.98], [y, y], color=ACCENT, lw=1.2, transform=ax.transAxes)
    y -= 0.025
    if subtitle:
        y = paragraph(ax, subtitle, y, fontsize=9.5, color=MUTED, width=105)
    return y


def paragraph(ax, text: str, y: float, *, fontsize: float = 10, color: str = INK,
              width: int = 100, x: float = 0.02, spacing: float = 1.35) -> float:
    lines = textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False)
    if not lines:
        return y - 0.015
    ax.text(x, y, "\n".join(lines), fontsize=fontsize, color=color, linespacing=spacing,
            transform=ax.transAxes, va="top")
    bottom = y - 0.0195 * len(lines) * spacing - 0.014
    LAYOUT_BOTTOM[CURRENT_PAGE] = min(LAYOUT_BOTTOM[CURRENT_PAGE], bottom)
    return bottom


def bullets(ax, items: list[str], y: float, *, fontsize: float = 9.7, width: int = 95) -> float:
    for item in items:
        wrapped = textwrap.wrap(item, width=width, subsequent_indent="   ",
                                break_long_words=False, break_on_hyphens=False)
        ax.text(0.025, y, "• " + "\n".join(wrapped), fontsize=fontsize, color=INK,
                linespacing=1.3, transform=ax.transAxes, va="top")
        y -= 0.019 * len(wrapped) * 1.3 + 0.013
    LAYOUT_BOTTOM[CURRENT_PAGE] = min(LAYOUT_BOTTOM[CURRENT_PAGE], y)
    return y


def draw_table(ax, y: float, number: int, title: str, columns: list[str],
               rows: list[list[str]], explanation: str, *, widths: list[float] | None = None,
               fontsize: float = 7.4) -> float:
    ax.text(0.02, y, f"Tabel {number}. {title}", fontsize=9.3, weight="bold",
            color=INK, transform=ax.transAxes, va="top")
    y -= 0.03
    height = 0.023 * (len(rows) + 1)
    table = ax.table(cellText=rows, colLabels=columns, colWidths=widths,
                     bbox=[0.02, y - height, 0.96, height], cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(fontsize)
    for (row, _), cell in table.get_celld().items():
        cell.set_edgecolor(GRID)
        cell.set_linewidth(0.5)
        cell.PAD = 0.35
        if row == 0:
            cell.set_facecolor(ACCENT)
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        else:
            cell.set_facecolor("white" if row % 2 else PALE)
            cell.get_text().set_color(INK)
    y -= height + 0.018
    y = paragraph(ax, f"Keterangan: {explanation}", y, fontsize=8.5, color=MUTED, width=110)
    LAYOUT_BOTTOM[CURRENT_PAGE] = min(LAYOUT_BOTTOM[CURRENT_PAGE], y)
    return y


def draw_image(ax, y: float, number: int, title: str, image_path: Path,
               explanation: str, *, height: float, width: float = 0.95,
               left: float = 0.025) -> float:
    ax.text(0.02, y, f"Gambar {number}. {title}", fontsize=9.3, weight="bold",
            color=INK, transform=ax.transAxes, va="top")
    y -= 0.032
    image = plt.imread(image_path)
    ax.imshow(image, extent=[left, left + width, y - height, y], aspect="auto",
              transform=ax.transAxes, zorder=2)
    y -= height + 0.015
    y = paragraph(ax, f"Keterangan: {explanation}", y, fontsize=8.5, color=MUTED, width=110)
    LAYOUT_BOTTOM[CURRENT_PAGE] = min(LAYOUT_BOTTOM[CURRENT_PAGE], y)
    return y


def build_report() -> None:
    split = read_json(ROOT / "data" / "processed" / "split_info.json")
    evaluation = read_json(EVALUATION / "evaluasi_test.json")
    m2 = read_csv("m2_perbandingan_model_fitur.csv")
    tuning = read_csv("m3_hasil_tuning.csv")
    stages = read_csv("m3_perbandingan_bertahap.csv")
    final_rows = evaluation["hasil"]

    # Cover
    fig, ax = new_page(None, 1)
    def mid(y, text, size, color=INK, bold=False):
        ax.text(0.5, y, text, ha="center", fontsize=size, color=color,
                weight="bold" if bold else "normal", transform=ax.transAxes)
    mid(0.96, "LAPORAN AKHIR  |  PEMBELAJARAN MESIN", 11, ACCENT, True)
    mid(0.90, "Prediksi Employee Attrition", 24, INK, True)
    mid(0.86, "Eksperimen klasifikasi dan evaluasi model", 12, MUTED)
    logo = plt.imread(REPORT_DIR / "logo.png")
    h = 0.27
    w = h * (11.69 * 0.87) / (8.27 * 0.85) * logo.shape[1] / logo.shape[0]
    box = ax.inset_axes([0.5 - w / 2, 0.53, w, h])
    box.imshow(logo)
    box.axis("off")
    mid(0.43, "Disusun oleh", 10, MUTED)
    mid(0.39, "Martin Sormin", 15, INK, True)
    mid(0.355, "NIM 231113035", 11)
    mid(0.27, "Kelompok A09  ·  Project ID W09", 11, INK, True)
    mid(0.235, "IF2116 Pembelajaran Mesin", 11)
    mid(0.15, "Repositori", 9, MUTED)
    url = "https://github.com/sorminmartin9-png/Employee_Attrition/tree/main/IF2116-ML-Project-A09"
    ax.text(0.5, 0.122, url, ha="center", fontsize=8, color=ACCENT, url=url, transform=ax.transAxes)
    mid(0.03, "2026", 11, INK, True)
    with PdfPages(PDF_PATH) as pdf:
        pdf.infodict()["Title"] = "Laporan Akhir IF2116 - Prediksi Employee Attrition"
        pdf.infodict()["Author"] = "Martin Sormin"
        pdf.infodict()["Subject"] = "Laporan berdasarkan eksperimen tersimpan, Project ID W09"
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Table of contents
        fig, ax = new_page(pdf, 2, "DAFTAR ISI")
        ax.text(0, 0.98, "Daftar Isi", fontsize=22, weight="bold", color=INK, transform=ax.transAxes)
        toc = [
            ("01", "Ringkasan eksekutif", "03"),
            ("02", "Latar belakang", "03"),
            ("03", "Rumusan masalah", "04"),
            ("04", "Tujuan, pertanyaan, dan ruang lingkup", "04"),
            ("05", "Dataset dan pembagian data", "05"),
            ("06", "Pemahaman data dan EDA", "06"),
            ("07", "Preprocessing dan pencegahan kebocoran", "07"),
            ("08", "Feature engineering", "07"),
            ("09", "Metodologi eksperimen", "08"),
            ("10", "Baseline dan kandidat model", "09"),
            ("11", "Eksperimen lanjutan dan tuning", "10"),
            ("12", "Evaluasi final dan pembahasan", "11–14"),
            ("13", "Kesimpulan dan rekomendasi", "15"),
            ("", "Referensi", "16"),
        ]
        y = 0.92
        for num, title, page in toc:
            ax.text(0.03, y, num, fontsize=10, weight="bold", color=ACCENT, transform=ax.transAxes)
            ax.text(0.12, y, title, fontsize=10.5, color=INK, transform=ax.transAxes)
            ax.text(0.93, y, page, fontsize=9.5, color=MUTED, ha="right", transform=ax.transAxes)
            ax.plot([0.12, 0.93], [y - 0.018, y - 0.018], color=GRID, lw=0.45, transform=ax.transAxes)
            y -= 0.052
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 3: Sections 1-2
        fig, ax = new_page(pdf, 3, "RINGKASAN")
        y = section(ax, 1, "Ringkasan Eksekutif", 0.98)
        y = paragraph(ax,
                      "Proyek ini membandingkan model klasifikasi untuk mengidentifikasi karyawan berlabel "
                      "Attrition=Yes pada dataset IBM HR Analytics. Protokol kelompok menggunakan split "
                      "stratified 80:20, validasi silang pada data training, serta satu evaluasi final pada "
                      "data test setelah konfigurasi dicatat [2, 3].",
                      y)
        y = paragraph(ax,
                      f"Pada data test (n={evaluation['data_test']['n']}, positif={evaluation['data_test']['resign']}), "
                      "model final Logistic Regression dengan threshold 0.41 menghasilkan accuracy 0.8571, "
                      "precision 0.5676, recall 0.4468, F1 0.5000, ROC-AUC 0.8262, dan PR-AUC 0.5801.",
                      y)
        y = paragraph(ax,
                      "Hasilnya tidak menunjukkan keunggulan pada semua metrik. Titik awal M2 pada threshold "
                      "0.50 memperoleh F1 0.5263 dan accuracy 0.8776; model final memiliki recall lebih tinggi "
                      "(0.4468 dibanding 0.4255), tetapi precision dan F1 lebih rendah. Karena itu, kesimpulan "
                      "utama adalah adanya trade-off, bukan pemenang universal.",
                      y)
        y = section(ax, 2, "Latar Belakang", y - 0.02)
        y = paragraph(ax,
                      "Attrition dapat meningkatkan biaya rekrutmen dan menghilangkan pengetahuan organisasi. "
                      "Model klasifikasi dapat membantu mengidentifikasi pola pada data historis, tetapi skor "
                      "prediksi tidak menjelaskan sebab-akibat dan tidak dengan sendirinya menjadi dasar "
                      "keputusan terhadap karyawan.",
                      y)
        y = paragraph(ax,
                      "Dataset memiliki kelas yang tidak seimbang (sekitar 16% label Yes). Oleh karena itu, "
                      "laporan menafsirkan recall, precision, F1, ROC-AUC, dan PR-AUC bersama accuracy; "
                      "accuracy tinggi saja dapat menutupi kegagalan mengenali kelas resign [1, 7].",
                      y)
        y = paragraph(ax,
                      "Fokus proyek adalah eksperimen akademik pada satu dataset benchmark, bukan penerapan "
                      "operasional HR. Hasil perlu dibaca bersama keterbatasan ukuran data, sumber, dan "
                      "validasi eksternal.",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 4: Sections 3-4
        fig, ax = new_page(pdf, 4, "TUJUAN DAN RUANG LINGKUP")
        y = section(ax, 3, "Rumusan Masalah", 0.98)
        y = paragraph(ax,
                      "Masalah yang dipelajari adalah klasifikasi biner terhadap label Attrition. Kelas positif "
                      "adalah Yes (karyawan keluar) dan kelas negatif adalah No. Tantangan utamanya adalah "
                      "kelas positif yang minoritas dan konsekuensi berbeda dari false positive serta false "
                      "negative.",
                      y)
        y = bullets(ax, [
            "Apakah fitur turunan dan kelompok fitur tambahan memberi manfaat yang konsisten dibanding baseline?",
            "Bagaimana beberapa keluarga model bekerja di bawah protokol validasi yang sama?",
            "Apa trade-off precision dan recall ketika threshold klasifikasi disesuaikan?",
            "Seberapa besar ketidakpastian hasil evaluasi akhir pada data test yang kecil?",
        ], y)
        y = section(ax, 4, "Tujuan, Pertanyaan, dan Ruang Lingkup", y - 0.02)
        y = bullets(ax, [
            "Menyusun baseline dan membandingkan kandidat Logistic Regression, Random Forest, Gradient Boosting, serta model pembanding lain yang tercatat di notebook.",
            "Mengevaluasi fitur M1–M3, termasuk pengelompokan fitur dan eksperimen threshold, tanpa memakai data test untuk seleksi.",
            "Melaporkan hasil dengan metrik yang sesuai untuk kelas tidak seimbang dan membandingkan ketidakpastian bootstrap.",
            "Membatasi klaim pada dataset dan protokol yang digunakan; tidak mengklaim generalisasi atau dampak kausal.",
        ], y)
        y = paragraph(ax,
                      "Target proyek adalah evaluasi ilmiah model dan alur reproduksibel. Proyek tidak menguji "
                      "intervensi retensi, tidak memiliki validasi prospektif, dan tidak menyimpulkan bahwa "
                      "karakteristik personal menyebabkan resign.",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 5: Section 5
        fig, ax = new_page(pdf, 5, "DATASET")
        y = section(ax, 5, "Dataset dan Pembagian Data", 0.98)
        y = paragraph(ax,
                      "Sumber data adalah IBM HR Analytics Employee Attrition & Performance, dataset publik "
                      "untuk pembelajaran. Data berisi 1.470 baris dan 35 kolom; fitur mencakup demografi, "
                      "pekerjaan, kompensasi, masa kerja, kepuasan, dan lembur. Target Attrition memiliki "
                      "237 label Yes dan 1.233 label No [2].",
                      y)
        y = paragraph(ax,
                      "Pembagian stratified 80:20 dengan random_state=42 menghasilkan 1.176 baris training "
                      "(190 positif) dan 294 baris test (47 positif). Persentase positif relatif terjaga pada "
                      "kedua subset. Hasil pembagian diverifikasi melalui split_info.json.",
                      y)
        rows = [
            ["Seluruh data", "1.470", "237", "1.233", "16,1%"],
            ["Training", "1.176", "190", "986", "16,2%"],
            ["Test", "294", "47", "247", "16,0%"],
        ]
        y = draw_table(ax, y, 1, "Distribusi label pada dataset dan split",
                       ["Subset", "Baris", "Yes", "No", "Yes (%)"], rows,
                       "Jumlah split berasal dari split stratified kelompok. Test disimpan untuk evaluasi akhir dan tidak digunakan dalam seleksi model.",
                       widths=[0.24, 0.16, 0.16, 0.16, 0.18], fontsize=8)
        y = paragraph(ax,
                      "Kolom konstan EmployeeCount, Over18, StandardHours, serta pengenal EmployeeNumber "
                      "dikeluarkan sesuai keputusan preprocessing. Target dipisahkan dari fitur; Yes dikodekan "
                      "sebagai kelas positif. Dataset memiliki atribut sensitif seperti Gender, Age, dan "
                      "MaritalStatus sehingga interpretasi dan penggunaan perlu berhati-hati.",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 6: Section 6
        fig, ax = new_page(pdf, 6, "PEMAHAMAN DATA")
        y = section(ax, 6, "Pemahaman Data dan EDA", 0.98)
        y = paragraph(ax,
                      "Notebook 01 memeriksa struktur dan kualitas awal dataset; notebook 02 melakukan EDA "
                      "pada data training. Fokus EDA adalah distribusi target, perbandingan karakteristik "
                      "antar kelas, outlier, dan korelasi. Karena test ditahan sampai notebook 09, EDA "
                      "eksploratif tidak dipakai untuk memilih model menggunakan label test.",
                      y)
        y = paragraph(ax,
                      "Proporsi label positif pada training adalah 190/1.176 (16,2%). Pola ini menjelaskan "
                      "mengapa baseline mayoritas memiliki accuracy tinggi, tetapi F1 dan recall kelas positif "
                      "nol. Metrik kelas positif menjadi penting untuk menilai apakah model memberi nilai "
                      "tambah dibanding tebakan mayoritas.",
                      y)
        y = draw_table(ax, y, 2, "Persentase resign per kelompok (data training)",
                       ["Fitur", "Kategori", "Jumlah", "Resign (%)"],
                       [["OverTime", "Yes", "340", "28,53"], ["OverTime", "No", "836", "11,12"],
                        ["MaritalStatus", "Single", "373", "25,47"], ["MaritalStatus", "Married", "540", "12,22"],
                        ["BusinessTravel", "Travel_Frequently", "225", "25,33"], ["BusinessTravel", "Non-Travel", "123", "7,32"],
                        ["JobRole", "Sales Representative", "60", "41,67"], ["JobRole", "Research Director", "63", "1,59"]],
                       "Kategori terpilih dari notebook 02. Perbedaan persentase bersifat deskriptif, bukan bukti sebab-akibat.",
                       widths=[0.26, 0.34, 0.18, 0.18], fontsize=8)
        y = paragraph(ax,
                      "Rata-rata karyawan yang resign lebih muda (33,13 dibanding 37,74 tahun), berpendapatan "
                      "bulanan lebih rendah (4.843,88 dibanding 6.871,64), dan memiliki masa kerja di perusahaan "
                      "lebih pendek (4,90 dibanding 7,46 tahun).", y)
        y = paragraph(ax,
                      "Beberapa fitur berkorelasi kuat, misalnya JobLevel dengan MonthlyIncome (0,95) dan dengan "
                      "TotalWorkingYears (0,79). Karena itu, koefisien Logistic Regression tidak ditafsirkan "
                      "sebagai efek independen satu fitur.", y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 7: Sections 7-8
        fig, ax = new_page(pdf, 7, "PREPROCESSING DAN FITUR")
        y = section(ax, 7, "Preprocessing dan Pencegahan Kebocoran Data", 0.98)
        y = paragraph(ax,
                      "Split stratified dibuat sebelum eksperimen model. Imputasi median dan StandardScaler "
                      "digunakan untuk fitur numerik; imputasi modus dan OneHotEncoder(handle_unknown='ignore') "
                      "digunakan untuk fitur kategorikal. Seluruh transformasi dibungkus dalam scikit-learn "
                      "Pipeline/ColumnTransformer sehingga pada setiap fold, parameter preprocessing dipelajari "
                      "hanya dari bagian training fold [5].",
                      y)
        rows = [
            ["EmployeeCount", "Konstan"],
            ["Over18", "Konstan"],
            ["StandardHours", "Konstan"],
            ["EmployeeNumber", "Pengenal individu"],
            ["Attrition", "Target; dipisahkan dari X"],
        ]
        y = draw_table(ax, y, 3, "Kolom yang dikeluarkan dari fitur",
                       ["Kolom", "Alasan"], rows,
                       "Daftar mengikuti keluaran load/build_xy dan catatan split; kolom target tidak digunakan sebagai prediktor.",
                       widths=[0.34, 0.62], fontsize=8.2)
        y = section(ax, 8, "Feature Engineering", y - 0.015)
        y = paragraph(ax,
                      "M1 menambahkan rasio kompensasi dan masa kerja, promotion gap, serta log pendapatan. "
                      "M2 menguji kelompok kepuasan (G2), beban kerja (G3), dan jenjang/kompensasi (G4). "
                      "M3 menilai fitur baris (G5) dan fitur relatif terhadap median rekan kerja (G6).",
                      y)
        y = paragraph(ax,
                      "Fitur berbasis statistik kelompok dipasang di dalam pipeline agar median dipelajari "
                      "pada data fit masing-masing fold. Keputusan ini mengurangi risiko kebocoran statistik "
                      "validasi ke training.",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 8: Section 9
        fig, ax = new_page(pdf, 8, "METODOLOGI")
        y = section(ax, 9, "Metodologi Eksperimen dan Validasi", 0.98)
        y = paragraph(ax,
                      "Seluruh notebook dijalankan berurutan 01–09 agar keputusan dan artefak setiap tahap "
                      "menjadi masukan tahap berikutnya. Seed utama adalah 42. Kandidat model dibandingkan "
                      "dengan Stratified 5-Fold CV; eksperimen stabilitas dan perbandingan bertahap juga "
                      "menggunakan repeated stratified CV sebagaimana tercatat pada artefak M2/M3 [3].",
                      y)
        rows = [
            ["M1", "01–04", "Pemahaman, EDA, split, baseline", "5-Fold CV"],
            ["M2", "05", "Kandidat model dan ablation fitur", "5-Fold + repeated CV"],
            ["M3", "06–08", "Fitur lanjutan, tuning, threshold, perbandingan", "Repeated CV / nested threshold"],
            ["M4", "09", "Evaluasi final, bootstrap, kalibrasi", "Test satu kali"],
        ]
        y = draw_table(ax, y, 4, "Tahapan eksperimen dan validasi",
                       ["Milestone", "Notebook", "Fokus", "Validasi"], rows,
                       "Ringkasan mengikuti reproducibility/run_instructions.md; protokol rinci tersimpan di notebook dan file konfigurasi.",
                       widths=[0.13, 0.15, 0.43, 0.25], fontsize=7.6)
        y = paragraph(ax,
                      "Metrik yang dipakai meliputi F1, recall, precision, ROC-AUC, PR-AUC, dan accuracy "
                      "sebagai pelengkap. Pada threshold tuning, pemilihan dilakukan dari prediksi out-of-fold "
                      "training di dalam prosedur CV, bukan dengan mengoptimalkan hasil test [1, 8].",
                      y)
        y = paragraph(ax,
                      "Notebook 09 mencatat konfigurasi dan hash sebelum evaluasi akhir. File "
                      "evaluasi_test.json mencatat jumlah eksekusi satu kali, 2.000 bootstrap resamples, dan "
                      "versi lingkungan yang digunakan.",
                      y)
        y = paragraph(ax,
                      "Keterbatasan desain: ukuran test hanya 294 baris, dan 47 di antaranya positif. CI "
                      "bootstrap dilaporkan untuk menunjukkan ketidakpastian; hasil tidak diperlakukan "
                      "sebagai estimasi presisi tinggi. Pemilihan model dan tuning mengacu pada materi kuliah [9].",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 9: Section 10
        fig, ax = new_page(pdf, 9, "MODEL KANDIDAT")
        y = section(ax, 10, "Baseline dan Kandidat Model", 0.98)
        y = paragraph(ax,
                      "Baseline dummy mayoritas menunjukkan mengapa accuracy tidak cukup: pada CV, accuracy "
                      "sekitar 0,838, tetapi F1 dan recall untuk kelas resign bernilai nol. Model Logistic "
                      "Regression dipilih sebagai baseline bermakna dan dibandingkan dengan versi fitur "
                      "F0/F1/F5, class_weight, Random Forest, dan Gradient Boosting.",
                      y)
        selected = [
            ("Logistic Regression", "F1"),
            ("Logistic Regression", "F5"),
            ("LR + class_weight", "F5"),
            ("RF (regularisasi)", "F5"),
            ("Gradient Boosting", "F5"),
        ]
        rows = []
        for model, feature_set in selected:
            row = next(r for r in m2 if r["Model"] == model and r["Fitur"] == feature_set)
            rows.append([model, feature_set, row["F1"], row["Recall"], row["Precision"], row["ROC-AUC"]])
        y = draw_table(ax, y, 5, "Kandidat terpilih pada validasi silang M2",
                       ["Model", "Fitur", "F1 (mean ± SD)", "Recall", "Precision", "ROC-AUC"],
                       rows,
                       "Angka adalah rata-rata ± simpangan baku 5-Fold CV pada training; bukan skor test. F5 menggabungkan kelompok fitur M2 dengan fitur turunan M1.",
                       widths=[0.23, 0.09, 0.18, 0.16, 0.17, 0.17], fontsize=7.1)
        y = paragraph(ax,
                      "Pada set F5, Logistic Regression mencapai F1 CV 0.619 ± 0.086 dan recall 0.526 ± 0.093. "
                      "Menambahkan class_weight menaikkan recall CV menjadi sekitar 0.732, tetapi menurunkan "
                      "precision ke sekitar 0.394. Ini menggambarkan trade-off dan alasan pemilihan model "
                      "bergantung pada tujuan, bukan satu angka tunggal.",
                      y)
        y = paragraph(ax,
                      "Random Forest dengan regularisasi pada F5 memiliki precision 0.557 dan recall 0.389, "
                      "keduanya lebih rendah daripada Logistic Regression. Versi tanpa regularisasi mencapai "
                      "precision 0.907, tetapi recall hanya 0.263 dengan selisih F1 train–CV 0.613, tanda "
                      "overfitting berat.",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 10: Section 11
        fig, ax = new_page(pdf, 10, "TUNING DAN PERBANDINGAN")
        y = section(ax, 11, "Eksperimen Lanjutan, Tuning, dan Threshold", 0.98)
        tuned_rows = []
        for row in tuning:
            tuned_rows.append([
                row["Model"], row["PR-AUC (CV)"], row["ROC-AUC (CV)"],
                row["F1 @0,5 (CV)"], row["Recall @0,5 (CV)"],
            ])
        y = paragraph(ax,
                      "Notebook 06 menguji fitur/imbalance; notebook 07 menala tiga keluarga model. "
                      "Tabel 6 merangkum hasil CV training yang tersimpan.",
                      y)
        y = draw_table(ax, y, 6, "Hasil tuning pada cross-validation",
                       ["Model", "PR-AUC (CV)", "ROC-AUC (CV)", "F1 @0,5 (CV)", "Recall @0,5 (CV)"],
                       tuned_rows,
                       "Semua nilai adalah rata-rata ± simpangan baku pada validasi CV training. Logistic Regression memiliki PR-AUC CV tertinggi di antara tiga keluarga yang dituning.",
                       widths=[0.24, 0.19, 0.19, 0.19, 0.19], fontsize=7.2)
        stage_rows = []
        for row in stages:
            stage_rows.append([
                row["Kondisi"], row["F1"], row["Recall"], row["Precision"], row["PR-AUC"],
            ])
        y = draw_table(ax, y, 7, "Perbandingan bertahap M1–M3 pada repeated CV",
                       ["Tahap", "F1", "Recall", "Precision", "PR-AUC"],
                       stage_rows,
                       "Hasil berasal dari repeated 5×2 CV yang tercatat. Threshold final memberikan F1 0.625 ± 0.082 dan recall 0.592 ± 0.099 pada CV; ini bukan hasil test.",
                       widths=[0.31, 0.16, 0.17, 0.19, 0.17], fontsize=7.2)
        y = paragraph(ax,
                      "Threshold 0.41 dipilih dari training/CV. Gambar 1 memperlihatkan perubahan rerata "
                      "dan simpangan baku; hasil CV bukan hasil test.",
                      y)
        y = draw_image(ax, y, 1, "Perbandingan metrik lintas tahap pada repeated CV",
                       FIGURES / "m3_perbandingan_bertahap.png",
                       "Batang menunjukkan rerata dan error bar menunjukkan simpangan baku; angka di bawah grafik menandai kondisi baseline M1 hingga M3 final.",
                       height=0.19)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 11: Section 12 test results
        fig, ax = new_page(pdf, 11, "EVALUASI FINAL")
        y = section(ax, 12, "Evaluasi Final pada Data Test", 0.98)
        final_table = []
        for row in final_rows:
            final_table.append([
                row["Model"], f'{row["Threshold"]:.2f}', f'{row["Accuracy"]:.4f}',
                f'{row["Precision"]:.4f}', f'{row["Recall"]:.4f}', f'{row["F1"]:.4f}',
                f'{row["ROC-AUC"]:.4f}', f'{row["PR-AUC"]:.4f}',
            ])
        y = paragraph(ax,
                      "Evaluasi final dilakukan setelah model dan threshold dikunci. Tabel 8 menampilkan "
                      "seluruh pembanding di data test; ini adalah satu evaluasi akhir dengan 294 observasi "
                      "(47 positif), bukan hasil validasi silang.",
                      y)
        y = draw_table(ax, y, 8, "Metrik model pada test split",
                       ["Model", "Thr.", "Acc.", "Prec.", "Recall", "F1", "ROC-AUC", "PR-AUC"],
                       final_table,
                       "Threshold ditulis per model. Dummy mayoritas mendapat accuracy tinggi karena dominasi kelas No, namun gagal menangkap kelas positif.",
                       widths=[0.25, 0.08, 0.09, 0.09, 0.10, 0.08, 0.15, 0.16], fontsize=6.6)
        y = paragraph(ax,
                      "Pada threshold final 0.41, model mengenali 21 dari 47 kasus resign, salah menandai 16 "
                      "karyawan sebagai resign (false positive), dan melewatkan 26 kasus (false negative). "
                      "F1 final 0.5000 lebih rendah daripada titik awal M2 (0.5263); recall final 0.4468 "
                      "sedikit lebih tinggi daripada M2 (0.4255), dengan precision lebih rendah.",
                      y)
        y = paragraph(ax,
                      "Gambar 2 menyajikan kurva ROC dan precision–recall serta confusion matrix untuk "
                      "baseline M1 dan model final. PR-AUC final 0.5801 sedikit di bawah titik awal M2 "
                      "(0.5858); AUC ROC keduanya 0.8262 setelah pembulatan.",
                      y)
        y = draw_image(ax, y, 2, "Kurva ROC/PR dan confusion matrix pada test",
                       FIGURES / "gambar1_roc_pr_cm.png",
                       "Grafik ini berlabel Gambar 1 pada notebook 09; penomoran di sini mengikuti urutan laporan. Titik operasi final memakai threshold 0.41; prevalensi positif test sekitar 0.160.",
                       height=0.20)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 12: Section 12 continued, calibration and uncertainty
        fig, ax = new_page(pdf, 12, "KALIBRASI DAN KETIDAKPASTIAN")
        y = section(ax, 12, "Evaluasi Final: Kalibrasi dan Ketidakpastian", 0.98)
        y = paragraph(ax,
                      "Kalibrasi membandingkan probabilitas prediksi dengan frekuensi positif aktual pada "
                      "bin. Grafik ini membantu menilai kualitas probabilitas, tetapi tidak menyatakan "
                      "kemampuan model menyebabkan atau mencegah attrition [4, 6, 8].",
                      y)
        y = draw_image(ax, y, 3, "Reliability diagram untuk baseline dan model final",
                       FIGURES / "gambar2_kalibrasi.png",
                       "Grafik ini berlabel Gambar 2 pada notebook 09; nomor laporan disesuaikan urutan penyajian. Garis diagonal menunjukkan kalibrasi sempurna.",
                       height=0.29, width=0.34, left=0.33)
        y = paragraph(ax,
                      "Evaluasi menggunakan 2.000 bootstrap resamples. Tabel 9 membandingkan selisih metrik "
                      "final dengan baseline dan titik awal M2. Interval yang memuat nol menunjukkan bahwa "
                      "perbedaan belum terpisah jelas dari nol pada resampling ini.",
                      y)
        paired = evaluation["selisih_berpasangan"]
        selected_pairs = [
            next(row for row in paired if row["Selisih (final - pembanding)"] == "ΔF1 vs baseline M1"),
            next(row for row in paired if row["Selisih (final - pembanding)"] == "ΔRecall vs baseline M1"),
            next(row for row in paired if row["Selisih (final - pembanding)"] == "ΔF1 vs titik awal M2"),
        ]
        rows = [[
            row["Selisih (final - pembanding)"],
            f'{row["Nilai"]:.4f}',
            f'[{row["CI 95% bawah"]:.4f}, {row["CI 95% atas"]:.4f}]',
            row["CI mencakup 0?"],
        ] for row in selected_pairs]
        y = draw_table(ax, y, 9, "Selisih berpasangan dengan bootstrap 95%",
                       ["Perbandingan", "Δ", "CI 95%", "Memuat 0"],
                       rows,
                       "CI yang memuat nol tidak memberi bukti kuat tentang perbedaan metrik pada resampling ini. Untuk ΔRecall vs baseline, CI tercatat tidak memuat nol.",
                       widths=[0.36, 0.12, 0.31, 0.17], fontsize=7.3)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 13: Section 12 continued, interpretation and limitations
        fig, ax = new_page(pdf, 13, "INTERPRETASI DAN BATASAN")
        y = section(ax, 12, "Interpretasi, Keterbatasan, dan Etika", 0.98)
        y = paragraph(ax,
                      "Gambar 4 memuat koefisien Logistic Regression dan permutation importance pada data "
                      "test. Fitur berkorelasi dapat membagi atau menggeser kontribusi koefisien; permutation "
                      "importance juga bergantung pada sampel dan metrik. Hasil ini deskriptif, bukan kausal.",
                      y)
        y = draw_image(ax, y, 4, "Koefisien dan permutation importance",
                       FIGURES / "gambar3_interpretasi.png",
                       "Visualisasi berlabel Gambar 3 pada notebook 09; nomor laporan mengikuti urutan bab. Panel kanan menunjukkan penurunan PR-AUC setelah fitur diacak.",
                       height=0.26)
        y = paragraph(ax,
                      "Keterbatasan yang menentukan interpretasi hasil:",
                      y)
        y = bullets(ax, [
            "Evaluasi hanya mencakup satu dataset benchmark dan satu test split; validasi eksternal pada perusahaan atau periode lain belum dilakukan.",
            "Pada test, model final melewatkan 26 dari 47 kasus positif dan menghasilkan 16 false positive.",
            "Threshold 0.41 tidak divalidasi terhadap biaya operasional organisasi tertentu; keputusan threshold perlu melibatkan pemangku kepentingan.",
            "Atribut Gender, Age, dan MaritalStatus sensitif. Laporan tidak mengklaim fairness atau kelayakan untuk keputusan kerja.",
            "Permutation importance diukur pada test setelah konfigurasi dikunci; nilainya hanya interpretasi pasca-evaluasi, bukan dasar tuning ulang.",
        ], y)
        y = paragraph(ax,
                      "Karena itu, model ini tidak direkomendasikan sebagai satu-satunya dasar keputusan HR. "
                      "Penggunaan nyata memerlukan audit privasi/fairness, validasi data lokal, tinjauan "
                      "manusia, dan evaluasi manfaat serta dampak kesalahan.",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 14: subgroup analysis
        fig, ax = new_page(pdf, 14, "ANALISIS SUBKELOMPOK")
        y = section(ax, 12, "Analisis Kesalahan per Subkelompok", 0.98)
        y = paragraph(ax, "Tabel 10 merinci kinerja model final pada data test menurut Gender, kelompok usia, "
                      "dan status pernikahan.", y)
        groups = []
        for key, label in [("Gender", "Gender"), ("Kelompok_usia", "Usia"), ("MaritalStatus", "Status")]:
            path = ROOT / "results" / "error_analysis" / f"subkelompok_{key}.csv"
            with path.open(encoding="utf-8-sig", newline="") as stream:
                for row in csv.reader(list(stream)[1:]):
                    groups.append([f"{label}: {row[0]}", row[1], row[2], f"{float(row[4]):.3f}", f"{float(row[5]):.3f}"])
        y = draw_table(ax, y, 10, "Kinerja model final per subkelompok",
                       ["Subkelompok", "n", "Resign aktual", "Recall", "Precision"], groups,
                       "Threshold 0.41. Jumlah kasus resign per subkelompok kecil, sehingga angka ini tidak stabil.",
                       widths=[0.32, 0.14, 0.2, 0.15, 0.15], fontsize=8)
        y = paragraph(ax, "Recall terendah terdapat pada karyawan bercerai (0 dari 4 kasus) dan usia di atas 40 tahun "
                      "(2 dari 15 kasus). Model sering melewatkan kasus resign pada kelompok ini.", y)
        y = paragraph(ax, "Perbedaan ini perlu diperiksa dengan data yang lebih besar sebelum ada kesimpulan tentang "
                      "fairness.", y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 15: Section 13
        fig, ax = new_page(pdf, 15, "KESIMPULAN")
        y = section(ax, 13, "Kesimpulan dan Rekomendasi", 0.98)
        y = paragraph(ax,
                      "Eksperimen menunjukkan bahwa pipeline dengan fitur dan threshold yang dipilih dapat "
                      "mengenali sebagian kasus positif lebih baik daripada baseline dummy, tetapi performa "
                      "pada test masih memiliki banyak kesalahan. Model final bukan pemenang pada seluruh "
                      "metrik: titik awal M2 memiliki F1/PR-AUC/accuracy test yang lebih tinggi, sementara "
                      "model final memiliki recall yang sedikit lebih tinggi.",
                      y)
        y = bullets(ax, [
            "Laporkan F1, precision, recall, PR-AUC, ROC-AUC, confusion matrix, dan interval ketidakpastian secara bersama; hindari klaim berdasarkan accuracy saja.",
            "Jangan menyebut model final paling unggul tanpa menyebut trade-off dan pembanding M2.",
            "Validasi eksternal pada data organisasi/periode lain diperlukan sebelum klaim generalisasi.",
            "Tinjau risiko fairness dan privasi untuk atribut sensitif; model tidak boleh menjadi dasar tunggal keputusan kerja.",
        ], y)
        y = paragraph(ax,
                      "Seluruh metrik dan visualisasi dalam laporan ini merujuk pada artefak notebook serta file "
                      "CSV/JSON di repository. Naskah disusun dengan bantuan AI dari hasil eksperimen kelompok; "
                      "kelompok perlu memverifikasi narasi akhir dan mengikuti kebijakan mata kuliah sebelum "
                      "pengumpulan.",
                      y)
        y = paragraph(ax,
                      "Kesimpulan akhir: model ini layak sebagai eksperimen akademik yang menunjukkan proses "
                      "pemilihan model dan trade-off metrik, tetapi belum layak sebagai alat prediksi operasional "
                      "tanpa validasi tambahan.",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Page 15: References
        fig, ax = new_page(pdf, 16, "REFERENSI")
        ax.text(0, 0.98, "Referensi", fontsize=20, weight="bold", color=INK, transform=ax.transAxes)
        references = [
            "Davis, J., & Goadrich, M. (2006). The Relationship Between Precision-Recall and ROC Curves. ICML.",
            "IBM HR Analytics Employee Attrition & Performance. Dataset publik untuk pembelajaran; salinan dataset yang digunakan berada di data/raw/.",
            "Kohavi, R. (1995). A Study of Cross-Validation and Bootstrap for Accuracy Estimation and Model Selection. IJCAI.",
            "Niculescu-Mizil, A., & Caruana, R. (2005). Predicting Good Probabilities With Supervised Learning. ICML.",
            "Pedregosa, F., et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
            "Platt, J. (1999). Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods.",
            "Provost, F. (2000). Machine Learning from Imbalanced Data Sets 101. AAAI Workshop on Imbalanced Data Sets.",
            "Scikit-learn documentation. Cross-validation; Tuning the decision threshold for class prediction; Probability calibration.",
            "Materi kuliah IF2116, pertemuan 9–13: probabilistic and margin-based learning, evaluasi klasifikasi, tuning, dan model selection.",
        ]
        y = 0.90
        for idx, reference in enumerate(references, 1):
            lines = textwrap.wrap(reference, width=100, subsequent_indent="    ",
                                  break_long_words=False, break_on_hyphens=False)
            ax.text(0.025, y, f"[{idx}] " + "\n".join(lines), fontsize=9, color=INK,
                    linespacing=1.35, transform=ax.transAxes, va="top")
            y -= 0.023 * len(lines) * 1.35 + 0.02
        y -= 0.04
        y = paragraph(ax,
                      "Sumber angka: notebook 01–09 yang sudah dieksekusi serta hasil tersimpan di data/processed/, "
                      "experiments/, results/tables/, results/evaluation/, dan results/figures/. Versi final "
                      "dijalankan dengan Python 3.12.3 dan scikit-learn 1.7.2, sebagaimana tercatat pada "
                      "evaluasi_test.json.",
                      y)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

    print(f"Created {PDF_PATH}")
    print("Pages: 16 (cover, contents, 13 numbered sections, references)")
    print("Lowest content Y by page:", {page: round(value, 3) for page, value in LAYOUT_BOTTOM.items()})


if __name__ == "__main__":
    build_report()
