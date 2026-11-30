"""Seed the five starter plans without relying on database-specific IDs."""

import unicodedata

from django.db import migrations


PLANES_INICIALES = (
    {
        'nombre': 'Escapada Caribe',
        'descripcion': 'Una pausa junto al mar en una habitaci\u00f3n c\u00f3moda para compartir.',
        'tipo': 'Est\u00e1ndar',
        'dias': 2,
        'adultos': 2,
        'ninos': 0,
        'imagen': 'plan1.jpg',
        'orden': 1,
        'caracteristicas': ('2 noches de alojamiento', 'Ideal para dos hu\u00e9spedes'),
    },
    {
        'nombre': 'Romance frente al mar',
        'descripcion': 'Disfruta la costa de Riohacha y despierta cerca del Caribe.',
        'tipo': 'Vista al Mar',
        'dias': 2,
        'adultos': 2,
        'ninos': 0,
        'imagen': 'plan3.jpg',
        'orden': 2,
        'caracteristicas': ('2 noches en habitaci\u00f3n Vista al Mar', 'Ideal para parejas'),
    },
    {
        'nombre': 'Suite familiar Caribe',
        'descripcion': 'M\u00e1s espacio para compartir una estad\u00eda en familia.',
        'tipo': 'Suite Presidencial',
        'dias': 2,
        'adultos': 2,
        'ninos': 2,
        'imagen': 'plan2.jpg',
        'orden': 3,
        'caracteristicas': ('2 noches en Suite Presidencial', 'Para hasta cuatro hu\u00e9spedes'),
    },
    {
        'nombre': 'Descanso junto al mar',
        'descripcion': 'Tres noches para descansar y disfrutar Riohacha a tu ritmo.',
        'tipo': 'Vista al Mar',
        'dias': 3,
        'adultos': 2,
        'ninos': 0,
        'imagen': 'planes.jpg',
        'orden': 4,
        'caracteristicas': ('3 noches en habitaci\u00f3n Vista al Mar', 'Ideal para dos hu\u00e9spedes'),
    },
    {
        'nombre': 'Experiencia Suite Presidencial',
        'descripcion': 'Una estad\u00eda amplia y c\u00f3moda para disfrutar en grupo.',
        'tipo': 'Suite Presidencial',
        'dias': 3,
        'adultos': 4,
        'ninos': 0,
        'imagen': 'plan1.jpg',
        'orden': 5,
        'caracteristicas': ('3 noches en Suite Presidencial', 'Para hasta cuatro hu\u00e9spedes'),
    },
)


def _normalizar(texto):
    texto = str(texto or '').strip().casefold()
    texto = ''.join(
        caracter
        for caracter in unicodedata.normalize('NFKD', texto)
        if not unicodedata.combining(caracter)
    )
    return ''.join(caracter for caracter in texto if caracter.isalnum())


def cargar_planes(apps, schema_editor):
    Planes = apps.get_model('caribeconfort', 'Planes')
    TipoHabitacion = apps.get_model('caribeconfort', 'TipoHabitacion')
    CaracteristicaPlan = apps.get_model('caribeconfort', 'CaracteristicaPlan')
    db = schema_editor.connection.alias

    tipos = list(TipoHabitacion.objects.using(db).all().order_by('id'))
    for datos in PLANES_INICIALES:
        tipo = next(
            (registro for registro in tipos if _normalizar(registro.nombre) == _normalizar(datos['tipo'])),
            None,
        )
        if tipo is None:
            raise RuntimeError(
                'No se pueden cargar los planes iniciales: falta el tipo de habitación '
                f"'{datos['tipo']}' en esta base de datos."
            )

        plan, _ = Planes.objects.using(db).get_or_create(
            nombre=datos['nombre'],
            defaults={'precio': 0},
        )
        plan.descripcion = datos['descripcion']
        plan.precio = 0
        plan.imagen = datos['imagen']
        plan.estado = True
        plan.orden = datos['orden']
        plan.disponibles = 10
        plan.tipo_habitacion_id = tipo.pk
        plan.cantidad_habitaciones_incluidas = 1
        plan.servicios_cantidades = {}
        plan.modo_precio = 'habitacion'
        plan.duracion_dias = datos['dias']
        plan.max_adultos = datos['adultos']
        plan.max_ninos = datos['ninos']
        plan.save(using=db)

        CaracteristicaPlan.objects.using(db).filter(plan_id=plan.pk).delete()
        CaracteristicaPlan.objects.using(db).bulk_create([
            CaracteristicaPlan(
                plan_id=plan.pk,
                icono='estrella',
                texto=texto,
                orden=orden,
            )
            for orden, texto in enumerate(datos['caracteristicas'])
        ])


class Migration(migrations.Migration):
    dependencies = [
        ('caribeconfort', '0041_planes_cantidad_habitaciones_incluidas_and_more'),
    ]

    operations = [
        migrations.RunPython(cargar_planes, migrations.RunPython.noop),
    ]
