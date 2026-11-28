import database
from models import Resource

def add_resource(title, author, year_of_publication, source_type, study_status):

    resource = Resource(
        resource_id=None,
        title=title,
        source_type=source_type,
        study_status=study_status,
        author=author,
        year_of_publication=year_of_publication
        )

    resource_id = database.insert_resource(resource)

    return resource_id


def get_resources():

    return database.get_all_resources()


def update_resource(resource):
    
    return database.update_resource(resource)


def delete_resource(resource_id):
    
    return database.delete_resource(resource_id)


def add_note(resource_id, content):
    content = content.strip()

    if not content:
        raise ValueError("متن یادداشت نمی‌تواند خالی باشد.")

    return database.insert_note(resource_id, content)


def get_notes(resource_id):
    return database.get_notes_by_resource(resource_id)


def update_note(note_id, resource_id, content):
    content = content.strip()

    if not content:
        return False

    return database.update_note(note_id, resource_id, content)


def delete_note(note_id, resource_id):
    return database.delete_note(note_id, resource_id)


def get_resources_count():
    return database.get_resources_count()


def get_notes_count():
    return database.get_notes_count()


def get_completed_resources_count():
    return database.get_completed_resources_count()

def get_resource_statistics():
    return database.get_resource_statistics()
