#include <fstream>
#include <ctime>
#include <iostream>
#include <filesystem>
#include <set>
#include <utility>
#include <vector>
#include "filemanager.h"
#include "utils.h"

using namespace std;

// Constructor
FileManager::FileManager(const string& booksFile, const string& usersFile)
    : booksFileName(booksFile), usersFileName(usersFile) {}

// Save all library data
bool FileManager::saveLibraryData(Library& library) {
    if (booksFileName.empty() || usersFileName.empty()) {
        cout << "Aucun répertoire de données spécifié (--data-dir) : sauvegarde ignorée.\n";
        return false;
    }
    return saveBooksToFile(library) && saveUsersToFile(library);
}

// Load all library data
bool FileManager::loadLibraryData(Library& library) {
    bool booksLoaded = loadBooksFromFile(library);
    bool usersLoaded = loadUsersFromFile(library);
    return booksLoaded || usersLoaded; // Return true if at least one file was loaded
}

// Save books to file
bool FileManager::saveBooksToFile(Library& library) {
    ofstream file(booksFileName);
    if (!file.is_open()) {
        cout << "Erreur : Impossible d'ouvrir " << booksFileName << " en écriture.\n";
        return false;
    }
    
    auto books = library.getAllBooks();
    for (Book* book : books) {
        file << book->toFileFormat() << "\n";
    }
    
    file.close();
    return true;
}

// Save books to CSV file
bool FileManager::saveBooksToCSV(Library& library, string csvDir) {
  // NOTE: Source pour la solution du timestamp:
  // https://www.w3schools.com/cpp/ref_ctime_strftime.asp

    time_t timestamp;
    char output[50];
    struct tm * datetime;

    time(&timestamp);
    datetime = localtime(&timestamp);

    strftime(output, 50, "%m_%d_%y", datetime);

    string filename = csvDir + "/books_" + output + ".csv";

    ofstream file(filename);
    if (!file.is_open()) {
      cout << "Erreur : Impossible d'ouvrir " << filename << " en écriture.\n";
      return false;
    }

    // Header
    file << "title," << "author," << "isbn," << "isAvailable," << "borrowerId,\n";

    auto books = library.getAllBooks();
    for (Book* book : books) {
        file << book->toCSV() << "\n";
    }
    
    file.close();
    cout << "Exporté " << books.size() << " livre(s) vers " << filename << ".\n";
    return true;
}

// Save users to file
bool FileManager::saveUsersToFile(Library& library) {
    ofstream file(usersFileName);
    if (!file.is_open()) {
        cout << "Erreur : Impossible d'ouvrir " << usersFileName << " en écriture.\n";
        return false;
    }
    
    auto users = library.getAllUsers();
    for (User* user : users) {
        file << user->toFileFormat() << "\n";
    }
    
    file.close();
    return true;
}

// Save users to CSV file
bool FileManager::saveUsersToCSV(Library& library, string csvDir) {
  // NOTE: Source pour la solution du timestamp:
  // https://www.w3schools.com/cpp/ref_ctime_strftime.asp

    time_t timestamp;
    char output[50];
    struct tm * datetime;

    time(&timestamp);
    datetime = localtime(&timestamp);

    strftime(output, 50, "%m_%d_%y", datetime);

    string filename = csvDir + "/users_" + output + ".csv";

    ofstream file(filename);
    if (!file.is_open()) {
      cout << "Erreur : Impossible d'ouvrir " << filename << " en écriture.\n";
      return false;
    }

    // Header
    file << "name," << "userId," << "borrowedBooks,\n";

    auto users = library.getAllUsers();
    for (User* user : users) {
        file << user->toCSV() << "\n";
    }
    
    file.close();
    cout << "Exporté " << users.size() << " utilisateur(s) vers " << filename << ".\n";
    return true;
}

// Load books from file
bool FileManager::loadBooksFromFile(Library& library) {
    ifstream file(booksFileName);
    if (!file.is_open()) {
        cout << "Aucun fichier de livres existant trouvé. Démarrage avec une bibliothèque vide.\n";
        return false;
    }
    
    string line;
    int count = 0;
    while (getline(file, line)) {
        if (!line.empty()) {
            Book book;
            book.fromFileFormat(line);
            library.addBook(book);
            count++;
        }
    }
    
    file.close();
    cout << "Chargé " << count << " livre(s) depuis le fichier.\n";
    return true;
}

