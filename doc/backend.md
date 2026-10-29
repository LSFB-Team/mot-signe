# Backend Documentation

The backend of GiveMeASign provide a set of API for the chrome extension along with a web interface allowing the users to manage their data in the app. The architecture of the backend and its components are introduced in this documentations.

## Start the Server

To start the backend in development, you have to install the python dependencies. It is recommended to use a [virtualenv](https://docs.python.org/3/library/venv.html). The command to install the dependencies is :

```
python -m pip install -r ./backend/requirements.txt
```

Once installed, you can run the backend using those commands :
```
cd ./backend
uvicorn app.main:app --reload
```

## Web Pages

The `html` templates for the webpages are located in the `templates` folder of the backend. The existing pages are the following :

- **home** : The home page of the application
- **signs_page**: display all the signs recorded by one user

Reusable components are shared between those pages. They are located in the `templates/components` folder.

The stylesheets and the scripts required by the templates are located un the `static` folder.

## Database

The backend uses [sql-alchemy](https://www.sqlalchemy.org/) as its ORM. The models for the various tables are defined in `app/models`. The existing models are the following:
- **user**: represents a user of the application
- **sign_recording**: represents the recording of a sign performed by a user
- **group_model**: A group connect user togethers. Users from the same groups can share their signs.