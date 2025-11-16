from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.html import strip_tags
from django.conf import settings


# from django.contrib.auth import get_user_model
# User = get_user_model()


class CustomUserManager(BaseUserManager):

    def create_user(self, email: str, first_name: str, last_name: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("The email field must be set")

        email = self.normalize_email(email)
        user = self.model(
            email=email,
            first_name=first_name,
            last_name=last_name,
            **extra_fields
        )

        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, first_name: str, last_name: str, password: str | None = None, **extra_fields):

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, first_name, last_name, password, **extra_fields)


class CustomUser(AbstractUser):
    username = None  # полностью отключаем стандартный username

    email = models.EmailField(unique=True, max_length=150)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    first_address = models.CharField(max_length=200, blank=True, null=True)
    second_address = models.CharField(max_length=200, blank=True, null=True)
    city = models.CharField(max_length=150, blank=True, null=True)
    country = models.CharField(max_length=150, blank=True, null=True)
    province = models.CharField(max_length=150, blank=True, null=True)
    postal_code = models.CharField(max_length=50, blank=True, null=True)
    phone_number = models.CharField(max_length=50, blank=True, null=True)

    marketing_consent1 = models.BooleanField(default=False)
    marketing_consent2 = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    def __str__(self):
        return self.email

    def clean(self):
        fields_to_clean = [
            "first_address",
            "second_address",
            "city",
            "country",
            "province",
            "postal_code",
            "phone_number",
        ]

        for field in fields_to_clean:
            value = getattr(self, field)
            if value:
                setattr(self, field, strip_tags(value))


class AccessRule(models.Model):
    RESOURCE_CHOICES = [
        ('profile', 'Profile'),
        ('update_profile', 'Update Profile'),
        ('delete_account', 'Delete Account'),
    ]

    resource_name = models.CharField(max_length=100, choices=RESOURCE_CHOICES)
    role = models.CharField(max_length=50, null=True, blank=True, help_text="Role required for access (e.g., is_staff, is_superuser)")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, help_text="Specific user access")

    can_view = models.BooleanField(default=True)
    can_edit = models.BooleanField(default=False)

    class Meta:
        unique_together = ('resource_name', 'role', 'user')

    def __str__(self):
        if self.user:
            return f"{self.user.email} -> {self.resource_name}"
        return f"{self.role} -> {self.resource_name}"
