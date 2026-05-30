"""
Friends/social routes
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from database import get_db
from models import User, Friendship
from schemas import UserBase, FriendshipOut, FriendRequest
from auth import get_current_user

router = APIRouter(prefix="/api/friends", tags=["friends"])


@router.get("/", response_model=List[UserBase])
async def get_friends(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of accepted friends"""
    friendships = db.query(Friendship).filter(
        or_(
            Friendship.user_id == current_user.id,
            Friendship.friend_id == current_user.id
        ),
        Friendship.status == "accepted"
    ).all()
    
    friends = []
    for f in friendships:
        friend = f.friend if f.user_id == current_user.id else f.user
        friends.append(friend)
    
    return friends


@router.get("/requests/incoming", response_model=List[FriendshipOut])
async def get_incoming_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get incoming friend requests"""
    requests = db.query(Friendship).filter(
        Friendship.friend_id == current_user.id,
        Friendship.status == "pending"
    ).all()
    return requests


@router.get("/requests/outgoing", response_model=List[FriendshipOut])
async def get_outgoing_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get outgoing friend requests"""
    requests = db.query(Friendship).filter(
        Friendship.user_id == current_user.id,
        Friendship.status == "pending"
    ).all()
    return requests


@router.post("/request")
async def send_friend_request(
    data: FriendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a friend request"""
    if data.friend_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot friend yourself")
    
    # Check if target user exists
    friend = db.query(User).filter(User.id == data.friend_id).first()
    if not friend:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if friendship already exists (in either direction)
    existing = db.query(Friendship).filter(
        or_(
            and_(Friendship.user_id == current_user.id, Friendship.friend_id == data.friend_id),
            and_(Friendship.user_id == data.friend_id, Friendship.friend_id == current_user.id)
        )
    ).first()
    
    if existing:
        if existing.status == "accepted":
            raise HTTPException(status_code=400, detail="Already friends")
        elif existing.status == "pending":
            raise HTTPException(status_code=400, detail="Request already pending")
    
    # Create friend request
    friendship = Friendship(
        user_id=current_user.id,
        friend_id=data.friend_id,
        status="pending"
    )
    db.add(friendship)
    db.commit()
    
    return {"message": "Friend request sent"}


@router.post("/accept/{friendship_id}")
async def accept_friend_request(
    friendship_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Accept a friend request"""
    friendship = db.query(Friendship).filter(
        Friendship.id == friendship_id,
        Friendship.friend_id == current_user.id,
        Friendship.status == "pending"
    ).first()
    
    if not friendship:
        raise HTTPException(status_code=404, detail="Friend request not found")
    
    friendship.status = "accepted"
    db.commit()
    
    return {"message": "Friend request accepted"}


@router.post("/reject/{friendship_id}")
async def reject_friend_request(
    friendship_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Reject a friend request"""
    friendship = db.query(Friendship).filter(
        Friendship.id == friendship_id,
        Friendship.friend_id == current_user.id,
        Friendship.status == "pending"
    ).first()
    
    if not friendship:
        raise HTTPException(status_code=404, detail="Friend request not found")
    
    db.delete(friendship)
    db.commit()
    
    return {"message": "Friend request rejected"}


@router.delete("/{friend_id}")
async def remove_friend(
    friend_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a friend"""
    friendship = db.query(Friendship).filter(
        or_(
            and_(Friendship.user_id == current_user.id, Friendship.friend_id == friend_id),
            and_(Friendship.user_id == friend_id, Friendship.friend_id == current_user.id)
        ),
        Friendship.status == "accepted"
    ).first()
    
    if not friendship:
        raise HTTPException(status_code=404, detail="Friendship not found")
    
    db.delete(friendship)
    db.commit()
    
    return {"message": "Friend removed"}
