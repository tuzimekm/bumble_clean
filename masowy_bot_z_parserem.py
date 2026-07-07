from playwright.sync_api import sync_playwright
import time
import os
import re
import pandas as pd

def Tworcy_Twoj_Parser(strona_playwright):
    """

    Wyciąga ukryte i leniwie ładowane elementy (bio, karteczki, pigułki hobby)
    bezpośrednio z pamięci DOM przeglądarki.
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
        # Czekamy na główną kartę
        strona_playwright.wait_for_selector(".encounters-story-profile", timeout=3000)
        
        # Pobieramy surowy zrzut tekstu dla celów analitycznych (backup)
        caly_tekst = strona_playwright.locator(".encounters-story-profile").first.inner_text()
        dane["cechy_lista"] = " | ".join([l.strip() for l in caly_tekst.split("\n") if l.strip()])
        
        # POPRAWIONY EXECUTE SCRIPT: Precyzyjniejsze selektory dla Bumble
        wyciagniete_dane = strona_playwright.evaluate("""
            () => {
                let wyniki = { name_age: "", bio: "", tags: [], prompts: [] };
                
                // 1. Imię i wiek
                let elName = document.querySelector(".encounters-story-profile__name");
                if (elName) wyniki.name_age = elName.innerText.trim().replace(/\\n/g, ", ");
                
                // 2. POPRAWIONE BIO: Szukamy bezpośrednio dedykowanego bloku tekstu o mnie
                let elBio = document.querySelector(".encounters-user-about__text, .encounters-story-profile__about, [class*='user-about']");
                if (elBio) {
                    wyniki.bio = elBio.innerText.trim();
                } else {
                    // Próba zapasowa: szukamy paragrafu wewnątrz sekcji o mnie
                    let backupBio = document.querySelector(".encounters-story-profile p");
                    if (backupBio && backupBio.innerText.length > 15) {
                        wyniki.bio = backupBio.innerText.trim();
                    }
                }
                
                // 3. Karteczki (prompts)
                let elPrompts = document.querySelectorAll(".encounters-story-profile__prompt, [class*='prompt']");
                elPrompts.forEach(p => {
                    if(p.innerText.trim()) {
                        wyniki.prompts.push(p.innerText.trim().replace(/\\n/g, ": "));
                    }
                });
                
                // 4. Hobby / Tagi (pigułki)
                let elPills = document.querySelectorAll("[class*='pill'], [class*='badge'], .pill-content");
                elPills.forEach(pill => {
                    let txt = pill.innerText.trim();
                    if (txt && txt.length < 40 && !txt.toLowerCase().includes("karteczka") && !wyniki.tags.includes(txt)) {
                        wyniki.tags.push(txt);
                    }
                });
                
                return wyniki;
            }
        """)
        
        # Mapujemy wyniki z JavaScriptu z powrotem do naszego słownika w Pythonie
        dane["wiek_i_imie"] = wyciagniete_dane["name_age"]
        dane["bio"] = wyciagniete_dane["bio"]
        dane["karteczki"] = " || ".join(wyciagniete_dane["prompts"])
        dane["zainteresowania"] = ", ".join(wyciagniete_dane["tags"])
        
    except Exception as e:
        print(f"Błąd zaawansowanej ekstrakcji DOM (JS Evaluation): {e}")

    return dane

def zapisz_do_bazy_csv(dane_profilu, sciezka_bazy="baza_profili.csv"):
    for klucz in dane_profilu:
        if isinstance(dane_profilu[klucz], str):
            dane_profilu[klucz] = dane_profilu[klucz].replace(";", " ")

    df_nowy = pd.DataFrame([dane_profilu])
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
    print(f"Uruchamiam system z głębokim maskowaniem i parserem JS. Cel: {ile_profili} profili...")
    folder_zdjec = "pobrane_zdjecia"
    
    if not os.path.exists(folder_zdjec):
        os.makedirs(folder_zdjec)
        
    user_data_dir = os.path.abspath("./bumble_session_new")
    
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir, 
            headless=False,
            channel="chrome", 
            no_viewport=True,
            args=[
                "--start-maximized",
                "--disable-blink-features=AutomationControlled",
                "--excludeSwitches=enable-automation",
                "--use-fake-ui-for-media-stream"
            ]
        )
        page = context.new_page()
        page.set_default_timeout(0)
        
        print("Wchodzę na Bumble...")
        page.goto("https://bumble.com/app")
        
        print("Masz teraz 30 sekund na kliknięcie akceptacji cookies, zalogowanie się i wejście w karty.")
        time.sleep(30)
        
        zebrane = 0
        while zebrane < ile_profili:
            print(f"\n--- Skanuję profil nr {zebrane + 1} ---")
            
            try:
                page.wait_for_selector(".encounters-story-profile", timeout=10000)
            except:
                print("Profil się nie załadował. Odświeżam...")
                page.reload()
                time.sleep(5)
                continue
                
            time.sleep(2.5)
            
            # POPRAWIONE SCROLOWANIE: Symulacja dokładniejszego czytania opisu
            try:
                for _ in range(4):
                    page.keyboard.press("PageDown")
                    time.sleep(0.5)
                time.sleep(1.0) # Dajemy DOM sekundę na render tekstu bio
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
    uruchom_masowego_bota(ile_profili=100)