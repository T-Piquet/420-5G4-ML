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

// Enregistre et affiche un message d'erreur.
bool FileManager::fail(const string& message) {
    lastError = message;
    cout << "\nErreur : " << message << endl;
    return false;
}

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

// Get the last error message
string FileManager::getLastError() const {
    return lastError;
}

// Create backup
vector<string> FileManager::createBackup() {
    lastError.clear();

    // Horodatage commun aux deux fichiers : MM_DD_YY_HHMMSS.
    time_t timestamp;
    char output[50];
    struct tm *datetime;

    time(&timestamp);
    datetime = localtime(&timestamp);
    strftime(output, 50, "%m_%d_%y_%H%M%S", datetime);

    vector<string> backups;
    const vector<string> sources = {booksFileName, usersFileName};

    for (const string &source : sources) {
        if (!fileExists(source)) {
            continue;
        }

        filesystem::path sourcePath(source);
        filesystem::path base = sourcePath.parent_path() /
            (sourcePath.stem().string() + "_" + output);

        // Éviter d'écraser une sauvegarde existante.
        filesystem::path destination = base.string() + ".backup";
        int suffix = 1;
        error_code existsError;
        while (filesystem::exists(destination, existsError)) {
            destination = base.string() + "_" + to_string(suffix) + ".backup";
            suffix++;
        }

        error_code ec;
        filesystem::copy_file(sourcePath, destination,
                              filesystem::copy_options::none, ec);
        if (ec) {
            lastError = "Impossible de sauvegarder " + source + " : " + ec.message();
            cout << "Erreur : " << lastError << "\n";
            return {};
        }

        backups.push_back(destination.string());
    }

    if (backups.empty()) {
        lastError = "Aucun fichier à sauvegarder.";
        cout << "Erreur : " << lastError << "\n";
        return {};
    }

    for (const string &backup : backups) {
        cout << "Sauvegarde créée : " << backup << "\n";
    }

    return backups;
}

// Import Books by CSV
int FileManager::importBooksCSV(Library &library, string csvPath) {
  lastError.clear();
  ifstream file(csvPath);

  if (!file.is_open()) {
    lastError = "Impossible d'ouvrir le fichier de livres (" + csvPath + ").";
    cout << "Erreur : " << lastError << "\n";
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
      const string reason = lastError;
      lastError = "Ligne " + to_string(lineNumber) + " : " + reason;
      cout << csvPath << ":" << "Ligne " << lineNumber << endl;
      cout << "Import interrompu : aucun livre ajouté." << endl;
      return 0;
    }

    // Doublons internes au fichier : verifyBookConflict ne voit que la bibliothèque.
    if (!isbns.insert(book.getISBN()).second ||
        !titleAuthors.insert(make_pair(book.getTitle(), book.getAuthor())).second) {
      const string reason = "livre en doublon dans le fichier.";
      lastError = "Ligne " + to_string(lineNumber) + " : " + reason;
      cout << csvPath << ":" << "Ligne " << lineNumber << endl;
      cout << "Import interrompu : " << reason << endl;
      return 0;
    }

    booksToAdd.push_back(book);
  }

  if (booksToAdd.empty()) {
    lastError = "Aucun livre à importer dans le fichier.";
    cout << lastError << endl;
    return 0;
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
  lastError.clear();
  ifstream file(csvPath);

  if (!file.is_open()) {
    lastError = "Impossible d'ouvrir le fichier d'utilisateurs (" + csvPath + ").";
    cout << "Erreur : " << lastError << "\n";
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
      const string reason = lastError;
      lastError = "Ligne " + to_string(lineNumber) + " : " + reason;
      cout << csvPath << ":" << "Ligne " << lineNumber << endl;
      cout << "Import interrompu : aucun utilisateur ajouté." << endl;
      return 0;
    }

    // Doublons internes au fichier : verifyUserConflict ne voit que la bibliothèque.
    if (!userIds.insert(user.getUserId()).second) {
      const string reason = "utilisateur en doublon dans le fichier.";
      lastError = "Ligne " + to_string(lineNumber) + " : " + reason;
      cout << csvPath << ":" << "Ligne " << lineNumber << endl;
      cout << "Import interrompu : " << reason << endl;
      return 0;
    }

    for (const string &isbn : user.getBorrowedBooks()) {
      if (!borrowedIsbns.insert(isbn).second) {
        const string reason = "livre déjà emprunté dans le fichier.";
        lastError = "Ligne " + to_string(lineNumber) + " : " + reason;
        cout << csvPath << ":" << "Ligne " << lineNumber << endl;
        cout << "Import interrompu : " << reason << endl;
        return 0;
      }
    }

    usersToAdd.push_back(user);
  }

  if (usersToAdd.empty()) {
    lastError = "Aucun utilisateur à importer dans le fichier.";
    cout << lastError << endl;
    return 0;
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
  lastError.clear();

  string title = book.getTitle();
  string author = book.getAuthor();
  string isbn = book.getISBN();
  bool isAvailable = book.getAvailability();
  string borrowerId = book.getBorrowerId();

  // Vérifier les champs obligatoires.
  if (title.empty() || author.empty() || isbn.empty()) {
    return fail("Tous les champs sont requis. Veuillez réessayer.");
  }

  // Vérifier l'unicité de l'ISBN.
  if (library.findBookByISBN(isbn)) {
    return fail("Un livre avec l'ISBN " + isbn + " existe déjà.");
  }

  // Vérifier l'unicité du titre et de l'auteur.
  for (Book *b : library.searchBooksByTitle(title)) {
    if (b->getAuthor() == author) {
      return fail("Un livre de titre (" + title +
                  ") de l'auteur (" + author + ") existe déjà.");
    }
  }

  // Vérifier la cohérence entre la disponibilité et l'emprunteur.
  if (isAvailable && borrowerId != "") {
    return fail("Le livre '" + title +
                "' est marqué comme disponible alors qu'il est emprunté.");
  }

  if (!isAvailable && borrowerId == "") {
    return fail("Le livre '" + title +
                "' est marqué comme indisponible alors qu'il n'est pas emprunté.");
  }

  // Vérifier que l'emprunteur existe.
  if (borrowerId != "" && library.findUserById(borrowerId) == nullptr) {
    return fail("L'utilisateur " + borrowerId + " n'existe pas.");
  }

  return true;
}

bool FileManager::verifyUserConflict(Library &library, User &user) {
  lastError.clear();

  string name = user.getName();
  string userId = user.getUserId();
  vector<string> borrowedBooks = user.getBorrowedBooks();

  // Vérifier les champs obligatoires.
  if (name.empty() || userId.empty()) {
    return fail("Tous les champs sont requis. Veuillez réessayer.");
  }

  // Vérifier l'unicité de l'ID utilisateur.
  if (library.findUserById(userId)) {
    return fail("Un utilisateur avec l'ID " + userId + " existe déjà.");
  }

  for (const string &isbn : borrowedBooks) {
    // Vérifier que le livre existe.
    Book *book = library.findBookByISBN(isbn);
    if (book == nullptr) {
      return fail("Le livre avec l'ISBN " + isbn + " n'existe pas.");
    }

    // Vérifier que le livre est disponible.
    if (!book->getAvailability()) {
      return fail("Le livre '" + book->getTitle() + "' est déjà emprunté.");
    }
  }

  return true;
}
