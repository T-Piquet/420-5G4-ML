def test_add_and_list_book(service):
    assert service.add_book("L'Étranger", "Albert Camus", "111")

    books = service.list_books()
    assert len(books) == 1
    assert books[0].title == "L'Étranger"
    assert books[0].author == "Albert Camus"
    assert books[0].isbn == "111"
    assert books[0].is_available is True
    assert books[0].borrower_id == ""

    # Même ISBN et même titre + auteur sont refusés.
    assert not service.add_book("Autre titre", "Autre auteur", "111")
    assert not service.add_book("L'Étranger", "Albert Camus", "222")
    assert len(service.list_books()) == 1


def test_checkout_and_return(service):
    assert service.add_book("L'Étranger", "Albert Camus", "111")
    assert service.add_user("Émile", "u1")

    assert service.checkout("111", "u1")
    assert service.list_books()[0].is_available is False
    assert service.list_books()[0].borrower_id == "u1"
    assert service.list_users()[0].borrowed_books == ("111",)

    assert not service.checkout("111", "u1")

    assert service.return_book("111")
    assert service.list_books()[0].is_available is True
    assert service.list_users()[0].borrowed_books == ()
    assert not service.return_book("111")


def test_statistics(service):
    assert service.add_book("L'Étranger", "Albert Camus", "111")
    assert service.add_book("La Peste", "Albert Camus", "222")
    assert service.add_user("Émile", "u1")
    assert service.checkout("111", "u1")

    stats = service.stats()
    assert stats.users == 1
    assert stats.available_books == 1
    assert stats.borrowed_books == 1


def test_csv_import_export(service, tmp_path):
    books_csv = tmp_path / "import_books.csv"
    books_csv.write_text(
        "title,author,isbn,isAvailable,borrowerId,\n"
        "La Peste,Albert Camus,222,1,\n",
        encoding="utf-8",
    )
    assert service.import_books(books_csv) == 1

    users_csv = tmp_path / "import_users.csv"
    users_csv.write_text(
        "name,userId,borrowedBooks,\nÉmile,u1,\n",
        encoding="utf-8",
    )
    assert service.import_users(users_csv) == 1

    assert service.export_books(tmp_path)
    exported_books = next(tmp_path.glob("books_*.csv"))
    assert exported_books.read_text(encoding="utf-8").splitlines() == [
        "title,author,isbn,isAvailable,borrowerId,",
        "La Peste,Albert Camus,222,1,",
    ]

    assert service.export_users(tmp_path)
    exported_users = next(tmp_path.glob("users_*.csv"))
    assert exported_users.read_text(encoding="utf-8").splitlines() == [
        "name,userId,borrowedBooks,",
        "Émile,u1,",
    ]


def test_save_and_load_round_trip(service, tmp_path):
    assert service.add_book("Le Mythe de Sisyphe", "Albert Camus", "333")
    assert service.add_user("Albert", "u1")
    assert service.checkout("333", "u1")

    assert service.save()
    assert (tmp_path / "books.txt").read_text(encoding="utf-8").strip() == (
        "Le Mythe de Sisyphe|Albert Camus|333|0|u1"
    )
    assert (tmp_path / "users.txt").read_text(encoding="utf-8").strip() == (
        "Albert|u1|333"
    )

    reloaded = type(service)(tmp_path)
    assert reloaded.list_books()[0].is_available is False
    assert reloaded.list_books()[0].borrower_id == "u1"
    assert reloaded.list_users()[0].borrowed_books == ("333",)
