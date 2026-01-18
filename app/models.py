from sqlalchemy import Column, Integer, String, ForeignKey, Text, Float, Boolean, DateTime, Table, LargeBinary
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from app.database import Base

Base = declarative_base()

# Association table for many-to-many relationship between users and roles
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)

class Author(Base):
    """
    Represents an author in the system.

    Attributes:
        id (int): Primary key for the author.
        name (str): Name of the author (unique and non-nullable).
        books (relationship): Relationship to the `Book` model.
    """
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    
    books = relationship("Book", back_populates="author")

class Genre(Base):
    """
    Represents a genre in the system.

    Attributes:
        id (int): Primary key for the genre.
        name (str): Name of the genre (unique and non-nullable).
        books (relationship): Relationship to the `Book` model.
    """
    __tablename__ = "genres"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    
    books = relationship("Book", back_populates="genre")

class Book(Base):
    """
    Represents a book in the system.

    Attributes:
        id (int): Primary key for the book.
        title (str): Title of the book (non-nullable).
        author_id (int): Foreign key referencing the `Author` model.
        genre_id (int): Foreign key referencing the `Genre` model.
        year_published (int): Year the book was published.
        summary (str): Summary of the book.
        author (relationship): Relationship to the `Author` model.
        genre (relationship): Relationship to the `Genre` model.
        reviews (relationship): Relationship to the `Review` model.
    """
    __tablename__ = "books"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    author_id = Column(Integer, ForeignKey("authors.id"), nullable=False)
    genre_id = Column(Integer, ForeignKey("genres.id"), nullable=False)
    year_published = Column(Integer)
    summary = Column(Text)

    author = relationship("Author", back_populates="books")
    genre = relationship("Genre", back_populates="books")
    reviews = relationship("Review", back_populates="book")

class Review(Base):
    """
    Represents a review for a book.

    Attributes:
        id (int): Primary key for the review.
        book_id (int): Foreign key referencing the `Book` model.
        user_id (int): ID of the user who wrote the review.
        review_text (str): Text of the review.
        rating (float): Rating given to the book.
        book (relationship): Relationship to the `Book` model.
    """
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True)
    book_id = Column(Integer, ForeignKey("books.id"))
    user_id = Column(Integer)
    review_text = Column(Text)
    rating = Column(Float)

    book = relationship("Book", back_populates="reviews")

class User(Base):
    """
    Represents a user in the system.

    Attributes:
        id (int): Primary key for the user.
        username (str): Username of the user (unique and non-nullable).
        password_hash (str): Hashed password of the user.
        is_active (bool): Indicates if the user is active.
        created_at (datetime): Timestamp when the user was created.
        roles (relationship): Many-to-many relationship with the `Role` model.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    roles = relationship(
        "Role",
        secondary=user_roles,
        back_populates="users",
        lazy="selectin"
    )

class Role(Base):
    """
    Represents a role in the system.

    Attributes:
        id (int): Primary key for the role.
        name (str): Name of the role (unique and non-nullable).
        can_read (bool): Permission to read.
        can_write (bool): Permission to write.
        can_delete (bool): Permission to delete.
        is_admin (bool): Indicates if the role has admin privileges.
        users (relationship): Many-to-many relationship with the `User` model.
    """
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    can_read = Column(Boolean, default=True)
    can_write = Column(Boolean, default=False)
    can_delete = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)

    users = relationship(
        "User",
        secondary=user_roles,
        back_populates="roles",
        lazy="selectin"
    )

class AuthToken(Base):
    """
    Represents an authentication token for a user.

    Attributes:
        id (int): Primary key for the token.
        user_id (int): Foreign key referencing the `User` model.
        token (str): The authentication token.
        is_revoked (bool): Indicates if the token is revoked.
        created_at (datetime): Timestamp when the token was created.
    """
    __tablename__ = "auth_tokens"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    token = Column(String, nullable=False)
    is_revoked = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Document(Base):
    """
    Represents a document uploaded by a user.

    Attributes:
        id (int): Primary key for the document.
        filename (str): Name of the uploaded file.
        file_size (int): Size of the file in bytes.
        uploaded_by (int): Foreign key referencing the `User` model.
        uploaded_at (datetime): Timestamp when the document was uploaded.
        status (str): Status of the document (e.g., uploaded, ingested, failed).
    """
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)
    filename = Column(String(255))
    file_size = Column(Integer, default=0)  # File size in bytes
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(50), default="uploaded")  # uploaded | ingested | failed

class IngestionJob(Base):
    """
    Represents an ingestion job for a document.

    Attributes:
        id (int): Primary key for the ingestion job.
        document_id (int): Foreign key referencing the `Document` model.
        status (str): Status of the ingestion job (e.g., pending, running, completed, failed).
        created_at (datetime): Timestamp when the ingestion job was created.
    """
    __tablename__ = "ingestion_jobs"

    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    status = Column(String(50), default="pending")  # pending | running | completed | failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())