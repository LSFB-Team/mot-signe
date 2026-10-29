# Give Me a Sign V2

This repository contains the code for the GiveMeASign chrome extension providing a tool to find the translation of a word into the french belgian sign language. 
This document contains information about the development of the project and how to contribute to it.

## Components

The application is made of the following component :

- **Web Interface** : The user interface of the application developped using [Sveltekit](https://kit.svelte.dev/)
- **REST API** : Contains all the business logic of the application. Provide endpoints for the web-interface and the extension. The API is coded in [FastAPI](https://fastapi.tiangolo.com/)
- **Chrome Extension** : Add interactivity to the page browsed by the user. The extension is developped in [Svelte](https://svelte.dev/)
- **Meïlisearch** : Search engine for the dictionary. This uses [meïlisearch](https://www.meilisearch.com/) and [meili-sync](https://github.com/long2ice/meilisync) for database sync.

## Contribute to the website

This section explain how to contribute to the website developed with [Sveltekit](https://kit.svelte.dev/). 

### Environment

To run and test the website you'll need :
- [Docker](https://docs.docker.com/engine/install/)
- [npm](https://www.npmjs.com/) 

### Run locally

## Run the frontend

Ensure that [NodeJS](https://nodejs.org/en) is installed on your machine. We recommand to use [pnpm](https://pnpm.io/fr/) as package manager. 

Install the dependencies of the project with :
```
cd frontend
pnpm install
```

To launch the frontend server run :
```
pnpm run dev
```

This will activate the hot reload which is handy for development.

To run the database and the API to test your website you can run :
```
docker compose --profile backend up
```



## Contribute to the API

This section explain how to contribute to the REST API.


## Development 

The backend consist of an API code in python using the [fastapi](https://fastapi.tiangolo.com/) framework. The dependencies for the backend are located in `requirements.txt` file. We recommand you to create a [virtual environment](https://docs.python.org/3/library/venv.html) before installing the dependencies with the command :

```
pip install -r ./backend/requirements.txt
```

Once the dependencies are installed, you can run the api with the command :

```
cd ./backend
fastapi run app/main.py
``` 

To run the **chrome extension** you first need to install all the node dependencies. The package manager chosen is [pnpm](https://pnpm.io/fr/). To install the dependencies you need to run the following command :

```
cd chrome_extension
pnpm i
```

Once all the dependencies are installed, you can build the extension using the command `pnmp run build`. This will create a `dist` file containing the extension. This project only supports the creation of Chrome extensions. 

To integrate the extension into your browser, navigate to [`chrome://extensions`](chrome://extensions) and activate the developer mode. Click on the `load unpacked` button and select the `dist` folder. The app is added to the browser and you can refresh it after each build to have the last version.

Make sure that the backend is running before using it. 

