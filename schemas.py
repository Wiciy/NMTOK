from pydantic import BaseModel,ConfigDict

# Dane, które przysyła użytkownik (nie podaje movieId, bo baza generuje je sama)
class MovieCreate(BaseModel):
    title: str
    genres: str

# Dane, które API zwraca w odpowiedzi (zawierają już wygenerowane movieId)
class MovieResponse(MovieCreate):
    movieId: int

    class Config:
        from_attributes = True  # Pozwala Pydantic czytać obiekty ORM SQLAlchemy

# --- LINKS ---
class LinkCreate(BaseModel):
    movieId: int
    imdbId: int | str
    tmdbId: int | str | None = None

class LinkResponse(LinkCreate):
    model_config = ConfigDict(from_attributes=True)


# --- RATINGS ---
class RatingCreate(BaseModel):
    userId: int
    movieId: int
    rating: float
    timestamp: int | None = None

class RatingResponse(BaseModel):
    id: int
    userId: int
    movieId: int
    rating: float
    timestamp: int
    model_config = ConfigDict(from_attributes=True)


# --- TAGS ---
class TagCreate(BaseModel):
    userId: int
    movieId: int
    tag: str
    timestamp: int | None = None

class TagResponse(BaseModel):
    id: int
    userId: int
    movieId: int
    tag: str
    timestamp: int
    model_config = ConfigDict(from_attributes=True)

class LinkUpdate(BaseModel):
    imdbId: int | str
    tmdbId: int | str | None = None