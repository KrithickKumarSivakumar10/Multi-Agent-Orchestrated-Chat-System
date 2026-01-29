# models.py
from database.db import get_db_connection


def add_agent(name, system, description):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO agents (name, system, description) VALUES (?, ?, ?)",
        (name, system, description)
    )
    conn.commit()
    conn.close()


def get_all_agents():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name, system, description FROM agents")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_agent_by_name(name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name, system, description FROM agents WHERE name = ?",
        (name,)
    )
    row = cursor.fetchone()
    conn.close()
    return row
def update_agent(old_name, new_name, system, description):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE agents
        SET name = ?, system = ?, description = ?
        WHERE name = ?
    """, (new_name, system, description, old_name))

    cursor.execute("""
        UPDATE conversations
        SET agent_name = ?
        WHERE agent_name = ?
    """, (new_name, old_name))

    conn.commit()
    conn.close()


def save_message(agent_name, role, content):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO conversations (agent_name, role, content) VALUES (?, ?, ?)",
        (agent_name, role, content)
    )
    conn.commit()
    conn.close()


def delete_agent(name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM conversations WHERE agent_name = ?", (name,))
    cursor.execute("DELETE FROM agents WHERE name = ?", (name,))
    conn.commit()
    conn.close()
