from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Project, Task, ActivityLog

# User Registration [cite: 22]
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'email')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'
        read_only_fields = ('created_at',)

class ProjectSerializer(serializers.ModelSerializer):
    # Nesting tasks for detail view [cite: 27]
    # Note: For list views, we might want to exclude this for performance, 
    # but keeping it simple here.
    tasks = TaskSerializer(many=True, read_only=True) 

    class Meta:
        model = Project
        fields = '__all__'
        read_only_fields = ('created_by', 'created_at')