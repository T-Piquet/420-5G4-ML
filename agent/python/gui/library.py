class LibraryManager:

    def __init__(self):
        self.books = []
        self.users = []

    def add_book(self, title, author, isbn):
        self.books.append({
            "title": title,
            "author": author,
            "isbn": isbn
        })

    def add_user(self, name, user_id):
        self.users.append({
            "name": name,
            "id": user_id
        })

    def get_books(self):
        return self.books

    def get_users(self):
        return self.users