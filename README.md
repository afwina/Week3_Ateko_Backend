How to install dependencies
- Run 'pip install -r requirements.txt' 

How to configure the database
- Install MySQL. Open Ateko_Db and run the file.

How to run the application
- Rename .env.example to .env
- Change the DB_PASSWORD in .env to SQL root user password.
- Run 'uvicorn main:app --reload'
- Open http://127.0.0.1:8000/docs for Swagger Page

Briefly explain in your README why cursor-based pagination scales better than offset pagination:
Offset pagination does not 'skip' the rows it is offset by. If offset is 100, those 100 rows are still scalled before being discarded. 
The larger the database, the larger the offset and the more resources are wasted, which is why it scales poorly. On the other hand, 
cursor based pagination uses a marker to skip ahead and retrieve rows. It does not have to waste resources reading previous rows.