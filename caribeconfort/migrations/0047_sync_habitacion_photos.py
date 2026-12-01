"""Publish the locally assigned room photos in every environment."""

from django.db import migrations


FOTOS_POR_HABITACION = (
    ('101', 'uploads/habitaciones/1839830a332146daa584d22618adba92.webp'),
    ('102', 'uploads/habitaciones/09db22865aac43a2a6ef14caed38ce18.webp'),
    ('103', 'uploads/habitaciones/e43ca050612b487e9a0d5d199c7e8761.webp'),
    ('104', 'uploads/habitaciones/ba0546d6bf624523aa0c75aa0759905d.webp'),
    ('105', 'uploads/habitaciones/6bc9edb2205c4a6ca6b4157c0fc3b13b.webp'),
    ('201', 'uploads/habitaciones/51bf1b7524324e46aea3df4eb367e111.webp'),
    ('202', 'uploads/habitaciones/fcaa33b8bf5d4d8a907e427512570697.webp'),
    ('203', 'uploads/habitaciones/80dc4dcdeac74730a1ef670b46b47abc.webp'),
    ('204', 'uploads/habitaciones/5f1981deb54b4f1d875d7a9f6c23cc48.webp'),
    ('205', 'uploads/habitaciones/79bb05ad274d460294d41703d8a0b45d.webp'),
    ('301', 'uploads/habitaciones/53e4768e5bce458d948ea94ff9091303.webp'),
    ('302', 'uploads/habitaciones/f045d416dc9e48cc93c1705f1533c123.webp'),
    ('303', 'uploads/habitaciones/ef1f977598ac4c86a104b917571c6991.webp'),
    ('304', 'uploads/habitaciones/31cc2669b4c741cbb86705e1f27906bc.webp'),
    ('305', 'uploads/habitaciones/155d39c8aca14cdea0f1ad66d3c10261.webp'),
)


def publicar_fotos(apps, schema_editor):
    Habitaciones = apps.get_model('caribeconfort', 'Habitaciones')
    db = schema_editor.connection.alias
    for numero, ruta in FOTOS_POR_HABITACION:
        Habitaciones.objects.using(db).filter(numero=numero).update(imagen=ruta)


class Migration(migrations.Migration):
    dependencies = [
        ('caribeconfort', '0046_sync_catalogo_servicios'),
    ]

    operations = [
        migrations.RunPython(publicar_fotos, migrations.RunPython.noop),
    ]
