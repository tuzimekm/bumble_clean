import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def register_polish_font():
    """Rejestruje czcionkę systemową Arial obsługującą polskie znaki."""
    possible_paths = [
        "C:\\Windows\\Fonts\\arial.ttf",          # Windows
        "/Library/Fonts/Arial.ttf",                # Mac
        "/System/Library/Fonts/RegisteredFonts/Arial.ttf" # Nowsze wersje Mac
    ]
    font_path = None
    for path in possible_paths:
        if os.path.exists(path):
            font_path = path
            break
            
    if font_path:
        pdfmetrics.registerFont(TTFont('Arial', font_path))
        bold_path = font_path.replace('arial.ttf', 'arialbd.ttf').replace('Arial.ttf', 'Arial Bold.ttf')
        if os.path.exists(bold_path):
            pdfmetrics.registerFont(TTFont('Arial-Bold', bold_path))
            return 'Arial', 'Arial-Bold'
        return 'Arial', 'Arial'
    else:
        print("[OSTRZEŻENIE] Nie znaleziono czcionki Arial. Używam domyślnej Helvetica.")
        return 'Helvetica', 'Helvetica-Bold'

def generate_eda_plots(df):
    """Generuje i zapisuje wykresy do plików graficznych."""
    print(" Generowanie wykresów i nakładanie krzywej populacyjnej Polski...")
    sns.set_theme(style="whitegrid")
    plt.rcParams['font.sans-serif'] = 'Arial'
    plt.rcParams['font.family'] = 'sans-serif'
    
    # 1. HISTOGRAMY (Wiek i Wzrost z nałożeniem populacji PL)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    
    # Wykres Wieku
    if 'wiek1' in df.columns:
        sns.histplot(df['wiek1'].dropna(), bins=15, kde=True, ax=axes[0], color='#2B6CB0')
        axes[0].set_title('Rozkład Wieku (wiek1)')
        axes[0].set_xlabel('Wiek')
        axes[0].set_ylabel('Częstość')
        
    # Wykres Wzrostu (Bumble vs Populacja PL)
    if 'wzrost' in df.columns:
        # Rysujemy dane z Bumble jako gęstość (stat="density"), aby pasowały do krzywej teoretycznej
        sns.histplot(df['wzrost'].dropna(), bins=15, kde=False, stat="density", ax=axes[1], color='#2C5282', alpha=0.6, label='Dane z Bumble')
        
        # Wyliczamy krzywą rozkładu normalnego dla Polski ręcznie w numpy (Średnia=178, Odchylenie=7)
        mu_pl, sigma_pl = 178, 7
        x = np.linspace(155, 205, 100)
        
        # Wzór na krzywą Gaussa w czystym numpy:
        y = (1 / (sigma_pl * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x - mu_pl) / sigma_pl) ** 2)
        
        axes[1].plot(x, y, color='#E53E3E', linewidth=3, label='Populacja mężczyzn w PL (GUS)')
        
        axes[1].set_title('Wzrost: Bumble vs Rzeczywistość w PL')
        axes[1].set_xlabel('Wzrost (cm)')
        axes[1].set_ylabel('Gęstość rozkładu')
        axes[1].legend(loc='upper left', fontsize=9)
        
    plt.tight_layout()
    plt.savefig('histograms.png', dpi=150)
    plt.close()

    # 2. WYKRESY SŁUPKOWE (Zmienne kategoryczne)
    categorical_cols = ['religia', 'polityka', 'szukam', 'dzieci', 'alkohol', 'cwiczenia', 'wyksztalcenie', 'chce_dzieci', 'palenie', 'znak_zodiaku']
    plot_paths = []
    
    valid_cols = [col for col in categorical_cols if col in df.columns]
    
    for i in range(0, len(valid_cols), 2):
        pair = valid_cols[i:i+2]
        fig, axes = plt.subplots(1, len(pair), figsize=(11, 4.5))
        if len(pair) == 1:
            axes = [axes]
            
        for ax, col in zip(axes, pair):
            counts = df[col].value_counts()
            orient = 'h' if len(counts) > 6 else 'v'
            
            if orient == 'h':
                sns.barplot(x=counts.values, y=counts.index, ax=ax, palette='Blues_r', orient='h')
                ax.set_xlabel('Liczba odpowiedzi')
            else:
                sns.barplot(x=counts.index, y=counts.values, ax=ax, palette='Blues_r')
                ax.set_ylabel('Liczba odpowiedzi')
                ax.set_xticklabels(ax.get_xticklabels(), rotation=25, ha='right')
                
            ax.set_title(f'Rozkład: {col.replace("_", " ").capitalize()}')
            
        plt.tight_layout()
        path = f'bar_pair_{i}.png'
        plt.savefig(path, dpi=150)
        plt.close()
        plot_paths.append(path)
        
    return 'histograms.png', plot_paths

