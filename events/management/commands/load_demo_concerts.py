from datetime import datetime, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import Concert


class Command(BaseCommand):
    help = "Carga conciertos ficticios para demostración escolar. Las fechas y precios son editables."

    def handle(self, *args, **options):
        # IMPORTANTE: estos registros son ejemplos de interfaz, no anuncios de conciertos reales.
        samples = [
            ("Noche de Los Nuevos Rebeldes", "Los Nuevos Rebeldes", "rebelde", 18, "Foro Starlight", "Una noche de música norteña para cantar los temas favoritos del público."),
            ("Remmy Valenzuela en vivo", "Remmy Valenzuela", "sierreno", 25, "Auditorio Starlight", "Presentación de demostración con un concepto visual acústico y sierreño."),
            ("Grupo Feroz: En concierto", "Grupo Feroz", "feroz", 32, "Foro Starlight", "Evento de ejemplo con una propuesta regional llena de energía."),
            ("El Panter Bélico: Noche en vivo", "El Panter Bélico", "panter", 39, "Arena Starlight", "Cartel de demostración con identidad visual urbana y regional."),
            ("Los Hijos de Barrón", "Los Hijos de Barrón", "barron", 46, "Auditorio Starlight", "Una velada de música sinaloense en un formato de evento de ejemplo."),
            ("Clase Personal: Sesión en vivo", "Clase Personal", "personal", 53, "Foro Starlight", "Propuesta de cartel minimalista para una fecha ficticia de muestra."),
            ("Perdidos de Sinaloa", "Perdidos de Sinaloa", "sinaloa", 60, "Arena Starlight", "Una noche de ejemplo inspirada en el sonido de la sierra sinaloense."),
            ("Alfredo Olivas: Noche especial", "Alfredo Olivas", "olivas", 67, "Auditorio Starlight", "Evento de muestra con una identidad elegante en tonos vino y oro."),
            ("El Komander en vivo", "El Komander", "komander", 74, "Foro Starlight", "Registro ficticio para demostrar la cartelera y el filtro por fechas."),
            ("Cardenales de Nuevo León", "Cardenales de Nuevo León", "cardenales", 81, "Arena Starlight", "Evento de demostración con una estética clásica de música regional."),
            ("Tercer Elemento: En vivo", "Tercer Elemento", "tercer", 88, "Foro Starlight", "Fecha de ejemplo; si ya existe un concierto del artista, no se duplica."),
        ]
        today = timezone.localdate()
        created = 0
        skipped = 0
        for index, (title, artist, theme, offset, venue, description) in enumerate(samples):
            existing = Concert.objects.filter(artist__iexact=artist).order_by("date").first()
            if existing:
                # No duplicar artistas ya registrados; sí asignarles el nuevo cartel temático.
                if existing.visual_theme != theme:
                    existing.visual_theme = theme
                    existing.save(update_fields=["visual_theme"])
                skipped += 1
                continue
            day = today + timedelta(days=offset)
            event_date = timezone.make_aware(datetime.combine(day, time(hour=20)))
            Concert.objects.create(
                title=title, artist=artist, venue=venue, city="Tijuana", date=event_date,
                description=(description + "\n\nAVISO: fecha, sede y precio ficticios para demostración académica; deben editarse antes de publicar como evento real."),
                price=Decimal(str(450 + index * 50)), capacity=500, visual_theme=theme,
            )
            created += 1
        self.stdout.write(self.style.SUCCESS(f"Listo: {created} conciertos de demostración creados; {skipped} omitidos porque ya existían."))
        self.stdout.write(self.style.WARNING("Recuerda editar fecha, sede, precio y disponibilidad desde el panel de administración. No son eventos reales confirmados."))
