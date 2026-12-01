# Classes de l'application
```mermaid
classDiagram
    class Book {
        -string title
        -string author
        -string isbn
        -bool isAvailable
        -string borrowerId
        +checkOut(borrowerId)
        +returnBook()
        +toString() string
        +toFileFormat() string
        +toCSV() string
        +fromFileFormat(line)
        +fromCSV(line)
    }
    class User {
        -string name
        -string userId
        -vector~string~ borrowedBooks
        +borrowBook(isbn)
        +returnBook(isbn)
        +hasBorrowedBook(isbn) bool
        +getNumberOfBorrowedBooks() int
        +toString() string
        +toFileFormat() string
        +toCSV() string
        +fromFileFormat(line)
        +fromCSV(line)
    }
    class Library {
        -vector~unique_ptr~Book~~ books
        -vector~unique_ptr~User~~ users
        +addBook(book)
        +removeBook(isbn) bool
        +findBookByISBN(isbn) Book*
        +searchBooksByTitle(title) vector~Book*~
        +searchBooksByAuthor(author) vector~Book*~
        +getAvailableBooks() vector~Book*~
        +getAllBooks() vector~Book*~
        +addUser(user)
        +findUserById(id) User*
        +getAllUsers() vector~User*~
        +checkOutBook(isbn, userId) bool
        +returnBook(isbn) bool
        +getTotalBooks() int
        +getAvailableBookCount() int
        +getCheckedOutBookCount() int
        +displayAllBooks()
        +displayAvailableBooks()
        +displayAllUsers()
    }
    class FileManager {
        -string booksFileName
        -string usersFileName
        -string lastError
        +saveLibraryData(lib) bool
        +loadLibraryData(lib) bool
        +createBackup() vector~string~
        +getLastError() string
        +verifyBookConflict(lib, book) bool
        +verifyUserConflict(lib, user) bool
        +importBooksCSV(lib, path) int
        +importUsersCSV(lib, path) int
        +saveBooksToCSV(lib, dir) bool
        +saveUsersToCSV(lib, dir) bool
    }
    class Logger {
        -ofstream logFile
        +log(type, message)
    }

    Library "1" *-- "0..*" Book : possède
    Library "1" *-- "0..*" User : possède
    User ..> Book : référence par ISBN
    FileManager ..> Library : lit / écrit
    class main_cpp {
        <<CLI>>
        Logger logger("app.log")
    }
    main_cpp ..> Library : appelle
    main_cpp ..> FileManager : appelle
    main_cpp ..> Logger : journalise
```

