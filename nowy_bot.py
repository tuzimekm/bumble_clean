# Tworzymy unikalny identyfikator dla tego profilu (np. na podstawie czasu)
            id_profilu = time.strftime("%Y%m%d_%H%M%S")
            
            # Definiujemy nazwy dla OBU zdjęć
            nazwa_foto_main = f"profil_{id_profilu}_FOTO.png"
            nazwa_foto_bio = f"profil_{id_profilu}_BIO.png"
            
            pelna_sciezka_main = os.path.join(folder_zdjec, nazwa_foto_main)
            pelna_sciezka_bio = os.path.join(folder_zdjec, nazwa_foto_bio)
            
            try:
                # --- ZDJĘCIE 1: Jesteśmy na samej górze profilu ---
                time.sleep(1.0)  # Czekamy chwilę na załadowanie zdjęcia głównego
                page.screenshot(path=pelna_sciezka_main)
                print(f" Zrobiono zdjęcie główne: {nazwa_foto_main}")
                
                # --- RUCH: Przewijamy na sam dół, żeby odsłonić bio ---
                print("Przewijam w dół do sekcji bio...")
                for _ in range(5):
                    page.keyboard.press("PageDown")
                    time.sleep(0.4)
                time.sleep(1.2)  # Ważne! Dajemy tekstowi czas na wyrenderowanie się na ekranie
                
                # --- ZDJĘCIE 2: Jesteśmy na dole profilu (tam gdzie jest tekst bio) ---
                page.screenshot(path=pelna_sciezka_bio)
                print(f" Zrobiono zdjęcie sekcji BIO: {nazwa_foto_bio}")
                
                # --- POWRÓT: Wracamy na górę strony przed zmianą profilu (dobra praktyka dla bota) ---
                page.keyboard.press("Home")
                time.sleep(0.5)
                
                # Zapisujemy do słownika parsera nazwy obu plików, żeby trafiły do bazy CSV
                efekt_parsera["linki_zdjec"] = f"{nazwa_foto_main} | {nazwa_foto_bio}"
                efekt_parsera["ilosc_zdjec"] = 2
                
            except Exception as e:
                print(f"Błąd podczas robienia serii zdjęć: {e}")
                efekt_parsera["linki_zdjec"] = ""
                efekt_parsera["ilosc_zdjec"] = 0