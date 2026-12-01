"""Merge duplicate Estándar room types into the most-used record."""

import unicodedata

from django.db import migrations


def normalizar_nombre(valor):
    # Some existing rows contain U+FFFD where the accented "á" was lost.
    valor = str(valor or '').casefold().replace('\ufffd', 'a')
    return ''.join(
        caracter
        for caracter in unicodedata.normalize('NFKD', valor)
        if not unicodedata.combining(caracter) and caracter.isalnum()
    )


def consolidar_estandar(apps, schema_editor):
    TipoHabitacion = apps.get_model('caribeconfort', 'TipoHabitacion')
    Habitaciones = apps.get_model('caribeconfort', 'Habitaciones')
    Planes = apps.get_model('caribeconfort', 'Planes')
    db = schema_editor.connection.alias

    duplicados = [
        tipo for tipo in TipoHabitacion.objects.using(db).all().order_by('id')
        if normalizar_nombre(tipo.nombre) == 'estandar'
    ]
    if len(duplicados) < 2:
        return

    conteos = {}
    for tipo in duplicados:
        habitaciones = Habitaciones.objects.using(db).filter(
            tipohabitacion_id=tipo.pk,
        ).count()
        planes = Planes.objects.using(db).filter(
            tipo_habitacion_id=tipo.pk,
        ).count()
        conteos[tipo.pk] = (habitaciones, planes)

    # Retain the record with the most links; break ties by room count and then
    # by the lower primary key for deterministic results.
    conservar = min(
        duplicados,
        key=lambda tipo: (
            -sum(conteos[tipo.pk]),
            -conteos[tipo.pk][0],
            -conteos[tipo.pk][1],
            tipo.pk,
        ),
    )

    for tipo in duplicados:
        if tipo.pk == conservar.pk:
            continue
        Habitaciones.objects.using(db).filter(
            tipohabitacion_id=tipo.pk,
        ).update(tipohabitacion_id=conservar.pk)
        Planes.objects.using(db).filter(
            tipo_habitacion_id=tipo.pk,
        ).update(tipo_habitacion_id=conservar.pk)
        tipo.delete(using=db)


class Migration(migrations.Migration):
    dependencies = [
        ('caribeconfort', '0047_sync_habitacion_photos'),
    ]

    operations = [
        migrations.RunPython(consolidar_estandar, migrations.RunPython.noop),
    ]
