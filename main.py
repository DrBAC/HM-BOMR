from dotenv import load_dotenv
load_dotenv()

from src.ui.app import App

if __name__ == "__main__":
    App().run()
