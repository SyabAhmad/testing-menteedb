from menteedb import MenteeDB

db = MenteeDB(base_path="./test_data/db")


def creatTable(tablePerams):
    try:
        db.create_table(
            table_name=tablePerams["name"],
            fields=tablePerams["fields"],
            vector_field=tablePerams["content"],
        )
        print(f"Table '{tablePerams['name']}' created successfully.")

    except Exception as e:
        print(f"Error creating table '{tablePerams['name']}': {e}") 


def insertData(tableName, data):
    try:
        db.insert(tableName, data)
        print(f"Data inserted into table '{tableName}' successfully.")

    except Exception as e:
        print(f"Error inserting data into table '{tableName}': {e}")


def queryData(tableName, query):
    try:
        results = db.find(tableName).select(query).execute()
        print(f"Query results from table '{tableName}':")
        for result in results:
            print(result)

    except Exception as e:
        print(f"Error querying data from table '{tableName}': {e}")


# lets create table
tablePerams = {
    "name": "test_table",
    "fields": {"content": "str", "metadata": "str"},
    "content": "content",
}

creatTable(tablePerams)

# lets insert data

data = {
    "content": "This is a test content.",
    "metadata": "Test metadata information.",
}
insertData("test_table", data)

# lets query data
queryData("test_table", "metadata")
