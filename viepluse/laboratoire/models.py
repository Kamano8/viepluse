from django.db import models

class Analyse(models.Model):
    nom = models.CharField(max_length=100)
    nombre = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.nom} ({self.nombre})"
