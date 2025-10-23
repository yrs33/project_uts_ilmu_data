from flask import Flask, render_template
import matplotlib
matplotlib.use('Agg')  # cegah warning GUI
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import os

app = Flask(__name__)

# ====== SETUP FOLDER GAMBAR ======
IMG_DIR = "static/img"
os.makedirs(IMG_DIR, exist_ok=True)

# ====== LOAD DATASET DARI CSV ======
df = pd.read_csv("heart_disease.csv")  # pastikan file ada di folder yang sama dengan app.py
df.columns = [c.lower() for c in df.columns]  # semua nama kolom lowercase

@app.route('/')
def index():
    # ====== CEK DAN TABEL MISSING VALUE ======
    missing_values = df.isnull().sum()
    missing_table_html = pd.DataFrame({
        'Kolom': missing_values.index,
        'Jumlah Missing': missing_values.values
    }).to_html(classes='table table-bordered table-striped table-sm', index=False)

    # ====== TANGANI MISSING VALUE ======
    df_filled = df.copy()
    for col in df_filled.columns:
        if df_filled[col].isnull().sum() > 0:
            if df_filled[col].dtype == 'object':
                df_filled[col] = df_filled[col].fillna(df_filled[col].mode()[0])
            else:
                df_filled[col] = df_filled[col].fillna(df_filled[col].mean())

    # ====== DETEKSI OUTLIER (IQR) ======
    Q1 = df_filled.quantile(0.25)
    Q3 = df_filled.quantile(0.75)
    IQR = Q3 - Q1
    outliers = ((df_filled < (Q1 - 1.5 * IQR)) | (df_filled > (Q3 + 1.5 * IQR))).sum()
    outlier_table_html = pd.DataFrame({
        'Kolom': outliers.index,
        'Jumlah Outlier': outliers.values
    }).to_html(classes='table table-bordered table-striped table-sm', index=False)

    # ====== STATISTIK DESKRIPTIF ======
    stats_desc = df_filled.describe().to_html(classes='table table-bordered table-hover table-sm')

    # ====== FUNGSI SIMPAN GAMBAR ======
    def save_plot(fig, name):
        path = os.path.join(IMG_DIR, name)
        fig.savefig(path, bbox_inches='tight')
        plt.close(fig)

    # Kolom penting
    gender_col = 'sex'   # sesuaikan jika berbeda di CSV
    target_col = 'num'   # sesuaikan jika berbeda di CSV

    # ====== PLOT ======
    # 1. Distribusi Usia Pasien
    fig1, ax1 = plt.subplots()
    df_filled['age'].hist(ax=ax1, bins=20)
    ax1.set_title("Distribusi Usia Pasien")
    ax1.set_xlabel("Usia")
    ax1.set_ylabel("Jumlah")
    save_plot(fig1, 'distribusi_usia.png')

    # 2. Perbandingan Thalach
    fig2, ax2 = plt.subplots()
    df_filled.boxplot(column='thalach', by=gender_col, ax=ax2)
    ax2.set_title("Perbandingan Detak Jantung Maksimum (Thalach)\nAntara Laki-laki dan Perempuan")
    plt.suptitle("")
    save_plot(fig2, 'thalach_gender.png')

    # 3. Perbandingan Usia
    fig3, ax3 = plt.subplots()
    df_filled.boxplot(column='age', by=gender_col, ax=ax3)
    ax3.set_title("Perbandingan Usia (Age)\nAntara Laki-laki dan Perempuan")
    plt.suptitle("")
    save_plot(fig3, 'age_gender.png')

    # 4. Perbandingan Tipe Nyeri Dada
    fig4, ax4 = plt.subplots()
    pd.crosstab(df_filled['cp'], df_filled[gender_col]).plot(kind='bar', ax=ax4)
    ax4.set_title("Perbandingan Tipe Nyeri Dada (CP)\nAntara Laki-laki dan Perempuan")
    save_plot(fig4, 'cp_gender.png')

    # 5. Perbandingan Tekanan Darah Istirahat
    fig5, ax5 = plt.subplots()
    df_filled.boxplot(column='trestbps', by=gender_col, ax=ax5)
    ax5.set_title("Perbandingan Tekanan Darah Saat Istirahat (Trestbps)\nAntara Laki-laki dan Perempuan")
    plt.suptitle("")
    save_plot(fig5, 'trestbps_gender.png')

    # 6. Perbandingan Kadar Kolesterol
    fig6, ax6 = plt.subplots()
    df_filled.boxplot(column='chol', by=gender_col, ax=ax6)
    ax6.set_title("Perbandingan Kadar Kolesterol (Chol)\nAntara Laki-laki dan Perempuan")
    plt.suptitle("")
    save_plot(fig6, 'chol_gender.png')

    # 7. Perbandingan Oldpeak
    fig7, ax7 = plt.subplots()
    df_filled.boxplot(column='oldpeak', by=gender_col, ax=ax7)
    ax7.set_title("Perbandingan Oldpeak\nAntara Laki-laki dan Perempuan")
    plt.suptitle("")
    save_plot(fig7, 'oldpeak_gender.png')

    # 8. Perbandingan RestECG
    fig8, ax8 = plt.subplots()
    pd.crosstab(df_filled['restecg'], df_filled[gender_col]).plot(kind='bar', ax=ax8)
    ax8.set_title("Perbandingan Hasil Elektrokardiogram (RestECG)\nAntara Laki-laki dan Perempuan")
    save_plot(fig8, 'restecg_gender.png')

    # 9. Distribusi Status Penyakit Jantung - Laki-laki
    fig9, ax9 = plt.subplots()
    df_filled[df_filled[gender_col] == 1][target_col].value_counts().plot(kind='bar', ax=ax9)
    ax9.set_title("Distribusi Status Penyakit Jantung - Pasien Laki-laki")
    save_plot(fig9, 'status_male.png')

    # 10. Distribusi Status Penyakit Jantung - Perempuan
    fig10, ax10 = plt.subplots()
    df_filled[df_filled[gender_col] == 0][target_col].value_counts().plot(kind='bar', ax=ax10)
    ax10.set_title("Distribusi Status Penyakit Jantung - Pasien Perempuan")
    save_plot(fig10, 'status_female.png')

    # 11. Perbandingan Status Penyakit Jantung
    fig11, ax11 = plt.subplots()
    pd.crosstab(df_filled[gender_col], df_filled[target_col]).plot(kind='bar', ax=ax11)
    ax11.set_title("Perbandingan Status Penyakit Jantung\nAntara Laki-laki dan Perempuan")
    save_plot(fig11, 'status_compare.png')

    # 12. Distribusi Tekanan Darah Istirahat
    fig12, ax12 = plt.subplots()
    df_filled['trestbps'].hist(ax=ax12, bins=20)
    ax12.set_title("Distribusi Tekanan Darah Istirahat Pasien")
    save_plot(fig12, 'trestbps_dist.png')

    # 13. Hubungan Kolesterol dan Tekanan Darah
    fig13, ax13 = plt.subplots()
    ax13.scatter(df_filled['chol'], df_filled['trestbps'])
    ax13.set_title("Hubungan Kolesterol dan Tekanan Darah Istirahat")
    ax13.set_xlabel("Kolesterol")
    ax13.set_ylabel("Trestbps")
    save_plot(fig13, 'chol_trestbps.png')

    # 14. Histogram Pasien Penyakit Jantung
    fig14, ax14 = plt.subplots()
    df_filled[target_col].hist(ax=ax14)
    ax14.set_title("Histogram Pasien dengan dan tanpa Penyakit Jantung")
    save_plot(fig14, 'target_hist.png')

    # 15. Histogram Usia Laki-laki Positif Penyakit Jantung
    fig15, ax15 = plt.subplots()
    df_filled[(df_filled[gender_col] == 1) & (df_filled[target_col] > 0)]['age'].hist(ax=ax15, bins=10)
    ax15.set_title("Histogram Usia Pasien Laki-laki Positif Penyakit Jantung")
    save_plot(fig15, 'male_positive_age.png')

    # 16. Distribusi Usia Perempuan Positif Penyakit Jantung
    fig16, ax16 = plt.subplots()
    df_filled[(df_filled[gender_col] == 0) & (df_filled[target_col] > 0)]['age'].hist(ax=ax16, bins=10)
    ax16.set_title("Distribusi Usia Pasien Perempuan Positif Penyakit Jantung")
    save_plot(fig16, 'female_positive_age.png')

    # ====== KIRIM KE TEMPLATE ======
    plots = [
        'distribusi_usia.png', 'thalach_gender.png', 'age_gender.png', 'cp_gender.png',
        'trestbps_gender.png', 'chol_gender.png', 'oldpeak_gender.png', 'restecg_gender.png',
        'status_male.png', 'status_female.png', 'status_compare.png', 'trestbps_dist.png',
        'chol_trestbps.png', 'target_hist.png', 'male_positive_age.png', 'female_positive_age.png'
    ]

    return render_template(
        'index.html',
        missing_table=missing_table_html,
        outlier_table=outlier_table_html,
        stats_desc=stats_desc,
        plots=plots
    )

if __name__ == '__main__':
    app.run(debug=True)
