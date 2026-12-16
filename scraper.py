# scraper.py
import asyncio
import os
from playwright.async_api import async_playwright
import requests

# La URL de la página que quieres vigilar
URL = "https://whos.amung.us/stats/gq23foahpx/"

# Obtén el token de la variable de entorno (que viene del secreto de GitHub)
PUSHWARD_TOKEN = os.environ["PUSHWARD_TOKEN"]
PUSHWARD_SLUG = "total-users"  # El slug que le diste a tu widget en PushWard

async def main():
    async with async_playwright() as p:
        # Lanzamos un navegador Chromium en modo headless (sin interfaz)
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        print(f"Cargando {URL}...")
        await page.goto(URL, wait_until="networkidle")  # Espera a que la red se calme
        
        # Esperamos explícitamente a que el elemento con id="totalusers" sea visible.
        # Esto es clave para contenido dinámico como el tuyo.
        element = await page.wait_for_selector("#totalusers", timeout=15000)
        
        # Extraemos el texto (el número) del elemento
        total_users = await element.inner_text()
        total_users = total_users.strip()
        print(f"Número extraído: {total_users}")
        
        await browser.close()

    # Ahora enviamos el número a PushWard
    pushward_url = f"https://api.pushward.app/widgets/{PUSHWARD_SLUG}"
    headers = {
        "Authorization": f"Bearer {PUSHWARD_TOKEN}",
        "Content-Type": "application/json"
    }
    # La plantilla "value" espera un número (float) en el campo "value"[reference:4]
    payload = {
        "content": {
            "template": "value",
            "value": float(total_users),  # Convertimos a número para que el widget lo formatee bien
            "label": "Usuarios online"
        }
    }
    
    print(f"Enviando a PushWard: {payload}")
    response = requests.patch(pushward_url, json=payload, headers=headers)
    
    if response.status_code == 200:
        print("¡Widget actualizado correctamente en PushWard!")
    else:
        print(f"Error al actualizar PushWard: {response.status_code} - {response.text}")

if __name__ == "__main__":
    asyncio.run(main())
