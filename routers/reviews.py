from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, field_validator
from services import reviews_service
from middleware.auth_middleware import get_current_user

router = APIRouter()


class ReviewRequest(BaseModel):
    game_id: int
    rating: int
    body: str

    @field_validator("rating")
    @classmethod
    def valid_rating(cls, v):
        if v < 1 or v > 10:
            raise ValueError("Rating must be between 1 and 10")
        return v

    @field_validator("body")
    @classmethod
    def body_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Review body cannot be empty")
        return v.strip()


class ReviewUpdateRequest(BaseModel):
    rating: int
    body: str

    @field_validator("rating")
    @classmethod
    def valid_rating(cls, v):
        if v < 1 or v > 10:
            raise ValueError("Rating must be between 1 and 10")
        return v

    @field_validator("body")
    @classmethod
    def body_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Review body cannot be empty")
        return v.strip()


@router.get("/")
def list_reviews():
    """Get all reviews across all games."""
    return reviews_service.get_all_reviews()


@router.post("/", status_code=status.HTTP_201_CREATED)
def post_review(body: ReviewRequest, current_user: dict = Depends(get_current_user)):
    """Post a review for a game. Requires authentication."""
    result = reviews_service.create_review(
        current_user["user_id"], body.game_id, body.rating, body.body
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return result


@router.put("/{review_id}")
def edit_review(review_id: int, body: ReviewUpdateRequest, current_user: dict = Depends(get_current_user)):
    """Edit your own review. Requires authentication."""
    result = reviews_service.update_review(
        review_id, current_user["user_id"], body.rating, body.body
    )
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    if result == "forbidden":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own reviews")
    return result


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_review(review_id: int, current_user: dict = Depends(get_current_user)):
    """Delete your own review. Requires authentication."""
    result = reviews_service.delete_review(review_id, current_user["user_id"])
    if result == "not_found":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    if result == "forbidden":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own reviews")
