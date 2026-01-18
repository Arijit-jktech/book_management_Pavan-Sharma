from sqlalchemy.future import select
from app.models import Book, Review

async def create_book(db, book):
    """
    Create a new book record in the database.

    Args:
        db: SQLAlchemy async database session.
        book: Book instance to add.

    Returns:
        The created Book instance with refreshed state.
    """
    db.add(book)
    await db.commit()
    await db.refresh(book)
    return book

async def get_books(db):
    """
    Retrieve all books from the database.

    Args:
        db: SQLAlchemy async database session.

    Returns:
        List of all Book instances.
    """
    result = await db.execute(select(Book))
    return result.scalars().all()

async def add_review(db, review):
    """
    Add a new review to the database.

    Args:
        db: SQLAlchemy async database session.
        review: Review instance to add.

    Returns:
        The created Review instance.
    """
    db.add(review)
    await db.commit()
    return
