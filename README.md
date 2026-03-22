# Library Book Management System

## About the Project

This project is a backend system built using FastAPI for managing a simple library. The idea was to create something practical where users can view books, borrow them, and handle situations like waiting if a book is not available.

## What this project does

- Shows all available books  
- Allows borrowing a book  
- If a book is not available, the user is added to a waiting queue  
- When a book is returned, it can be automatically reassigned  
- Supports updating, deleting, and adding books  
- Includes search, sorting, and pagination features  

## Features implemented

- Basic GET APIs (list, single item, summary)  
- POST APIs with proper validation using Pydantic  
- Helper functions for cleaner logic  
- Full CRUD operations  
- Multi-step workflow (borrow → queue → return)  
- Advanced APIs like search, sort, and pagination  

## How to run this project

1. Install the required packages:
pip install -r requirements.txt

2. Run the server:
uvicorn main:app --reload

3. Open in browser:
http://127.0.0.1:8000/docs

## Project structure

Library-book-management-system

main.py  
requirements.txt  
README.md  
screenshots/  

## Screenshots

All APIs were tested using Swagger UI, and screenshots are included in the screenshots folder.

## Tech used

- Python  
- FastAPI  
- Pydantic  
- Uvicorn  

## Final Note

This project helped me understand how backend systems actually work, especially handling workflows like queue management and API design using FastAPI.