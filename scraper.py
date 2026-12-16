import asyncio
from datetime import datetime, timezone  # <-- Añadido 'timezone'
from playwright.async_api import async_playwright
from feedgen.feed import FeedGenerator

URL = "https://whos.amung.us/stats/gq23foahpx/"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        print(f"Cargando {URL}...")
        await page.goto(URL, wait_until="networkidle")
        element = await page.wait_for_selector("#totalusers", timeout=15000)
        total_users = (await element.inner_text()).strip()
        print(f"Número extraído: {total_users}")
        await browser.close()

    fg = FeedGenerator()
    fg.id('https://conejotoy-gif.github.io/.github-workflows-/feed.xml')
    fg.title('Usuarios Online en whos.amung.us')
    fg.link(href='https://whos.amung.us/stats/gq23foahpx/', rel='alternate')
    fg.description('Número de usuarios extraído automáticamente.')

    fe = fg.add_entry()
    fe.id(f'urn:uuid:{datetime.now(timezone.utc).isoformat()}')  # <-- UTC
    fe.title(f'Usuarios online: {total_users}')
    fe.description(f'El número de usuarios en este momento es {total_users}.')
    fe.pubDate(datetime.now(timezone.utc))  # <-- UTC, la clave para evitar el error

    fg.rss_file('feed.xml')
    print("Archivo feed.xml generado correctamente.")

if __name__ == "__main__":
    asyncio.run(main())
