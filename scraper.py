import asyncio
import os
from datetime import datetime
from playwright.async_api import async_playwright
from feedgen.feed import FeedGenerator

# URL de la página que se va a vigilar
URL = "https://whos.amung.us/stats/gq23foahpx/"

async def main():
    async with async_playwright() as p:
        # Lanzamos el navegador Chromium en modo headless (sin interfaz)
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        print(f"Cargando {URL}...")
        await page.goto(URL, wait_until="networkidle")
        
        # Esperamos explícitamente a que el elemento #totalusers sea visible
        element = await page.wait_for_selector("#totalusers", timeout=15000)
        
        # Extraemos el texto y lo limpiamos
        total_users = await element.inner_text()
        total_users = total_users.strip()
        print(f"Número extraído: {total_users}")
        
        await browser.close()

    # Generamos el archivo feed.xml con el número extraído
    fg = FeedGenerator()
    fg.id('https://tu-usuario.github.io/tu-repo/feed.xml')  # Cambia esto por tu URL real
    fg.title('Usuarios Online en whos.amung.us')
    fg.link(href='https://whos.amung.us/stats/gq23foahpx/', rel='alternate')
    fg.description('Número de usuarios extraído automáticamente.')

    fe = fg.add_entry()
    fe.id(f'urn:uuid:{datetime.now().isoformat()}')
    fe.title(f'Usuarios online: {total_users}')
    fe.description(f'El número de usuarios en este momento es {total_users}.')
    fe.pubDate(datetime.now())

    # Guardamos el archivo en la raíz del repositorio
    fg.rss_file('feed.xml')
    print("Archivo feed.xml generado correctamente.")

if __name__ == "__main__":
    asyncio.run(main())
