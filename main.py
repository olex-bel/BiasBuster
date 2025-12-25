from dotenv import load_dotenv
from application import Application
from config.loader import load_config

def main():
    load_dotenv()
    config = load_config('config.toml')
    app = Application(config=config)
    app.mainloop()

if __name__ == '__main__':
    main()