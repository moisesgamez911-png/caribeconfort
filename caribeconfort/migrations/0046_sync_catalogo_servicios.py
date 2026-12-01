"""Synchronize the public service catalog and its committed image paths."""

from decimal import Decimal

from django.db import migrations


SERVICIOS = (
    {
        'nombre': 'Cerveza Nacional',
        'descripcion': 'Cerveza fría en tu habitación',
        'precio': Decimal('6000.00'),
        'categoria': 'Minibar',
        'imagen': 'uploads/servicios/5ea2e217ef2042a4890a7043ddc83be7.jpg',
        'estado': True,
        'destacado': True,
    },
    {
        'nombre': 'Desayuno a la Habitación',
        'descripcion': 'Desayuno completo servido en tu cuarto',
        'precio': Decimal('25000.00'),
        'categoria': 'Alimentación',
        'imagen': 'uploads/servicios/0163ae68fc124958bca3197c8287765c.jpg',
        'estado': True,
        'destacado': False,
    },
    {
        'nombre': 'Lavandería Express',
        'descripcion': 'Lavado y planchado en 4 horas',
        'precio': Decimal('15000.00'),
        'categoria': 'Lavandería',
        'imagen': 'uploads/servicios/66d4358c9c294389bb7bd5f19202a655.jpg',
        'estado': True,
        'destacado': False,
    },
    {
        'nombre': 'Masaje Relajante',
        'descripcion': 'Masaje de 60 minutos en el spa',
        'precio': Decimal('80000.00'),
        'categoria': 'Recreación',
        'imagen': 'uploads/servicios/9eed6693f86644daa0523252b5dba83c.webp',
        'estado': True,
        'destacado': False,
    },
)


def sincronizar_servicios(apps, schema_editor):
    CategoriaServicio = apps.get_model('caribeconfort', 'CategoriaServicio')
    ServiciosModel = apps.get_model('caribeconfort', 'Servicios')
    db = schema_editor.connection.alias

    categorias = {}
    for datos in SERVICIOS:
        categoria, _ = CategoriaServicio.objects.using(db).get_or_create(
            nombre=datos['categoria'],
        )
        categorias[datos['categoria']] = categoria

    for datos in SERVICIOS:
        servicio = ServiciosModel.objects.using(db).filter(
            nombre=datos['nombre'],
        ).order_by('id').first()
        if servicio is None:
            servicio = ServiciosModel()
        for campo in ('nombre', 'descripcion', 'precio', 'categoria', 'imagen', 'estado', 'destacado'):
            setattr(servicio, campo, datos[campo])
        servicio.categoria_catalogo_id = categorias[datos['categoria']].pk
        servicio.save(using=db)


class Migration(migrations.Migration):
    dependencies = [
        ('caribeconfort', '0045_gallery_categories_and_remove_escapada_caribe'),
    ]

    operations = [
        migrations.RunPython(sincronizar_servicios, migrations.RunPython.noop),
    ]
