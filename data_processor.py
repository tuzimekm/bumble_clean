import pandas as pd
import re

# 1. Funkcja do parsowania raportu
def parse_report(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read().split('--------------------------------------------------')
        for entry in content:
            if 'Plik:' in entry:
                file_name = re.search(r'Plik: (.*)', entry).group(1).strip()
                # Logika: jeśli nie ma 'OK', uznajemy za FAKE_AI
                verdict = 'OK' if 'OK' in entry else 'FAKE_AI'
                data.append({'zdjecie': file_name, 'status_zdjecia': verdict})
    return pd.DataFrame(data)

# 2. Główna logika przetwarzania
def run_pipeline():
    # Wczytanie danych profilowych
    df_profiles = pd.read_csv('wyczyszczone_dane_cale.csv')
    
    # Przetworzenie raportu AI
    df_raport = parse_report('raport_bumble.txt')
    
    # Połączenie (Merge) po kolumnie 'zdjecie'
    # 'left' merge zachowuje wszystkie profile z oryginalnego CSV
    final_df = pd.merge(df_profiles, df_raport, on='zdjecie', how='left')
    
    # Wypełnienie brakujących statusów (jeśli jakiś profil nie miał raportu)
    final_df['status_zdjecia'] = final_df['status_zdjecia'].fillna('BRAK_DANYCH')
    
    # Zapis finalnego zbioru
    final_df.to_csv('finalny_dataset.csv', index=False)
    print("Sukces! 'finalny_dataset.csv' jest gotowy.")

if __name__ == "__main__":
    run_pipeline()