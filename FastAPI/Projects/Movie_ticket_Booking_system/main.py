# =====================================================================
#                     MOVIE TICKET BOOKING SYSTEM
#              FastAPI + SQLite + SQLAlchemy  (Title-3)
# =====================================================================

from datetime import datetime                                   # to store the booking date and time
from typing import List, Optional                               # type hints for lists and optional fields

from fastapi import Depends, FastAPI, HTTPException             # FastAPI app, dependency injection, error handling
from pydantic import BaseModel, Field                           # for request/response data validation
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, create_engine  # table column types
from sqlalchemy.orm import Session, declarative_base, sessionmaker  # ORM tools to talk to the database

# ---------------- Database (SQLite) ----------------
DATABASE_URL = "sqlite:///./movie_booking.db"                   # SQLite file created in the project folder
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})  # connection to SQLite (allow multi-thread use)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)      # factory that creates DB sessions
Base = declarative_base()                                       # base class for all table models


class Movie(Base):                                              # "movies" table
    __tablename__ = "movies"                                    # actual table name in SQLite
    id = Column(Integer, primary_key=True, index=True)          # unique movie id (auto increment)
    title = Column(String, nullable=False, index=True)          # movie name (required, indexed for search)
    genre = Column(String)                                      # e.g. Action, Comedy
    language = Column(String)                                   # e.g. Tamil, English
    duration_minutes = Column(Integer)                          # movie length in minutes
    show_time = Column(String, nullable=False)                  # show date and time, e.g. "2026-12-25 18:30"
    price = Column(Float, nullable=False)                       # price of one ticket
    total_seats = Column(Integer, nullable=False)               # total seats in the show
    available_seats = Column(Integer, nullable=False)           # seats still free to book


class Booking(Base):                                            # "bookings" table
    __tablename__ = "bookings"                                  # actual table name in SQLite
    id = Column(Integer, primary_key=True, index=True)          # unique booking id
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)  # links the booking to a movie
    customer_name = Column(String, nullable=False)              # who booked the ticket
    seats = Column(Integer, nullable=False)                     # number of seats booked
    total_amount = Column(Float, nullable=False)                # seats x ticket price
    status = Column(String, default="BOOKED")                   # BOOKED or CANCELLED
    booked_at = Column(DateTime, default=datetime.utcnow)       # time when booking was made


Base.metadata.create_all(bind=engine)                           # create the tables if they do not exist yet


def get_db():                                                   # gives each request its own DB session
    db = SessionLocal()                                         # open a new session
    try:
        yield db                                                # hand the session to the API function
    finally:
        db.close()                                              # always close the session after the request


# ---------------- Schemas (request / response models) ----------------
class MovieCreate(BaseModel):                                   # data needed to add a movie
    title: str                                                  # movie name
    genre: Optional[str] = None                                 # optional genre
    language: Optional[str] = None                              # optional language
    duration_minutes: Optional[int] = None                      # optional duration
    show_time: str                                              # show date and time
    price: float = Field(gt=0)                                  # price must be greater than 0
    total_seats: int = Field(gt=0)                              # seats must be greater than 0


class MovieUpdate(BaseModel):                                   # data allowed when updating a movie
    title: Optional[str] = None                                 # all fields optional, send only what changes
    genre: Optional[str] = None                                 # new genre
    language: Optional[str] = None                              # new language
    duration_minutes: Optional[int] = None                      # new duration
    show_time: Optional[str] = None                             # new show time
    price: Optional[float] = Field(default=None, gt=0)          # new price (must be > 0)


class MovieOut(MovieCreate):                                    # movie data sent back to the user
    id: int                                                     # include the movie id
    available_seats: int                                        # include remaining seats

    class Config:
        from_attributes = True                                  # allow reading data from the database object


class BookingCreate(BaseModel):                                 # data needed to book tickets
    customer_name: str                                          # name of the customer
    seats: int = Field(gt=0)                                    # at least 1 seat


class BookingOut(BaseModel):                                    # booking data sent back to the user
    id: int                                                     # booking id
    movie_id: int                                               # which movie was booked
    customer_name: str                                          # customer name
    seats: int                                                  # seats booked
    total_amount: float                                         # total price paid
    status: str                                                 # BOOKED or CANCELLED
    booked_at: datetime                                         # booking time

    class Config:
        from_attributes = True                                  # allow reading data from the database object


# ---------------- App ----------------
app = FastAPI(title="Movie Ticket Booking System")              # create the FastAPI application


def get_movie_or_404(db: Session, movie_id: int) -> Movie:      # helper to find a movie or raise an error
    movie = db.query(Movie).filter(Movie.id == movie_id).first()  # search the movie by id
    if not movie:                                               # if no movie was found
        raise HTTPException(status_code=404, detail="Movie not found")  # return 404 error
    return movie                                                # otherwise return the movie


# POST /movies - Add movie
@app.post("/movies", response_model=MovieOut, status_code=201)  # endpoint to add a new movie
def add_movie(data: MovieCreate, db: Session = Depends(get_db)):  # receive movie data and DB session
    movie = Movie(**data.model_dump(), available_seats=data.total_seats)  # all seats are free at the start
    db.add(movie)                                               # add the movie to the session
    db.commit()                                                 # save it in the database
    db.refresh(movie)                                           # reload it to get the generated id
    return movie                                                # send the saved movie back


