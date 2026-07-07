from playwright.sync_api import sync_playwright
import time
import os
import re
import pandas as pd

def Tworcy_Twoj_Parser(strona_playwright):
    """
    Stabilny parser sekwencyjny. Wyciąga Imię, Wiek, Bio oraz Karteczki
    bezpośrednio z surowego tekstu karty, gwarantując idealny układ kolumn.
    """
    dane = {
        "wiek_i_imie": "",
        "bio": "",
        "zainteresowania": "",
        "karteczki": "",
        "cechy_lista": "",
        "linki_zdjec": "",  
        "ilosc_zdjec": 0
    }
    
    try:
        # Czekamy na główny kontener profilu
        strona_playwright.wait_for_selector(".encounters-story-profile", timeout=3000)
        kontener = strona_playwright.locator(".encounters-story-profile").first
        
        # Pobieramy czysty tekst z profilu renderowany linia po linii
        caly_tekst = kontener.inner_text()
        linijki = [l.strip() for l in caly_tekst.split("\n") if l.strip()]
        dane["cechy_lista"] = " | ".join(linijki)
        
        if not linijki:
            return dane
            
        # 1. WYCIĄGAMY IMIĘ I WIEK
        for linijka in linijki[:3]:
            m = re.search(r"([A-ZŁŚĆŻŹÓ][a-złśćżźó]+),\s*(\d{2})", linijka)
            if m:
                dane["wiek_i_imie"] = f"{m.group(1)}, {m.group(2)}"
                break
        if not dane["wiek_i_imie"]:
            dane["wiek_i_imie"] = linijki[0]

        # Słownik znanych pytań z karteczek Bumble
        naglowki_prompts = [
            "moja pokorna przechwałka", "najbardziej zwariowana rzecz", 
            "wyprawa moich marzeń", "uwielbiam", "idealna niedziela",
            "klucz do mojego serca", "nie zniosę w relacji", "zielone flagi",
            "rozmawiam o", "skrajności", "w relacji szukam"
        ]
        
        bio_linie = []
        karteczki_linie = []
        hobby_linie = []
        w_sekcji_bio = False
        
        # 2. PARSOWANIE LINIA PO LINII
        for i, linijka in enumerate(linijki):
            linijka_low = linijka.lower()
            
            # Detekcja sekcji bio
            if "moje bio" in linijka_low:
                w_sekcji_bio = True
                continue
                
            if w_sekcji_bio:
                if "karteczka" in linijka_low or any(n in linijka_low for n in naglowki_prompts) or len(linijka) < 2:
                    w_sekcji_bio = False
                else:
                    bio_linie.append(linijka)
                    continue
            
            # Detekcja karteczek (Pytanie -> Następna linia to odpowiedź)
            is_prompt = any(n in linijka_low for n in naglowki_prompts)
            if is_prompt and i + 1 < len(linijki):
                odpowiedz = linijki[i+1]
                if "karteczka" not in odpowiedz.lower():
                    karteczki_linie.append(f"{linijka}: {odpowiedz}")
                    continue
            
            # Zbieranie pozostałych cech (krótkie teksty: zodiak, praca, miasto)
            czarna_lista = ["zweryfikowany", "wyślij", "profil", "polub", "poczekalnia", "rozmowy", "karteczka", "moje bio", "nieprzeczytane", "najnowsze"]
            if len(linijka) < 45 and not any(c in linijka_low for c in czarna_lista):
                if linijka_low not in dane["wiek_i_imie"].lower() and not any(linijka in kp for kp in karteczki_linie):
                    if linijka not in hobby_linie:
                        hobby_linie.append(linijka)

        # Koło ratunkowe dla bio: jeśli nie było napisu "Moje bio", szukamy najdłuższego bloku tekstu
        if not bio_linie:
            for linijka in linijki:
                if len(linijka) > 40 and "profil" not in linijka.lower() and not any(n in linijka.lower() for n in naglowki_prompts):
                    bio_linie.append(linijka)

        dane["bio"] = " ".join(bio_linie)
        dane["karteczki"] = " || ".join(karteczki_linie)
        dane["zainteresowania"] = ", ".join(hobby_linie)
        
    except Exception as e:
        print(f"Błąd parsowania: {e}")

    return dane

