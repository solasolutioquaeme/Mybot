
import asyncio
import os
from dotenv import load_dotenv
from core.base_automator import BaseAutomator

class TwitterAutomator(BaseAutomator):
    def __init__(self, headless=True):
        super().__init__(headless)
        load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))
        self.username = os.getenv('TWITTER_USER')
        self.password = os.getenv('TWITTER_PASS')
        self.base_url = "https://twitter.com/login"

    async def login(self):
        if not self.username or not self.password:
            print("Erreur: Nom d'utilisateur ou mot de passe Twitter non configuré dans .env")
            return False

        await self.navigate(self.base_url)
        
        # Attendre le champ de saisie du nom d'utilisateur/email
        try:
            await self.page.wait_for_selector('input[name="text"]', timeout=30000)
            await self.type_text('input[name="text"]', self.username)
            await self.click_element('button:has-text("Suivant")')
        except Exception as e:
            print(f"Impossible de trouver le champ utilisateur/email ou le bouton Suivant: {e}")
            return False

        # Gérer l'étape de vérification si elle apparaît (ex: numéro de téléphone)
        try:
            await self.page.wait_for_selector('input[name="text"]', timeout=5000) # Si un champ de vérification apparaît
            print("Étape de vérification détectée. Le bot ne peut pas la gérer automatiquement.")
            return False
        except Exception:
            pass # Pas d'étape de vérification, continuer

        # Attendre le champ de saisie du mot de passe
        try:
            await self.page.wait_for_selector('input[name="password"]', timeout=30000)
            await self.type_text('input[name="password"]', self.password)
            await self.click_element('button:has-text("Se connecter")')
        except Exception as e:
            print(f"Impossible de trouver le champ mot de passe ou le bouton Se connecter: {e}")
            return False

        try:
            await self.page.wait_for_url(lambda url: "twitter.com" in url and "login" not in url, timeout=30000)
            print("Connexion Twitter réussie.")
            return True
        except Exception as e:
            print(f"Échec de la connexion Twitter: {e}")
            return False

    async def post_tweet(self, text):
        print(f"Tentative de publication de tweet sur Twitter : {text}")
        await self.navigate("https://twitter.com/compose/tweet") # Naviguer directement vers la page de composition

        # Attendre le champ de saisie du tweet
        tweet_input_selector = "div[data-testid=\"tweetTextarea_0\"]"
        await self.page.wait_for_selector(tweet_input_selector, timeout=30000)
        await self.type_text(tweet_input_selector, text)
        await self.human_delay()

        # Cliquer sur le bouton 'Tweeter'
        tweet_button_selector = "button[data-testid=\"tweetButton\"]"
        await self.click_element(tweet_button_selector)
        await self.human_delay()
        print(f"Tweet publié : {text}")
        return True

    async def comment_on_tweet(self, tweet_url, comment_text):
        print(f"Tentative de commenter \"{comment_text}\" sur le tweet : {tweet_url}")
        await self.navigate(tweet_url)

        # Attendre le champ de saisie du commentaire
        comment_input_selector = "div[data-testid=\"replyTextarea_0\"]"
        await self.page.wait_for_selector(comment_input_selector, timeout=30000)
        await self.type_text(comment_input_selector, comment_text)
        await self.human_delay()

        # Cliquer sur le bouton de réponse
        reply_button_selector = "button[data-testid=\"tweetButton\"]"
        await self.click_element(reply_button_selector)
        await self.human_delay()
        print(f"Commentaire publié sur {tweet_url}.")
        return True

async def main():
    automator = TwitterAutomator(headless=False)
    try:
        await automator.launch_browser()
        await automator.login()
        # await automator.post_tweet("Ceci est un tweet de test.")
        # await automator.comment_on_tweet("https://twitter.com/YOUR_TWEET_ID", "Super tweet !")
    finally:
        await automator.close_browser()

if __name__ == '__main__':
    asyncio.run(main())
