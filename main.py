
import asyncio
import os
from dotenv import load_dotenv
from modules.instagram_automator import InstagramAutomator
from modules.facebook_automator import FacebookAutomator
from modules.twitter_automator import TwitterAutomator
from modules.tiktok_automator import TikTokAutomator
from modules.youtube_processor import YouTubeProcessor
from modules.content_generator import ContentGenerator

async def main():
    load_dotenv(os.path.join(os.path.dirname(__file__), 'config', '.env'))

    youtube_processor = YouTubeProcessor()
    content_generator = ContentGenerator()

    # Exemple de flux complet : Télécharger, traiter, générer du contenu et (conceptuellement) publier
    import json
    with open(os.path.join(os.path.dirname(__file__), 'config', 'config.json'), 'r') as f:
        config = json.load(f)

    youtube_videos_to_process = config.get('youtube_videos', [])
    social_media_platforms = config.get('social_media_platforms', [])
    scheduling_config = config.get('scheduling', {})


    for video_info in youtube_videos_to_process:
        youtube_url = video_info['url']
        video_description = video_info['description']

        print(f"Début du traitement pour la vidéo YouTube : {youtube_url}")
        video_path = youtube_processor.download_video(youtube_url)

        if video_path:
            segments = youtube_processor.find_viral_segments(video_path)
            viral_segments = youtube_processor.filter_and_rank_segments(segments)

            if viral_segments:
                print("Segments viraux sélectionnés :")
                for i, segment in enumerate(viral_segments):
                    output_segment_path = os.path.join(youtube_processor.output_dir, f"viral_segment_{i+1}.mp4")
                    youtube_processor.extract_segment(video_path, segment["start_time"], segment["end_time"], output_segment_path)
                    
                    print(f"Génération de contenu pour le segment {i+1}...")
                    for platform in social_media_platforms:
                        generated_content = content_generator.generate_caption_and_hashtags(video_description, platform=platform)
                        caption_text = generated_content["caption"]
                        hashtags_str = ", ".join(generated_content["hashtags"])
                        print(f"  Contenu pour {platform}:\n    Légende: {caption_text}")
                        print(f"    Hashtags: {hashtags_str}")
                        # TODO: Intégrer la logique de publication réelle ici
                        # if platform == "Instagram":
                        #     automator = InstagramAutomator(headless=True)
                        #     await automator.launch_browser()
                        #     if await automator.login():
                        #         await automator.post_image(output_segment_path, generated_content['caption'])
                        #     await automator.close_browser()
                        # elif platform == "Facebook":
                        #     automator = FacebookAutomator(headless=True)
                        #     await automator.launch_browser()
                        #     if await automator.login():
                        #         await automator.post_text(generated_content['caption'])
                        #     await automator.close_browser()
                        # # ... et ainsi de suite pour Twitter et TikTok

            else:
                print("Aucun segment viral trouvé selon les critères.")
        else:
            print("Le téléchargement de la vidéo a échoué.")

    print("\nLe bot est prêt. Configurez les identifiants dans .env et décommentez les sections pour tester chaque automate et la publication.")

async def test_automators():
    load_dotenv(os.path.join(os.path.dirname(__file__), 'config', '.env'))

    # Test Instagram
    print("\n--- Test Instagram ---")
    insta_automator = InstagramAutomator(headless=False)
    try:
        await insta_automator.launch_browser()
        if await insta_automator.login():
            print("Instagram: Connexion réussie.")
            # await insta_automator.post_image("path/to/your/image.jpg", "Test post depuis le bot.")
            # await insta_automator.comment_on_post("https://www.instagram.com/p/YOUR_POST_ID/", "Test commentaire.")
        else:
            print("Instagram: Échec de la connexion.")
    finally:
        await insta_automator.close_browser()

    # Test Facebook
    print("\n--- Test Facebook ---")
    fb_automator = FacebookAutomator(headless=False)
    try:
        await fb_automator.launch_browser()
        if await fb_automator.login():
            print("Facebook: Connexion réussie.")
            # await fb_automator.post_text("Test post depuis le bot.")
            # await fb_automator.comment_on_post("https://www.facebook.com/YOUR_POST_ID/", "Test commentaire.")
        else:
            print("Facebook: Échec de la connexion.")
    finally:
        await fb_automator.close_browser()

    # Test Twitter
    print("\n--- Test Twitter ---")
    tw_automator = TwitterAutomator(headless=False)
    try:
        await tw_automator.launch_browser()
        if await tw_automator.login():
            print("Twitter: Connexion réussie.")
            # await tw_automator.post_tweet("Test tweet depuis le bot.")
            # await tw_automator.comment_on_tweet("https://twitter.com/YOUR_TWEET_ID", "Test commentaire.")
        else:
            print("Twitter: Échec de la connexion.")
    finally:
        await tw_automator.close_browser()

    # Test TikTok
    print("\n--- Test TikTok ---")
    tt_automator = TikTokAutomator(headless=False)
    try:
        await tt_automator.launch_browser()
        if await tt_automator.login():
            print("TikTok: Connexion réussie.")
            # await tt_automator.upload_video("path/to/your/video.mp4", "Test upload depuis le bot.")
            # await tt_automator.comment_on_video("https://www.tiktok.com/@YOUR_USER/video/YOUR_VIDEO_ID", "Test commentaire.")
        else:
            print("TikTok: Échec de la connexion.")
    finally:
        await tt_automator.close_browser()


if __name__ == '__main__':
    # Pour exécuter le flux complet (téléchargement, traitement, génération de contenu)
    asyncio.run(main())

    # Pour tester les automates de connexion et publication/commentaire individuellement
    # asyncio.run(test_automators())
