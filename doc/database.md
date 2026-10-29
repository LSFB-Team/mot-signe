# Database

Give Me A Sign uses a [PostgreSQL database](https://www.postgresql.org/) to store all the data related to the application.

## Database Schema

You can consult the schema of the database in the folder `./database/doc`

## Working with the database

For development purpose, the application will run with an in memory database by defaults. If you want to use a persistent database, you can run the `docker-compose`file using :
```
docker compose up --build
```
This will run the backend on port `8000` and the database on port `5432`. A [database management interface](https://www.adminer.org/) will also be available on port `8080`.

## Loading Lexicon

The `scripts` folder contains python script for extracting lexicon data from the [corpus lsfb](https://www.corpus-lsfb.be/) and the [dicto](https://dicto.lsfb.be/) website. Once obtained, you can inject the JSON in the database.
