
import asyncio
import random
import os
from dotenv import load_dotenv
from playwright.async_api import async_playwright, Page, BrowserContext
from playwright_stealth import stealth

class BaseAutomator:
    def __init__(self, headless=True, browser_type='chromium'):
        load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))
        self.headless = os.getenv('HEADLESS', str(headless)).lower() == 'true'
        self.browser_type = os.getenv('BROWSER_TYPE', browser_type)
        self.user_data_dir = os.getenv('USER_DATA_DIR', os.path.join(os.path.dirname(__file__), '..', 'assets', 'user_data'))
        self.delay_min = int(os.getenv('DELAY_MIN', 3))
        self.delay_max = int(os.getenv('DELAY_MAX', 10))
        self.browser = None
        self.context = None
        self.page = None

    async def launch_browser(self):
        self.playwright = await async_playwright().start()
        if self.browser_type == 'chromium':
            self.browser = await self.playwright.chromium.launch_persistent_context(
                self.user_data_dir,
                headless=self.headless,
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )
        elif self.browser_type == 'firefox':
            self.browser = await self.playwright.firefox.launch_persistent_context(
                self.user_data_dir,
                headless=self.headless
            )
        elif self.browser_type == 'webkit':
            self.browser = await self.playwright.webkit.launch_persistent_context(
                self.user_data_dir,
                headless=self.headless
            )
        else:
            raise ValueError(f"Type de navigateur non supporté : {self.browser_type}")
        
        self.page = await self.browser.new_page()
        await stealth(self.page)
        print(f"Navigateur {self.browser_type} lancé en mode {'headless' if self.headless else 'visible'}.")

    async def close_browser(self):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        print("Navigateur fermé.")

    async def human_delay(self):
        delay = random.uniform(self.delay_min, self.delay_max)
        await asyncio.sleep(delay)
        return delay

    async def navigate(self, url):
        await self.page.goto(url)
        await self.human_delay()
        print(f"Navigué vers : {url}")

    async def type_text(self, selector, text):
        await self.page.fill(selector, text)
        await self.human_delay()
        print(f"Texte tapé dans {selector}")

    async def click_element(self, selector):
        await self.page.click(selector)
        await self.human_delay()
        print(f"Élément cliqué : {selector}")

    async def wait_for_selector(self, selector, state='visible', timeout=30000):
        await self.page.wait_for_selector(selector, state=state, timeout=timeout)
        await self.human_delay()
        print(f"Attendu le sélecteur : {selector}")

    async def get_page_content(self):
        content = await self.page.content()
        return content

    async def screenshot(self, path):
        await self.page.screenshot(path=path)
        print(f"Capture d'écran enregistrée : {path}")


async def main():
    automator = BaseAutomator(headless=False) # Pour tester en mode visible
    try:
        await automator.launch_browser()
        await automator.navigate("https://www.google.com")
        await automator.type_text("textarea[name='q']", "Playwright test")
        await automator.click_element("button:has-text('Recherche Google')")
        await automator.screenshot("google_search.png")
    finally:
        await automator.close_browser()

if __name__ == '__main__':
    asyncio.run(main())
