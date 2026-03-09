
# Immersio AI

Brief description of your project.

## Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

## Understand Django

https://www.djangoproject.com/start/
https://docs.djangoproject.com/en/5.0/intro/tutorial01/

## Setup

### Prerequisites

What things you need to install the software and how to install them:

- Python 3.12.x
- pip (Python package manager)

### Installing

A step-by-step series of examples that tell you how to get a development environment running.

#### Clone the Repository

```bash
git clone [git@github.com:Immersio-io/immersio_ai.git]
cd [immersio_ai]
```


#### Setup Virtual Environment

Create a virtual environment in the project directory:

```bash
python -m venv .venv
```

Activate the virtual environment:

- On Windows:
  ```bash
  .venv\Scripts\activate
  ```

- On Linux/macOS:
  ```bash
  source .venv/bin/activate
  ```
#### Create .env File
A developer will share the environment with you in  a secure manner.
Set ENVIRONMENT variable to 'development' in order to speed up your development times (and save money).

#### Install Dependencies

Install all dependencies using the `requirements_*.txt` file:
* includes dev (dev env), stg (staging env) and prod (prod env)

```bash
pip install -r requirements_*.txt
```

#### Running the Application

Make sure your Python Interpreter points to you `.env` folder


```bash
python manage.py runserver
```




#### Testing the Application
Make sure your Python Interpreter points to you `.env` folder

```bash
python manage.py test -v 2 #2 is version that help to log function name and modules related
```

#### Testing coverage with unittest
```bash
python -m coverage run -m unittest # to gather info
python -m coverage html  # to generate report into HTML file
```


#### Testing in Pycharm
from pycharm, 

configure the tests as follows

`script path`: [path to manage.py]
`Parameters`: test api

Make sure your Python Interpreter points to you `.env` folder



### Deactivating the Virtual Environment

When you're done, you can deactivate the virtual environment:

```bash
deactivate
```
