import os
import django
import requests
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile

# Configuration de l'environnement Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'critique_films.settings')
django.setup()

from movies.models import Movie, Genre

def fetch_popular_movies(api_key, pages=1):
    """
    Récupère les films populaires via l'API TMDB et les enregistre dans la base de données.
    """
    base_url = "https://api.themoviedb.org/3"
    count = 0
    
    print(f"--- Début de l'importation ({pages} pages) ---")
    
    for page in range(1, pages + 1):
        print(f"Récupération de la page {page}...")
        url = f"{base_url}/movie/popular?api_key={api_key}&language=fr-FR&page={page}"
        
        try:
            response = requests.get(url)
            if response.status_code == 401:
                print("Erreur: Clé API invalide.")
                return
            if response.status_code != 200:
                print(f"Erreur API: {response.status_code}")
                break
                
            results = response.json().get('results', [])
            for movie_data in results:
                title = movie_data['title']
                release_date_str = movie_data.get('release_date', '')
                year = int(release_date_str[:4]) if release_date_str else None
                
                # Rechercher si le film existe
                movie = Movie.objects.filter(title=title, year=year).first()
                
                if not movie:
                    # Création du film
                    movie = Movie.objects.create(
                        title=title,
                        synopsis=movie_data.get('overview'),
                        year=year,
                        country="USA" 
                    )
                    print(f"Nouveau film: {title}")
                    count += 1
                
                # Gestion de l'affiche (Poster) si elle manque
                if not movie.poster:
                    poster_path = movie_data.get('poster_path')
                    if poster_path:
                        poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
                        try:
                            img_response = requests.get(poster_url)
                            if img_response.status_code == 200:
                                img_temp = NamedTemporaryFile()
                                img_temp.write(img_response.content)
                                img_temp.flush()
                                movie.poster.save(f"tmdb_{movie_data['id']}.jpg", File(img_temp), save=True)
                                print(f"Affiche ajoutée pour: {title}")
                        except Exception as e:
                            print(f"Erreur affiche {title}: {e}")
                else:
                    print(f"Saut: {title} (déjà complet)")
                    
        except Exception as e:
            print(f"Erreur page {page}: {e}")
            break

    print(f"--- Terminé ! {count} nouveaux films ajoutés. ---")

if __name__ == "__main__":
    VOTRE_CLE_API = "8346e2740d12e62ed84411b0e0a5edb1" # À remplacer par une clé valide
    fetch_popular_movies(VOTRE_CLE_API, pages=3)
