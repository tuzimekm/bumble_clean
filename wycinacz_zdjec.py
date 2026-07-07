import os
from PIL import Image

# ==============================================================================
# --- PODAJ SWOJE IDEALNE WSPÓŁRZĘDNE (X dla boków, Y dla góry i dołu) ---
# ==============================================================================
LEWY = 685
PRAWY = 1200

GORA = 115  # <--- Zmień na swoją wartość Y z samej góry zdjęcia
DOL = 785   # <--- Zmień na swoją wartość Y z samego dołu zdjęcia
# ==============================================================================

# Definiujemy foldery na podstawie Twojej struktury plików
FOLDER_ZRODLOWY = "pobrane_zdjecia"
FOLDER_WYJSCIOWY = "wycięte_profile"

# Automatycznie tworzymy folder docelowy, jeśli jeszcze nie istnieje
if not os.path.exists(FOLDER_WYJSCIOWY):
    os.makedirs(FOLDER_WYJSCIOWY)
    print(f"Stworzono nowy folder: '{FOLDER_WYJSCIOWY}'")

# Pobieramy listę wszystkich plików do przetworzenia
pliki = os.listdir(FOLDER_ZRODLOWY)
licznik = 0

print("Rozpoczynam masowe wycinanie zdjęć...")

for plik in pliki:
    # Filtrujemy tylko pliki graficzne
    if plik.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
        sciezka_wej = os.path.join(FOLDER_ZRODLOWY, plik)
        sciezka_wyj = os.path.join(FOLDER_WYJSCIOWY, plik) # Zachowuje tę samą nazwę pliku
        
        try:
            with Image.open(sciezka_wej) as img:
                box = (LEWY, GORA, PRAWY, DOL)
                wytniete_img = img.crop(box)
                wytniete_img.save(sciezka_wyj)
                licznik += 1
        except Exception as e:
            print(f"Błąd podczas wycinania pliku {plik}: {e}")

print(f"\n[SUKCES] Gotowe! Wycięto {licznik} zdjęć.")
print(f"Wszystkie idealnie przycięte fotki znajdziesz w folderze: '{FOLDER_WYJSCIOWY}'")