def generate_eda_pdf(file_path, output_pdf="raport_eda_wyczyszczone.pdf"):
    try:
        df_full = pd.read_csv(file_path)
        df = df_full.iloc[:, 0:13].copy()
    except Exception as e:
        print(f"[BŁĄD] Nie udało się wczytać pliku: {e}")
        return

    if 'wzrost' in df.columns:
        df['wzrost'] = df['wzrost'].astype(str).str.extract(r'(\d+)')
        df['wzrost'] = pd.to_numeric(df['wzrost'], errors='coerce')

    hist_path, bar_paths = generate_eda_plots(df)
    font_regular, font_bold = register_polish_font()

    info_data = [["Kolumna", "Typ danych", "Nie-puste", "Braki (NaN)", "Braki (%)"]]
    for col in df.columns:
        null_count = df[col].isnull().sum()
        null_pct = f"{(null_count / len(df) * 100).round(2)}%"
        info_data.append([col, str(df[col].dtype), str(df[col].count()), str(null_count), null_pct])

    numeric_cols = df.select_dtypes(include=['number'])
    if not numeric_cols.empty:
        stats_num = numeric_cols.describe().T
        num_data = [["Cecha", "Średnia", "Odchylenie std.", "Min", "25%", "Mediana", "75%", "Max"]]
        for idx, row in stats_num.iterrows():
            num_data.append([idx, f"{row['mean']:.2f}", f"{row['std']:.2f}", f"{row['min']:.2f}", f"{row['25%']:.2f}", f"{row['50%']:.2f}", f"{row['75%']:.2f}", f"{row['max']:.2f}"])
    else:
        num_data = [["Brak kolumn numerycznych"]]

    doc = SimpleDocTemplate(output_pdf, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontName=font_bold, fontSize=24, spaceAfter=15, textColor=colors.HexColor("#1A365D"))
    h2_style = ParagraphStyle('Heading2', parent=styles['Heading2'], fontName=font_bold, fontSize=14, spaceBefore=15, spaceAfter=10, textColor=colors.HexColor("#2C5282"))
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontName=font_regular, fontSize=10, spaceAfter=10)

    story.append(Paragraph("Zaawansowany Raport EDA z Wykresami", title_style))
    story.append(Paragraph(f"Plik źródłowy: <b>{file_path}</b> | Liczba zanalizowanych profili: <b>{len(df)}</b>", body_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("1. Typy danych i analiza brakujących wartości", h2_style))
    t1 = Table(info_data, hAlign='LEFT')
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2B6CB0")), ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'), ('ALIGN', (2,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,-1), font_regular), ('FONTNAME', (0,0), (-1,0), font_bold),
        ('BOTTOMPADDING', (0,0), (-1,0), 5), ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#F7FAFC")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")), ('FONTSIZE', (0,0), (-1,-1), 8.5),
    ]))
    story.append(t1)
    
    story.append(Paragraph("2. Podsumowanie statystyczne kolumn liczbowych", h2_style))
    t2 = Table(num_data, hAlign='LEFT')
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2C5282")), ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'), ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,-1), font_regular), ('FONTNAME', (0,0), (-1,0), font_bold),
        ('BOTTOMPADDING', (0,0), (-1,0), 5), ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#F7FAFC")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")), ('FONTSIZE', (0,0), (-1,-1), 8.5),
    ]))
    story.append(t2)
    story.append(Spacer(1, 15))

    story.append(Paragraph("3. Rozkłady zmiennych numerycznych (Bumble vs Populacja Polski)", h2_style))
    story.append(Image(hist_path, width=500, height=205))
    story.append(Spacer(1, 15))

    story.append(Paragraph("4. Rozkłady cech kategorycznych", h2_style))
    for path in bar_paths:
        story.append(Image(path, width=520, height=210))
        story.append(Spacer(1, 10))

    doc.build(story)
    
    os.remove(hist_path)
    for path in bar_paths:
        os.remove(path)
        
    print(f"\n[SUKCES] Wygenerowano raport PDF: '{output_pdf}'")

if __name__ == "__main__":
    target_file = "wyczyszczone_dane_cale.csv"
    if os.path.exists(target_file):
        generate_eda_pdf(target_file)
    else:
        print(f"[BŁĄD] Plik '{target_file}' nie został znaleziony.")