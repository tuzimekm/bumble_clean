from playwright.sync_api import sync_playwright
import time

def zrzuc_kod_ze_scrollem():
    print("Otwieram Bumble i uruchamiam symulację scrollowania dla multimediów...")
    with sync_playwright() as p:
        user_data_dir = "./bumble_session"
        context = p.chromium.launch_persistent_context(
            user_data_dir, headless=False, args=["--start-maximized"]
        )
        page = context.new_page()
        page.goto("https://bumble.com/app")
        
        print("Czekam 10 sekund na załadowanie zarysu strony...")
        time.sleep(10)
        
        print("Symuluję przewijanie profilu w dół, aby wywołać Lazy Loading...")
        # Przewijamy główny ekran w dół o 800 pikseli
        page.evaluate("window.scrollTo(0, 800);")
        time.sleep(2)
        
        # Na wypadek, gdyby profil był wewnątrz dedykowanego kontenera, próbujemy też przewinąć sam element profilu
        try:
            page.evaluate("document.querySelector('.encounters-story-profile').scrollTop = 1000;")
            time.sleep(2)
        except:
            pass
            
        print("Wracam na górę strony...")
        page.evaluate("window.scrollTo(0, 0);")
        time.sleep(3)
        
        # Pobieramy zaktualizowany kod HTML strony
        html = page.content()
        
        with open("zrzut_kodu.html", "w", encoding="utf-8") as f:
            f.write(html)
            
        print("Świeży kod ze scrollowania zapisany do 'zrzut_kodu.html'.")
        context.close()

if __name__ == "__main__":
    zrzuc_kod_ze_scrollem()