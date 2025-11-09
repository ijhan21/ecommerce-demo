from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from .serializers import (
    UserSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
    ChangePasswordSerializer,
)

User = get_user_model()


class AuthRateThrottle(AnonRateThrottle):
    """인증 관련 엔드포인트 Rate Throttle"""
    rate = 'auth'


class UserViewSet(viewsets.ModelViewSet):
    """사용자 ViewSet"""

    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        """권한 설정"""
        if self.action == 'create':
            # 회원가입은 누구나 가능
            return [AllowAny()]
        elif self.action in ['list', 'retrieve', 'update', 'partial_update', 'destroy']:
            # 사용자 목록 조회, 수정, 삭제는 관리자만 가능 (IsAdminUser는 IsAuthenticated 포함)
            return [IsAdminUser()]
        return [IsAuthenticated()]

    def get_throttles(self):
        """액션별 Throttle 설정"""
        if self.action == 'create':
            # 회원가입은 엄격한 rate limiting
            return [AuthRateThrottle()]
        return super().get_throttles()

    def get_serializer_class(self):
        """액션별 Serializer 선택"""
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        elif self.action == 'change_password':
            return ChangePasswordSerializer
        return UserSerializer

    def get_queryset(self):
        """사용자는 자신의 정보만 조회 가능"""
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)

    @action(detail=False, methods=['get'])
    def me(self, request):
        """현재 로그인한 사용자 정보 조회"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['put', 'patch'])
    def me_update(self, request):
        """현재 로그인한 사용자 정보 수정"""
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=request.method == 'PATCH'
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """비밀번호 변경"""
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'detail': '비밀번호가 성공적으로 변경되었습니다.'},
            status=status.HTTP_200_OK
        )


class LogoutView(APIView):
    """로그아웃 (Refresh Token Blacklist)"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Refresh Token을 blacklist에 추가하여 무효화"""
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return Response(
                    {'detail': 'Refresh token이 필요합니다.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response(
                {'detail': '로그아웃되었습니다.'},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {'detail': '잘못된 토큰입니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )
