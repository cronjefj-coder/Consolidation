# Consolidation Capstone
# News NewsMoose Application
## Getting Started

This document provides guidance on how to setup and run News.

## Prerequisites

Python 3.14 is required to be installed on your system.

## Local setup

Take note that this setup is for a Windows operating system using command prompt. If you have a MacOS or Linux setup, the commands will differ. Please refer to MacOS or Linux terminal documentation for equivalent commands. Clone the github repository for the application.

1. **Clone Github repository**

To access/download the project, clone ```https://github.com/cronjefj-coder/Consolidation``` github repository and store the project in your preferred project folder.

2. **Setup an isolated Python virtual environment:**

To setup a virtual environment on your system, navigate to your project directory where the github repository is stored and use the following command in command prompt.
```cmd
python -m venv env_name
```

To activate the environment,  run
```cmd
env_name\Scripts\activate
```
Ensure that you are within the directory where the environment was created.

Once the virtual environment is active, install the required packages

```cmd
pip install -r requirements.txt
```

3. **Assignment security setup**

In the django settings file, certain security items has been removed and needs to be added by using a ```.env```file. Inside the repository, create a .env file and copy the text from ```environment.txt``` file into the ```.env``` file. NOTE the ```.env``` file must be created in the same directory as the ```manage.py``` file. This will allow the setup to pull the required variables into the django settings file.

For the ```SECURITY_KEY``` you need to generate you own django security key by running:

```cmd
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the generated security key into the environment veriable.

Take note that if you have restrictions on your local computer and cannot run MariaDB, the application can run SQLite. For local setup, change the database engine to:

```
DB_ENGINE=django.db.backends.sqlite3
```

The remaining database variables will not be required for SQLite.

If you can run MariaDB, follow the instructions below.

This is the setup for using MariaDB as a datbase. From the command prompt, log in to the MariaDB command line as a root user with your password.

```cmd
mysql -u root -p
```

Once you are logged in, enter the following query to create the database:

```sql
CREATE DATABASE your_database_name CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

You can replace 'your_database_name' with any name you want as a database name. Once you have created the database, update the database settings inside the .env file. Also update the DB_ENGINE as stated.

```
DB_ENGINE=django.db.backends.mysql
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_password
DB_ROOT_PASSWORD=your_root_password
DB_HOST=localhost
DB_PORT=3306
```

4. **Running the application locally**

After configuring the ```.env``` file, first apply the following before running the application.

Database migrations:

```cmd
pyhton manage.py migrate
```

Create the application groups:

```cmd
python manage.py group_setup
```

If you want to use django administrator portal (optional):

```cmd
python manage.py createsuperuser
```

Finally, run the application:

```cmd
python manage.py runserver
```

Access the application from your browser:

```
http://127.0.0.1:8000/
```

4. **Running the application with Docker**

Ensure you have docker desktop installed and run docker desktop. 

Firstly, for Docker, your ```.env``` file needs to be updated with the following (keep the SECURITY_KEY and DEBUG):

```
DB_ENGINE=django.db.backends.mysql
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_password
DB_ROOT_PASSWORD=your_root_password
DB_HOST=db
DB_PORT=3306
```

Replace the placeholders with your cridentials. NOTE: The database hostname is db because this the the MariaDB service name in the Docker Compose file.

In command prompt, ensure you are in the directory where ```docker-compose.yml``` is located, then run:

```cmd
docker-compose up --build -d
```

Open a new terminal and run the following commands. Ensure the container is running.

```cmd
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py group_setup
```

If you want to access django administrator interface, you can create a super user by running:

```cmd
docker-compose exec web python manage.py createsuperuser
```

Once the setup is complete you can run the application from a browser using the following URL:

```http://localhost:8000/```

If you are done with the application, stop the containers using:

```cmd
docker-compose down
```

Take note, if you want to remove the MariaDB database volume as well, use:

```cmd
docker-compose down -v
```

Take note that this will remove all the data stored in the database in Docker as well.

