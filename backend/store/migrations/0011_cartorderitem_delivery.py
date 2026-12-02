from django.db import migrations, models


def delivered_orders(apps, schema_editor):
    apps.get_model('store', 'CartOrderItem').objects.filter(order__order_status='fulfilled').update(
        delivery_status='delivered')


class Migration(migrations.Migration):
    dependencies = [('store', '0010_cartorder_mpesa_request_id')]

    operations = [
        migrations.AddField(
            model_name='cartorderitem', name='delivery_status',
            field=models.CharField(choices=[('pending', 'Pending'), ('shipped', 'Shipped'), ('delivered', 'Delivered')],
                                   default='pending', max_length=20)),
        migrations.AddField(model_name='cartorderitem', name='courier',
                            field=models.CharField(blank=True, max_length=100)),
        migrations.AddField(model_name='cartorderitem', name='tracking_number',
                            field=models.CharField(blank=True, max_length=100)),
        migrations.RunPython(delivered_orders, migrations.RunPython.noop),
    ]
