from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import Book
from sqlalchemy.future import select

async def recommend_books(db, genre: str):
    """
    Asynchronously retrieves a list of books from the database that match the specified genre.

    Args:
        db: The asynchronous database session or connection to use for executing the query.
        genre (str): The genre of books to filter by.

    Returns:
        List[Book]: A list of Book objects that belong to the specified genre.

    Raises:
        Any exceptions raised by the database execution will propagate up to the caller.
    """
    result = await db.execute(
        select(Book).where(Book.genre == genre)
    )
    return result.scalars().all()
