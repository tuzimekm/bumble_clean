from bs4 import BeautifulSoup
import re

def uniwersalny_parser():
    print("Uruchamiam uniwersalny algorytm skanujący...")
    
    with open("zrzut_kodu.html", "r", encoding="utf-8") as f:
        html = f.read()
        
    soup = BeautifulSoup(html, "html.parser")
    
    # 1. AUTOMATYCZNE WYCIĄGANIE CECH (Wzrost, religia, znaki zodiaku itp.)
    print("\n--- WYKRYTE CECHY PROFILU ---")
    cechy = []
    
    # Szukamy wszystkich elementów tekstowych, które Bumble formatuje jako odznaki/pigułki
    for element in soup.find_all(class_=re.compile(re.escape("pill"))):
        tekst = element.get_text().strip()
        if tekst and tekst not in cechy:
            cechy.append(tekst)
            
    # Jeśli powyższe nie znalazło, szukamy po uniwersalnych kontenerach tekstowych Bumble
    if not cechy:
        for span in soup.find_all("span"):
            klasa = "".join(span.get("class", []))
            if "profile" in klasa or "badge" in klasa or "pill" in klasa:
                tekst = span.get_text().strip()
                if tekst and len(tekst) < 40 and tekst not in cechy:
                    cechy.append(tekst)

    for i, cecha in enumerate(cechy, 1):
        print(f"Cecha [{i}]: {cecha}")

    # 2. AUTOMATYCZNE WYCIĄGANIE ZDJĘĆ PROFILEWYCH
    print("\n--- WYKRYTE LINKI DO ZDJĘĆ ---")
    linki_do_zdjec = []
    
    # Szukamy wszystkich linków do serwerów zdjęciowych (Bumble używa formatów webp/jpg ze specyficznymi ścieżkami)
    wszystkie_linki = re.findall(r'https://[^\s"\'>]+\.(?:jpg|jpeg|png|webp)', html)
    
    for link in set(wszystkie_linki):
        # Filtrujemy linki – szukamy tych, które zawierają zdjęcia użytkowników (często mają w URL 'content', 'user' lub 'images')
        if "content" in link or "user" in link:
            if link not in linki_do_zdjec:
                linki_do_zdjec.append(link)
                
    if not linki_do_zdjec:
        # Jeśli filtr był za ostry, weźmy po prostu pierwsze lepsze duże zdjęcia z CDN Bumble
        linki_do_zdjec = [l for l in set(wszystkie_linki) if "bumble" in l][:5]

    for i, link in enumerate(linki_do_zdjec, 1):
        print(f"Zdjęcie [{i}]: {link}")

if __name__ == "__main__":
    uniwersalny_parser()