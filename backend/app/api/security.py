from fastapi import Depends, HTTPException
from app.api.deps import get_current_active_user
from app.core.database import execute_one
from app.models.schemas import UserResponse


def require_permission(module_key: str, action: str):
    def _dependency(current_user: UserResponse = Depends(get_current_active_user)):
        # superuser bypass if attribute present
        if getattr(current_user, "is_superuser", False):
            return True
        row = execute_one(
            "SELECT 1 FROM role_permissions WHERE role_id = %s AND module_key = %s AND action = %s AND allowed = TRUE",
            (current_user.role_id, module_key, action),
        )
        if not row:
            raise HTTPException(status_code=403, detail="Forbidden")
        return True

    return _dependency
