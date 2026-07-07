import re

def analizuj_strukture():
    print("Rozpoczynam analizę struktury kodu Bumble...")
    with open("zrzut_kodu.html", "r", encoding="utf-8") as f:
        html = f.read()
        
    print("\n1. SZUKANIE LINKÓW DO ZDJĘĆ:")
    # Szukamy wszystkich linków do obrazów CDN (Content Delivery Network), z których korzysta Bumble
    linki = re.findall(r'https://[^\s"\'>]+\.(?:jpg|jpeg|png|webp)', html)
    unikalne_linki = list(set(linki))
    
    print(f"Znaleziono w ogóle {len(unikalne_linki)} linków do plików graficznych na stronie.")
    # Wyświetlamy pierwsze 5, żeby zobaczyć ich format
    for i, link in enumerate(unikalne_linki[:7], 1):
        print(f"  [{i}] {link}")
        
    print("\n2. SZUKANIE STRUKTURY ODZNAK:")
    # Szukamy fragmentu kodu, gdzie pojawia się tekst 'Lewicowe' lub '188 cm'
    # Pokaże nam to, w jakich znacznikach siedzą te dane
    linie = html.split('\n')
    znaleziono_kontekst = False
    for linia in linie:
        if "Lewicowe" in linia or "188 cm" in linia:
            # Wycinamy fragment wokół słowa kluczowego
            start = max(0, linia.find("Lewicowe") - 150)
            koniec = linia.find("Lewicowe") + 200
            print(f"  Kontekst w kodzie: ... {linia[start:koniec].strip()} ...")
            znaleziono_kontekst = True
            break
            
    if not znaleziono_kontekst:
        print("  Nie znaleziono tekstu bezpośrednio w kodzie – możliwe, że dane są w obiekcie JSON na dole strony.")

if __name__ == "__main__":
    analizuj_strukture()