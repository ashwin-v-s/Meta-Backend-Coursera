from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Category(models.Model):
    slug = models.SlugField(unique=True, max_length=100)
    title = models.CharField(max_length=255, db_index=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['title']

    def __str__(self):
        return self.title


class MenuItem(models.Model):
    title = models.CharField(max_length=255, db_index=True)
    price = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        db_index=True,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    featured = models.BooleanField(default=False, db_index=True)
    category = models.ForeignKey(
        Category, 
        on_delete=models.PROTECT, 
        related_name='menu_items'
    )

    class Meta:
        ordering = ['id']
        indexes = [
            models.Index(fields=['category', 'featured']),
        ]

    def __str__(self):
        return self.title


class Cart(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='cart_items'
    )
    menuitem = models.ForeignKey(
        MenuItem, 
        on_delete=models.CASCADE,
        related_name='cart_items'
    )
    quantity = models.SmallIntegerField(
        validators=[MinValueValidator(1)]
    )
    unit_price = models.DecimalField(max_digits=6, decimal_places=2)
    price = models.DecimalField(max_digits=6, decimal_places=2)

    class Meta:
        unique_together = ('user', 'menuitem')
        ordering = ['id']

    def __str__(self):
        return f"{self.user.username} - {self.menuitem.title} x{self.quantity}"


class Order(models.Model):
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='orders'
    )
    delivery_crew = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='delivery_orders',
        null=True,
        blank=True
    )
    status = models.BooleanField(default=False, db_index=True)
    total = models.DecimalField(
        max_digits=8, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    date = models.DateField(db_index=True)

    class Meta:
        ordering = ['-date', '-id']

    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, 
        on_delete=models.CASCADE,
        related_name='order_items'
    )
    menuitem = models.ForeignKey(
        MenuItem, 
        on_delete=models.CASCADE
    )
    quantity = models.SmallIntegerField(
        validators=[MinValueValidator(1)]
    )
    unit_price = models.DecimalField(max_digits=6, decimal_places=2)
    price = models.DecimalField(max_digits=6, decimal_places=2)

    class Meta:
        ordering = ['id']
        unique_together = ('order', 'menuitem')

    def __str__(self):
        return f"Order #{self.order.id} - {self.menuitem.title}"