# GET /movies - Get all movies
@app.get("/movies", response_model=List[MovieOut])              # endpoint to list all movies
def get_all_movies(db: Session = Depends(get_db)):              # get the DB session
    return db.query(Movie).all()                                # fetch and return every movie


# GET /movies/{id} - Get movie by ID
@app.get("/movies/{id}", response_model=MovieOut)               # endpoint to get one movie
def get_movie(id: int, db: Session = Depends(get_db)):          # id comes from the URL
    return get_movie_or_404(db, id)                             # return the movie or a 404 error


# PUT /movies/{id} - Update movie details
@app.put("/movies/{id}", response_model=MovieOut)               # endpoint to update a movie
def update_movie(id: int, data: MovieUpdate, db: Session = Depends(get_db)):  # id from URL, new data from body
    movie = get_movie_or_404(db, id)                            # find the movie first
    for key, value in data.model_dump(exclude_unset=True).items():  # loop only over the fields the user sent
        setattr(movie, key, value)                              # update each field on the movie
    db.commit()                                                 # save the changes
    db.refresh(movie)                                           # reload the updated movie
    return movie                                                # send the updated movie back


# DELETE /movies/{id} - Delete movie
@app.delete("/movies/{id}")                                     # endpoint to delete a movie
def delete_movie(id: int, db: Session = Depends(get_db)):       # id comes from the URL
    movie = get_movie_or_404(db, id)                            # find the movie first
    db.query(Booking).filter(Booking.movie_id == id).delete()   # remove its bookings too
    db.delete(movie)                                            # remove the movie
    db.commit()                                                 # save the deletion
    return {"message": "Movie deleted successfully"}            # confirmation message


# POST /book-ticket/{id} - Book movie ticket (id = movie id)
@app.post("/book-ticket/{id}", response_model=BookingOut, status_code=201)  # endpoint to book tickets
def book_ticket(id: int, data: BookingCreate, db: Session = Depends(get_db)):  # movie id + customer details
    movie = get_movie_or_404(db, id)                            # find the movie to book
    if movie.available_seats < data.seats:                      # check if enough seats are free
        raise HTTPException(                                    # if not, return an error
            status_code=400,                                    # 400 = bad request
            detail=f"Only {movie.available_seats} seats available",  # tell how many seats are left
        )
    movie.available_seats -= data.seats                         # reduce the free seats
    booking = Booking(                                          # create the booking record
        movie_id=id,                                            # link to the movie
        customer_name=data.customer_name,                       # customer name from the request
        seats=data.seats,                                       # number of seats booked
        total_amount=data.seats * movie.price,                  # total = seats x ticket price
    )
    db.add(booking)                                             # add the booking to the session
    db.commit()                                                 # save booking and seat update together
    db.refresh(booking)                                         # reload to get the booking id
    return booking                                              # send the booking details back


# POST /cancel-ticket/{id} - Cancel booked ticket (id = booking id)
@app.post("/cancel-ticket/{id}", response_model=BookingOut)     # endpoint to cancel a booking
def cancel_ticket(id: int, db: Session = Depends(get_db)):      # id is the booking id
    booking = db.query(Booking).filter(Booking.id == id).first()  # find the booking
    if not booking:                                             # if the booking does not exist
        raise HTTPException(status_code=404, detail="Booking not found")  # return 404 error
    if booking.status == "CANCELLED":                           # if it is already cancelled
        raise HTTPException(status_code=400, detail="Booking already cancelled")  # return error
    movie = db.query(Movie).filter(Movie.id == booking.movie_id).first()  # find the booked movie
    if movie:                                                   # if the movie still exists
        movie.available_seats += booking.seats                  # give the seats back
    booking.status = "CANCELLED"                                # mark the booking as cancelled
    db.commit()                                                 # save the changes
    db.refresh(booking)                                         # reload the updated booking
    return booking                                              # send the booking details back


# GET /available-shows - Get available shows
@app.get("/available-shows", response_model=List[MovieOut])     # endpoint to list shows with free seats
def available_shows(db: Session = Depends(get_db)):             # get the DB session
    return db.query(Movie).filter(Movie.available_seats > 0).all()  # only movies with seats left


# GET /bookings - Get all bookings
@app.get("/bookings", response_model=List[BookingOut])          # endpoint to list all bookings
def get_bookings(db: Session = Depends(get_db)):                # get the DB session
    return db.query(Booking).all()                              # fetch and return every booking


# GET /search-movie/{name} - Search movie by name
@app.get("/search-movie/{name}", response_model=List[MovieOut])  # endpoint to search movies by name
def search_movie(name: str, db: Session = Depends(get_db)):     # name comes from the URL
    results = db.query(Movie).filter(Movie.title.ilike(f"%{name}%")).all()  # case-insensitive partial match
    if not results:                                             # if nothing matched
        raise HTTPException(status_code=404, detail="No movie found")  # return 404 error
    return results                                              # return the matching movies
