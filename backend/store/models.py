from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.utils import timezone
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
    # Up to three levels: a category, the headings in its menu, and the links under each heading
    parent = models.ForeignKey('self', on_delete=models.PROTECT, null=True, blank=True, related_name='subcategories')
    image = models.FileField(upload_to='category', default='category.jpg', null=True, blank=True)
    active = models.BooleanField(default=True)
    slug = models.SlugField(unique=True, max_length=500, blank=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['title']

    def __str__(self):
        return self.title

    def depth(self):
        return 1 + (self.parent.depth() if self.parent else 0)

    def clean(self):
        above, seen = self.parent, {self.pk}
        while above:
            if above.pk in seen:
                raise ValidationError({'parent': 'A category cannot be inside itself.'})
            seen.add(above.pk)
            above = above.parent
        levels = (self.parent.depth() if self.parent else 0) + self.height()
        if levels > 3:
            raise ValidationError({'parent': 'Categories go three levels deep at most.'})

    def height(self):
        return 1 + max((child.height() for child in self.subcategories.all()), default=0) if self.pk else 1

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
    # Average of approved reviews, kept current by the signal below
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal('0.00'), editable=False)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    pid = ShortUUIDField(unique=True, length=10, max_length=20, alphabet='abcdefg12345')
    slug = models.SlugField(unique=True, max_length=500, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return self.title

    @classmethod
    def on_sale(cls):
        """What the public may see and buy: published, by an approved shop."""
        return cls.objects.filter(status=cls.Status.PUBLISHED, vendor__active=True)

    def update_rating(self):
        average = Review.objects.filter(product=self, active=True).aggregate(value=models.Avg('rating'))['value']
        self.rating = round(Decimal(average or 0), 2)
        # update() writes only the rating, so a stale copy cannot overwrite other fields
        Product.objects.filter(pk=self.pk).update(rating=self.rating)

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


class Tax(models.Model):
    country = models.CharField(max_length=100, unique=True)
    rate = models.PositiveIntegerField(default=5, validators=[MaxValueValidator(100)],
                                       help_text='Percent, for example 16')
    active = models.BooleanField(default=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Taxes'
        ordering = ['country']

    def __str__(self):
        return self.country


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

    class Meta:
        ordering = ['date']
        constraints = [models.UniqueConstraint(fields=['cart_id', 'product'], name='one_line_per_product')]

    def __str__(self):
        return f'{self.cart_id} - {self.product.title}'


class CartOrder(Amounts):
    class PaymentStatus(models.TextChoices):
        PAID = 'paid', 'Paid'
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        CANCELLED = 'cancelled', 'Cancelled'
        REFUNDED = 'refunded', 'Refunded'

    class Method(models.TextChoices):
        STRIPE = 'stripe', 'Card (Stripe)'
        MPESA = 'mpesa', 'M-Pesa'

    class OrderStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        FULFILLED = 'fulfilled', 'Fulfilled'
        CANCELLED = 'cancelled', 'Cancelled'

    vendor = models.ManyToManyField(Vendor, blank=True)
    buyer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    payment_status = models.CharField(max_length=100, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    order_status = models.CharField(max_length=100, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    cart_id = models.CharField(max_length=1000, blank=True, db_index=True, editable=False)
    stripe_session_id = models.CharField(max_length=1000, blank=True, editable=False)
    mpesa_request_id = models.CharField(max_length=100, blank=True, editable=False)
    payment_method = models.CharField(max_length=10, choices=Method.choices, blank=True, editable=False)
    initial_total = money_field()  # before coupons
    saved = money_field()
    full_name = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    mobile = models.CharField(max_length=100, null=True, blank=True)
    address = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    # Long and random: knowing it is what lets a guest open their order
    oid = ShortUUIDField(unique=True, length=22, max_length=22, editable=False)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'Order {self.oid}'


class CartOrderItem(Amounts):
    class Delivery(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SHIPPED = 'shipped', 'Shipped'
        DELIVERED = 'delivered', 'Delivered'

    delivery_status = models.CharField(max_length=20, choices=Delivery.choices, default=Delivery.PENDING)
    courier = models.CharField(max_length=100, blank=True)
    tracking_number = models.CharField(max_length=100, blank=True)
    payout = models.ForeignKey('vendor.Payout', on_delete=models.PROTECT, null=True, blank=True, editable=False,
                               related_name='lines')
    # Set once money already paid out for a refunded line has been taken back from a later payout
    recovered_in = models.ForeignKey('vendor.Payout', on_delete=models.PROTECT, null=True, blank=True, editable=False,
                                     related_name='recovered_lines')
    order = models.ForeignKey(CartOrder, on_delete=models.CASCADE, related_name='items')
    # Protected: sales records must outlive attempts to delete what was sold
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT)
    qty = models.PositiveIntegerField(default=0)
    color = models.CharField(max_length=100, null=True, blank=True)
    size = models.CharField(max_length=100, null=True, blank=True)
    coupon = models.ManyToManyField('store.Coupon', blank=True)
    price = money_field()
    initial_total = money_field()
    saved = money_field()
    oid = short_id()
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'{self.product} ({self.oid})'


class ProductFaq(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='faqs')
    email = models.EmailField(null=True, blank=True)
    question = models.CharField(max_length=1000)
    answer = models.TextField(null=True, blank=True)
    active = models.BooleanField(default=False)  # shown once approved
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Product FAQ'
        ordering = ['-date']

    def __str__(self):
        return self.question


class Review(models.Model):
    RATINGS = [(n, f'{n} star{"s" if n > 1 else ""}') for n in range(1, 6)]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    review = models.TextField()
    reply = models.TextField(null=True, blank=True)
    rating = models.IntegerField(choices=RATINGS, validators=[MinValueValidator(1), MaxValueValidator(5)])
    active = models.BooleanField(default=False)  # counted once approved
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Reviews and ratings'
        ordering = ['-date']

    def __str__(self):
        return f'{self.product}: {self.rating}'

    @property
    def profile(self):
        return getattr(self.user, 'profile', None)


@receiver([post_save, post_delete], sender=Review)
def update_product_rating(sender, instance, raw=False, **kwargs):
    if not raw:
        instance.product.update_rating()


class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        constraints = [models.UniqueConstraint(fields=['user', 'product'], name='one_wish_per_product')]

    def __str__(self):
        return str(self.product)


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, null=True, blank=True)
    order = models.ForeignKey(CartOrder, on_delete=models.SET_NULL, null=True, blank=True)
    order_item = models.ForeignKey(CartOrderItem, on_delete=models.SET_NULL, null=True, blank=True)
    seen = models.BooleanField(default=False)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return str(self.order) if self.order else 'Notification'


class Coupon(models.Model):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    used_by = models.ManyToManyField(User, blank=True)
    code = models.CharField(max_length=1000)
    discount = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(100)],
                                           help_text='Percent off')
    expires = models.DateField('Last day', null=True, blank=True, help_text='Empty: no end date')
    max_uses = models.PositiveIntegerField('Use limit', null=True, blank=True, validators=[MinValueValidator(1)],
                                           help_text='Paid orders in total. Each buyer may use it once')
    active = models.BooleanField(default=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        constraints = [models.UniqueConstraint(fields=['vendor', 'code'], name='one_code_per_vendor')]

    def __str__(self):
        return self.code


class RefundRequest(models.Model):
    """A request to cancel and refund a paid order. Staff decide in the admin."""

    class Status(models.TextChoices):
        REQUESTED = 'requested', 'Requested'
        REFUNDED = 'refunded', 'Refunded'
        REJECTED = 'rejected', 'Rejected'

    order = models.ForeignKey(CartOrder, on_delete=models.PROTECT, related_name='refunds')
    reason = models.TextField(max_length=1000)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED, editable=False)
    reference = models.CharField(max_length=100, blank=True,
                                 help_text='For money returned by hand: the M-Pesa or bank reference')
    response = models.TextField(max_length=1000, blank=True, help_text='Sent to the buyer')
    date = models.DateTimeField(auto_now_add=True)
    decided = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ['-date']
        constraints = [models.UniqueConstraint(fields=['order'], condition=models.Q(status='requested'),
                                               name='one_open_refund_per_order')]

    def __str__(self):
        return f'Refund for {self.order}'


class FlashSale(models.Model):
    """A real, timed price cut: prices drop while it runs and return when it ends."""

    title = models.CharField(max_length=100, default='Flash sale')
    percent = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(90)],
                                          help_text='Percent off the product price. Agree it with the shops first.')
    starts = models.DateTimeField()
    ends = models.DateTimeField()
    active = models.BooleanField(default=True)
    products = models.ManyToManyField(Product, blank=True, related_name='flash_sales')

    class Meta:
        ordering = ['ends']

    def __str__(self):
        return f'{self.title} ({self.percent}% off)'

    def clean(self):
        if self.starts and self.ends and self.ends <= self.starts:
            raise ValidationError({'ends': 'The sale must end after it starts.'})

    @classmethod
    def running(cls):
        now = timezone.now()
        return cls.objects.filter(active=True, starts__lte=now, ends__gt=now)
