from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import User, Role, AuthToken
from app.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

class SignupRequest(BaseModel):
    username: str
    password: str

@router.post("/signup")
async def signup(data: SignupRequest, db: AsyncSession = Depends(get_db)):
    """
    Register a new user with the default 'user' role.
    - Checks if the username already exists.
    - Creates the default user role if it does not exist.
    - Hashes the password and saves the user.
    - Assigns the default role to the new user.
    """
    try:
        # Check if user exists
        result = await db.execute(select(User).where(User.username == data.username))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Username already exists")
        
        # Get or create default user role
        user_role_result = await db.execute(select(Role).where(Role.name == "user"))
        user_role = user_role_result.scalar_one_or_none()
        
        if not user_role:
            user_role = Role(
                name="user",
                can_read=True,
                can_write=False,
                can_delete=False,
                is_admin=False
            )
            db.add(user_role)
            await db.flush()
        
        # Create user
        user = User(
            username=data.username,
            password_hash=hash_password(data.password)
        )
        db.add(user)
        await db.flush()
        
        # Assign default user role
        user.roles = [user_role]
        await db.commit()
        
        return {"message": "User registered successfully"}
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Signup error: {str(e)}")

@router.post("/create-admin")
async def create_admin(data: SignupRequest, db: AsyncSession = Depends(get_db)):
    """
    Create a new admin user.
    - Checks if the admin role exists, creates it if not.
    - Hashes the password and saves the admin user.
    - Assigns the admin role to the new user.
    """
    try:
        # Check if admin role exists, create if not
        admin_role_result = await db.execute(select(Role).where(Role.name == "admin"))
        admin_role = admin_role_result.scalar_one_or_none()
        
        if not admin_role:
            admin_role = Role(
                name="admin",
                can_read=True,
                can_write=True,
                can_delete=True,
                is_admin=True
            )
            db.add(admin_role)
            await db.flush()
        
        # Create admin user
        user = User(
            username=data.username,
            password_hash=hash_password(data.password)
        )
        db.add(user)
        await db.flush()
        
        # Assign admin role
        user.roles = [admin_role]
        await db.commit()
        
        return {"message": "Admin user created successfully"}
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.post("/login")
async def login(data: SignupRequest, db: AsyncSession = Depends(get_db)):
    """
    Authenticate a user and return a JWT access token.
    - Verifies the username and password.
    - Loads user roles.
    - Returns a JWT token with user info and roles.
    """
    try:
        result = await db.execute(
            select(User).options(selectinload(User.roles)).where(User.username == data.username)
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(data.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        # Get user roles
        role_names = [role.name for role in user.roles] if user.roles else []

        token = create_access_token({
            "sub": user.username,
            "roles": role_names
        })

        return {
            "access_token": token,
            "token_type": "bearer"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login error: {str(e)}")


@router.post("/logout")
async def logout(token: str = None, db: AsyncSession = Depends(get_db)):
    """
    Handle user logout by revoking the JWT token.
    - Stores the token in the database as revoked.
    - Clients should send the token in the request body or Authorization header.
    """

    if not token:
        # Try to extract token from Authorization header if not provided directly
        import re
        request: Request = db.bind  # Hack: get the request object from dependency
        if hasattr(request, "headers"):
            auth_header = request.headers.get("Authorization")
            if auth_header and auth_header.lower().startswith("bearer "):
                token = auth_header[7:]
    if not token:
        raise HTTPException(status_code=400, detail="Token required for logout")

    # Store the token as revoked in the database
    revoked_token = AuthToken(token=token, is_revoked=True)
    db.add(revoked_token)
    await db.commit()
    return {"message": "Logout successful. Token revoked."}