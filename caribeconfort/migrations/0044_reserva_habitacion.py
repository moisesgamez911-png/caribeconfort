import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('caribeconfort', '0043_seed_galeria_publica_local'),
    ]

    operations = [
        migrations.CreateModel(
            name='ReservaHabitacion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('habitacion', models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name='asignaciones_reserva',
                    to='caribeconfort.habitaciones',
                )),
                ('reserva', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='habitaciones_asignadas',
                    to='caribeconfort.reservas',
                )),
            ],
        ),
        migrations.AddConstraint(
            model_name='reservahabitacion',
            constraint=models.UniqueConstraint(
                fields=('reserva', 'habitacion'),
                name='uniq_reserva_habitacion_plan',
            ),
        ),
    ]
