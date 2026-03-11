from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Rating(models.Model):
    customer_id = models.IntegerField()
    book_id = models.IntegerField()
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'rating'
        unique_together = ['customer_id', 'book_id']

    def __str__(self):
        return f"Rating: customer={self.customer_id} book={self.book_id} stars={self.rating}"
