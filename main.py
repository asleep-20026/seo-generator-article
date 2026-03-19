import os
import markdown
from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from google import genai

# Cargar variables de entorno desde el archivo .env
load_dotenv()

app = FastAPI(title="Generador SEO API")

# Configurar el motor de plantillas
templates = Jinja2Templates(directory="templates")

# Inicializa el cliente de Gemini (toma automáticamente GEMINI_API_KEY del entorno)
client = genai.Client()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Renderiza el formulario inicial"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/generate", response_class=HTMLResponse)
async def generate_seo_article(
    request: Request,
    palabra_clave: str = Form(...),
    marca_empresa: str = Form(...),
    url_web: str = Form(...)
):
    """Procesa el formulario, llama a Gemini y renderiza el resultado"""
    
    prompt = f"""Escribe como un experto SEO y en camionetas un artículo para el blog de mi web sobre venta de autos. Sigue estas directrices:

- Resuelve la intención de búsqueda de un usuario que quieren saber sobre: {palabra_clave}
- El post deberá tener una extensión de 1300 palabras.
- La palabra clave principal para las optimizaciones SEO es: {palabra_clave}
- Genera un título H1 con la keyword a posicionar que jale a leer.
- El articulo debe ser informativo sobre {palabra_clave} y terminar incentivando el servicio de {marca_empresa}.
- Genera un cuadro comparativo que ayude a entender el tema.
- Puedes usar tantos H2 y H3 como creas necesario para satisfacer la intención de búsqueda del artículo, no es necesario que los optimices todos para palabras clave.
- Coloca viñetas en alguna sección del artículo, no en todas es solo para estructurar la información.
- No añadas contenido que no aporte valor, no inventes datos, todo el artículo debe ser útil.
- Utiliza un lenguaje formal y amigable.
- Genera 5 links de alta autoridad para transmitir autoridad.
- Genera 3 urls seo frendly.
- Genera un meta title de 65 caracteres y una Metadescription de 165 caracteres con la keyword a posicionar y que aumente el ctr.
- Saca información del siguiente url: {url_web}

NOTA: No respondas con algun mensaje adicional de afirmación, solo el articulo.
"""

    try:
        # Usamos gemini-2.5-flash por rápidez y límite gratuito, 
        # pero puedes cambiar a gemini-2.5-pro si tienes cuota.
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        # Obtenemos el texto en Markdown
        raw_markdown = response.text
        
        # Opcional: Escribir a un archivo para tener respaldo local
        with open("articulo_seo_generado.md", "w", encoding="utf-8") as file:
            file.write(raw_markdown)
            
        # Convertir Markdown a HTML
        # Extensiones para soportar tablas y bloques de código
        html_content = markdown.markdown(raw_markdown, extensions=['tables', 'fenced_code'])
        
        return templates.TemplateResponse("result.html", {
            "request": request,
            "palabra_clave": palabra_clave,
            "html_content": html_content,
            "raw_markdown": raw_markdown
        })
        
    except Exception as e:
        # En caso de error (como cuota excedida), se vuelve al index con el mensaje
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": str(e)
        })

if __name__ == "__main__":
    import uvicorn
    # Se levanta el servidor en el puerto 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
