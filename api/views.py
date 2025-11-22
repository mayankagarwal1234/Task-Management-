from rest_framework import viewsets, permissions, filters, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from .models import Project, Task, ActivityLog
from .serializers import ProjectSerializer, TaskSerializer, UserSerializer
from .permissions import IsProjectOwner, IsTaskOwnerOrAssigned

# Registration View [cite: 22]
class RegisterView(APIView):
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsProjectOwner]

    def get_queryset(self):
        # Optimization: select_related/prefetch_related [cite: 42]
        # Prefetch tasks because they are nested in the serializer
        return Project.objects.select_related('created_by').prefetch_related('tasks').filter(created_by=self.request.user)

    def perform_create(self, serializer):
        # Automatically assign creator [cite: 25]
        serializer.save(created_by=self.request.user)

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsTaskOwnerOrAssigned]
    
    # Filtering and Search [cite: 33-36]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'assigned_to'] # [cite: 34, 35]
    search_fields = ['title'] # 

    def get_queryset(self):
        user = self.request.user
        # Requirement: Project owners see all tasks in their projects.
        # Assigned users see tasks assigned to them.
        return Task.objects.filter(
            models.Q(project__created_by=user) | models.Q(assigned_to=user)
        ).distinct()

    def perform_create(self, serializer):
        # Ensure task is created in a project owned by the user
        project = serializer.validated_data['project']
        if project.created_by != self.request.user:
            raise permissions.PermissionDenied("You can only add tasks to your own projects.")
        serializer.save()