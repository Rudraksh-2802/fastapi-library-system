from fastapi import FastAPI, Query, Response, status
from pydantic import BaseModel, Field

app = FastAPI()

# ================== MODELS ==================

class BorrowRequest(BaseModel):
    member_name: str = Field(..., min_length=2)
    book_id: int = Field(..., gt=0)
    borrow_days: int = Field(..., gt=0, le=30)
    member_id: str = Field(..., min_length=3)
    member_type: str = "regular"

class BookCreate(BaseModel):
    title: str = Field(..., min_length=2)
    author: str = Field(..., min_length=2)
    genre: str = Field(..., min_length=2)
    is_available: bool = True

# ================== DATA ==================

books = [
  {"id": 1, "title": "Python Basics", "author": "John", "genre": "Tech", "is_available": True},
  {"id": 2, "title": "History of India", "author": "Raj", "genre": "History", "is_available": True},
  {"id": 3, "title": "AI Guide", "author": "Alice", "genre": "Tech", "is_available": False},
  {"id": 4, "title": "Fiction World", "author": "Sam", "genre": "Fiction", "is_available": True},
  {"id": 5, "title": "Science 101", "author": "David", "genre": "Science", "is_available": True},
  {"id": 6, "title": "Modern Physics", "author": "Einstein", "genre": "Science", "is_available": False}
]

borrow_records = []
record_counter = 1
queue = []

# ================== HELPERS ==================

def find_book(book_id: int):
    return next((b for b in books if b["id"] == book_id), None)

def calculate_due(days: int, member_type: str):
    if member_type == "premium":
        return f"Return by Day {10 + min(days, 60)}"
    return f"Return by Day {10 + min(days, 30)}"

def filter_books_logic(genre=None, author=None, is_available=None):
    result = books

    if genre is not None:
        result = [b for b in result if b["genre"].lower() == genre.lower()]

    if author is not None:
        result = [b for b in result if author.lower() in b["author"].lower()]

    if is_available is not None:
        result = [b for b in result if b["is_available"] == is_available]

    return result

# ================== DAY 1 ==================

@app.get("/")
def home():
    return {"message": "Welcome to City Public Library"}

@app.get("/books")
def get_books():
    return {"books": books, "total": len(books)}

@app.get("/books/summary")
def books_summary():
    total = len(books)
    available = len([b for b in books if b["is_available"]])
    borrowed = total - available

    genre_count = {}
    for b in books:
        genre_count[b["genre"]] = genre_count.get(b["genre"], 0) + 1

    return {
        "total_books": total,
        "available": available,
        "borrowed": borrowed,
        "genre_distribution": genre_count
    }

# ================== FILTER ==================

@app.get("/books/filter")
def filter_books(
    genre: str = Query(None),
    author: str = Query(None),
    is_available: bool = Query(None)
):
    result = filter_books_logic(genre, author, is_available)
    return {"results": result, "count": len(result)}

# ================== SEARCH / SORT / PAGE ==================

@app.get("/books/search")
def search_books(keyword: str):
    result = [
        b for b in books
        if keyword.lower() in b["title"].lower()
        or keyword.lower() in b["author"].lower()
    ]

    if not result:
        return {"message": "No books found"}

    return {"total_found": len(result), "books": result}

@app.get("/books/sort")
def sort_books(sort_by: str = "title", order: str = "asc"):
    if sort_by not in ["title", "author", "genre"]:
        return {"error": "sort_by must be title, author, or genre"}
    if order not in ["asc", "desc"]:
        return {"error": "order must be asc or desc"}

    sorted_list = sorted(books, key=lambda b: b[sort_by], reverse=(order == "desc"))
    return {"books": sorted_list}

