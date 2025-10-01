import pymongo, os, sys, importlib
import pandas as pd

class MongoDBClient:
    def __init__(self, hostname: str, port: int, db_name: str):

        self.hostname = hostname
        self.port = port
        self.client = pymongo.MongoClient(self.hostname, self.port)
        self.db = self.client[db_name]

    def get_databases(self):
        return self.client.list_database_names()

    def get_collections(self):
        return self.db.list_collection_names()
    
    def get_collection_content(self, collection_name:str) -> list:
        return list(self.db[collection_name].find())
    
    def insert_row_collection(self, collection_name: str, row_dict: dict):
        self.db[collection_name].insert_one(row_dict)
        #print("Row added to collection!")

    def read_file(self, file_path: str, file_extension: str, python_var=None, python_parent_dir=None) -> list:
        ###
        #We check the extension for as certain file types can be read with quicker methods
        #We also make everything lower so user input does not need to be case sensetive
        #If the file type is a python file we can specify what variable we ant much quicker
        ###
             
        if file_extension.lower() == "py":
            return self.build_python_file_list(file_path, python_var, python_parent_dir)
        elif file_extension.lower() == "csv":
            return self.build_csv_path_list(file_path)
        else:
            file_content = []
            with open (file_path, 'r') as f:
                for line in f:
                    file_content.append(line)
            return file_content
        
    def build_python_file_list(self, file_path: str, python_var=None, python_parent_dir=None) -> list:
        file_content = []
        try:
            if python_parent_dir != None:
                sys.path.append(python_parent_dir)
                module = importlib.import_module(file_path.split("/")[-1][:-3])
            else:
                module = importlib.import_module(file_path[:-3])
            print("Successfully imported python file")
        except Exception as e:
            print(f"Error importing python file: {e}")
        if python_var != None:
            var_value = getattr(module, python_var)
            if type(var_value) != list:
                file_content.append(var_value)
            else:
                return var_value  
        else:
            for var_name, var_value in module.__dict__.items():
                value_dict = {var_name: var_value}
                file_content.append(value_dict)
        return file_content

    def build_csv_path_list(self, csv_dir_path: str) -> list:
        ###
        #This function will build a list only of csv files it will ignore any
        #other file types inside the directories
        #It will also only work on a single child directory 
        ###

        full_path_list = []
        dir_list = os.listdir(csv_dir_path)
        for directory in dir_list:
            file_list = os.listdir(f"{csv_dir_path}/{directory}")
            for _file in file_list: 
                if _file[-3:] == "csv":
                    full_path_list.append(f"{csv_dir_path}/{directory}/{_file}")
        return full_path_list

    def insert_csv_collection(self, collection_name: str, csv_path: str):
        try:
            df = pd.read_csv(csv_path)
            df['Time'] = csv_path.split('/')[-2].split("_")[1]
            df['Date'] = csv_path.split('/')[-2].split("_")[0]
            csv_dict = df.to_dict(orient="records")
            for csv in csv_dict:
                #self.db[collection_name].create_index([('Symbol', 1)], unique=True)
                self.db[collection_name].insert_one(csv) 
        except Exception as e:
            print(f"{collection_name} ERROR: {e}")

    def query(self, query_filter: list, collection_name: str):

        try:
            combined_filter = {'$and': query_filter}
            result = self.db[collection_name].find(combined_filter)

            return pd.DataFrame(list(result))
        except Exception as e:
            print(f'Error: {e}')  

    def query_direct(self, query_filter: list, collection_name: str):


        #print(f"query_filters mongo_class -> {query_filter}")

        try:
            #combined_filter = {'$and': query_filter}

            #print(query_filter)
            result = self.db[collection_name].find(query_filter)
            #print(f"QUERY LIST in mongo class -> {list(result)}")
            #print(f"QUERY df in mongo class -> {pd.DataFrame(list(result))}")
            return pd.DataFrame(list(result))
        except Exception as e:
            pass #print(f'Error: {e}')
