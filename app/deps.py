from typing import Annotated
from fastapi import Depends, HTTPException, status

from app.models import User, Role
from app.security import get_current_user


def require_roles(*roles: Role):
    def checker(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return user

    return checker
