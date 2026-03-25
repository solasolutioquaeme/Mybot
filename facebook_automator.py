
import asyncio
import os
from dotenv import load_dotenv
from core.base_automator import BaseAutomator

class FacebookAutomator(BaseAutomator):
    def __init__(self, headless=True):
        super().__init__(headless)
        load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))
        self.username = os.getenv('FACEBOOK_USER')
        self.password = os.getenv('FACEBOOK_PASS')
        self.base_url = "https://m.facebook.com/"

    async def login(self):
        if not self.username or not self.password:
            print("Erreur: Nom d'utilisateur ou mot de passe Facebook non configuré dans .env")
            return False

        await self.navigate(self.base_url)
        await self.page.wait_for_selector('input[name="email"]', timeout=60000)
        await self.type_text('input[name="email"]', self.username)
        await self.type_text('input[name="pass"]', self.password)
        await self.click_element('button[name="login"]')

        try:
            await self.page.wait_for_url(lambda url: "facebook.com" in url and "login" not in url, timeout=30000)
            print("Connexion Facebook réussie.")
            return True
        except Exception as e:
            print(f"Échec de la connexion Facebook: {e}")
            return False

    async def post_text(self, text):
        print(f"Tentative de publication de texte sur Facebook : {text}")
        await self.navigate(self.base_url)

        # Cliquer sur le champ de saisie du post (peut varier)
        # Chercher un sélecteur générique pour le champ de texte de publication
        post_input_selector = "div[data-pagelet=\"FeedUnit_\"], div[role=\"feed\"] div[contenteditable=\"true\"]"
        try:
            await self.page.wait_for_selector(post_input_selector, timeout=10000)
            await self.page.click(post_input_selector)
            await self.human_delay()
        except Exception:
            print("Impossible de trouver le champ de saisie du post. Essai d'un autre sélecteur.")
            # Alternative: essayer de cliquer sur le bouton "Quoi de neuf ?"
            try:
                await self.click_element("div[aria-label=\"Créer une publication\"]")
                await self.human_delay()
                await self.page.wait_for_selector("div[data-testid=\"UFI2ShareKit/ShareKitRoot\"] div[contenteditable=\"true\"]", timeout=10000)
                await self.page.type("div[data-testid=\"UFI2ShareKit/ShareKitRoot\"] div[contenteditable=\"true\"]", text)
            except Exception as e:
                print(f"Échec de la publication sur Facebook: {e}")
                return False

        # Saisir le texte
        await self.page.type("div[data-testid=\"UFI2ShareKit/ShareKitRoot\"] div[contenteditable=\"true\"]", text)
        await self.human_delay()

        # Cliquer sur le bouton 'Publier'
        await self.click_element("button:has-text(\"Publier\")")
        await self.human_delay()
        print(f"Texte publié sur Facebook : {text}")
        return True

    async def comment_on_post(self, post_url, comment_text):
        print(f"Tentative de commenter \"{comment_text}\" sur le post Facebook : {post_url}")
        await self.navigate(post_url)

        # Attendre le champ de commentaire
        comment_input_selector = "div[aria-label=\"Écrire un commentaire\"]"
        await self.page.wait_for_selector(comment_input_selector, timeout=30000)
        await self.type_text(comment_input_selector, comment_text)
        await self.human_delay()

        # Simuler la touche Entrée pour publier le commentaire
        await self.page.keyboard.press("Enter")
        await self.human_delay()
        print(f"Commentaire publié sur {post_url}.")
        return True

async def main():
    automator = FacebookAutomator(headless=False)
    try:
        await automator.launch_browser()
        await automator.login()
        # await automator.post_text("Ceci est un post de test sur Facebook.")
        # await automator.comment_on_post("https://www.facebook.com/YOUR_POST_ID/", "Super commentaire !")
    finally:
        await automator.close_browser()

if __name__ == '__main__':
    asyncio.run(main())
