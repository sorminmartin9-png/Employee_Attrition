"""Generate milestone report PDFs from saved experiment artifacts."""
from __future__ import annotations

import csv
import base64
import io
import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
TABLES = ROOT / "results" / "tables"
FIGURES = ROOT / "results" / "figures"
EVALUATION = ROOT / "results" / "evaluation"
INK = "#172238"
MUTED = "#58677b"
ACCENT = "#2257a5"
PALE = "#edf3fb"
GRID = "#d7dfeb"
PAGE_BOTTOM: dict[int, float] = {}
CURRENT_PAGE = 0

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42})


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def notebook_png(path: Path, cell_index: int) -> io.BytesIO:
    notebook = read_json(path)
    for output in notebook["cells"][cell_index].get("outputs", []):
        image_data = output.get("data", {}).get("image/png")
        if image_data:
            if isinstance(image_data, list):
                image_data = "".join(image_data)
            return io.BytesIO(base64.b64decode(image_data))
    raise ValueError(f"No saved PNG output in {path.name}, cell {cell_index}")


def page(pdf: PdfPages, page_number: int, milestone: str, heading: str):
    global CURRENT_PAGE
    CURRENT_PAGE = page_number
    PAGE_BOTTOM[page_number] = 1.0
    fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
    ax = fig.add_axes([0.075, 0.07, 0.85, 0.86])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0, 1.025, f"IF2116  /  W09  /  A09  /  {milestone}", fontsize=8,
            color=MUTED, transform=ax.transAxes, va="top")
    ax.text(1, 1.025, heading, fontsize=8, color=MUTED, ha="right",
            transform=ax.transAxes, va="top")
    ax.plot([0, 1], [1.005, 1.005], color=GRID, lw=0.8,
            transform=ax.transAxes, clip_on=False)
    fig.text(0.925, 0.035, f"{page_number:02d}", ha="right", fontsize=8, color=MUTED)
    return fig, ax


def title(ax, heading: str, y: float = 0.98, subtitle: str | None = None) -> float:
    ax.text(0.01, y, heading, fontsize=19, weight="bold", color=INK,
            transform=ax.transAxes, va="top")
    y -= 0.045
    ax.plot([0.01, 0.99], [y, y], color=ACCENT, lw=1.2, transform=ax.transAxes)
    y -= 0.025
    if subtitle:
        y = paragraph(ax, subtitle, y, size=9, color=MUTED, width=108)
    return y


def paragraph(ax, text: str, y: float, *, size: float = 9.5, color: str = INK,
              width: int = 105, x: float = 0.02) -> float:
    lines = textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False)
    if not lines:
        return y - 0.015
    ax.text(x, y, "\n".join(lines), fontsize=size, color=color, linespacing=1.32,
            transform=ax.transAxes, va="top")
    bottom = y - 0.019 * len(lines) * 1.32 - 0.012
    PAGE_BOTTOM[CURRENT_PAGE] = min(PAGE_BOTTOM[CURRENT_PAGE], bottom)
    return bottom


def bullets(ax, items: list[str], y: float, *, size: float = 9.2, width: int = 100) -> float:
    for item in items:
        lines = textwrap.wrap(item, width=width, subsequent_indent="   ",
                              break_long_words=False, break_on_hyphens=False)
        ax.text(0.03, y, "• " + "\n".join(lines), fontsize=size, color=INK,
                linespacing=1.25, transform=ax.transAxes, va="top")
        y -= 0.0185 * len(lines) * 1.25 + 0.012
    PAGE_BOTTOM[CURRENT_PAGE] = min(PAGE_BOTTOM[CURRENT_PAGE], y)
    return y


