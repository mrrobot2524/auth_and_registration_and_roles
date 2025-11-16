from rest_framework import serializers
from django.contrib.auth import authenticate
from django.utils.html import strip_tags
from django.core.validators import RegexValidator
from .models import AccessRule
from django.contrib.auth import get_user_model

User = get_user_model()


# REGISTER SERIALIZER
class RegisterSerializer(serializers.ModelSerializer):
    password1 = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True, min_length=6)

    marketing_consent1 = serializers.BooleanField(required=False)
    marketing_consent2 = serializers.BooleanField(required=False)

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
            "marketing_consent1",
            "marketing_consent2",
        )

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email has already been taken!")
        return value

    def validate(self, data):
        # Password check
        if data.get("password1") != data.get("password2"):
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return data

    def create(self, validated_data):
        password = validated_data.pop("password1")
        validated_data.pop("password2")

        marketing_consent1 = validated_data.pop("marketing_consent1", False)
        marketing_consent2 = validated_data.pop("marketing_consent2", False)

        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        user.marketing_consent1 = marketing_consent1
        user.marketing_consent2 = marketing_consent2
        user.save()

        return user



# LOGIN SERIALIZER
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        user = authenticate(username=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account is inactive.")

        data["user"] = user
        return data



# UPDATE PROFILE SERIALIZER
class UserUpdateSerializer(serializers.ModelSerializer):

    phone_number = serializers.CharField(
        required=False,
        validators=[RegexValidator(r"^\+?1?\d{9,15}$", "Enter a valid phone number.")],
    )

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "email",
            "first_address",
            "second_address",
            "city",
            "country",
            "province",
            "postal_code",
            "phone_number",
        )

    def validate_email(self, value):
        user_id = self.instance.id  # current user
        if User.objects.filter(email=value).exclude(id=user_id).exists():
            raise serializers.ValidationError("This email is already in use.")
        return value

    def validate(self, data):
        # Clean HTML tags from text fields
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
            if field in data and data[field]:
                data[field] = strip_tags(data[field])

        return data

# DELETE OR DEACTIVATE PROFILE SERIALIZER
class DeleteUserSerializer(serializers.Serializer):
    confirm = serializers.BooleanField(required=True, help_text="Подтвердите деактивацию аккаунта")
    
# GIVE ACCESS PROFILE SERIALIZER
class AccessRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessRule
        fields = '__all__'
