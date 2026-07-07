import pandas as pd
import re

# 1. Wczytaj plik CSV
df = pd.read_csv("baza_profili.csv")

# ==============================================================================
# --- LISTY SŁÓW KLUCZOWYCH (Ujednolicone do małych liter + Poprawiona kolejność) ---
# ==============================================================================
# Dodano 'agnostyka' bezpośrednio do listy, aby kod nie traktował jej jako ogólne "Inna"
religie = ['ateizm', 'buddyzm', 'katolicyzm', 'chrześcijaństwo', 'hinduizm', 'dzinizm', 'judaizm', 'mormonizm', 'kościoł jezusa chrystusa świetych w dniach ostatnich', 'islam', 'sikinizm', 'spirytualizm', 'agnostyka', 'inna','sikhizm']
polityka_opcje = ['apolityczny', 'umiarkowanie', 'liberalne', 'lewicowe', 'prawicowe', 'umiarkowane']

# Porządek od najbardziej szczegółowych do pojedynczych słów
szukam_opcje = [
    'długotrwały związek', 
    'chętnie się przekonam co z tego wyniknie', 
    'partnerka na całe życie', 
    'etyczna niemonogamia',
    'coś nieformalnego', 
    'małzeństwo', 
    'związek'
]

# Od najdłuższych fraz do najkrótszych, aby zapobiec błędnemu wycinaniu pojedynczych liter
alkohol_opcje = ['żyje w trzeźwości', 'w towarzystwie', 'nie pije', 'rzadko', 'czasami', 'nigdy', 'tak','niepijący']
cwiczenia_opcje = ['tak', 'czasami', 'bardzo rzadko', 'często']
wyksztalcenie_opcje = ['szkoła ponadgimnazjalna', 'technikum', 'student-licencjat', 'licencjat', 'student-podyplomowe/skie', 'magister', 'doktor','Magister']
chce_dzieci_opcje = ['Nie chce mieć dzieci', 'nie mam nic przeciwko', 'chce mieć dzieci', 'nie mam pewności']
palenie_opcje = ['czasami', 'nie', 'tak', 'probuje rzucic']
zodiaki = ['baran', 'byk', 'bliźnięta', 'rak', 'lew', 'panna', 'waga', 'skorpion', 'strzelec', 'koziorożec', 'wodnik', 'ryby']


# ==============================================================================
# --- FUNKCJE PRZESZUKUJĄCE CAŁY WIERSZ ---
# ==============================================================================

def znajdz_imie_w_wierszu(row):
    pelny_tekst = " ".join([str(val) for val in row.values if pd.notna(val)])
    wynik = re.search(r"\b[A-ZŻŹĆŃÓŁĘĄŚ][a-zżźćńółęąś]+\b", pelny_tekst)
    return wynik.group(0) if wynik else ""

def znajdz_wiek_w_wierszu(row):
    pelny_tekst = " ".join([str(val) for val in row.values if pd.notna(val)])
    wyniki = re.findall(r"\b\d{2}\b", pelny_tekst)
    for w in wyniki:
        if 18 <= int(w) <= 99:
            return w
    return ""

def znajdz_wzrost_w_wierszu(row):
    pelny_tekst = " ".join([str(val) for val in row.values if pd.notna(val)])
    wynik = re.search(r"\b\d{3}\s*(?:cm)?\b", pelny_tekst)
    return wynik.group(0) if wynik else ""

