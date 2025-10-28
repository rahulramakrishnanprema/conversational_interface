from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from typing import List, Dict, Any, Optional
import json


class MongoDBService:
    def __init__(
        self,
        connection_string: str,
        database_name: str,
        allowed_collections: List[str]
    ):
        self.connection_string = connection_string
        self.database_name = database_name
        self.allowed_collections = [c.strip() for c in allowed_collections if c.strip()]
        self.client = None
        self.db = None

        if self.connection_string and self.database_name:
            try:
                self.client = MongoClient(self.connection_string)
                self.db = self.client[self.database_name]
            except Exception as e:
                print(f"MongoDB connection error: {e}")

    def check_connection(self) -> bool:
        if self.client is None:
            return False
        try:
            self.client.admin.command('ping')
            return True
        except ConnectionFailure:
            return False

    def get_allowed_collections(self) -> List[str]:
        return self.allowed_collections

    def get_collections_info(self) -> Dict[str, Any]:
        collections_info = {}

        if self.db is None:
            return collections_info

        for collection_name in self.allowed_collections:
            try:
                collection = self.db[collection_name]
                sample_doc = collection.find_one()

                if sample_doc:
                    sample_doc.pop('_id', None)
                    collections_info[collection_name] = sample_doc
                else:
                    collections_info[collection_name] = {}
            except Exception as e:
                print(f"Error getting info for collection {collection_name}: {e}")
                collections_info[collection_name] = {}

        return collections_info

    def get_collection_schema(self, collection_name: str) -> Dict[str, Any]:
        if collection_name not in self.allowed_collections:
            raise ValueError(f"Collection '{collection_name}' is not allowed")

        if self.db is None:
            return {}

        try:
            collection = self.db[collection_name]
            sample_doc = collection.find_one()

            if sample_doc:
                sample_doc.pop('_id', None)
                return self._analyze_document_schema(sample_doc)
            return {}
        except Exception as e:
            print(f"Error getting schema for {collection_name}: {e}")
            return {}

    def _analyze_document_schema(self, doc: Dict[str, Any]) -> Dict[str, str]:
        schema = {}
        for key, value in doc.items():
            schema[key] = type(value).__name__
        return schema

    def query_collection(
        self,
        collection_name: str,
        filter_query: Optional[Dict[str, Any]] = None,
        limit: int = 10,
        projection: Optional[Dict[str, int]] = None
    ) -> List[Dict[str, Any]]:
        if collection_name not in self.allowed_collections:
            raise ValueError(f"Collection '{collection_name}' is not allowed")

        if self.db is None:
            return []

        try:
            collection = self.db[collection_name]

            if filter_query is None:
                filter_query = {}

            cursor = collection.find(filter_query, projection).limit(limit)

            results = []
            for doc in cursor:
                doc['_id'] = str(doc['_id'])
                results.append(doc)

            return results
        except Exception as e:
            print(f"Error querying collection {collection_name}: {e}")
            return []

    def count_documents(
        self,
        collection_name: str,
        filter_query: Optional[Dict[str, Any]] = None
    ) -> int:
        if collection_name not in self.allowed_collections:
            raise ValueError(f"Collection '{collection_name}' is not allowed")

        if self.db is None:
            return 0

        try:
            collection = self.db[collection_name]
            if filter_query is None:
                filter_query = {}
            return collection.count_documents(filter_query)
        except Exception as e:
            print(f"Error counting documents in {collection_name}: {e}")
            return 0
