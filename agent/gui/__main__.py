from gui.app import LibraryApp
from gui.service import LibraryService


def main():
    service = LibraryService()
    app = LibraryApp(service)
    app.mainloop()


if __name__ == "__main__":
    main()