// Load users from file
bool FileManager::loadUsersFromFile(Library& library) {
    ifstream file(usersFileName);
    if (!file.is_open()) {
        cout << "Aucun fichier d'utilisateurs existant trouvé. Démarrage sans utilisateurs enregistrés.\n";
        return false;
    }
    
    string line;
    int count = 0;
    while (getline(file, line)) {
        if (!line.empty()) {
            User user;
            user.fromFileFormat(line);
            library.addUser(user);
            count++;
        }
    }
    
    file.close();
    cout << "Chargé " << count << " utilisateur(s) depuis le fichier.\n";
    return true;
}

// Check if file exists
bool FileManager::fileExists(const string& filename) {
    ifstream file(filename);
    return file.good();
}

// Create backup
void FileManager::createBackup() {
    if (fileExists(booksFileName)) {
        filesystem::copy_file(booksFileName, booksFileName + ".backup");
    }
    
    if (fileExists(usersFileName)) {
        filesystem::copy_file(usersFileName, usersFileName + ".backup");
    }
    
    cout << "Fichiers de sauvegarde créés.\n";
}

// Import Books by CSV
int FileManager::importBooksCSV(Library &library, string csvPath) {
  ifstream file(csvPath);

  if (!file.is_open()) {
    cout << "Erreur : Impossible d'ouvrir le fichier de livres (" + csvPath + ").\n";
    return 0;
  }

  // Première passe : valider toutes les lignes avant de modifier la bibliothèque.
  vector<Book> booksToAdd;
  set<string> isbns;
  set<pair<string, string>> titleAuthors;

  string line;
  int lineNumber = 0;

  while (getline(file, line)) {
    lineNumber++;

    if (lineNumber == 1) {
      // Ignorer l'en-tête du CSV.
      continue;
    }

    if (trim(line).empty())
      continue;

    Book book;
    book.fromCSV(line);

    if (!verifyBookConflict(library, book)) {
      cout << csvPath << ":" << "Ligne " << lineNumber << endl;
      cout << "Import interrompu : aucun livre ajouté." << endl;
      return 0;
    }

    // Doublons internes au fichier : verifyBookConflict ne voit que la bibliothèque.
    if (!isbns.insert(book.getISBN()).second ||
        !titleAuthors.insert(make_pair(book.getTitle(), book.getAuthor())).second) {
      cout << csvPath << ":" << "Ligne " << lineNumber << endl;
      cout << "Import interrompu : livre en doublon dans le fichier." << endl;
      return 0;
    }

    booksToAdd.push_back(book);
  }

  // Deuxième passe : appliquer l'import seulement si toutes les lignes sont valides.
  for (Book &book : booksToAdd) {
    library.addBook(book);

    // Emprunter le livre si l'import fournit un emprunteur.
    if (book.getBorrowerId() != "") {
      User *user = library.findUserById(book.getBorrowerId());
      user->borrowBook(book.getISBN());
    }
  }

  file.close();
  cout << "Chargé " << booksToAdd.size() << " livre(s) depuis le fichier.\n";
  return static_cast<int>(booksToAdd.size());
}

