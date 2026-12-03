from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from shortuuid.django_fields import ShortUUIDField


class User(AbstractUser):
    username = models.CharField(unique=True, max_length=100)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=100, null=True, blank=True)
    phone = models.CharField(max_length=100, null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        email_name = self.email.split('@')[0]
        if not self.full_name:
            self.full_name = email_name
        if not self.username:
            # Two addresses can share the part before "@", and usernames are unique
            username, n = email_name[:90], 1
            while User.objects.filter(username=username).exists():
                n += 1
                username = f'{email_name[:90]}{n}'
            self.username = username
        super().save(*args, **kwargs)


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.FileField(upload_to='image', default='default/default-user.jpg', null=True, blank=True)
    full_name = models.CharField(max_length=100, null=True, blank=True)
    about = models.TextField(null=True, blank=True)
    gender = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    address = models.CharField(max_length=100, null=True, blank=True)
    date = models.DateTimeField(auto_now_add=True)
    pid = ShortUUIDField(unique=True, length=10, max_length=20)

    def __str__(self):
        return str(self.full_name or self.user.full_name)

    def save(self, *args, **kwargs):
        if not self.full_name:
            self.full_name = self.user.full_name
        super().save(*args, **kwargs)


class SecondFactor(models.Model):
    """The key a staff member's authenticator app shares with us."""

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    secret = models.CharField(max_length=32)
    last_step = models.BigIntegerField(default=0)  # a code works once


@receiver(post_save, sender=User)
def create_or_save_user_profile(sender, instance, created, raw=False, **kwargs):
    if raw:  # fixtures bring their own profiles
        return
    # get_or_create also repairs a user that somehow has no profile
    profile, new = Profile.objects.get_or_create(user=instance)
    if not new:
        profile.save()
