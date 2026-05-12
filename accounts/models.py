from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    favorite_themes = models.TextField(verbose_name="Thèmes favoris", blank=True, help_text="Séparez les thèmes par des virgules")    
    favorite_genres = models.ManyToManyField('movies.Genre', related_name="liked_by", blank=True, verbose_name="Genres préférés")
    history = models.ManyToManyField('movies.Movie', related_name="viewed_by", blank=True, verbose_name="Historique de visionnage")
    favorite_movies = models.ManyToManyField('movies.Movie', related_name="liked_by", blank=True, verbose_name="Films préférés")
    
    class Meta:
        verbose_name = "Profil"

    
    def __str__(self):
        return f"Profil de {self.user.username}"
    
    
    @receiver(post_save, sender=User)
    def create_user_profile(sender, instance, created, **kwargs):
        if created:
            Profile.objects.create(user=instance)
    
    @receiver(post_save, sender=User)
    def save_user_profile(sender, instance, **kwargs):
        instance.profile.save()