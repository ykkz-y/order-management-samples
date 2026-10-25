from django.db import migrations


class Migration(migrations.Migration):
    """受注番号の採番用シーケンス（モデルでは表現できないため SQL で作成する）"""

    dependencies = [
        ('sales', '0001_initial'),
    ]

    operations = [
        migrations.RunSQL(
            sql='CREATE SEQUENCE seq_order_no START WITH 1 INCREMENT BY 1',
            reverse_sql='DROP SEQUENCE seq_order_no',
        ),
    ]
