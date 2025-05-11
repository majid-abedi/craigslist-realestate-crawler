import json
from abc import ABC, abstractmethod
from mongo import MongoDataBase
import logging
import os


class BaseStorage(ABC):

    @abstractmethod
    def store(self, data, filename, *args):
        pass

    @abstractmethod
    def load(self, *args, **kwargs):
        pass


class MongoStorage(BaseStorage):
    def __init__(self):
         self.mongo = MongoDataBase()

    def load(self, collection_name, query=None):
        try:
            collection = self.mongo.database[collection_name]
            cursor = collection.find(query or {})
            data = list(cursor)
            logging.info(f"Loaded {len(data)} documents from {collection_name}")
            return data
        except Exception as e:
            logging.error(f"Error loading data from {collection_name}: {e}")
            return []

    def store(self, data, collection, *args):
        try:
            collection = getattr(self.mongo.database, collection)
            if isinstance(data, list) and len(data) > 1:
                collection.insert_many(data)
                logging.info(f"Stored {len(data)} documents in {collection.name}")
            else:
                collection.insert_one(data)
                logging.info(f"Stored one document in {collection.name} with post_id: {data.get('post_id', 'N/A')}")
        except Exception as e:
            logging.error(f"Error storing data in {collection.name}: {e}")


    def update_flag(self, link):
        try:
            result = self.mongo.database.Advertisement_Link.find_one_and_update(
                {'_id': link['_id']},
                {'$set': {'flag': True}}
            )
            if result:
                logging.info(f"Updated flag for link with ID: {link['_id']}")
            else:
                logging.warning(f"No document found with ID: {link['_id']}")
        except Exception as e:
            logging.error(f"Error updating flag: {e}")

    def update_advlink(self):
        try:
            self.mongo.database.Advertisement_Link.update_many(
                {'flag': False},
                {'$set': {'flag': True}}
            )
            logging.info("Updated all advertisement links with flag=False")
        except Exception as e:
            logging.error(f"Error updating advertisement links: {e}")


class FileStorage:
    def __init__(self):
        self.new_link = list()

    def load(self, collection_name, filter_data=None):
        file_path = f'data/adv/{collection_name}.json'
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                links = json.loads(f.read())
            self.new_link = links
            return links
        else:
            return []

    def delete_obsolete(self, obsolete_link):
        for rm in self.new_link:
            if rm == obsolete_link:
                self.new_link.remove(rm)
                print(f"{obsolete_link['url']} is DELETED")

    def update_advlink(self):
        with open('data/adv/Advertisement_Link.json', 'w') as f:
            f.write(json.dumps(self.new_link, indent=4))
        print('***** Advertisement_Link has been UPDATED ****')

    def update_flag(self, finished_link):
        for fl in self.new_link:
            if fl == finished_link:
                fl['flag'] = True

    def store(self, data, filename, *args):
        file_path = f'data/adv/{filename}.json'


        existing_data = []
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                existing_data = json.loads(f.read())


        if isinstance(data, list):
            existing_data.extend(data)
        else:
            existing_data.append(data)


        with open(file_path, 'w') as f:
            f.write(json.dumps(existing_data, indent=4))
        print(f'{filename} was CREATED')
