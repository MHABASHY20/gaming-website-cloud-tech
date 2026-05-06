from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, field_validator
from services import games_service
from middleware.auth_middleware import get_current_user

router = APIRouter()


class GameRequest(BaseModel):
    title: str
    genre: str
    platform: str
    release_year: int

    @field_validator("title", "genre", "platform")
    @classmethod
    def not_empty(cls, v):
        if not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()

    @field_validator("release_year")
    @classmethod
    def valid_year(cls, v):
        if v < 1970 or v > 2030:
            raise ValueError("Release year must be between 1970 and 2030")
        return v


@router.get("/")
def list_games():
    """Get all games in the library."""
    return games_service.get_all_games()


@router.get("/{game_id}")
def get_game(game_id: int):
    """Get a single game by ID, including all its reviews."""
    game = games_service.get_game_by_id(game_id)
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return game


@router.post("/", status_code=status.HTTP_201_CREATED)
def add_game(body: GameRequest, current_user: dict = Depends(get_current_user)):
    """Add a new game to the library. Requires authentication."""
    return games_service.create_game(body.title, body.genre, body.platform, body.release_year)


@router.put("/{game_id}")
def edit_game(game_id: int, body: GameRequest, current_user: dict = Depends(get_current_user)):
    """Update an existing game. Requires authentication."""
    game = games_service.update_game(game_id, body.title, body.genre, body.platform, body.release_year)
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    return game


@router.delete("/{game_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_game(game_id: int, current_user: dict = Depends(get_current_user)):
    """Delete a game from the library. Requires authentication."""
    deleted = games_service.delete_game(game_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
