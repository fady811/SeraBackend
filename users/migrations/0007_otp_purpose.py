from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0006_otp'),
    ]

    operations = [
        migrations.AddField(
            model_name='otp',
            name='purpose',
            field=models.CharField(
                choices=[
                    ('email_verify', 'Email verification'),
                    ('password_reset', 'Password reset'),
                ],
                default='email_verify',
                max_length=20,
            ),
        ),
    ]
