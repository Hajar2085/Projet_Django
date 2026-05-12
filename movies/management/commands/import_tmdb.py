import requests
import os
from django.core.management.base import BaseCommand
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from movies.models import Movie, Genre
from datetime import datetime

class Command(BaseCommand):
    help = 'Importe des films depuis TMDB API'

    def add_arguments(self, parser):
        parser.add_argument('--api_key', type=str, help='Votre clé API TMDB', default='8346e2740d12e62ed84411b0e0a5edb1')
        parser.add_argument('--pages', type=int, help='Nombre de pages à importer', default=3)

    def handle(self, *args, **options):
        api_key = options['api_key']
        pages = options['pages']
        base_url = "https://api.themoviedb.org/3"
        
        self.stdout.write(self.style.SUCCESS(f"Début de l'importation ({pages} pages)..."))

        headers = {
            "accept": "application/json",
        }

        count = 0
        for page in range(1, pages + 1):
            self.stdout.write(f"Traitement de la page {page}...")
            url = f"{base_url}/movie/popular?api_key={api_key}&language=fr-FR&page={page}"
            response = requests.get(url, headers=headers)
            
            if response.status_code != 200:
                self.stdout.write(self.style.ERROR(f"Erreur lors de l'appel API page {page}: {response.status_code}"))
                self.stdout.write("Assurez-vous que votre clé API TMDB est valide.")
                break

            results = response.json().get('results', [])
            
            for movie_data in results:
                tmdb_id = movie_data['id']
                title = movie_data['title']
                
                release_date_str = movie_data.get('release_date', '')
                year_val = None
                if release_date_str:
                    year_val = int(release_date_str[:4])

                if Movie.objects.filter(title=title, year=year_val).exists():
                    self.stdout.write(self.style.WARNING(f"Le film '{title}' existe déjà."))
                    continue

                # Détails supplémentaires (durée, réalisateur, acteurs)
                detail_url = f"{base_url}/movie/{tmdb_id}?api_key={api_key}&language=fr-FR&append_to_response=credits"
                detail_res = requests.get(detail_url, headers=headers).json()

                release_date = None
                if release_date_str:
                    try:
                        release_date = datetime.strptime(release_date_str, '%Y-%m-%d').date()
                    except ValueError:
                        pass

                # Créer le film
                movie = Movie.objects.create(
                    title=title,
                    synopsis=detail_res.get('overview'),
                    release_date=release_date,
                    year=year_val,
                    duration=detail_res.get('runtime'),
                    country=detail_res.get('production_countries', [{}])[0].get('name', 'Inconnu') if detail_res.get('production_countries') else 'Inconnu'
                )

                # Genres
                for genre_data in detail_res.get('genres', []):
                    genre_name = genre_data['name']
                    genre, created = Genre.objects.get_or_create(name=genre_name)
                    movie.genres.add(genre)

                # Réalisateur et Acteurs
                credits = detail_res.get('credits', {})
                directors = [member['name'] for member in credits.get('crew', []) if member['job'] == 'Director']
                movie.director = ", ".join(directors[:2])
                
                actors = [member['name'] for member in credits.get('cast', [])]
                movie.actors = ", ".join(actors[:10])
                
                movie.save()

                # Poster
                poster_path = detail_res.get('poster_path')
                if poster_path:
                    poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
                    try:
                        response_img = requests.get(poster_url)
                        if response_img.status_code == 200:
                            img_temp = NamedTemporaryFile(delete=True)
                            img_temp.write(response_img.content)
                            img_temp.flush()
                            movie.poster.save(f"poster_{tmdb_id}.jpg", File(img_temp), save=True)
                    except Exception as e:
                        self.stdout.write(self.style.ERROR(f"Erreur poster {title}: {e}"))

                self.stdout.write(self.style.SUCCESS(f"Film importé : {title}"))
                count += 1

        self.stdout.write(self.style.SUCCESS(f"Importation terminée ! {count} films ajoutés."))
