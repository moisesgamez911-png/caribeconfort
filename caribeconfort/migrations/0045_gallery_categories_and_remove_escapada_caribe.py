"""Populate the public gallery with project photos and remove one starter plan."""

import unicodedata

from django.db import migrations


FOTOS = (
    ('Exteriores', 'BASO.webp'),
    ('Exteriores', 'F2.webp'),
    ('Espacios comunes', 'FBAR.webp'),
    ('Exteriores', 'foto1.webp'),
    ('Exteriores', 'foto2.webp'),
    ('Exteriores', 'foto3.webp'),
    ('Exteriores', 'foto4.webp'),
    ('Espacios comunes', 'pexels-30nudos-adicora-164429726-10877598.webp'),
    ('Habitaciones', 'pexels-30nudos-adicora-164429726-11061846.webp'),
    ('Habitaciones', 'pexels-30nudos-adicora-164429726-11061847.webp'),
    ('Habitaciones', 'pexels-30nudos-adicora-164429726-11061866.webp'),
    ('Habitaciones', 'pexels-30nudos-adicora-164429726-11062795.webp'),
    ('Habitaciones', 'pexels-30nudos-adicora-164429726-11062799.webp'),
    ('Habitaciones', 'pexels-30nudos-adicora-164429726-11063549.webp'),
    ('Habitaciones', 'pexels-30nudos-adicora-164429726-11063553.webp'),
    ('Exteriores', 'pexels-30nudos-adicora-164429726-11452052.webp'),
    ('Exteriores', 'pexels-30nudos-adicora-164429726-13696647.webp'),
    ('Habitaciones', 'pexels-bertellifotografia-12513475.webp'),
    ('Habitaciones', 'pexels-bertellifotografia-9056663.webp'),
    ('Habitaciones', 'pexels-manuel-aldana-321951004-13893887.webp'),
    ('Habitaciones', 'pexels-muhammedtarikkahraman-17395984.webp'),
    ('Habitaciones', 'pexels-quang-nguyen-vinh-222549-14025904.webp'),
    ('Habitaciones', 'pexels-quang-nguyen-vinh-222549-14025907.webp'),
    ('Habitaciones', 'pexels-rebornfilmes-27638193.webp'),
    ('Exteriores', 'plan1.webp'),
    ('Exteriores', 'plan2.webp'),
    ('Experiencias', 'plan3.webp'),
    ('Espacios comunes', 'planes.webp'),
)

FOTOS_SUBIDAS = (
    ('Exteriores', 'uploads/galeria/ffeb0344edab4d10950cb76e46226d2b.jpg'),
    ('Exteriores', 'uploads/galeria/3769f486adb64b32ae17addca2f2be6e.webp'),
    ('Exteriores', 'uploads/galeria/3317d8d5ebf144a1a07aa9696a881cae.webp'),
    ('Exteriores', 'uploads/galeria/71baa39b9b914a63be672cc54fe1f40a.jpg'),
    ('Espacios comunes', 'uploads/galeria/e2012ad7cfc44531bdf056fe1bd8e434.webp'),
)

CATEGORIAS = (
    ('Habitaciones', 'cama', 1),
    ('Exteriores', 'exterior', 2),
    ('Espacios comunes', 'edificio', 3),
    ('Experiencias', 'estrella', 4),
    ('Hotel', 'edificio', 5),
)


def normalizar_nombre(texto):
    texto = str(texto or '').strip().casefold()
    return ''.join(
        caracter
        for caracter in unicodedata.normalize('NFKD', texto)
        if not unicodedata.combining(caracter)
    )


def obtener_categoria(CategoriaGaleria, db, nombre, icono, orden):
    categoria = CategoriaGaleria.objects.using(db).filter(
        nombre=nombre,
    ).order_by('id').first()
    if categoria is None:
        categoria = CategoriaGaleria.objects.using(db).create(
            nombre=nombre,
            icono=icono,
            orden=orden,
            estado=True,
        )
    return categoria


def obtener_imagen(ImagenGaleria, db, archivo, categoria_id):
    imagen = ImagenGaleria.objects.using(db).filter(
        imagen=archivo,
    ).order_by('id').first()
    if imagen is None:
        imagen = ImagenGaleria(
            imagen=archivo,
            categoria_id=categoria_id,
        )
    return imagen


def actualizar_catalogo(apps, schema_editor):
    Planes = apps.get_model('caribeconfort', 'Planes')
    Reservas = apps.get_model('caribeconfort', 'Reservas')
    CategoriaGaleria = apps.get_model('caribeconfort', 'CategoriaGaleria')
    ImagenGaleria = apps.get_model('caribeconfort', 'ImagenGaleria')
    db = schema_editor.connection.alias

    plan = Planes.objects.using(db).filter(nombre__iexact='Escapada Caribe').first()
    if plan:
        if Reservas.objects.using(db).filter(planes_id=plan.pk).exists():
            # Preserve reservations and their history while removing the plan from
            # the public catalog and future bookings.
            plan.estado = False
            plan.save(using=db, update_fields=['estado'])
        else:
            plan.delete(using=db)

    categorias = {}
    for nombre, icono, orden in CATEGORIAS:
        categoria = obtener_categoria(
            CategoriaGaleria,
            db,
            nombre,
            icono,
            orden,
        )
        categoria.icono = icono
        categoria.orden = orden
        categoria.estado = True
        categoria.save(using=db, update_fields=['icono', 'orden', 'estado'])
        categorias[nombre] = categoria

    # Existing records with the generic "Galería" label receive a neutral
    # category; the known seeded photos below then receive their precise labels.
    for categoria in CategoriaGaleria.objects.using(db).all():
        if normalizar_nombre(categoria.nombre) == 'galeria':
            ImagenGaleria.objects.using(db).filter(categoria_id=categoria.pk).update(
                categoria_id=categorias['Hotel'].pk,
            )
            categoria.estado = False
            categoria.save(using=db, update_fields=['estado'])

    for categoria_nombre, archivo in FOTOS_SUBIDAS:
        imagen = obtener_imagen(
            ImagenGaleria,
            db,
            archivo,
            categorias[categoria_nombre].pk,
        )
        imagen.categoria_id = categorias[categoria_nombre].pk
        imagen.titulo = ''
        imagen.seccion = 'galeria'
        imagen.estado = True
        imagen.save(using=db, update_fields=['categoria', 'titulo', 'seccion', 'estado'])

    for categoria_nombre, archivo in FOTOS:
        imagen = obtener_imagen(
            ImagenGaleria,
            db,
            archivo,
            categorias[categoria_nombre].pk,
        )
        imagen.categoria_id = categorias[categoria_nombre].pk
        imagen.titulo = ''
        imagen.seccion = 'galeria'
        imagen.estado = True
        imagen.save(using=db, update_fields=['categoria', 'titulo', 'seccion', 'estado'])


class Migration(migrations.Migration):
    dependencies = [
        ('caribeconfort', '0044_reserva_habitacion'),
    ]

    operations = [
        migrations.RunPython(actualizar_catalogo, migrations.RunPython.noop),
    ]
