
import os
from openai import OpenAI

class ContentGenerator:
    def __init__(self):
        self.client = OpenAI()

    def generate_caption_and_hashtags(self, video_description, platform="general"):
        prompt = f"""Génère une légende courte et engageante ainsi que 5 à 10 hashtags pertinents pour une vidéo destinée à {platform}. La vidéo est décrite comme suit : "{video_description}".
La légende doit être percutante et les hashtags doivent maximiser la visibilité. Format de sortie: {'caption': '...', 'hashtags': ['#...', '#...']}"""

        response = self.client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role": "system", "content": "Vous êtes un assistant créatif expert en marketing digital et en réseaux sociaux."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
            temperature=0.7,
            response_format={ "type": "json_object" }
        )
        
        try:
            content = response.choices[0].message.content
            import json
            return json.loads(content)
        except Exception as e:
            print(f"Erreur lors de la génération de contenu: {e}")
            return {"caption": "", "hashtags": []}

async def main():
    generator = ContentGenerator()
    video_desc = "Un chat mignon qui joue avec une balle de laine, très drôle et énergique."
    
    print("Génération pour Instagram:")
    content_insta = generator.generate_caption_and_hashtags(video_desc, platform="Instagram")
    print(content_insta)

    print("\nGénération pour TikTok:")
    content_tiktok = generator.generate_caption_and_hashtags(video_desc, platform="TikTok")
    print(content_tiktok)

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
