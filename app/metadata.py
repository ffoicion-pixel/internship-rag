from contextlib import closing
import sqlite3


def read_rows(vs):
    database = vs.path / "chroma.sqlite3"
    query = """
        SELECT em.id, e.embedding_id, em.key,
               COALESCE(em.string_value, em.int_value, em.float_value, em.bool_value) AS value
        FROM embedding_metadata AS em
        JOIN embeddings AS e ON e.id = em.id
        JOIN segments AS s ON e.segment_id = s.id
        JOIN collections AS c ON c.id = s.collection
        WHERE c.name = ? AND em.key <> 'chroma:document'
        ORDER BY em.id, em.key
    """
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as conn:
        return conn.execute(query, (vs.collection.name,)).fetchall()
