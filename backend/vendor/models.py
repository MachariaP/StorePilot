from django.db import models
from shortuuid.django_fields import ShortUUIDField

from backend.slugs import unique_slug
from userauths.models import User


class Vendor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.FileField(upload_to='vendor', default='vendor.jpg', null=True, blank=True)
    name = models.CharField(max_length=100, help_text='Shop name')
    description = models.TextField(null=True, blank=True)
    mobile = models.CharField(max_length=100, null=True, blank=True, help_text='Shop mobile number')
    active = models.BooleanField(default=False)
    date = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(unique=True, max_length=500, blank=True)
    # The platform's own name for the shop. It stays the same whatever the shop renames itself to
    code = ShortUUIDField('Shop ID', length=6, max_length=9, prefix='SP-', unique=True, editable=False,
                          alphabet='23456789ABCDEFGHJKLMNPQRSTUVWXYZ')
    # Proved by text message at registration. Only staff can change it
    verified_phone = models.CharField(max_length=12, unique=True, null=True, blank=True)

    class Meta:
        verbose_name_plural = 'Vendors'
        ordering = ['-date']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)


class PhoneCode(models.Model):
    """The latest code sent to a number, and how often it has been asked for."""

    phone = models.CharField(max_length=12, unique=True)
    code = models.CharField(max_length=128)  # hashed
    sent = models.DateTimeField()
    window_start = models.DateTimeField(null=True)
    sends = models.PositiveSmallIntegerField(default=0)
    tries = models.PositiveSmallIntegerField(default=0)


class Payout(models.Model):
    """Money owed to a shop for delivered sales. Staff send it, then record the reference."""

    class Status(models.TextChoices):
        DUE = 'due', 'To be sent'
        PAID = 'paid', 'Sent'

    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT, related_name='payouts')
    amount = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DUE, editable=False)
    reference = models.CharField(max_length=100, blank=True, help_text='M-Pesa or bank reference of the transfer')
    date = models.DateTimeField(auto_now_add=True)
    paid_date = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'{self.vendor}: KSh {self.amount}'