@app.get("/books/page")
def paginate(page: int = Query(1, ge=1), limit: int = Query(3, ge=1)):
    start = (page - 1) * limit
    data = books[start:start + limit]

    return {
        "page": page,
        "limit": limit,
        "total": len(books),
        "total_pages": -(-len(books) // limit),
        "books": data
    }

@app.get("/books/browse")
def browse_books(
    keyword: str = Query(None),
    sort_by: str = "title",
    order: str = "asc",
    page: int = 1,
    limit: int = 3
):
    result = books

    if keyword:
        result = [
            b for b in result
            if keyword.lower() in b["title"].lower()
            or keyword.lower() in b["author"].lower()
        ]

    if sort_by in ["title", "author", "genre"]:
        result = sorted(result, key=lambda b: b[sort_by], reverse=(order == "desc"))

    total = len(result)
    start = (page - 1) * limit
    paged = result[start:start + limit]

    return {
        "keyword": keyword,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": -(-total // limit),
        "books": paged
    }

# ================== CRUD ==================

@app.post("/books")
def add_book(book: BookCreate, response: Response):
    if any(b["title"].lower() == book.title.lower() for b in books):
        response.status_code = status.HTTP_400_BAD_REQUEST
        return {"error": "Duplicate book"}

    new_id = max(b["id"] for b in books) + 1
    new_book = {"id": new_id, **book.dict()}

    books.append(new_book)
    response.status_code = status.HTTP_201_CREATED
    return new_book

@app.put("/books/{book_id}")
def update_book(book_id: int, is_available: bool = Query(None)):
    book = find_book(book_id)

    if not book:
        return {"error": "Book not found"}

    if is_available is not None:
        book["is_available"] = is_available

    return {"updated": book}

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    book = find_book(book_id)

    if not book:
        return {"error": "Book not found"}

    books.remove(book)
    return {"message": "Book deleted"}

# ================== BORROW ==================

@app.post("/borrow")
def borrow_book(data: BorrowRequest):
    global record_counter

    book = find_book(data.book_id)

    if not book:
        return {"error": "Book not found"}

    if not book["is_available"]:
        queue.append({"member": data.member_name, "book_id": data.book_id})
        return {"message": "Book unavailable, added to queue"}

    book["is_available"] = False

    record = {
        "record_id": record_counter,
        "member_name": data.member_name,
        "book": book["title"],
        "days": data.borrow_days,
        "due": calculate_due(data.borrow_days, data.member_type)
    }

    borrow_records.append(record)
    record_counter += 1

    return {"message": "Borrow successful", "record": record}

@app.get("/borrow-records")
def get_records():
    return {"records": borrow_records, "total": len(borrow_records)}

@app.get("/borrow-records/search")
def search_records(member_name: str):
    result = [
        r for r in borrow_records
        if member_name.lower() in r["member_name"].lower()
    ]
    return {"total": len(result), "records": result}

@app.get("/borrow-records/page")
def paginate_records(page: int = 1, limit: int = 3):
    start = (page - 1) * limit
    data = borrow_records[start:start + limit]

    return {
        "page": page,
        "limit": limit,
        "total": len(borrow_records),
        "total_pages": -(-len(borrow_records) // limit),
        "records": data
    }

# ================== QUEUE ==================

@app.post("/queue/add")
def add_queue(member_name: str, book_id: int):
    book = find_book(book_id)

    if not book:
        return {"error": "Book not found"}

    if book["is_available"]:
        return {"message": "Book is available, no need to queue"}

    queue.append({"member": member_name, "book_id": book_id})
    return {"message": "Added to queue"}

@app.get("/queue")
def view_queue():
    return {"queue": queue, "total": len(queue)}

@app.post("/return/{book_id}")
def return_book(book_id: int):
    book = find_book(book_id)

    if not book:
        return {"error": "Book not found"}

    book["is_available"] = True

    for q in queue:
        if q["book_id"] == book_id:
            book["is_available"] = False

            record = {
                "record_id": len(borrow_records) + 1,
                "member_name": q["member"],
                "book": book["title"],
                "days": 7,
                "due": calculate_due(7, "regular")
            }

            borrow_records.append(record)
            queue.remove(q)

            return {"message": "Returned and reassigned", "record": record}

    return {"message": "Returned and available"}

# ================== FINAL VARIABLE ROUTE ==================

@app.get("/books/{book_id}")
def get_single_book(book_id: int):
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found"}
    return {"book": book}