def zapisz_do_bazy_csv(dane_profilu, sciezka_bazy="baza_profili.csv"):
    df_nowy = pd.DataFrame([dane_profilu])
    
    # Stała, sztywna kolejność kolumn w pliku wyjściowym
    kolejnosc_kolumn = ["wiek_i_imie", "bio", "zainteresowania", "karteczki", "cechy_lista", "linki_zdjec", "ilosc_zdjec", "pobrane_w"]
    df_nowy = df_nowy.reindex(columns=kolejnosc_kolumn)
    
    if os.path.exists(sciezka_bazy) and os.path.getsize(sciezka_bazy) > 0:
        try:
            df_baza = pd.read_csv(sciezka_bazy, sep=";", encoding="utf-8-sig")
            if "cechy_lista" in df_baza.columns and dane_profilu["cechy_lista"] in df_baza["cechy_lista"].values:
                print("-> Ten profil już mamy w bazie. Pomijam.")
                return False
            df_baza = pd.concat([df_baza, df_nowy], ignore_index=True)
            df_baza.to_csv(sciezka_bazy, index=False, sep=";", encoding="utf-8-sig")
        except Exception as e:
            df_nowy.to_csv(sciezka_bazy, index=False, sep=";", encoding="utf-8-sig")
    else:
        df_nowy.to_csv(sciezka_bazy, index=False, sep=";", encoding="utf-8-sig")
        
    lacznie_w_bazie = len(pd.read_csv(sciezka_bazy, sep=";", encoding="utf-8-sig"))
    print(f"-> Zapisano! Łącznie w bazie: {lacznie_w_bazie} profili.")
    return True

def uruchom_masowego_bota(ile_profili=100):
    print(f"Uruchamiam system z głębokim maskowaniem. Cel: {ile_profili} profili...")
    folder_zdjec = "pobrane_zdjecia"
    
    if not os.path.exists(folder_zdjec):
        os.makedirs(folder_zdjec)
        
    # Słownik sesji odizolowany na nowo
    user_data_dir = os.path.abspath("./bumble_session_new")
    
    with sync_playwright() as p:
        # URUCHOMIENIE W TRYBIE DETEKCJI LUDZKIEJ (Używa czystego Chrome z Twojego systemu)
        context = p.chromium.launch_persistent_context(
            user_data_dir, 
            headless=False,
            channel="chrome",  # Kluczowe: odpala oficjalny Google Chrome zamiast deweloperskiego Chromium
            no_viewport=True,
            args=[
                "--start-maximized",
                "--disable-blink-features=AutomationControlled",
                "--excludeSwitches=enable-automation",
                "--use-fake-ui-for-media-stream"
            ]
        )
        page = context.new_page()
        
        # Całkowity brak blokad czasowych na start
        page.set_default_timeout(0)
        
        print("Wchodzę na Bumble... Omijamy systemy detekcji.")
        page.goto("https://bumble.com/app")
        
        # Czas na zalogowanie
        print("Masz teraz 30 sekund na kliknięcie akceptacji cookies, zalogowanie się i wejście w karty.")
        time.sleep(30)
        
        zebrane = 0
        while zebrane < ile_profili:
            print(f"\n--- Skanuję profil nr {zebrane + 1} ---")
            
            try:
                page.wait_for_selector(".encounters-story-profile", timeout=10000)
            except:
                print("Profil się nie załadował. Możliwe okno dialogowe lub koniec profili. Odświeżam...")
                page.reload()
                time.sleep(5)
                continue
                
            time.sleep(2.5)
            
            # Przewijanie karty
            try:
                for _ in range(5):
                    page.keyboard.press("PageDown")
                    time.sleep(0.4)
                page.keyboard.press("Home")
                time.sleep(0.8)
            except Exception as e:
                print(f"Problem ze skrolowaniem: {e}")
            
            efekt_parsera = Tworcy_Twoj_Parser(page)
            efekt_parsera["pobrane_w"] = time.strftime("%Y-%m-%d %H:%M:%S")
            
            id_profilu = time.strftime("%Y%m%d_%H%M%S")
            nazwa_pliku_relatywna = f"profil_{id_profilu}_foto_main.png"
            pelna_sciezka_pliku = os.path.join(folder_zdjec, nazwa_pliku_relatywna)
            
            try:
                page.screenshot(path=pelna_sciezka_pliku)
                efekt_parsera["linki_zdjec"] = nazwa_pliku_relatywna
                efekt_parsera["ilosc_zdjec"] = 1
            except Exception as e:
                efekt_parsera["linki_zdjec"] = ""
                efekt_parsera["ilosc_zdjec"] = 0
            
            czy_zapisano = zapisz_do_bazy_csv(efekt_parsera)
            if czy_zapisano:
                zebrane += 1
            
            print("Przechodzę do następnego profilu (ArrowLeft)...")
            page.keyboard.press("ArrowLeft")
            time.sleep(2.5)        
        
        context.close()

if __name__ == "__main__":
    uruchom_masowego_bota(ile_profili=5)