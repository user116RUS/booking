import os

from dotenv import load_dotenv
from pymongo.mongo_client import MongoClient
from typing import *  # need to import only neccessary modules

# from settings import DATABASE_NAME


load_dotenv()

uri = os.getenv("URL")

client = MongoClient(uri)

db = client["db_0"]  # нужно починить импорт из settings.p
user_info_collection = db["users"]
services_collection = db["services"]
products_collection = db["products"]


def get_or_create(userid: int) -> list:
    """
    Function to either retrieve customer info based on the provided userid, or create a new customer entry in the database if it does not exist.
    Parameters:
        userid: int - the unique identifier for the customer
    Returns:
        list - the customer information
    """
    try:
        user_info_collection.insert_one(
            {
                "_id": userid,
                "phone_num": str(),
                "prepay": list(),
                "goods": list(),
                "info": str(),
                "messages_history": list()

            }
        )
        find_result = user_info_collection.find({"_id": userid})[0]
        return find_result
    except:
        find_result = user_info_collection.find({"_id": userid})[0]
        return find_result


def update_data(userid: int, key_name: str, new_data: Any) -> None:
    """
    Updates the data for a specific customer in the user_info_collection.

    Args:
        userid (int): The customer ID.
        key_name (str): The name of the key to be updated.
        new_data (Any): The new data to be set for the specified key.

    Returns:
        None
    """
    try:
        user_info_collection.update_one(
            {"_id": userid},
            {"$set":
                {
                    key_name: new_data
                }
             }
        )
    except:
        get_or_create(userid)
        return update_data(userid, new_data)


def get_data() -> id:
    """
    Get data from the user_info_collection and return distinct _id values.
    """
    return user_info_collection.distinct("_id")


def create_by_pk(_id: str) -> None:
    """
    Function to create a new document in the services collection by primary key.

    Args:
        _id (str): The primary key for the new document.

    Returns:
        None
    """
    try:
        services_collection.insert_one(
            {
                "_id": _id,
                "photo": str(),
                "time": str(),
                "price": str(),
                "calendar_url": str(),
                "callback_data": str(),
            }
        )
        return None
    except Exception as e:
        ...


def get_the_value(_id: str, value_name: str) -> str:
    """
    Get the value of a specific field from a document in the services collection.

    Parameters:
        _id (str): The identifier of the document.
        value_name (str): The name of the field whose value is to be retrieved.

    Returns:
        str: The value of the specified field.
    """
    try:
        find_result = services_collection.find({"_id": _id})[0][value_name]
        return find_result
    except Exception as e:
        create_by_pk(_id)


def change_the_value(_id: str, value_name: str, new_value: str) -> None:
    """
    Updates a value in the services collection for a given _id. If the _id does not exist, it creates a new document and sets the value.

    Args:
        _id (str): The identifier of the document to update.
        value_name (str): The name of the value to update.
        new_value (str): The new value to set.

    Returns:
        None
    """
    try:
        services_collection.update_one(
            {"_id": _id},
            {"$set":
                {
                    value_name: new_value
                }
             }
        )
    except:
        create_by_pk(_id)
        return change_the_value(_id, new_value)


def create_product(_id: str) -> None:
    """
    Function to create a new document in the products collection by id or primary key.

    Args:
        _id (str): The primary key for the new document.

    Returns:
        None
    """
    try:
        products_collection.insert_one(
            {
                "_id": _id,
                "name": str(),
                "description": str(),
                "price": str(),
                "photo_path": str(),
                "callback_data": str(),
            }
        )
        return None
    except Exception as e:
        ...


def change_product_value(_id: str, value_name: str, new_value: str) -> None:
    """
    Updates a value in the products collection for a given _id. If the _id does not exist, it creates a new document and sets the value.

    Args:
        _id (str): The identifier of the document to update.
        value_name (str): The name of the value to update.
        new_value (str): The new value to set.

    Returns:
        None
    """
    try:
        products_collection.update_one(
            {"_id": _id},
            {"$set":
                {
                    value_name: new_value
                }
             }
        )
    except Exception as e:
        create_product(_id)
        return change_product_value(_id, value_name, new_value)


def get_product_value(_id: str, value_name: str) -> str:
    """
    Get the value of a specific field from a document in the products collection.

    Parameters:
        _id (str): The identifier of the document.
        value_name (str): The name of the field whose value is to be retrieved.

    Returns:
        str: The value of the specified field.
    """
    try:
        find_result = products_collection.find({"_id": _id})[0][value_name]
        return find_result
    except Exception as e:
        create_product(_id)
        return get_product_value(_id, value_name)
