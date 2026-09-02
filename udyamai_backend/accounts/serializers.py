from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Profile

User = get_user_model()


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['role', 'avatar', 'is_hindi']


class UserSerializer(serializers.ModelSerializer):
    """Read-only view of the logged-in user, shaped like the frontend's
    `state.user` object: { name, email, role, avatar }."""
    name = serializers.SerializerMethodField()
    role = serializers.CharField(source='profile.role')
    avatar = serializers.CharField(source='profile.avatar')

    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'role', 'avatar']

    def get_name(self, obj):
        return obj.get_full_name() or obj.username


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    name = serializers.CharField(write_only=True)
    role = serializers.CharField(write_only=True, required=False, default='Entrepreneur')
    avatar = serializers.CharField(write_only=True, required=False, default='👨‍🌾')

    class Meta:
        model = User
        fields = ['email', 'password', 'name', 'role', 'avatar']

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return value

    def create(self, validated_data):
        name = validated_data.pop('name')
        role = validated_data.pop('role', 'Entrepreneur')
        avatar = validated_data.pop('avatar', '👨‍🌾')
        email = validated_data['email']

        user = User(username=email, email=email, first_name=name)
        user.set_password(validated_data['password'])
        user.save()
        # A Profile is auto-created by the post_save signal in accounts.signals.
        # Update it through `user.profile` (not a separate queryset call) so
        # Django's related-object cache on `user` stays in sync — otherwise a
        # serializer reading user.profile.role right after this would see the
        # stale pre-update instance the signal cached.
        profile = user.profile
        profile.role = role
        profile.avatar = avatar
        profile.save(update_fields=['role', 'avatar'])
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
