"""The player's own categories for imported pictures.

Membership lives in the save file, never in the .pcolor level, so moving a picture or
deleting a category cannot touch the picture or its painting progress. A picture without
a row here is shown under "Yüklenenler".
"""

import time

MAX_NAME_LENGTH = 24  # category tabs share one width, so a long name would widen them all
_PREFIX = 'user:'


def category_key(category_id):
    """The collection key of a user category; it can never equal a built-in category name."""
    return f'{_PREFIX}{category_id}'


def is_user_category(key):
    return isinstance(key, str) and key.startswith(_PREFIX)


def category_id(key):
    return int(key[len(_PREFIX):]) if is_user_category(key) else None


def clean_name(name, taken=(), fold=str.casefold):
    """Collapse spaces and validate; ``taken`` holds the names already on screen."""
    name = ' '.join(str(name).split())
    if not name:
        raise ValueError('Kategori adı boş olamaz.')
    if len(name) > MAX_NAME_LENGTH:
        raise ValueError('Kategori adı çok uzun.')
    if fold(name) in {fold(other) for other in taken}:
        raise ValueError('Bu isimde bir kategori zaten var.')
    return name


def list_categories(database):
    """[(id, name)] in the order they were created."""
    with database.connect() as con:
        return con.execute('SELECT id,name FROM user_categories ORDER BY id').fetchall()


def create(database, name):
    with database.connect() as con:
        return con.execute('INSERT INTO user_categories (name,created_at) VALUES (?,?)',
                           (name, time.time())).lastrowid


def rename(database, id, name):
    with database.connect() as con:
        con.execute('UPDATE user_categories SET name=? WHERE id=?', (name, id))


def delete(database, id):
    """Remove the category only; its pictures fall back to "Yüklenenler" with their progress."""
    with database.connect() as con:
        con.execute('DELETE FROM user_categories WHERE id=?', (id,))


def memberships(database):
    """{painting id: category id}"""
    with database.connect() as con:
        return dict(con.execute('SELECT painting_id,category_id FROM user_category_paintings'))


def assign(database, painting_id, id):
    """Move an imported picture; ``None``, or a category deleted meanwhile, means "Yüklenenler"."""
    if painting_id.startswith('sample-'):
        raise ValueError('Hazır koleksiyon resimleri taşınamaz')
    with database.connect() as con:
        con.execute('DELETE FROM user_category_paintings WHERE painting_id=?', (painting_id,))
        con.execute('INSERT INTO user_category_paintings SELECT ?,id FROM user_categories WHERE id=?',
                    (painting_id, id))
