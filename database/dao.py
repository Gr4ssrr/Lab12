from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    @staticmethod
    def get_magazzini():
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM magazzino")
        result = [Magazzino(**row) for row in cursor]
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_rotte(anno):
        conn = DBConnect.get_connection()
        if conn is None:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM rotta WHERE anno <= %s", (anno,))
        result = [Rotta(**row) for row in cursor]
        cursor.close()
        conn.close()
        return result
