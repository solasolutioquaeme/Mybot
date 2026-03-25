# Bot d'Automatisation Multi-plateformes pour Réseaux Sociaux

Ce projet vise à créer un bot Python capable d'automatiser la publication de contenu (vidéos courtes, légendes, hashtags) et les commentaires sur plusieurs plateformes de réseaux sociaux (Instagram, Facebook, Twitter/X, TikTok). Le bot intègre également des fonctionnalités d'analyse et de découpage de vidéos YouTube pour en extraire les segments les plus viraux.

## Fonctionnalités

*   **Téléchargement de vidéos YouTube** : Télécharge des vidéos à partir d'URL YouTube spécifiées.
*   **Détection de segments viraux** : Analyse les vidéos pour identifier les changements de scène et propose des segments potentiellement viraux.
*   **Découpage vidéo** : Extrait des segments spécifiques des vidéos téléchargées.
*   **Génération de contenu** : Utilise l'IA pour générer des légendes et des hashtags pertinents pour chaque segment vidéo et plateforme.
*   **Automatisation des réseaux sociaux (sans API)** : Publie des posts et des commentaires sur Instagram, Facebook, Twitter/X et TikTok en simulant l'interaction humaine via un navigateur web (Playwright).
*   **Configuration flexible** : Permet de configurer les vidéos à traiter, les plateformes cibles et les identifiants via des fichiers de configuration.

## Technologies Utilisées

*   **Python 3.11+**
*   **Playwright** : Pour l'automatisation du navigateur.
*   **Playwright-Stealth** : Pour masquer les traces d'automatisation et éviter la détection.
*   **yt-dlp** : Pour le téléchargement de vidéos YouTube.
*   **scenedetect** : Pour la détection de changements de scène dans les vidéos.
*   **FFmpeg** : Pour le découpage et le traitement vidéo (doit être installé sur le système).
*   **OpenAI API** : Pour la génération de légendes et hashtags (modèle `gemini-2.5-flash`).
*   **python-dotenv** : Pour la gestion sécurisée des variables d'environnement.

## Installation

1.  **Cloner le dépôt** :
    ```bash
    git clone https://github.com/votre_utilisateur/social_bot.git
    cd social_bot
    ```

2.  **Installer FFmpeg** :
    Assurez-vous que FFmpeg est installé sur votre système. Pour Ubuntu/Debian :
    ```bash
    sudo apt-get update
    sudo apt-get install -y ffmpeg
    ```

3.  **Créer un environnement virtuel (recommandé)** :
    ```bash
    python3.11 -m venv venv
    source venv/bin/activate
    ```

4.  **Installer les dépendances Python** :
    ```bash
    pip install -r requirements.txt
    playwright install chromium
    ```
    (Note: `requirements.txt` sera généré à l'étape suivante)

## Configuration

1.  **Variables d'environnement (`.env`)** :
    Créez un fichier `.env` dans le dossier `config/` en vous basant sur `config/.env.template`. Remplissez vos identifiants pour chaque réseau social et votre clé API OpenAI.
    ```ini
    # config/.env
    OPENAI_API_KEY=votre_clé_api_openai

    INSTAGRAM_USER=votre_utilisateur_instagram
    INSTAGRAM_PASS=votre_mot_de_passe_instagram

    FACEBOOK_USER=votre_email_facebook
    FACEBOOK_PASS=votre_mot_de_passe_facebook

    TWITTER_USER=votre_utilisateur_twitter
    TWITTER_PASS=votre_mot_de_passe_twitter

    TIKTOK_USER=votre_utilisateur_tiktok
    TIKTOK_PASS=votre_mot_de_passe_tiktok

    HEADLESS=True # Mettre à False pour voir le navigateur en action (utile pour le débogage)
    BROWSER_TYPE=chromium
    USER_DATA_DIR=./assets/user_data
    DELAY_MIN=3
    DELAY_MAX=10
    ```

2.  **Configuration des tâches (`config/config.json`)** :
    Modifiez `config/config.json` pour spécifier les vidéos YouTube à traiter, les plateformes cibles et les paramètres de planification.
    ```json
    {
        "youtube_videos": [
            {
                "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "description": "Un chat mignon qui joue avec une balle de laine, très drôle et énergique."
            }
        ],
        "social_media_platforms": [
            "Instagram",
            "Facebook",
            "Twitter",
            "TikTok"
        ],
        "scheduling": {
            "enabled": false,
            "frequency_minutes": 60,
            "start_time": "09:00",
            "end_time": "17:00"
        }
    }
    ```

## Utilisation

Pour lancer le bot, exécutez le script `main.py` :

```bash
python main.py
```

Le bot va alors télécharger les vidéos, les analyser, générer le contenu et tenter de publier sur les plateformes configurées. Les sections de publication dans `main.py` sont actuellement commentées et devront être décommentées et adaptées à vos besoins spécifiques.

## Avertissements et Bonnes Pratiques

*   **Utilisation responsable** : L'automatisation des réseaux sociaux peut enfreindre les conditions d'utilisation des plateformes. Utilisez ce bot avec prudence et à vos propres risques.
*   **Détection de bot** : Les plateformes mettent constamment à jour leurs systèmes de détection. Le bot utilise des techniques de 
contournement (stealth, délais humains), mais il n'y a aucune garantie de succès à long terme.
*   **Proxies** : Pour une utilisation à grande échelle ou pour éviter les blocages d'IP, l'utilisation de proxies résidentiels est fortement recommandée.
*   **Débogage** : Si le bot rencontre des problèmes, mettez `HEADLESS=False` dans votre fichier `.env` pour observer le comportement du navigateur et identifier la cause du problème.

## Contribution

Les contributions sont les bienvenues ! N'hésitez pas à soumettre des pull requests ou à ouvrir des issues pour toute amélioration ou correction de bug.
