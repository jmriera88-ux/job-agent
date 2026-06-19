import requests
from bs4 import BeautifulSoup
import google.generativeai as genai
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import date
import sys
sys.path.insert(0, os.path.expanduser('~/job-agent'))
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
EMAIL_DESTINO = os.environ.get("EMAIL_DESTINO", "jmriera88@gmail.com")

# Configurar Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

CV = """
JUAN MANUEL RIERA - Country Manager | Account Strategy | P&L Leadership
15+ años de experiencia en ventas B2B y liderazgo comercial en LATAM.
Roles: Country Manager Bigbox Chile (2023-presente), Corporate Sales Manager LATAM (2022),
Corporate Sales Manager Chile/Perú/Uruguay (2021-2022), Senior KAM (2019-2021).
Skills: P&L ownership, HubSpot CRM, Account Management, negociación C-Level,
liderazgo de equipos (SDRs, KAMs, Inside Sales), go-to-market desde cero,
expansión regional, forecasting, partnerships estratégicos.
Busco: Country Manager, Sales Manager, Commercial Manager, GTM Lead, Regional Manager.
Modalidad: remoto o híbrido. Ubicación: Buenos Aires, Argentina.
"""

def scrape_getonboard():
    ofertas = []
    urls = [
        "https://www.getonbrd.com/jobs/sales",
        "https://www.getonbrd.com/jobs/management",
    ]
    headers = {'User-Agent': 'Mozilla/5.0'}
    for url in urls:
        try:
            r = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(r.text, 'html.parser')
            jobs = soup.find_all('a', class_='results-item')
            for job in jobs[:10]:
                titulo = job.get_text(strip=True)
                link = "https://www.getonbrd.com" + job.get('href', '')
                ofertas.append({'titulo': titulo, 'link': link, 'fuente': 'GetOnBoard'})
        except Exception as e:
            print(f"Error scraping GetOnBoard: {e}")
    return ofertas

def scrape_bumeran():
    ofertas = []
    searches = ["country manager", "sales manager", "gerente comercial"]
    headers = {'User-Agent': 'Mozilla/5.0'}
    for term in searches:
        try:
            url = f"https://www.bumeran.com.ar/empleos-busqueda-{term.replace(' ', '-')}.html"
            r = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(r.text, 'html.parser')
            jobs = soup.find_all('a', attrs={'data-qa': 'posting-list-item'})
            for job in jobs[:5]:
                titulo = job.get_text(strip=True)
                link = job.get('href', '')
                if link and not link.startswith('http'):
                    link = "https://www.bumeran.com.ar" + link
                ofertas.append({'titulo': titulo, 'link': link, 'fuente': 'Bumeran'})
        except Exception as e:
            print(f"Error scraping Bumeran: {e}")
    return ofertas

def analizar_match(oferta):
    prompt = f"""
Analizá esta oferta de trabajo y decime si es un buen match para este candidato.

CV DEL CANDIDATO:
{CV}

OFERTA:
Título: {oferta['titulo']}
Fuente: {oferta['fuente']}
Link: {oferta['link']}

Respondé SOLO en JSON con este formato exacto:
{{
  "score": 75,
  "recomendacion": "SI" o "NO",
  "fortalezas": "texto breve",
  "gaps": "texto breve",
  "resumen": "una línea"
}}

Score: 0-100. Recomendá SI solo si score >= 65.
"""
    try:
        response = model.generate_content(prompt)
        texto = response.text.strip()
        if '```' in texto:
            texto = texto.split('```')[1]
            if texto.startswith('json'):
                texto = texto[4:]
        return json.loads(texto.strip())
    except Exception as e:
        print(f"Error analizando {oferta['titulo']}: {e}")
        return None

def generar_email(resultados):
    hoy = date.today().strftime("%d/%m/%Y")
    html = f"<h2>🎯 Job Agent — Reporte del {hoy}</h2>"
    html += f"<p>Se analizaron <b>{len(resultados)}</b> ofertas. Estas son las recomendadas:</p>"
    
    recomendadas = [r for r in resultados if r['analisis'] and r['analisis']['recomendacion'] == 'SI']
    
    if not recomendadas:
        html += "<p>No se encontraron ofertas con match suficiente hoy. Mañana se revisa de nuevo.</p>"
    else:
        for r in sorted(recomendadas, key=lambda x: x['analisis']['score'], reverse=True):
            a = r['analisis']
            html += f"""
            <hr>
            <h3>{'⭐' if a['score'] >= 80 else '✅'} {r['titulo']} — Score: {a['score']}/100</h3>
            <p><b>Fuente:</b> {r['fuente']}</p>
            <p><b>Resumen:</b> {a['resumen']}</p>
            <p><b>Fortalezas:</b> {a['fortalezas']}</p>
            <p><b>Gaps:</b> {a['gaps']}</p>
            <p><a href="{r['link']}">👉 Ver oferta</a></p>
            """
    
    html += "<br><p><i>Job Agent corriendo en tu Mac 🤖</i></p>"
    return html, len(recomendadas)

def correr_agente():
    print("🔍 Buscando ofertas...")
    ofertas = scrape_getonboard() + scrape_bumeran()
    print(f"   Encontradas: {len(ofertas)} ofertas")
    
    resultados = []
    for oferta in ofertas:
        print(f"   Analizando: {oferta['titulo'][:50]}...")
        analisis = analizar_match(oferta)
        resultados.append({**oferta, 'analisis': analisis})
    
    html, cantidad = generar_email(resultados)
    
    print(f"\n✅ Análisis completo. {cantidad} ofertas recomendadas.")
    print("\n--- PREVIEW DEL REPORTE ---")
    recomendadas = [r for r in resultados if r['analisis'] and r['analisis']['recomendacion'] == 'SI']
    for r in recomendadas:
        a = r['analisis']
        print(f"\n[{a['score']}/100] {r['titulo']} ({r['fuente']})")
        print(f"  {a['resumen']}")
        print(f"  {r['link']}")

if __name__ == "__main__":
    correr_agente()
