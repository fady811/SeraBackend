from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0007_otp_purpose'),
    ]

    operations = [
        migrations.AddField(
            model_name='user',
            name='has_2fa_enabled',
            field=models.BooleanField(default=False),
        ),
        migrations.AlterField(
            model_name='otp',
            name='purpose',
            field=models.CharField(
                choices=[
                    ('email_verify', 'Email verification'),
                    ('password_reset', 'Password reset'),
                    ('two_fa_enable', '2FA enable'),
                    ('two_fa_disable', '2FA disable'),
                    ('two_fa_login', '2FA login'),
                ],
                default='email_verify',
                max_length=20,
            ),
        ),
    ]
