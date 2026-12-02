from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from shortuuid.django_fields import ShortUUIDField

from backend.slugs import unique_slug
from userauths.models import User
from vendor.models import Vendor


def money_field(**kwargs):
    return models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'),
                               validators=[MinValueValidator(Decimal('0.00'))], **kwargs)


def short_id():
    return ShortUUIDField(unique=True, length=10, max_length=20, alphabet='abcdefg12345', editable=False)


class Amounts(models.Model):
    """The money breakdown shared by carts, orders and order lines."""

    subtotal = money_field()
    shipping_amount = money_field()
    tax_fee = money_field()
    service_fee = money_field()
    total = money_field()

    class Meta:
        abstract = True


class Category(models.Model):
    title = models.CharField(max_length=100)
    image = models.FileField(upload_to='category', default='category.jpg', null=True, blank=True)
    active = models.BooleanField(default=True)
    slug = models.SlugField(unique=True, max_length=500, blank=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        super().save(*args, **kwargs)


class Product(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        DISABLED = 'disabled', 'Disabled'
        IN_REVIEW = 'in_review', 'In review'
        PUBLISHED = 'published', 'Published'

    title = models.CharField(max_length=100)
    image = models.FileField(upload_to='products', default='product.jpg', null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    price = money_field()
    old_price = money_field()
    shipping_amount = money_field()
    stock_qty = models.PositiveIntegerField(default=1)
    in_stock = models.BooleanField(default=True, editable=False)
    status = models.CharField(max_length=100, choices=Status.choices, default=Status.PUBLISHED)
    featured = models.BooleanField(default=False)
    views = models.PositiveIntegerField(default=0)
    rating = models.PositiveIntegerField(default=0)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    pid = ShortUUIDField(unique=True, length=10, max_length=20, alphabet='abcdefg12345')
    slug = models.SlugField(unique=True, max_length=500, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        self.in_stock = self.stock_qty > 0
        super().save(*args, **kwargs)


class Gallery(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='gallery')
    image = models.FileField(upload_to='products', default='product.jpg')
    active = models.BooleanField(default=True)
    date = models.DateTimeField(auto_now_add=True)
    gid = ShortUUIDField(unique=True, length=10, max_length=20, alphabet='abcdefg12345', editable=False)

    class Meta:
        verbose_name_plural = 'Product images'

    def __str__(self):
        return f'{self.product} image {self.gid}'


class Specification(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='specifications')
    title = models.CharField(max_length=1000)
    content = models.CharField(max_length=1000)

    def __str__(self):
        return self.title


class Size(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sizes')
    name = models.CharField(max_length=100)
    price = money_field()

    def __str__(self):
        return self.name


class Color(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='colors')
    name = models.CharField(max_length=100)
    color_code = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Cart(Amounts):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # empty for guests
    qty = models.PositiveIntegerField(default=0)
    price = money_field()
    country = models.CharField(max_length=100, null=True, blank=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    color = models.CharField(max_length=100, null=True, blank=True)
    cart_id = models.CharField(max_length=1000, db_index=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.cart_id} - {self.product.title}'


class CartOrder(Amounts):
    class PaymentStatus(models.TextChoices):
        PAID = 'paid', 'Paid'
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        CANCELLED = 'cancelled', 'Cancelled'

    class OrderStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        FULFILLED = 'fulfilled', 'Fulfilled'
        CANCELLED = 'cancelled', 'Cancelled'

    vendor = models.ManyToManyField(Vendor, blank=True)
    buyer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    payment_status = models.CharField(max_length=100, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    order_status = models.CharField(max_length=100, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    initial_total = money_field()  # before coupons
    saved = money_field()
    full_name = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    mobile = models.CharField(max_length=100, null=True, blank=True)
    address = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    oid = short_id()
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'Order {self.oid}'


class CartOrderItem(Amounts):
    order = models.ForeignKey(CartOrder, on_delete=models.CASCADE, related_name='items')
    # Protected: sales records must outlive attempts to delete what was sold
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT)
    qty = models.PositiveIntegerField(default=0)
    color = models.CharField(max_length=100, null=True, blank=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    price = money_field()
    initial_total = money_field()
    saved = money_field()
    oid = short_id()
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'{self.product} ({self.oid})'
