"""Publish the current local home-gallery images on databases upgraded later."""

from django.db import migrations


IMAGENES_GALERIA = (
    ('G1', 'uploads/galeria/ffeb0344edab4d10950cb76e46226d2b.jpg', 1),
    ('G2', 'uploads/galeria/3769f486adb64b32ae17addca2f2be6e.webp', 2),
    ('G3', 'uploads/galeria/3317d8d5ebf144a1a07aa9696a881cae.webp', 3),
    ('G4', 'uploads/galeria/71baa39b9b914a63be672cc54fe1f40a.jpg', 4),
)


def publicar_galeria(apps, schema_editor):
    CategoriaGaleria = apps.get_model('caribeconfort', 'CategoriaGaleria')
    ImagenGaleria = apps.get_model('caribeconfort', 'ImagenGaleria')
    db = schema_editor.connection.alias

    categoria = CategoriaGaleria.objects.using(db).filter(
        nombre='Galer\u00eda',
    ).order_by('id').first()
    if categoria is None:
        categoria = CategoriaGaleria.objects.using(db).create(
            nombre='Galer\u00eda',
            icono='imagen',
            orden=4,
            estado=True,
        )
    categoria.estado = True
    categoria.save(using=db, update_fields=['estado'])

    for titulo, ruta, orden in IMAGENES_GALERIA:
        imagen = ImagenGaleria.objects.using(db).filter(
            imagen=ruta,
        ).order_by('id').first()
        if imagen is None:
            imagen = ImagenGaleria(
                categoria_id=categoria.pk,
                imagen=ruta,
            )
        imagen.categoria_id = categoria.pk
        imagen.titulo = titulo
        imagen.seccion = 'galeria'
        imagen.estado = True
        # The record may have just been constructed above and have no primary
        # key yet; a full save handles both inserts and updates safely.
        imagen.save(using=db)


class Migration(migrations.Migration):
    dependencies = [
        ('caribeconfort', '0042_seed_catalogo_planes'),
    ]

    operations = [
        migrations.RunPython(publicar_galeria, migrations.RunPython.noop),
    ]
