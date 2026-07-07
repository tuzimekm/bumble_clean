# Analiza behawioralna użytkowników Bumble

Projekt badawczy mający na celu analizę strategii autoprezentacji użytkowników aplikacji randkowych. Projekt obejmuje automatyczne pobieranie danych, klasyfikację zdjęć przy użyciu modeli AI oraz analizę statystyczną zachowań.

## Metodologia

### 1. Pozyskiwanie danych
Dane zostały zebrane przy użyciu autorskiego bota wykorzystującego API platformy Bumble. Bot logował się przez autoryzowany profil użytkownika, pobierając publicznie dostępne informacje o profilach oraz pliki graficzne.

### 2. Przetwarzanie i inżynieria cech
*   **Wykrywanie AI/Deepfake:** Wykorzystano model `umm-maybe/AI-image-detector` oparty na bibliotece `transformers` do oceny prawdopodobieństwa sztucznego wygenerowania obrazu.
*   **Detekcja filtrów:** Zastosowano algorytm wariancji laplasjanina (OpenCV) do analizy tekstury skóry (tzw. "mocne filtry" vs. "naturalna tekstura").
*   **Etykietowanie:** Stworzono zmienną `status_zdjecia`, klasyfikującą zdjęcia jako „OK” lub „FAKE_AI” (próg pewności 0.7).
*   **Czyszczenie:** Dane wzrostu zostały oczyszczone z formatowania tekstowego i przefiltrowane (zakres 150-210 cm).

### 3. Analiza statystyczna
*   **Weryfikacja rozkładu:** Test Shapiro-Wilka.
*   **Porównanie z populacją:** Test t-Studenta (one-sample) w odniesieniu do średniej GUS (178 cm).
*   **Analiza zależności:** Test Chi-kwadrat (zależność „AI/FAKE” vs „zawyżanie wzrostu”) oraz test t-Studenta dla prób niezależnych.
*   **Analiza korelacji:** Korelacja Spearmana (wiek vs wzrost).

## Kluczowe wnioski
*   **Powszechne zawyżanie:** Średni wzrost w próbie (ok. 180-181 cm) jest istotnie wyższy od średniej krajowej (p < 0.0001).
*   **Niezależność strategii:** Nie stwierdzono korelacji między używaniem filtrów/AI a zawyżaniem wzrostu (p = 0.7809). Zawyżanie wzrostu jest uniwersalną praktyką, niezależną od technicznej atrakcyjności zdjęcia.
*   **Wiek:** Wiek użytkownika nie wpływa na deklarowany wzrost (korelacja r = -0.004).
*   **Statystyka AI:** 41,4% męskich profili wykorzystuje wspomaganie cyfrowe (34% mocne filtry, 66% obróbka tekstury skóry).

## Technologie
*   Python (Pandas, Scipy, OpenCV, Transformers)
*   GitHub (kontrola wersji)