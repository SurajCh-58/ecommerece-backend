from account.serializers import ProfileSerializer
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated

# Create your views here.

class UserDashboardView(RetrieveUpdateAPIView):
    serializer_class=ProfileSerializer
    permission_classes=IsAuthenticated

    def get_queryset(self):
        return self.request.user.profile
