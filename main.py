"""Desktop entry point for ResearchYar."""

import database
from gui.dashboard import ResearchYarApp


def main():
    database.initialize_database()
    app = ResearchYarApp()
    app.mainloop()


if __name__ == "__main__":
    main()
