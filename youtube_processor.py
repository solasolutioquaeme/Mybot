
import yt_dlp
import os
import subprocess
from scenedetect import VideoManager
from scenedetect import SceneManager
from scenedetect.detectors import ContentDetector
from scenedetect.frame_timecode import FrameTimecode

class YouTubeProcessor:
    def __init__(self, output_dir="./social_bot/assets/videos"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def download_video(self, youtube_url):
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'noplaylist': True,
            'quiet': True,
            'no_warnings': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(youtube_url, download=True)
            video_path = ydl.prepare_filename(info_dict)
            print(f"Vidéo téléchargée : {video_path}")
            return video_path

    def find_viral_segments(self, video_path, threshold=5.0):
        video_manager = VideoManager([video_path])
        scene_manager = SceneManager()
        scene_manager.add_detector(ContentDetector(threshold=threshold))

        base_timecode = video_manager.get_base_timecode()
        video_manager.set_downscale_factor() # Optimisation pour l'analyse
        video_manager.start()

        scene_manager.detect_scenes(frame_source=video_manager)
        scene_list = scene_manager.get_scene_list(base_timecode)

        print(f"Scènes détectées dans {video_path}:")

        segments = []
        for i, scene in enumerate(scene_list):
            start_time = scene[0].get_seconds()
            end_time = scene[1].get_seconds()
            duration = end_time - start_time
            # Le ContentDetector ne fournit pas directement un score de viralité, mais le seuil de détection
            # peut être ajusté pour des changements plus ou moins importants.
            # Pour une viralité plus poussée, il faudrait une analyse de contenu (audio/visuel) plus complexe.
            segments.append({
                "start_time": start_time,
                "end_time": end_time,
                "duration": duration,
                "scene_number": i + 1,
                "content_score": threshold # Utiliser le seuil comme indicateur de changement pour l'instant
            })
            print(f"  Scène {i+1}: {scene[0].get_timecode()} - {scene[1].get_timecode()} (Durée: {duration:.2f}s)")
        
        video_manager.release()
        if not segments:
            # Fallback: si aucune scène n'est détectée, prendre un segment par défaut (ex: 30s au milieu)
            video_manager_fallback = VideoManager([video_path])
            # Utiliser ffprobe pour obtenir la durée de la vidéo de manière fiable
            try:
                result = subprocess.run(
                    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", video_path],
                    capture_output=True, text=True, check=True
                )
                video_duration = float(result.stdout.strip())
            except (subprocess.CalledProcessError, ValueError) as e:
                print(f"Erreur lors de l'obtention de la durée de la vidéo avec ffprobe: {e}")
                video_duration = 0 # Fallback à 0 si la durée ne peut pas être obtenue
            video_manager_fallback.release() # S'assurer que le VideoManager est libéré même si ffprobe échoue

            if video_duration > 30:
                start_time = (video_duration / 2) - 15
                end_time = (video_duration / 2) + 15
                segments.append({
                    "start_time": start_time,
                    "end_time": end_time,
                    "duration": 30,
                    "scene_number": 1,
                    "content_score": 0 # Score par défaut
                })
                print(f"Aucune scène détectée, utilisation d'un segment par défaut: {start_time:.2f}s - {end_time:.2f}s")
            else:
                print("La vidéo est trop courte pour un segment par défaut de 30s.")

        return segments

    def filter_and_rank_segments(self, segments, min_duration=15, max_duration=60, top_n=3):
        # Filtrer les segments par durée pour les formats courts
        filtered_segments = [s for s in segments if min_duration <= s["duration"] <= max_duration]

        # Trier les segments par un "score de viralité" (ici, la durée plus courte est privilégiée pour les formats courts)
        # On pourrait aussi utiliser le 'content_score' si on avait une métrique plus fine de scenedetect
        ranked_segments = sorted(filtered_segments, key=lambda x: x["duration"])

        return ranked_segments[:top_n]


    
    def extract_segment(self, video_path, start_time, end_time, output_path):
        print(f"Extraction du segment de {start_time}s à {end_time}s de {video_path} vers {output_path}")
        command = f"ffmpeg -y -i \"{video_path}\" -ss {start_time} -to {end_time} -vf scale=1280:-1 -c:v libx264 -preset ultrafast -crf 28 -c:a aac -b:a 96k \"{output_path}\""
        try:
            subprocess.run(command, shell=True, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            print(f"Erreur lors de l'exécution de ffmpeg: {e.stderr.decode()}")
            return False
        print(f"Segment extrait avec succès : {output_path}")
        return True

async def main():
    processor = YouTubeProcessor()
    youtube_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ" # Exemple de vidéo
    video_path = processor.download_video(youtube_url)
    if video_path:
        segments = processor.find_viral_segments(video_path)
        # Exemple d'extraction du premier segment
        if video_path:
            segments = processor.find_viral_segments(video_path)
            viral_segments = processor.filter_and_rank_segments(segments)

            if viral_segments:
                print("Segments viraux sélectionnés :")
                for i, segment in enumerate(viral_segments):
                    output_segment_path = os.path.join(processor.output_dir, f"viral_segment_{i+1}.mp4")
                    processor.extract_segment(video_path, segment["start_time"], segment["end_time"], output_segment_path)
            else:
                print("Aucun segment viral trouvé selon les critères.")

if __name__ == '__main__':
    asyncio.run(main())
