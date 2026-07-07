import os
import cv2
import numpy as np
from PIL import Image
from transformers import pipeline

# Nazwa folderu wejściowego
FOLDER_Z_FOTKAMI = "wyciete_profile"
PLIK_RAPORTU = "raport_bumble.txt"

print("Ładowanie modelu do wykrywania AI...")
try:
    ai_detector = pipeline(
        "image-classification", model="umm-maybe/AI-image-detector"
    )
    print("Model załadowany pomyślnie!\n")
except Exception as e:
    print(f"Błąd podczas ładowania modelu: {e}")
    ai_detector = None


def analizuj_zdjecie(sciezka_do_pliku):
    wyniki = {"ai_score": 0.0, "is_ai": False, "filter_score": 0.0, "komentarz": ""}
    
    # === KROK 1: Wykrywanie AI / Deepfake ===
    if ai_detector:
        try:
            predictions = ai_detector(sciezka_do_pliku)
            for pred in predictions:
                if pred["label"] == "artificial":
                    wyniki["ai_score"] = pred["score"]
                    if pred["score"] > 0.7:
                        wyniki["is_ai"] = True
        except Exception as e:
            wyniki["komentarz"] += f"[Błąd AI: {e}] "

    # === KROK 2: Wykrywanie filtrów ===
    try:
        img = cv2.imread(sciezka_do_pliku, cv2.IMREAD_GRAYSCALE)
        if img is not None:
            laplacian_var = cv2.Laplacian(img, cv2.CV_64F).var()
            wyniki["filter_score"] = laplacian_var
        else:
            wyniki["komentarz"] += "[Nie można wczytać obrazu przez OpenCV] "
    except Exception as e:
        wyniki["komentarz"] += f"[Błąd filtrów: {e}] "

    return wyniki


def uruchom_masowa_analize():
    # Sprawdzenie, czy folder istnieje
    if not os.path.exists(FOLDER_Z_FOTKAMI):
        print(f"❌ Błąd: Folder '{FOLDER_Z_FOTKAMI}' nie istnieje! Stwórz go i wrzuć tam zdjęcia.")
        return

    # Pobranie listy plików o odpowiednich rozszerzeniach
    rozszerzenia = (".jpg", ".jpeg", ".png", ".webp")
    pliki = [f for f in os.listdir(FOLDER_Z_FOTKAMI) if f.lower().endswith(rozszerzenia)]

    if not pliki:
        print(f"ℹ️  Folder '{FOLDER_Z_FOTKAMI}' jest pusty lub nie zawiera zdjęć.")
        return

    print(f"Znaleziono {len(pliki)} zdjęć do analizy. Zaczynamy...\n")
    
    # Otwieramy plik raportu do zapisu
    with open(PLIK_RAPORTU, "w", encoding="utf-8") as raport:
        raport.write("=== RAPORT ANALIZY ZDJĘĆ BUMBLE ===\n\n")

        for i, nazwa_pliku in enumerate(pliki, 1):
            sciezka_pelna = os.path.join(FOLDER_Z_FOTKAMI, nazwa_pliku)
            print(f"[{i}/{len(pliki)}] Analizuję: {nazwa_pliku}...")
            
            res = analizuj_zdjecie(sciezka_pelna)
            
            # Budowanie tekstu do raportu i konsoli
            status_ai = "❌ AI/FAKE" if res["is_ai"] else "✅ OK (Prawdziwe)"
            status_filtr = "⚠️ Mocny filtr/Słaba jakość" if res["filter_score"] < 150 else "🔍 Naturalna tekstura"
            
            linia_raportu = (
                f"Plik: {nazwa_pliku}\n"
                f"  -> Werdykt AI: {status_ai} (Pewność sztuczności: {res['ai_score']*100:.2f}%)\n"
                f"  -> Tekstura skóry: {res['filter_score']:.2f} ({status_filtr})\n"
            )
            if res["komentarz"]:
                linia_raportu += f"  -> Uwagi: {res['komentarz']}\n"
            linia_raportu += "-" * 50 + "\n"
            
            # Zapis do pliku
            raport.write(linia_raportu)

    print(f"\n🎉 Gotowe! Pełny raport został zapisany w pliku: {PLIK_RAPORTU}")


if __name__ == "__main__":
    uruchom_masowa_analize()