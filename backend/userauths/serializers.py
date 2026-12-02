from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Profile, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        # Explicit list: "__all__" would send password hashes and permission flags
        fields = ['id', 'email', 'username', 'full_name', 'phone']


class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Profile
        fields = '__all__'


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['full_name'] = user.full_name
        token['email'] = user.email
        token['username'] = user.username
        vendor = getattr(user, 'vendor', None)  # the Vendor model arrives later in the course
        token['vendor_id'] = vendor.id if vendor else 0
        return token
