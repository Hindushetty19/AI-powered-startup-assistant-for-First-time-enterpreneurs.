from django.contrib.auth import authenticate, get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .serializers import LoginSerializer, RegisterSerializer, UserSerializer

User = get_user_model()


def _token_response(user):
    token, _ = Token.objects.get_or_create(user=user)
    return Response({
        'token': token.key,
        'user': UserSerializer(user).data,
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """POST { name, email, password, role?, avatar? } -> { token, user }"""
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    return _token_response(user)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """POST { email, password } -> { token, user }"""
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.validated_data['email']
    password = serializer.validated_data['password']

    user = authenticate(request, username=email, password=password)
    if user is None:
        return Response({'detail': 'Invalid email or password.'}, status=status.HTTP_401_UNAUTHORIZED)
    return _token_response(user)


@api_view(['POST'])
@permission_classes([AllowAny])
def demo_login(request):
    """
    Mirrors the frontend's '1-Click Demo Login' button: creates (or reuses)
    a fixed demo account so reviewers can explore the app without registering.
    """
    email = 'ramesh.sharma@demo.udyamai.local'
    user, created = User.objects.get_or_create(
        username=email, defaults={'email': email, 'first_name': 'Ramesh Sharma'}
    )
    if created:
        user.set_unusable_password()
        user.save()
        # See the comment in accounts.serializers.RegisterSerializer.create —
        # update through user.profile, not a separate queryset call, so the
        # cache Django attaches to `user` stays consistent for the response
        # built by _token_response() below.
        profile = user.profile
        profile.role = 'Small Business Founder'
        profile.avatar = '👨‍🌾'
        profile.save(update_fields=['role', 'avatar'])
    return _token_response(user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    request.user.auth_token.delete()
    return Response({'detail': 'Logged out.'}, status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)
