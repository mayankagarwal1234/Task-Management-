from rest_framework import permissions

class IsProjectOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners of a project to update/delete it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any authenticated user (filtered in view)
        if request.method in permissions.SAFE_METHODS:
            return True
        # Write permissions are only allowed to the owner [cite: 28, 38]
        return obj.created_by == request.user

class IsTaskOwnerOrAssigned(permissions.BasePermission):
    """
    Owners can update/delete. Assigned users can only view/update status (if logic allows).
    Requirements say: User can only update/delete tasks inside *their own* projects[cite: 39].
    """
    def has_object_permission(self, request, view, obj):
        # Start with the project owner
        is_project_owner = obj.project.created_by == request.user
        
        if request.method in permissions.SAFE_METHODS:
            # Assigned users can view [cite: 40]
            return is_project_owner or obj.assigned_to == request.user
        
        # Only project owner can delete/update generally [cite: 39]
        return is_project_owner