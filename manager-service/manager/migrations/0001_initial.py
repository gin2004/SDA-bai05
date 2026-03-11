from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='Manager',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('password', models.CharField(max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False)),
                ('username', models.CharField(max_length=150, unique=True)),
                ('email', models.EmailField(max_length=254, unique=True)),
                ('full_name', models.CharField(max_length=200)),
                ('phone', models.CharField(blank=True, max_length=20)),
                ('level', models.CharField(
                    choices=[
                        ('manager', 'Manager'),
                        ('senior_manager', 'Senior Manager'),
                        ('director', 'Director'),
                    ],
                    default='manager',
                    max_length=50,
                )),
                ('is_active', models.BooleanField(default=True)),
                ('is_staff', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('groups', models.ManyToManyField(
                    blank=True,
                    related_name='manager_set',
                    related_query_name='manager',
                    to='auth.group',
                )),
                ('user_permissions', models.ManyToManyField(
                    blank=True,
                    related_name='manager_set',
                    related_query_name='manager',
                    to='auth.permission',
                )),
            ],
            options={
                'db_table': 'manager',
            },
        ),
    ]
