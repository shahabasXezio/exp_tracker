from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('myapp', '0001_initial')]

    operations = [
        migrations.AddField(
            model_name='expense',
            name='last_action',
            field=models.CharField(
                choices=[('added', 'Added'), ('edited', 'Edited'), ('deleted', 'Deleted')],
                default='added',
                max_length=8,
            ),
        ),
    ]
