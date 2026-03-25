
import asyncio
import os
from dotenv import load_dotenv
from core.base_automator import BaseAutomator

class InstagramAutomator(BaseAutomator):
    def __init__(self, headless=True):
        super().__init__(headless)
        load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))
        self.username = os.getenv('INSTAGRAM_USER')
        self.password = os.getenv('INSTAGRAM_PASS')
        self.base_url = "https://www.instagram.com/"

    async def login(self):
        if not self.username or not self.password:
            print("Erreur: Nom d'utilisateur ou mot de passe Instagram non configuré dans .env")
            return False

        await self.navigate(self.base_url)
        await self.page.wait_for_selector('input[name="username"]', timeout=60000)
        await self.type_text('input[name="username"]', self.username)
        await self.type_text('input[name="password"]', self.password)
        await self.click_element('button[type="submit"]')

        # Attendre la redirection ou un élément post-connexion
        try:
            await self.page.wait_for_url(lambda url: "instagram.com" in url and "login" not in url, timeout=30000)
            print("Connexion Instagram réussie.")
            return True
        except Exception as e:
            print(f"Échec de la connexion Instagram: {e}")
            # Tenter de fermer la pop-up "Enregistrer les informations de connexion"
            try:
                await self.click_element('button:has-text("Pas maintenant")')
                await self.human_delay()
                print("Pop-up 'Enregistrer les informations de connexion' fermée.")
                return True
            except Exception:
                pass
            return False

    async def post_image(self, image_path, caption):
        print(f"Tentative de publication de l'image {image_path} sur Instagram avec la légende : {caption}")
        
        # Naviguer vers la page d'accueil ou une page où le bouton de création est visible
        await self.navigate(self.base_url)
        
        # Cliquer sur le bouton 'Créer' (peut varier, chercher des icônes ou des textes)
        # Exemple de sélecteur pour le bouton 'Créer' (peut nécessiter des ajustements)
        try:
            await self.click_element("svg[aria-label=\"Nouveau message\"]") # Icône plus pour créer un nouveau post
        except Exception:
            print("Impossible de trouver l'icône 'Nouveau message'. Essai d'un autre sélecteur.")
            await self.click_element("text=\"Créer\"") # Ou un bouton avec le texte 'Créer'
        
        await self.human_delay()

        # Attendre le sélecteur de l'input de fichier pour télécharger l'image
        file_input_selector = "input[type=\"file\"]"
        await self.page.wait_for_selector(file_input_selector, timeout=30000)
        
        # Uploader le fichier
        await self.page.set_input_files(file_input_selector, image_path)
        await self.human_delay()

        # Cliquer sur le bouton 'Suivant' (Next)
        await self.click_element("button:has-text(\"Suivant\")")
        await self.human_delay()

        # Cliquer sur le bouton 'Suivant' une deuxième fois (pour les filtres/édition)
        await self.click_element("button:has-text(\"Suivant\")")
        await self.human_delay()

        # Saisir la légende
        caption_selector = "textarea[aria-label=\"Écrire une légende...\"]"
        await self.page.wait_for_selector(caption_selector, timeout=30000)
        await self.type_text(caption_selector, caption)
        await self.human_delay()

        # Cliquer sur le bouton 'Partager' (Share)
        await self.click_element("button:has-text(\"Partager\")")
        await self.human_delay()

        print(f"Image {image_path} publiée sur Instagram.")

    async def comment_on_post(self, post_url, comment_text):
        print(f"Tentative de commenter \"{comment_text}\" sur le post Instagram : {post_url}")
        await self.navigate(post_url)
        
        # Attendre le champ de commentaire
        comment_input_selector = "textarea[aria-label=\"Ajouter un commentaire...\"]"
        await self.page.wait_for_selector(comment_input_selector, timeout=30000)
        await self.type_text(comment_input_selector, comment_text)
        await self.human_delay()

        # Cliquer sur le bouton 'Publier'
        post_button_selector = "button:has-text(\"Publier\")"
        await self.click_element(post_button_selector)
        await self.human_delay()
        print(f"Commentaire publié sur {post_url}.")

async def main():
    automator = InstagramAutomator(headless=False)
    try:
        await automator.launch_browser()
        await automator.login()
        # await automator.post_image("path/to/your/image.jpg", "Ceci est une légende de test.")
        # await automator.comment_on_post("https://www.instagram.com/p/YOUR_POST_ID/", "Super post !")
    finally:
        await automator.close_browser()

if __name__ == '__main__':
    asyncio.run(main())
