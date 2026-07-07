import pandas as pd
import re

def czysc_i_przygotuj_dane(sciezka_pliku="baza_profili.csv"):
    # Wczytujemy dane (jeśli poprawiłaś kod wyżej, użyj sep=";")
    # Na razie czytamy to, co masz na screenie (rozdzielane przecinkami)
    try:
        df = pd.read_csv(sciezka_pliku, sep=",", encoding="utf-8")
    except:
        df = pd.read_csv(sciezka_pliku, sep=";", encoding="utf-8-sig")

    print("Surowe kolumny:", df.columns.tolist())
    
    # 1. Wyciąganie WZROSTU jako liczby (szukamy cyfr przed 'cm')
    def wyciagnij_wzrost(tekst):
        match = re.search(r'(\d+)\s*cm', str(tekst))
        return int(match.group(1)) if match else None

    df['wzrost_num'] = df['cechy_lista'].apply(wyciagnij_wzrost)
    
    # 2. Mapowanie wykształcenia (zamieniamy na prostą skalę numeryczną)
    def koduj_wyksztalcenie(tekst):
        tekst = str(tekst)
        if "Magister" in tekst: return 3
        if "Licencjat" in tekst: return 2
        if "Studiuje" in tekst: return 1
        return 0 # Brak info / średnie

    df['wyksztalcenie_score'] = df['cechy_lista'].apply(koduj_wyksztalcenie)
    
    # 3. Flaga zodiaku (Sprawdzamy czy podał znak – co świadczy o zaangażowaniu w profil)
    znaki_zodiaku = ["Skorpion", "Lew", "Baran", "Byk", "Bliźnięta", "Rak", "Panna", "Waga", "Strzelec", "Koziorożec", "Wodnik", "Ryby"]
    df['podał_zodiak'] = df['cechy_lista'].apply(lambda x: int(any(znak in str(x) for znak in znaki_zodiaku)))

    print("\n--- PRZETWORZONE DANE DO MODELU ---")
    print(df[['wzrost_num', 'wyksztalcenie_score', 'podał_zodiak', 'ilosc_zdjec']].head())
    
    # Zapisujemy wyczyszczoną bazę jako wejście do modeli ML
    df.to_csv("czysta_baza_ml.csv", index=False, sep=";", encoding="utf-8-sig")
    print("\nZapisano czyste dane do 'czysta_baza_ml.csv'")

if __name__ == "__main__":
    czysc_i_przygotuj_dane()