def znajdz_religie(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    for r in religie:
        if r in pelny_tekst:
            return r.capitalize()
    return "Inna"

def znajdz_polityke(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    for p in polityka_opcje:
        if p in pelny_tekst:
            return p.capitalize()
    return "Nieokreślone"

def znajdz_szukam(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    
    # Obsługa uciętego tekstu z aplikacji: "formalnego" -> "coś nieformalnego"
    if "formalnego" in pelny_tekst:
        return "Coś nieformalnego"
        
    for s in szukam_opcje:
        if s in pelny_tekst:
            return s.capitalize()
    return "Inne"

def znajdz_dzieci(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    if "nie mam dzieci" in pelny_tekst:
        return "Nie mam dzieci"
    elif "mam dzieci" in pelny_tekst:
        return "Mam dzieci"
    return "Brak danych"

def znajdz_alkohol(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    for a in alkohol_opcje:
        if a in pelny_tekst:
            return a.capitalize()
    return "Brak danych"

def znajdz_cwiczenia(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    for c in cwiczenia_opcje:
        if c in pelny_tekst:
            return c.capitalize()
    return "Brak danych"

def znajdz_wyksztalcenie(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    for w in wyksztalcenie_opcje:
        if w in pelny_tekst:
            if w == 'student-podyplomowe/magisterskie':
                return 'Student podyplomowe/magisterskie'
            return w.capitalize()
    return "Inne/brak danych"

def znajdz_chce_dzieci(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    for ch in chce_dzieci_opcje:
        if ch in pelny_tekst:
            return ch.capitalize()
    return "Brak danych"

def znajdz_palenie(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    for p in palenie_opcje:
        if p in pelny_tekst:
            return p.capitalize()
    return "Brak danych"

def znajdz_zdjecie(row):
    pelny_tekst = " ".join([str(val) for val in row.values if pd.notna(val)])
    wynik = re.search(r"\b[\w\-_]+\.png\b", pelny_tekst)
    return wynik.group(0) if wynik else "Brak pliku"

def znajdz_date(row):
    pelny_tekst = " ".join([str(val) for val in row.values if pd.notna(val)])
    wynik = re.search(r"\b\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\b", pelny_tekst)
    return wynik.group(0) if wynik else "Brak daty"

def znajdz_zodiak(row):
    pelny_tekst = " ".join([str(val).lower() for val in row.values if pd.notna(val)])
    for z in zodiaki:
        if re.search(r'\b' + re.escape(z) + r'\b', pelny_tekst):
            return z.capitalize()
    return "Nieznany"


# ==============================================================================
# --- FINALNA, BEZWZGLĘDNA FUNKCJA CZYSZCZĄCA "RESZTĘ" ---
# ==============================================================================
def wyciagnij_reszte_v3(dataframe_row):
    # Odtwarzamy tekst surowy wyłącznie z oryginalnych kolumn wejściowych,
    # ignorując nowo dodane kolumny strukturalne (zapobiega to wyciekom metadanych)
    surowe_wartosci = [str(val) for col, val in dataframe_row.items() if col not in [
        'imie', 'wiek1', 'wzrost', 'religia', 'polityka', 'szukam', 'dzieci', 
        'alkohol', 'cwiczenia', 'wyksztalcenie', 'chce_dzieci', 'palenie', 'znak_zodiaku', 'zdjecie', 'data'
    ] and pd.notna(val)]
    
    reszta = " ".join(surowe_wartosci)
    
    # Pobieramy wartości, które wyciągnęliśmy do nowych kolumn w tym wierszu
    wyciagniete_wartosci = [
        str(dataframe_row.get('imie', '')),
        str(dataframe_row.get('wiek1', '')),
        str(dataframe_row.get('wzrost', '')),
        str(dataframe_row.get('religia', '')),
        str(dataframe_row.get('polityka', '')),
        str(dataframe_row.get('szukam', '')),
        str(dataframe_row.get('dzieci', '')),
        str(dataframe_row.get('alkohol', '')),
        str(dataframe_row.get('cwiczenia', '')),
        str(dataframe_row.get('wyksztalcenie', '')),
        str(dataframe_row.get('chce_dzieci', '')),
        str(dataframe_row.get('palenie', '')),
        str(dataframe_row.get('znak_zodiaku', '')),
        str(dataframe_row.get('zdjecie', '')),
        str(dataframe_row.get('data', ''))
    ]
    
    # Dodatkowe ucięte lub problematyczne frazy do usunięcia
    wyciagniete_wartosci.extend(["formalnego", "nieformalnego"])
    
    for wartosc in wyciagniete_wartosci:
        # Blokada usuwania domyślnych ciągów tekstowych z bazy
        if wartosc and wartosc.lower() not in ["inna", "nieokreślone", "inne", "brak danych", "inne/brak danych", "brak pliku", "brak daty", "nieznany", "nan", ""]:
            # 1. Próba usunięcia jako osobnego słowa (bezpieczna dla zrostów językowych) z flagą IGNORECASE
            reszta = re.sub(r'\b' + re.escape(wartosc) + r'\b', "", reszta, flags=re.IGNORECASE)
            # 2. Rezerwowa próba usunięcia bez granic słowa na wypadek braku spacji w surowym stringu
            reszta = re.sub(re.escape(wartosc), "", reszta, flags=re.IGNORECASE)
            
    # Oczyszczanie znaków interpunkcyjnych i technicznych śmieci pozostałych po wycięciu
    reszta = re.sub(r'\|', '', reszta)
    reszta = re.sub(r',+', ',', reszta)  # Zbija ciągi przecinków w jeden
    reszta = re.sub(r'\s+', ' ', reszta).strip()
    
    # Czyszczenie pojedynczych wiszących przecinków na początku lub końcu tekstu
    if reszta.startswith(','): reszta = reszta[1:].strip()
    if reszta.endswith(','): reszta = reszta[:-1].strip()
        
    return reszta


# ==============================================================================
# --- 2. GENEROWANIE I UKŁADANIE NOWYCH KOLUMN ---
# ==============================================================================

print("Krok 1/2: Wyciągam i mapuję podstawowe dane...")
df.insert(0, "imie", df.apply(znajdz_imie_w_wierszu, axis=1))
df.insert(1, "wiek1", df.apply(znajdz_wiek_w_wierszu, axis=1))
df.insert(2, "wzrost", df.apply(znajdz_wzrost_w_wierszu, axis=1))
df.insert(3, "religia", df.apply(znajdz_religie, axis=1))
df.insert(4, "polityka", df.apply(znajdz_polityke, axis=1))
df.insert(5, "szukam", df.apply(znajdz_szukam, axis=1))
df.insert(6, "dzieci", df.apply(znajdz_dzieci, axis=1))
df.insert(7, "alkohol", df.apply(znajdz_alkohol, axis=1))
df.insert(8, "cwiczenia", df.apply(znajdz_cwiczenia, axis=1))
df.insert(9, "wyksztalcenie", df.apply(znajdz_wyksztalcenie, axis=1))
df.insert(10, "chce_dzieci", df.apply(znajdz_chce_dzieci, axis=1))
df.insert(11, "palenie", df.apply(znajdz_palenie, axis=1))
df.insert(12, "znak_zodiaku", df.apply(znajdz_zodiak, axis=1))
df.insert(13, "zdjecie", df.apply(znajdz_zdjecie, axis=1))
df.insert(14, "data", df.apply(znajdz_date, axis=1))

# Uruchamiamy bezwzględne czyszczenie kolumny 'reszta' wersją v3
print("Krok 2/2: Filtruję i czyszczę kolumnę 'reszta'...")
df.insert(15, "reszta", df.apply(wyciagnij_reszte_v3, axis=1))

# ==============================================================================
# --- 3. ZAPIS WYNIKÓW ---
# ==============================================================================
df.to_csv("wyczyszczone_dane_cale.csv", index=False)
print("\n[SUKCES] Pełny proces zakończony! Nowy plik został zapisany jako 'wyczyszczone_dane_cale.csv'.")