// Import Users by CSV
int FileManager::importUsersCSV(Library &library, string csvPath) {
  ifstream file(csvPath);

  if (!file.is_open()) {
    cout << "Erreur : Impossible d'ouvrir le fichier d'utilisateurs (" + csvPath + ").\n";
    return 0;
  }

  // Première passe : valider toutes les lignes avant de modifier la bibliothèque.
  vector<User> usersToAdd;
  set<string> userIds;
  set<string> borrowedIsbns;

  string line;
  int lineNumber = 0;

  while (getline(file, line)) {
    lineNumber++;

    if (lineNumber == 1) {
      // Ignorer l'en-tête du CSV.
      continue;
    }

    if (trim(line).empty())
      continue;

    User user;
    user.fromCSV(line);

    if (!verifyUserConflict(library, user)) {
      cout << csvPath << ":" << "Ligne " << lineNumber << endl;
      cout << "Import interrompu : aucun utilisateur ajouté." << endl;
      return 0;
    }

    // Doublons internes au fichier : verifyUserConflict ne voit que la bibliothèque.
    if (!userIds.insert(user.getUserId()).second) {
      cout << csvPath << ":" << "Ligne " << lineNumber << endl;
      cout << "Import interrompu : utilisateur en doublon dans le fichier." << endl;
      return 0;
    }

    for (const string &isbn : user.getBorrowedBooks()) {
      if (!borrowedIsbns.insert(isbn).second) {
        cout << csvPath << ":" << "Ligne " << lineNumber << endl;
        cout << "Import interrompu : livre déjà emprunté dans le fichier." << endl;
        return 0;
      }
    }

    usersToAdd.push_back(user);
  }

  // Deuxième passe : appliquer l'import seulement si toutes les lignes sont valides.
  for (User &user : usersToAdd) {
    library.addUser(user);

    // Emprunter les livres si l'import les associe à l'utilisateur.
    for (const string &isbn : user.getBorrowedBooks()) {
      Book *book = library.findBookByISBN(isbn);
      book->checkOut(user.getUserId());
    }
  }

  file.close();
  cout << "Chargé " << usersToAdd.size() << " utilisateur(s) depuis le fichier.\n";
  return static_cast<int>(usersToAdd.size());
}

bool FileManager::verifyBookConflict(Library &library, Book& book) {
  string title = book.getTitle();
  string author = book.getAuthor();
  string isbn = book.getISBN();
  bool isAvailable = book.getAvailability();
  string borrowerId = book.getBorrowerId();

  // Check for empty fields
  if (title.empty() || author.empty() || isbn.empty()) {
    cout << "\nErreur : Tous les champs sont requis. Veuillez réessayer." << endl;
    return false;
  }

  // Check unique ISBN
  if (library.findBookByISBN(isbn)) {
    cout << "\nErreur : Un livre avec l'ISBN " << isbn << " existe déjà. " << endl;
    return false;
  }

  // Check unique title + author
  for (Book *b : library.searchBooksByTitle(title)) {
    if (b->getAuthor() == author) {
      cout << "\nErreur : Un livre de titre (" << title
           << ") de l'auteur (" + author + ") existe déjà." << endl;
      return false;
    }
  }

  // Check for borrower ID + Availablity mismatch
  if (isAvailable && borrowerId != "") {
    cout << "\nErreur: Le livre '" << title << "' est marqué comme disponible alors qu'il est emprunté" << endl;
    return false;
  }

  if (!isAvailable && borrowerId == "") {
    cout << "\nErreur: Le livre '" << title << "' est marqué comme indisponbile alors qu'il n'est pas emprunté" << endl;
    return false;
  }

  // Check for existing users
  if (borrowerId != "" && library.findUserById(borrowerId) == NULL) {
    cout << "\nErreur: L'utilisateur " << borrowerId << " n'existe pas" << endl;
    return false;
  }

  return true;
}

bool FileManager::verifyUserConflict(Library &library, User &user) {
  string name = user.getName();
  string userId = user.getUserId();
  vector<string> borrowedBooks = user.getBorrowedBooks();

  // Check for empty fields
  if (name.empty() || userId.empty()) {
    cout << "\nErreur : Tous les champs sont requis. Veuillez réessayer." << endl;
    return false;
  }

  // Check unique user ID
  if (library.findUserById(userId)) {
    cout << "\nErreur : Un utilisateur avec l'ID " << userId << " existe déjà. " << endl;
    return false;
  }

  for (const string &isbn : borrowedBooks) {
    // Check for existing books
    Book *book = library.findBookByISBN(isbn);
    if (book == NULL) {
      cout << "\nErreur: Le livre avec l'ISBN " << isbn << " n'existe pas" << endl;
      return false;
    }

    // Check for borrowed book + Availablity mismatch
    if (!book->getAvailability()) {
      cout << "\nErreur: Le livre '" << book->getTitle() << "' est déjà emprunté" << endl;
      return false;
    }
  }

  return true;
}
