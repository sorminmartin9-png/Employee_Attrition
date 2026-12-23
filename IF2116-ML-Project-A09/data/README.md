# Data
| Folder | Isi |
|---|---|
| `raw/` | `WA_Fn-UseC_-HR-Employee-Attrition.csv` (asli, **tidak diubah**) |
| `processed/` | `train.csv`, `test.csv`, `split_info.json` hasil notebook 03 (stratified 80:20, `random_state=42`) |
| `external/` | Tidak dipakai; proyek hanya memakai dataset asli |

Notebook 04–09 membentuk pembagian yang sama secara deterministik lewat `src.data_preprocessing.load_split()`;
notebook 03 memeriksa bahwa file di `processed/` identik dengan pembagian itu.
