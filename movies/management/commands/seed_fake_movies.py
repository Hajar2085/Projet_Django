import random
from django.core.management.base import BaseCommand
from movies.models import Movie, Genre
from datetime import date

class Command(BaseCommand):
    help = 'Génère des films fictifs pour remplir la base de données'

    def handle(self, *args, **options):
        titles = [
            "Inception", "Interstellar", "The Dark Knight", "Pulp Fiction", "The Matrix",
            "Fight Club", "Forrest Gump", "The Shawshank Redemption", "The Godfather",
            "Gladiator", "Titanic", "Avatar", "The Avengers", "Joker", "Parasite",
            "Seven", "The Silence of the Lambs", "The Lion King", "Spirited Away",
            "Back to the Future", "Star Wars", "Jurassic Park", "Blade Runner 2049",
            "Dune", "Oppenheimer", "Barbie", "Spider-Man: Across the Spider-Verse",
            "Everything Everywhere All At Once", "The Wolf of Wall Street", "Shutter Island"
        ]
        
        genres_names = ["Action", "Aventure", "Comédie", "Drame", "Horreur", "Science-Fiction", "Thriller", "Animation", "Documentaire"]
        
        for name in genres_names:
            Genre.objects.get_or_create(name=name)
            
        genres = list(Genre.objects.all())
        
        count = 0
        for title in titles:
            if not Movie.objects.filter(title=title).exists():
                movie = Movie.objects.create(
                    title=title,
                    synopsis=f"Un super film intitulé {title}. C'est une histoire passionnante qui vous tiendra en haleine.",
                    release_date=date(random.randint(1990, 2024), random.randint(1, 12), random.randint(1, 28)),
                    year=random.randint(1990, 2024),
                    duration=random.randint(90, 180),
                    country=random.choice(["USA", "France", "UK", "Japon", "Corée du Sud"]),
                    director="Réalisateur Inconnu",
                    actors="Acteur 1, Acteur 2, Acteur 3"
                )
                
                # Ajouter 1 à 3 genres au hasard
                selected_genres = random.sample(genres, k=random.randint(1, 3))
                movie.genres.add(*selected_genres)
                movie.save()
                count += 1
                self.stdout.write(self.style.SUCCESS(f"Film ajouté : {title}"))

        self.stdout.write(self.style.SUCCESS(f"Terminé ! {count} films ont été ajoutés."))
