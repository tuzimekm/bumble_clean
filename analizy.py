import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt

def run_full_analysis():
    # 1. Wczytanie danych
    df = pd.read_csv('finalny_dataset.csv')

    # 2. Czyszczenie danych (Preprocessing)
    df['wzrost'] = df['wzrost'].astype(str).str.replace(' cm', '', regex=False).str.strip()
    df['wzrost'] = pd.to_numeric(df['wzrost'], errors='coerce')
    df_clean = df.dropna(subset=['wzrost', 'wiek1', 'status_zdjecia']).copy()

    # 3. Wykrywanie i usuwanie outlierów (zakres 150-210 cm)
    df_clean = df_clean[(df_clean['wzrost'] >= 150) & (df_clean['wzrost'] <= 210)]
    
    srednia_gus = 178.0

    print("--- WYNIKI ANALIZY STATYSTYCZNEJ ---")

    # 4. Analiza statystyczna
    # Test Shapiro-Wilka (normalność)
    stat, p_shapiro = stats.shapiro(df_clean['wzrost'])
    print(f"Test Shapiro-Wilka (p-value): {p_shapiro:.4f}")

    # Test t-Studenta (porównanie z GUS)
    t_stat, p_ttest = stats.ttest_1samp(df_clean['wzrost'], srednia_gus)
    print(f"Test t-Studenta (porównanie z GUS, p-value): {p_ttest:.4f}")

    # Test Chi-kwadrat (zależność filtrów AI od zawyżania wzrostu)
    df_clean['czy_zawyza'] = df_clean['wzrost'] > srednia_gus
    df_clean['czy_fake'] = df_clean['status_zdjecia'] == 'FAKE_AI'
    contingency_table = pd.crosstab(df_clean['czy_fake'], df_clean['czy_zawyza'])
    chi2, p_chi2, _, _ = stats.chi2_contingency(contingency_table)
    print(f"Test Chi-kwadrat (p-value): {p_chi2:.4f}")

    # 5. Korelacja Spearmana (Wiek vs Wzrost)
    corr_spearman, p_spearman = stats.spearmanr(df_clean['wiek1'], df_clean['wzrost'])
    print(f"Korelacja Spearmana (wiek vs wzrost): {corr_spearman:.3f}, p-value: {p_spearman:.4f}")

    # 6. Analiza porównawcza: Wzrost w grupach OK vs FAKE_AI
    wzrost_ok = df_clean[df_clean['status_zdjecia'] == 'OK']['wzrost']
    wzrost_fake = df_clean[df_clean['status_zdjecia'] == 'FAKE_AI']['wzrost']
    
    print(f"Średni wzrost (OK): {wzrost_ok.mean():.2f} cm")
    print(f"Średni wzrost (FAKE_AI): {wzrost_fake.mean():.2f} cm")
    
    t_stat_grup, p_val_grup = stats.ttest_ind(wzrost_ok, wzrost_fake, equal_var=False)
    print(f"Test t-Studenta między grupami OK/FAKE (p-value): {p_val_grup:.4f}")

    # 7. Wizualizacja
    plt.figure(figsize=(10, 6))
    df_clean.boxplot(column='wzrost', by='status_zdjecia')
    plt.title('Porównanie wzrostu: OK vs FAKE_AI')
    plt.suptitle('')
    plt.show()

if __name__ == "__main__":
    run_full_analysis()