def table(ax, y: float, number: int, heading: str, columns: list[str],
          rows: list[list[str]], note: str, *, widths: list[float] | None = None,
          font: float = 7.4, row_height: float = 0.029) -> float:
    ax.text(0.02, y, f"Tabel {number}. {heading}", fontsize=9, weight="bold",
            color=INK, transform=ax.transAxes, va="top")
    y -= 0.028
    height = row_height * (len(rows) + 1)
    t = ax.table(cellText=rows, colLabels=columns, colWidths=widths,
                 bbox=[0.02, y - height, 0.96, height], cellLoc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(font)
    for (row, _), cell in t.get_celld().items():
        cell.set_edgecolor(GRID)
        cell.set_linewidth(0.45)
        cell.PAD = 0.28
        if row == 0:
            cell.set_facecolor(ACCENT)
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        else:
            cell.set_facecolor("white" if row % 2 else PALE)
            cell.get_text().set_color(INK)
    y -= height + 0.014
    y = paragraph(ax, f"Keterangan: {note}", y, size=8, color=MUTED, width=112)
    return y


def image(ax, y: float, number: int, heading: str, path: Path, note: str,
          *, height: float, width: float = 0.94, left: float = 0.03) -> float:
    ax.text(0.02, y, f"Gambar {number}. {heading}", fontsize=9, weight="bold",
            color=INK, transform=ax.transAxes, va="top")
    y -= 0.03
    ax.imshow(plt.imread(path), extent=[left, left + width, y - height, y],
              aspect="auto", transform=ax.transAxes, zorder=2)
    y -= height + 0.012
    return paragraph(ax, f"Keterangan: {note}", y, size=8, color=MUTED, width=112)


def save(pdf: PdfPages, fig, page_number: int) -> None:
    bottom = PAGE_BOTTOM[page_number]
    if bottom < 0.035:
        plt.close(fig)
        raise ValueError(f"Content overflows page {page_number}: lowest content y={bottom:.3f}")
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def report_m1() -> None:
    split = read_json(ROOT / "data/processed/split_info.json")
    eda = ROOT / "notebooks/02_eda.ipynb"
    baseline_notebook = ROOT / "notebooks/04_baseline_model.ipynb"
    baseline = read_csv(TABLES / "m1_perbandingan_model_awal.csv")
    threshold = read_csv(TABLES / "m1_eksplorasi_threshold.csv")
    derived = read_csv(TABLES / "m1_dampak_fitur_turunan.csv")
    out = REPORTS / "M1/laporan_M1.pdf"
    train_n, train_yes = split["train"]["baris"], split["train"]["resign"]
    test_n, test_yes = split["test"]["baris"], split["test"]["resign"]
    with PdfPages(out) as pdf:
        fig, ax = page(pdf, 1, "M1", "DATA UNDERSTANDING DAN EDA")
        y = title(ax, "Laporan Milestone M1",
                  subtitle="Notebook 01–04 · Pemahaman data, EDA training, preprocessing, dan baseline.")
        y = paragraph(ax, "Dataset IBM HR Analytics berisi 1.470 baris dan 35 kolom. Notebook 01 "
                          "mencatat tidak ada nilai hilang maupun baris duplikat; EmployeeCount, Over18, "
                          "dan StandardHours konstan, sedangkan EmployeeNumber merupakan ID unik.", y)
        rows = [
            ["Seluruh data", "1.470", "237", "1.233", "16,1%"],
            ["Training", str(train_n), str(train_yes), str(train_n-train_yes), "16,2%"],
            ["Test", str(test_n), str(test_yes), str(test_n-test_yes), "16,0%"],
        ]
        y = table(ax, y, 1, "Distribusi target dan split stratified",
                  ["Subset", "Baris", "Yes", "No", "Yes (%)"], rows,
                  "Split 80:20, random_state=42; train/test dari split_info.json. EDA dilakukan pada training.",
                  widths=[.24, .16, .16, .16, .18], font=7.8, row_height=.032)
        rows = [
            ["OverTime = Yes", "340", "28,53"],
            ["OverTime = No", "836", "11,12"],
            ["Single", "373", "25,47"],
            ["Travel_Frequently", "225", "25,33"],
            ["Sales Representative", "60", "41,67"],
        ]
        y = table(ax, y, 2, "Contoh proporsi attrition pada training",
                  ["Kelompok", "Jumlah", "Attrition Yes (%)"], rows,
                  "Deskripsi kategori dari Notebook 02; asosiasi bukan sebab-akibat dan ukuran kelompok berbeda.",
                  widths=[.48, .20, .26], font=7.8, row_height=.029)
        y = image(ax, y, 1, "Distribusi Attrition pada training",
                  notebook_png(eda, 6),
                  "Grafik disematkan dari output PNG Notebook 02; EDA hanya menggunakan training.",
                  height=.20, width=.60, left=.20)
        save(pdf, fig, 1)

        fig, ax = page(pdf, 2, "M1", "PREPROCESSING DAN FITUR")
        y = title(ax, "Preprocessing dan fitur turunan")
        y = paragraph(ax, f"Notebook 03 membentuk split stratified: training {train_n} baris "
                          f"({train_yes} positif), test {test_n} baris ({test_yes} positif).", y)
        y = table(ax, y, 3, "Kolom yang dikeluarkan dari fitur",
                  ["Kolom", "Alasan"], [
                      ["Attrition", "Target; dipisahkan dari fitur"],
                      ["EmployeeCount", "Konstan"],
                      ["Over18", "Konstan"],
                      ["StandardHours", "Konstan"],
                      ["EmployeeNumber", "Pengenal individu"],
                  ], "Mengikuti split_info.json; notebook memverifikasi split tersimpan identik dengan split deterministik.",
                  widths=[.33, .63], font=8, row_height=.033)
        lr_rows = [r for r in derived if r["Model"] == "Logistic Regression"]
        rows = [[r["Fitur"], r["F1"], r["Recall"], r["ROC-AUC"]] for r in lr_rows]
        y = table(ax, y, 4, "Dampak fitur turunan pada Logistic Regression",
                  ["Set fitur", "F1 (mean ± SD)", "Recall", "ROC-AUC"], rows,
                  "Sumber m1_dampak_fitur_turunan.csv. Lima fitur M1 meliputi rasio pendapatan/masa kerja, tenure, promotion gap, dan log income.",
                  widths=[.36, .23, .18, .19], font=7.5, row_height=.034)
        y = image(ax, y, 2, "Korelasi fitur pada training",
                  notebook_png(eda, 14),
                  "Output EDA Notebook 02; contoh JobLevel–MonthlyIncome r≈0,947. Korelasi bukan bukti kausal.",
                  height=.22, width=.50, left=.25)
        save(pdf, fig, 2)

        fig, ax = page(pdf, 3, "M1", "BASELINE DAN THRESHOLD")
        y = title(ax, "Baseline model dan eksplorasi threshold",
                  subtitle="Metrik utama adalah 5-Fold CV pada training; eksplorasi OOF dilaporkan terpisah.")
        rows = [[r["Model"], r["F1"], r["Recall"], r["Precision"], r["ROC-AUC"]]
                for r in baseline]
        y = table(ax, y, 5, "Perbandingan model awal (5-Fold CV)",
                  ["Model", "F1", "Recall", "Precision", "ROC-AUC"], rows,
                  "Sumber m1_perbandingan_model_awal.csv. Dummy gagal menangkap kelas positif (F1/recall=0).",
                  widths=[.32, .17, .17, .18, .16], font=6.8, row_height=.024)
        rows = [[r["Threshold"], r["Diprediksi Yes"], r["Precision"], r["Recall"], r["F1"]]
                for r in threshold]
        y = table(ax, y, 6, "Eksplorasi threshold dengan OOF training",
                  ["Threshold", "Prediksi Yes", "Precision", "Recall", "F1"], rows,
                  "Sumber m1_eksplorasi_threshold.csv. OOF tertinggi tercatat sekitar threshold 0,387 dengan F1=0,643; ini bukan skor baseline utama atau hasil test.",
                  widths=[.16, .22, .19, .19, .16], font=7, row_height=.022)
        y = paragraph(ax, "Baseline M1 yang diteruskan adalah Logistic Regression dengan fitur asli + turunan: "
                          "F1=0,5889, recall=0,4789, precision=0,7748, ROC-AUC=0,8466. Lima fitur M1 "
                          "sedikit meningkatkan metrik CV dibanding fitur asli.", y)
        save(pdf, fig, 3)
    print(out)


def report_m2() -> None:
    m2 = read_csv(TABLES / "m2_perbandingan_model_fitur.csv")
    ablation = read_csv(TABLES / "m2_ablation_kelompok_fitur_LR.csv")
    decision = read_json(ROOT / "experiments/candidate_models/keputusan_m2.json")
    out = REPORTS / "M2/laporan_M2.pdf"
    with PdfPages(out) as pdf:
        fig, ax = page(pdf, 1, "M2", "KANDIDAT MODEL")
        y = title(ax, "Laporan Milestone M2",
                  subtitle="Notebook 05 · Evaluasi kandidat model dan set fitur menggunakan data training.")
        y = paragraph(ax, "Tujuan M2 adalah membandingkan kandidat pada fitur F0, F1, dan F5 serta "
                          "memilih titik awal M3. F0 memuat fitur asli, F1 menambahkan fitur turunan M1, "
                          "dan F5 menggabungkan F1 dengan kelompok fitur G2–G4.", y)
        y = paragraph(ax, "Protokol keputusan mencatat Stratified 5-Fold CV, repeated 5-Fold × 3, "
                          "random_state=42, dan data_test_dipakai=false. Dengan demikian, angka di bawah "
                          "bukan hasil test.", y)
        selected = [
            ("Logistic Regression", "F1"),
            ("Logistic Regression", "F5"),
            ("LR + class_weight", "F5"),
            ("RF (regularisasi)", "F5"),
            ("Gradient Boosting", "F5"),
        ]
        rows = []
        for model, features in selected:
            r = next(row for row in m2 if row["Model"] == model and row["Fitur"] == features)
            rows.append([model, features, r["F1"], r["Recall"], r["Precision"], r["ROC-AUC"]])
        y = table(ax, y, 1, "Kandidat terpilih pada CV",
                  ["Model", "Set", "F1 (mean ± SD)", "Recall", "Precision", "ROC-AUC"], rows,
                  "Nilai disalin dari m2_perbandingan_model_fitur.csv. Class weighting menaikkan recall, "
                  "tetapi menurunkan precision dan F1 untuk Logistic Regression.",
                  widths=[.23, .08, .19, .15, .18, .17], font=6.9, row_height=.025)
        rows = [[r["Set"], r["Keterangan"], r["F1"], r["Recall"], r["ROC-AUC"],
                 r["Fold F1 membaik"]] for r in ablation]
        y = table(ax, y, 2, "Ablasi kelompok fitur Logistic Regression",
                  ["Set", "Komposisi", "F1", "Recall", "ROC-AUC", "Fold membaik"], rows,
                  "Nilai diambil dari m2_ablation_kelompok_fitur_LR.csv. F5 memberi kenaikan rerata kecil, "
                  "namun F1 membaik pada 8 dari 15 fold; manfaat tidak konsisten di semua fold.",
                  widths=[.07, .32, .12, .13, .15, .17], font=6.7, row_height=.023)
        save(pdf, fig, 1)

        fig, ax = page(pdf, 2, "M2", "KEPUTUSAN DAN INTERPRETASI")
        y = title(ax, "Keputusan M2 dan interpretasi")
        chosen = decision["terpilih_untuk_m3"]
        y = paragraph(ax, f"Kelompok memilih {chosen['model']} dengan set {chosen['fitur']} "
                          f"({chosen['keterangan']}) sebagai titik awal M3. Baseline M1 tetap "
                          f"{decision['baseline_m1']['model']} dengan fitur {decision['baseline_m1']['fitur']}.", y)
        y = bullets(ax, [
            "F5 memiliki F1 dan recall tertinggi di antara set fitur Logistic Regression pada tabel ablation, tetapi selisih antar set kecil.",
            "Uji Wilcoxon pada tabel ablation tidak menunjukkan peningkatan F1 F5 yang meyakinkan dibanding F1 (p=0.7615); keputusan F5 adalah pilihan eksperimen, bukan klaim signifikansi.",
            "Class_weight memberikan recall lebih tinggi dengan konsekuensi false positive yang lebih banyak; pemilihan strategi perlu mengikuti tujuan.",
            "Data test tidak digunakan dalam pemilihan model M2. Evaluasi independen baru dilakukan pada notebook 09.",
        ], y)
        y = table(ax, y, 3, "Komposisi fitur F5",
                  ["Kelompok", "Contoh fitur", "Peran eksperimen"], [
                      ["G2", "SatisfactionMean, SatisfactionMin", "Kepuasan"],
                      ["G3", "OverTimeFlag, OverTimeTravel", "Beban kerja"],
                      ["G4", "IncomePerJobLevel, YearsInRoleRatio", "Karier/kompensasi"],
                  ], "Komposisi mengikuti keputusan_m2.json dan feature_engineering.py. Tabel mencontohkan fitur tiap kelompok.",
                  widths=[.12, .50, .34], font=7.7, row_height=.032)
        y = paragraph(ax, "Kesimpulan M2: Logistic Regression + F5 diteruskan ke M3 untuk diuji lebih lanjut. "
                          "Hasil CV tidak boleh dibaca sebagai performa pada data test.", y)
        save(pdf, fig, 2)
    print(out)


def report_m3() -> None:
    imbalance = read_csv(TABLES / "m3_strategi_imbalance.csv")
    tuning = read_csv(TABLES / "m3_hasil_tuning.csv")
    stages = read_csv(TABLES / "m3_perbandingan_bertahap.csv")
    feature_decision = read_json(ROOT / "experiments/feature_experiments/keputusan_fitur_m3.json")
    tune_decision = read_json(ROOT / "experiments/hyperparameter_tuning/keputusan_tuning_m3.json")
    out = REPORTS / "M3/laporan_M3.pdf"
    with PdfPages(out) as pdf:
        fig, ax = page(pdf, 1, "M3", "FITUR DAN IMBALANCE")
        y = title(ax, "Laporan Milestone M3",
                  subtitle="Notebook 06–08 · Eksperimen fitur lanjutan, strategi imbalance, tuning, dan threshold.")
        y = paragraph(ax, "M3 meneruskan titik awal M2: Logistic Regression + F5. Protokol repeated CV "
                          "5×3 menetapkan data test tidak dipakai untuk seleksi. Aturan penerimaan fitur "
                          "memerlukan PR-AUC meningkat, ROC-AUC tidak turun, dan PR-AUC membaik pada "
                          "sekurangnya 10 dari 15 fold.", y)
        y = paragraph(ax, f"Keputusan fitur mencatat G5={feature_decision['g5']} dan "
                          f"G6 peer={feature_decision['peer']}; keduanya tidak masuk konfigurasi final.", y)
        rows = [[r["Model"], r["Strategi"], r["F1"], r["Recall"], r["Precision"], r["PR-AUC"]]
                for r in imbalance]
        y = table(ax, y, 1, "Strategi penanganan imbalance (CV)",
                  ["Model", "Strategi", "F1", "Recall", "Precision", "PR-AUC"], rows,
                  "Nilai disalin dari m3_strategi_imbalance.csv. Pada Logistic Regression, class_weight "
                  "dan RandomOverSampler menaikkan recall, namun menurunkan precision dan F1 dari strategi tanpa penanganan.",
                  widths=[.20, .22, .13, .14, .17, .14], font=6.9, row_height=.026)
        y = bullets(ax, [
            "Strategi imbalance tidak mendominasi semua metrik; tidak ada satu pilihan yang unggul pada recall, precision, F1, dan PR-AUC sekaligus.",
            "Keputusan fitur memilih titik awal S0/F5 tanpa G5/G6, sesuai aturan penerimaan yang ditetapkan sebelum evaluasi test.",
        ], y)
        save(pdf, fig, 1)

        fig, ax = page(pdf, 2, "M3", "TUNING")
        y = title(ax, "Tuning model dan pemilihan threshold")
        rows = [[r["Model"], r["PR-AUC (CV)"], r["ROC-AUC (CV)"],
                 r["F1 @0,5 (CV)"], r["Recall @0,5 (CV)"]] for r in tuning]
        y = table(ax, y, 2, "Hasil tuning pada cross-validation",
                  ["Model", "PR-AUC (CV)", "ROC-AUC (CV)", "F1 @0.5", "Recall @0.5"], rows,
                  "Sumber m3_hasil_tuning.csv. Logistic Regression memiliki PR-AUC CV tertinggi di antara tiga keluarga model yang dituning.",
                  widths=[.24, .20, .20, .18, .18], font=7.3, row_height=.034)
        params = tune_decision["hiperparameter"]["Logistic Regression"]
        y = paragraph(ax, f"Konfigurasi yang dipilih: Logistic Regression, C={params['C']:.4f}, "
                          f"penalty={params['penalty']}, class_weight={params['class_weight']}; "
                          f"threshold final {tune_decision['threshold_final']:.2f} dengan kebijakan "
                          f"{tune_decision['kebijakan_threshold']}.", y)
        cost = tune_decision["asumsi_biaya"]
        y = paragraph(ax, f"Catatan: asumsi biaya tercatat FN={cost['COST_FN']}, FP={cost['COST_FP']} "
                          f"dan target recall={cost['RECALL_TARGET']:.2f}; semuanya asumsi ilustratif, "
                          "bukan biaya bisnis hasil pengukuran. Threshold F1 tidak diklaim memenuhi target recall.", y)
        y = bullets(ax, [
            "Threshold dipilih menggunakan prediksi training/out-of-fold; data test tidak digunakan untuk mencari threshold.",
            "Perubahan threshold meningkatkan recall dengan mengorbankan precision, sehingga pemilihan threshold memerlukan tujuan dan biaya kesalahan yang jelas.",
        ], y)
        save(pdf, fig, 2)

        fig, ax = page(pdf, 3, "M3", "PERBANDINGAN BERTAHAP")
        y = title(ax, "Perbandingan tahap M1–M3",
                  subtitle="Repeated Stratified CV 5×2 pada training; hasil ini bukan evaluasi test.")
        rows = [[r["Kondisi"], r["F1"], r["Recall"], r["Precision"], r["PR-AUC"]]
                for r in stages]
        y = table(ax, y, 3, "Metrik lintas tahap",
                  ["Kondisi", "F1", "Recall", "Precision", "PR-AUC"], rows,
                  "Sumber m3_perbandingan_bertahap.csv. M3 final menaikkan rerata CV F1/recall, menurunkan precision, dan mempertahankan PR-AUC.",
                  widths=[.32, .16, .17, .18, .17], font=7.2, row_height=.031)
        y = image(ax, y, 1, "Metrik berulang lintas tahap",
                  FIGURES / "m3_perbandingan_bertahap.png",
                  "Grafik tersimpan hasil Notebook 08; batang menunjukkan rerata dan error bar menunjukkan simpangan baku fold.",
                  height=.27)
        y = paragraph(ax, "Kesimpulan M3: Logistic Regression dipilih untuk evaluasi final karena hasil CV "
                          "dan keputusan eksperimen kelompok. Keputusan ini tidak menjamin hasil test terbaik.", y)
        save(pdf, fig, 3)
    print(out)


def report_m4() -> None:
    results = read_json(EVALUATION / "evaluasi_test.json")
    out = REPORTS / "M4/laporan_M4.pdf"
    with PdfPages(out) as pdf:
        fig, ax = page(pdf, 1, "M4", "HASIL TEST")
        y = title(ax, "Laporan Milestone M4",
                  subtitle="Notebook 09 · Evaluasi akhir satu kali pada test setelah konfigurasi model dikunci.")
        y = paragraph(ax, f"Test berisi {results['data_test']['n']} baris dan "
                          f"{results['data_test']['resign']} kasus positif. evaluasi_test.json mencatat "
                          f"{results['jumlah_eksekusi']} eksekusi.", y)
        rows = [[r["Model"], f'{r["Threshold"]:.2f}', f'{r["Accuracy"]:.4f}',
                 f'{r["Precision"]:.4f}', f'{r["Recall"]:.4f}', f'{r["F1"]:.4f}',
                 f'{r["ROC-AUC"]:.4f}', f'{r["PR-AUC"]:.4f}'] for r in results["hasil"]]
        y = table(ax, y, 1, "Perbandingan model pada test",
                  ["Model", "Thr.", "Acc.", "Prec.", "Recall", "F1", "ROC-AUC", "PR-AUC"], rows,
                  "Disalin dari hasil_test_final.csv. Model final bukan yang terbaik pada semua metrik: M2 memiliki F1/accuracy/PR-AUC lebih tinggi, sementara final memiliki recall sedikit lebih tinggi.",
                  widths=[.25, .08, .09, .09, .10, .08, .15, .16], font=6.5, row_height=.026)
        final = results["hasil"][-1]
        y = paragraph(ax, f"Pada threshold {final['Threshold']:.2f}, model final menghasilkan "
                          f"TP={final['TP']}, FP={final['FP']}, FN={final['FN']}, TN={final['TN']}. "
                          "Artinya 26 dari 47 kasus positif pada test tidak terdeteksi.", y)
        y = image(ax, y, 1, "Kurva ROC/PR dan confusion matrix",
                  FIGURES / "gambar1_roc_pr_cm.png",
                  "Keluaran Notebook 09 pada test; confusion matrix menampilkan baseline M1 dan model final.",
                  height=.22)
        save(pdf, fig, 1)

        fig, ax = page(pdf, 2, "M4", "KALIBRASI DAN INTERPRETASI")
        y = title(ax, "Kalibrasi dan interpretasi model")
        y = paragraph(ax, "Reliability diagram membandingkan probabilitas prediksi dengan fraksi positif "
                          "aktual. Koefisien dan permutation importance bersifat deskriptif; keduanya "
                          "tidak menunjukkan hubungan sebab-akibat.", y)
        y = image(ax, y, 2, "Reliability diagram",
                  FIGURES / "gambar2_kalibrasi.png",
                  "Garis diagonal menunjukkan kalibrasi sempurna; bin dibentuk dari probabilitas pada test.",
                  height=.32, width=.48, left=.26)
        y = image(ax, y, 3, "Koefisien dan permutation importance",
                  FIGURES / "gambar3_interpretasi.png",
                  "Koefisien dipengaruhi korelasi fitur; importance menunjukkan penurunan PR-AUC ketika fitur diacak.",
                  height=.27)
        save(pdf, fig, 2)

        fig, ax = page(pdf, 3, "M4", "KETIDAKPASTIAN DAN BATASAN")
        y = title(ax, "Ketidakpastian, keterbatasan, dan kesimpulan")
        ci = read_csv(EVALUATION / "ci_bootstrap_model_final.csv")
        rows = [[r["Metrik (model final)"], f'{float(r["Nilai"]):.4f}',
                 f'{float(r["CI 95% bawah"]):.4f}', f'{float(r["CI 95% atas"]):.4f}'] for r in ci]
        y = table(ax, y, 2, "Interval bootstrap 95% model final",
                  ["Metrik", "Nilai", "Batas bawah", "Batas atas"], rows,
                  f"2.000 bootstrap resamples sesuai evaluasi_test.json. CI menunjukkan ketidakpastian pada test, bukan jaminan generalisasi.",
                  widths=[.36, .18, .22, .22], font=7.7, row_height=.032)
        paired = results["selisih_berpasangan"]
        keys = ["ΔF1 vs baseline M1", "ΔRecall vs baseline M1", "ΔF1 vs titik awal M2"]
        subset = [next(r for r in paired if r["Selisih (final - pembanding)"] == key) for key in keys]
        rows = [[r["Selisih (final - pembanding)"], f'{r["Nilai"]:.4f}',
                 f'[{r["CI 95% bawah"]:.4f}, {r["CI 95% atas"]:.4f}]',
                 r["CI mencakup 0?"]]
                for r in subset]
        y = table(ax, y, 3, "Selisih berpasangan dengan bootstrap",
                  ["Perbandingan", "Δ", "CI 95%", "Memuat 0"], rows,
                  "CI yang memuat nol belum menunjukkan perbedaan yang tegas pada resampling ini.",
                  widths=[.36, .12, .32, .16], font=7.1, row_height=.032)
        y = bullets(ax, [
            "Satu test split berisi 47 positif; ketidakpastian masih besar.",
            "Model final melewatkan 26 kasus positif dan menghasilkan 16 false positive.",
            "Dataset benchmark tidak membuktikan generalisasi ke perusahaan/periode lain atau fairness lintas kelompok.",
            "Model ini untuk eksperimen akademik, bukan dasar tunggal keputusan karyawan.",
        ], y)
        save(pdf, fig, 3)
    print(out)


def report_m5() -> None:
    results = read_json(EVALUATION / "evaluasi_test.json")
    out = REPORTS / "M5/laporan_M5.pdf"
    with PdfPages(out) as pdf:
        fig, ax = page(pdf, 1, "M5", "SINTESIS EKSPERIMEN")
        y = title(ax, "Laporan M5 — Sintesis dan Dokumentasi",
                  subtitle="README proyek memetakan M5 sebagai analisis akhir/dokumentasi, bukan notebook baru.")
        rows = [
            ["Split", "1.176 train / 294 test", "190 / 47 positif", "Stratified 80:20, seed 42"],
            ["Baseline M1", "F1 0.4571", "Recall 0.3404", "Test"],
            ["Titik awal M2", "F1 0.5263", "Recall 0.4255", "Test"],
            ["Model final M3", "F1 0.5000", "Recall 0.4468", "Test; threshold 0.41"],
            ["CI F1 final", "0.3561–0.6265", "2.000 resamples", "Bootstrap 95%"],
        ]
        y = table(ax, y, 1, "Sintesis hasil tersimpan",
                  ["Bukti", "Metrik/ukuran", "Rincian", "Sumber"], rows,
                  "Disusun dari split_info.json, hasil_test_final.csv, dan ci_bootstrap_model_final.csv. Tidak ada eksperimen baru pada M5.",
                  widths=[.21, .27, .25, .23], font=7.5, row_height=.035)
        y = image(ax, y, 1, "Perbandingan metrik M1–M3 pada repeated CV",
                  FIGURES / "m3_perbandingan_bertahap.png",
                  "Hasil training CV; tidak dicampur dengan skor test.",
                  height=.26)
        y = paragraph(ax, "Hasil akhir perlu menyatakan model final bukan pemenang di semua metrik. Titik awal "
                          "M2 memperoleh F1 test lebih tinggi, sedangkan threshold final sedikit menaikkan recall.", y)
        save(pdf, fig, 1)

        fig, ax = page(pdf, 2, "M5", "AUDIT DAN KESIAPAN LAPORAN")
        y = title(ax, "Jejak reproduksibilitas dan tindak lanjut")
        y = bullets(ax, [
            "Dataset asli dan split training/test tersimpan di data/raw/ dan data/processed/.",
            "Notebook 01–09 menyimpan output eksekusi; keputusan eksperimen tahap demi tahap tersimpan sebagai JSON.",
            "Konfigurasi final dan hash dicatat sebelum evaluasi; file hasil mencatat evaluasi test satu kali.",
            "Model final, tabel metrik, interval bootstrap, visualisasi, dan konfigurasi tersimpan di repository.",
            "Nama/NIM anggota masih perlu diisi oleh kelompok pada laporan final.",
            "Kelompok harus mencocokkan struktur dengan template dosen dan meninjau semua klaim sebelum pengumpulan.",
        ], y)
        y = table(ax, y, 2, "Batas klaim dokumentasi",
                  ["Klaim", "Status bukti"], [
                      ["Hasil CV dan test", "Tersimpan; laporkan terpisah"],
                      ["Kinerja lintas perusahaan", "Belum diuji"],
                      ["Fairness / dampak HR", "Belum dibuktikan"],
                      ["Intervensi retensi kausal", "Tidak dievaluasi"],
                  ], "Tabel ini mencegah ringkasan laporan menyatakan lebih dari yang ditunjukkan eksperimen.",
                  widths=[.42, .48], font=8, row_height=.038)
        y = paragraph(ax, "Laporan M5 ini adalah sintesis dari output kelompok, bukan klaim bahwa dokumen "
                          "resmi sudah disetujui atau dikumpulkan.", y)
        save(pdf, fig, 2)
    print(out)


def report_m6() -> None:
    results = read_json(EVALUATION / "evaluasi_test.json")
    out = REPORTS / "M6/laporan_M6.pdf"
    with PdfPages(out) as pdf:
        fig, ax = page(pdf, 1, "M6", "NARASI PRESENTASI")
        y = title(ax, "Laporan M6 — Bahan Presentasi dan Defense",
                  subtitle="README proyek memetakan M6 sebagai presentasi/defense; ini kerangka berbasis hasil, bukan bukti presentasi sudah dilaksanakan.")
        rows = [[r["Model"], f'{r["F1"]:.4f}', f'{r["Precision"]:.4f}',
                 f'{r["Recall"]:.4f}', f'{r["PR-AUC"]:.4f}',
                 f'{r["TP"]}/{r["FP"]}/{r["FN"]}/{r["TN"]}']
                for r in results["hasil"][1:]]
        y = table(ax, y, 1, "Bukti utama untuk slide hasil",
                  ["Model", "F1", "Precision", "Recall", "PR-AUC", "TP/FP/FN/TN"], rows,
                  "Test 294 baris, 47 positif; threshold baseline/M2=0.50 dan final=0.41. Sumber: hasil_test_final.csv.",
                  widths=[.29, .10, .14, .12, .12, .23], font=7, row_height=.033)
        y = bullets(ax, [
            "Mulai dari masalah attrition dan kelas positif yang hanya sekitar 16%.",
            "Jelaskan split stratified, validasi CV pada training, dan test ditahan sampai evaluasi final.",
            "Uraikan mengapa F5 dipilih sebagai titik awal dan mengapa G5/G6 tidak dipakai di konfigurasi final.",
            "Tunjukkan trade-off threshold final: recall lebih tinggi daripada M2, tetapi precision dan F1 lebih rendah.",
        ], y)
        y = image(ax, y, 1, "Kurva ROC/PR dan confusion matrix",
                  FIGURES / "gambar1_roc_pr_cm.png",
                  "Gunakan untuk menerangkan trade-off; tekankan 26 false negative model final.",
                  height=.25)
        save(pdf, fig, 1)

        fig, ax = page(pdf, 2, "M6", "PERTANYAAN DEFENSE")
        y = title(ax, "Pertanyaan yang perlu disiapkan")
        prompts = [
            ("Mengapa accuracy tidak cukup?",
             "Dummy mayoritas memperoleh accuracy 0.8401 tetapi recall/F1 kelas positif nol."),
            ("Mengapa Logistic Regression dipilih?",
             "Hasil tuning CV kompetitif dan prosedur kelompok memilihnya; hasil test tidak menunjukkan unggul pada semua metrik."),
            ("Mengapa threshold 0.41?",
             "Threshold dipilih dari training/CV memakai kebijakan F1, bukan dicari dengan mengoptimalkan test."),
            ("Apa konsekuensi operasional yang terlihat?",
             "Test mencatat 21 TP, 16 FP, dan 26 FN pada model final; biaya nyata belum diukur."),
            ("Seberapa pasti estimasinya?",
             "CI bootstrap 95% F1 final 0.3561–0.6265; test hanya memiliki 47 kasus positif."),
            ("Apakah fitur penting menyebabkan resign?",
             "Tidak dapat disimpulkan; koefisien dan permutation importance hanya bersifat deskriptif."),
            ("Apakah model siap dipakai perusahaan?",
             "Belum; dibutuhkan validasi lokal, kajian fairness/privacy, tujuan threshold yang disepakati, dan pengawasan manusia."),
        ]
        for prompt, answer in prompts:
            y = paragraph(ax, prompt, y, size=9.7, color=ACCENT)
            y = paragraph(ax, answer, y, size=9.1)
        y = paragraph(ax, "Sesuaikan kerangka ini dengan batas waktu presentasi, template dosen, dan pembagian "
                          "peran anggota. Dokumen tidak menyatakan presentasi/defense telah berlangsung.", y)
        save(pdf, fig, 2)
    print(out)


def report_m7() -> None:
    out = REPORTS / "M7/laporan_M7.pdf"
    with PdfPages(out) as pdf:
        fig, ax = page(pdf, 1, "M7", "STATUS DOKUMENTASI")
        y = title(ax, "Status M7 — Brief Belum Tersedia",
                  subtitle="Project ID W09 · Kelompok A09")
        y = paragraph(ax, "Pemetaan pada README proyek menjelaskan notebook 01–09 untuk M1–M4, M5 sebagai "
                          "analisis/dokumentasi, dan M6 sebagai presentasi/defense. Berkas yang tersedia "
                          "tidak mendefinisikan tujuan, format, atau eksperimen M7.", y)
        y = table(ax, y, 1, "Inventaris bukti pada repository",
                  ["Bukti", "Status"], [
                      ["Notebook", "01–09; label M1–M4"],
                      ["Keputusan eksperimen", "Baseline, kandidat M2, eksperimen/tuning/perbandingan M3"],
                      ["Evaluasi final", "Notebook 09 / M4"],
                      ["Brief atau rubrik M7", "Tidak tersedia"],
                      ["Hasil eksperimen M7", "Tidak tersedia"],
                  ], "Status ini hanya berdasarkan berkas repository yang tersedia; bukan konfirmasi resmi dari dosen.",
                  widths=[.39, .51], font=8, row_height=.04)
        y = paragraph(ax, "Tidak ada kegiatan atau hasil M7 yang dikarang pada laporan ini.", y)
        y = bullets(ax, [
            "Minta brief/rubrik M7 kepada dosen atau periksa LMS.",
            "Setelah ketentuan tersedia, ganti dokumen status ini dengan laporan berbasis eksperimen/artefak M7 yang sebenarnya.",
        ], y)
        y = paragraph(ax, "Dokumen ini bukan pengganti laporan akademik M7 dan belum dapat dianggap sebagai "
                          "deliverable resmi milestone.", y)
        save(pdf, fig, 1)
    print(out)


def main() -> None:
    report_m1()
    report_m2()
    report_m3()
    report_m4()
    report_m5()
    report_m6()
    report_m7()
    print("Lowest page content y:", {k: round(v, 3) for k, v in PAGE_BOTTOM.items()})


if __name__ == "__main__":
    main()
