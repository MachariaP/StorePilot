from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from .models import Profile, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'full_name', 'phone']


def user_payload(user):
    vendor = getattr(user, 'vendor', None)

    return {
        'user_id': user.id,
        'id': user.id,
        'email': user.email,
        'username': user.username,
        'full_name': user.full_name,
        'phone': user.phone,
        'vendor_id': vendor.id if vendor else 0,
        'is_staff': user.is_staff,
    }


def small_picture(image):
    if image.size > 2 * 1024 * 1024:
        raise serializers.ValidationError('Choose a picture under 2 MB.')
    return image


class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    image = serializers.ImageField(required=False)

    class Meta:
        model = Profile
        fields = '__all__'
        read_only_fields = ['pid', 'date']

    def validate_image(self, image):
        return small_picture(image)


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    remember_me = serializers.BooleanField(required=False, default=False, write_only=True)

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['full_name'] = user.full_name
        token['email'] = user.email
        token['username'] = user.username
        vendor = getattr(user, 'vendor', None)
        token['vendor_id'] = vendor.id if vendor else 0
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = user_payload(self.user)
        data['remember_me'] = attrs.get('remember_me', False)
        return data


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['full_name', 'email', 'phone', 'password', 'password2']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return attrs

    def create(self, validated_data):
        del validated_data['password2']
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()


def end_sessions(user):
    for token in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=token)


class PasswordChangeSerializer(serializers.Serializer):
    uidb64 = serializers.CharField(write_only=True)
    token = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        try:
            user = User.objects.get(pk=urlsafe_base64_decode(attrs['uidb64']).decode(), is_active=True)
        except (ValueError, TypeError, OverflowError, User.DoesNotExist):
            user = None

        if not user or not default_token_generator.check_token(user, attrs['token']):
            raise serializers.ValidationError({'detail': 'This reset link is invalid or has expired.'})

        try:
            validate_password(attrs['password'], user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({'password': error.messages})

        attrs['user'] = user
        return attrs

    def save(self):
        user = self.validated_data['user']
        user.set_password(self.validated_data['password'])
        user.save()
        end_sessions(user)
        return user


def token_pair(user):
    """Fresh login tokens, for non-browser compatibility paths."""
    refresh = MyTokenObtainPairSerializer.get_token(user)
    return {'refresh': str(refresh), 'access': str(refresh.access_token)}


class PasswordUpdateSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_old_password(self, value):
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError('That is not your current password.')
        return value

    def validate_new_password(self, value):
        try:
            validate_password(value, self.context['request'].user)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages)
        return value

    def save(self):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        end_sessions(user)
        return user
