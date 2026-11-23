import time
from fastapi import FastAPI, Depends, status, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Movie, Link, Rating, Tag
from schemas import MovieCreate, MovieResponse, LinkCreate, LinkResponse, RatingCreate, RatingResponse, TagCreate, TagResponse, LinkUpdate
from sqlalchemy import func

app = FastAPI()

#ZADANIE 4

# Funkcja pomocnicza do pobierania sesji bazy danych
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

##############################################
#--------------------------ENDPOINTY GET------
##############################################

#hello world
@app.get("/")
def read_root():
    return {"Hello": "World"}

#movies
@app.get("/movies")
def get_movies(db: Session = Depends(get_db)):
    return db.query(Movie).all()

#links
@app.get("/links")
def get_links(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Link).offset(skip).limit(limit).all()

#rating
@app.get("/ratings")
def get_ratings(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Rating).offset(skip).limit(limit).all()

#tags
@app.get("/tags")
def get_tags(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Tag).offset(skip).limit(limit).all()

##############################################
#--------------------------ENDPOINTY POST------
##############################################

@app.post(
    "/movies",
    response_model=MovieResponse,
    status_code=status.HTTP_201_CREATED
)
def create_movie(movie: MovieCreate, db: Session = Depends(get_db)):
    # 1. Tworzenie obiektu modelu SQLAlchemy na podstawie przekazanych danych
    max_id = db.query(func.max(Movie.movieId)).scalar() or 0
    db_movie = Movie(
        movieId=max_id + 1,
        title=movie.title,
        genres=movie.genres
    )

    # 2. Zapis w bazie SQLite
    db.add(db_movie)
    db.commit()

    # 3. Odświeżenie obiektu, aby pobrać nadany automatycznie klucz główny (movieId)
    db.refresh(db_movie)

    return db_movie

# POST /links
@app.post(
    "/links",
    response_model=LinkResponse,
    status_code=status.HTTP_201_CREATED
)
def create_link(link: LinkCreate, db: Session = Depends(get_db)):
    existing_link = db.query(Link).filter(Link.movieId == link.movieId).first()
    if existing_link:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Link dla filmu o movieId={link.movieId} już istnieje."
        )

    db_link = Link(
        movieId=link.movieId,
        imdbId=link.imdbId,
        tmdbId=link.tmdbId
    )

    db.add(db_link)
    db.commit()

    db.refresh(db_link)
    return db_link


# POST /ratings
@app.post(
    "/ratings",
    response_model=RatingResponse,
    status_code=status.HTTP_201_CREATED
)
def create_rating(rating: RatingCreate, db: Session = Depends(get_db)):
    max_id = db.query(func.max(Rating.id)).scalar() or 0
    db_rating = Rating(
        id=max_id + 1,
        userId=rating.userId,
        movieId=rating.movieId,
        rating=rating.rating,
        timestamp=rating.timestamp or int(time.time())
    )

    db.add(db_rating)
    db.commit()

    db.refresh(db_rating)
    return db_rating


# POST /tags
@app.post(
    "/tags",
    response_model=TagResponse,
    status_code=status.HTTP_201_CREATED
)
def create_tag(tag: TagCreate, db: Session = Depends(get_db)):
    max_id = db.query(func.max(Tag.id)).scalar() or 0
    db_tag = Tag(
        id=max_id + 1,
        userId=tag.userId,
        movieId=tag.movieId,
        tag=tag.tag,
        timestamp=tag.timestamp or int(time.time())
    )

    db.add(db_tag)
    db.commit()

    db.refresh(db_tag)
    return db_tag

##############################################
#--------------------------ENDPOINTY PUT------
##############################################

@app.put(
    "/movies/{movie_id}",
    response_model=MovieResponse,
    status_code=status.HTTP_200_OK
)
def update_movie(movie_id: int, movie: MovieCreate, db: Session = Depends(get_db)):
    # 1. Wyszukanie filmu w bazie po jego ID
    db_movie = db.query(Movie).filter(Movie.movieId == movie_id).first()

    # 2. Jeśli film nie istnieje, zwracamy błąd 404
    if db_movie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Film o movieId={movie_id} nie został znaleziony."
        )

    # 3. Aktualizacja pól obiektu nowymi danymi
    db_movie.title = movie.title
    db_movie.genres = movie.genres

    # 4. Zapis zmian w bazie SQLite i odświeżenie obiektu
    db.commit()
    db.refresh(db_movie)

    return db_movie

# PUT /links/{movie_id}
@app.put("/links/{movie_id}", response_model=LinkResponse)
def update_link(movie_id: int, link: LinkUpdate, db: Session = Depends(get_db)):
    db_link = db.query(Link).filter(Link.movieId == movie_id).first()
    if db_link is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Link dla filmu o movieId={movie_id} nie istnieje."
        )

    db_link.imdbId = link.imdbId
    db_link.tmdbId = link.tmdbId

    db.commit()
    db.refresh(db_link)
    return db_link


# PUT /ratings/{rating_id}
@app.put("/ratings/{rating_id}", response_model=RatingResponse)
def update_rating(rating_id: int, rating: RatingCreate, db: Session = Depends(get_db)):
    db_rating = db.query(Rating).filter(Rating.id == rating_id).first()
    if db_rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ocena o id={rating_id} nie istnieje."
        )

    db_rating.userId = rating.userId
    db_rating.movieId = rating.movieId
    db_rating.rating = rating.rating
    if rating.timestamp is not None:
        db_rating.timestamp = rating.timestamp

    db.commit()
    db.refresh(db_rating)
    return db_rating


# PUT /tags/{tag_id}
@app.put("/tags/{tag_id}", response_model=TagResponse)
def update_tag(tag_id: int, tag: TagCreate, db: Session = Depends(get_db)):
    db_tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if db_tag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tag o id={tag_id} nie istnieje."
        )

    db_tag.userId = tag.userId
    db_tag.movieId = tag.movieId
    db_tag.tag = tag.tag
    if tag.timestamp is not None:
        db_tag.timestamp = tag.timestamp

    db.commit()
    db.refresh(db_tag)
    return db_tag


##############################################
#--------------------------ENDPOINTY DELETE------
##############################################


@app.delete(
    "/movies/{movie_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    # 1. Wyszukanie filmu w bazie po jego ID
    db_movie = db.query(Movie).filter(Movie.movieId == movie_id).first()

    # 2. Jeśli rekord nie istnieje, zwracamy błąd 404
    if db_movie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Film o movieId={movie_id} nie został znaleziony."
        )

    # 3. Usunięcie obiektu z sesji i zatwierdzenie zmian w bazie
    db.delete(db_movie)
    db.commit()

    # 4. Przy kodzie 204 No Content nie zwracamy żadnej treści
    return None

# DELETE /links/{movie_id}
@app.delete("/links/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(movie_id: int, db: Session = Depends(get_db)):
    db_link = db.query(Link).filter(Link.movieId == movie_id).first()
    if db_link is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Link dla filmu o movieId={movie_id} nie istnieje."
        )

    db.delete(db_link)
    db.commit()
    return None


# DELETE /ratings/{rating_id}
@app.delete("/ratings/{rating_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rating(rating_id: int, db: Session = Depends(get_db)):
    db_rating = db.query(Rating).filter(Rating.id == rating_id).first()
    if db_rating is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ocena o id={rating_id} nie istnieje."
        )

    db.delete(db_rating)
    db.commit()
    return None


# DELETE /tags/{tag_id}
@app.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    db_tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if db_tag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tag o id={tag_id} nie istnieje."
        )

    db.delete(db_tag)
    db.commit()
    return None