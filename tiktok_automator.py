
import asyncio
import os
from dotenv import load_dotenv
from core.base_automator import BaseAutomator

class TikTokAutomator(BaseAutomator):
    def __init__(self, headless=True):
        super().__init__(headless)
        load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))
        self.username = os.getenv('TIKTOK_USER')
        self.password = os.getenv('TIKTOK_PASS')
        self.base_url = "https://www.tiktok.com/login"

    async def login(self):
        if not self.username or not self.password:
            print("Erreur: Nom d'utilisateur ou mot de passe TikTok non configuré dans .env")
            return False

        await self.navigate(self.base_url)
        
        # Tenter de trouver le bouton de connexion par email/utilisateur
        try:
            await self.click_element('div[data-e2e="tiktok-login-panel"] button:has-text("Utiliser le téléphone / e-mail / nom d\'utilisateur")')
            await self.human_delay()
        except Exception:
            print("Bouton 'Utiliser le téléphone / e-mail / nom d\'utilisateur' non trouvé, peut-être déjà sur la page de connexion.")

        try:
            await self.page.wait_for_selector('input[name="username"]', timeout=30000)
            await self.type_text('input[name="username"]', self.username)
            await self.type_text('input[name="password"]', self.password)
            await self.click_element('button[type="submit"]')
        except Exception as e:
            print(f"Impossible de trouver les champs de connexion ou le bouton de soumission: {e}")
            return False

        try:
            await self.page.wait_for_url(lambda url: "tiktok.com" in url and "login" not in url, timeout=30000)
            print("Connexion TikTok réussie.")
            return True
        except Exception as e:
            print(f"Échec de la connexion TikTok: {e}")
            return False

    async def upload_video(self, video_path, caption, tags=None):
        print(f"Tentative d'upload de la vidéo {video_path} sur TikTok avec la légende : {caption}")
        await self.navigate("https://www.tiktok.com/upload")

        # Attendre l'iframe d'upload (TikTok utilise souvent une iframe pour l'upload)
        try:
            await self.page.wait_for_selector('iframe[data-tt="Upload_index_iframe"]', timeout=30000)
            iframe_element = await self.page.query_selector('iframe[data-tt="Upload_index_iframe"]')
            frame = await iframe_element.content_frame()
        except Exception:
            print("Iframe d'upload non trouvée, tentative sur la page principale.")
            frame = self.page

        # Attendre le sélecteur de fichier
        file_input_selector = "input[type=\"file\"]"
        await frame.wait_for_selector(file_input_selector, timeout=30000)
        
        # Uploader le fichier
        await frame.set_input_files(file_input_selector, video_path)
        await self.human_delay()

        # Attendre que la vidéo soit chargée (peut prendre du temps)
        print("Attente du chargement de la vidéo...")
        await asyncio.sleep(15) # Attente arbitraire, à améliorer avec un sélecteur de fin de chargement

        # Saisir la légende
        caption_selector = "div.DraftEditor-editorContainer > div[contenteditable=\"true\"]"
        try:
            await frame.wait_for_selector(caption_selector, timeout=30000)
            await frame.type(caption_selector, caption)
            if tags:
                for tag in tags:
                    await frame.type(caption_selector, f" {tag}")
                    await self.human_delay()
                    await frame.keyboard.press("Enter") # Pour valider le tag si nécessaire
        except Exception as e:
            print(f"Erreur lors de la saisie de la légende: {e}")

        await self.human_delay()

        # Cliquer sur le bouton 'Publier'
        post_button_selector = "button:has-text(\"Publier\")"
        try:
            await frame.click(post_button_selector)
            await self.human_delay()
            print(f"Vidéo {video_path} publiée sur TikTok.")
            return True
        except Exception as e:
            print(f"Erreur lors du clic sur Publier: {e}")
            return False

    async def comment_on_video(self, video_url, comment_text):
        print(f"Tentative de commenter \"{comment_text}\" sur la vidéo TikTok : {video_url}")
        await self.navigate(video_url)

        # Attendre le champ de commentaire
        comment_input_selector = "div[contenteditable=\"true\"][aria-label=\"Ajouter un commentaire\"]"
        await self.page.wait_for_selector(comment_input_selector, timeout=30000)
        await self.type_text(comment_input_selector, comment_text)
        await self.human_delay()

        # Cliquer sur le bouton de publication du commentaire
        post_button_selector = "button:has-text(\"Publier\")"
        await self.click_element(post_button_selector)
        await self.human_delay()
        print(f"Commentaire publié sur {video_url}.")
        return True

async def main():
    automator = TikTokAutomator(headless=False)
    try:
        await automator.launch_browser()
        await automator.login()
        # await automator.upload_video("path/to/your/video.mp4", "Ceci est une légende de test.")
        # await automator.comment_on_video("https://www.tiktok.com/@YOUR_USER/video/YOUR_VIDEO_ID", "Super vidéo !")
    finally:
        await automator.close_browser()

if __name__ == '__main__':
    asyncio.run(main())
