import re
import sys

with open('app.py', 'r', encoding='utf-8') as f:
    app_code = f.read()

# 1. Add 'g' to flask import if not there
if 'from flask import ' in app_code and ' g,' not in app_code and ' g ' not in app_code:
    app_code = app_code.replace('from flask import Flask', 'from flask import Flask, g')

# 2. Add before_request and teardown_request
db_management_code = """
@app.before_request
def before_request():
    g.db = get_db_connection()
    if g.db:
        g.cursor = g.db.cursor(dictionary=True)
    else:
        g.cursor = None

@app.teardown_request
def teardown_request(exception):
    db_conn = getattr(g, 'db', None)
    if db_conn is not None:
        db_conn.close()
"""

# Find place to insert
if '@app.before_request' not in app_code:
    # insert after the first app routes
    # Actually just insert it after 'lawgyan_assistant = LawGyanAssistant()'
    parts = app_code.split('lawgyan_assistant = LawGyanAssistant()')
    app_code = parts[0] + 'lawgyan_assistant = LawGyanAssistant()\n' + db_management_code + parts[1]

# 3. Replace cursor with g.cursor and db.commit() with g.db.commit() inside routes
# Simply replacing \bcursor\b with g.cursor except where it's globally defined.
# I'll manually replace the route variables.
def repl(m):
    return 'g.cursor'

app_code = re.sub(r'(?<!def get_)cursor(?=\.execute|\.fetchone|\.fetchall|\.lastrowid)', 'g.cursor', app_code)
app_code = re.sub(r'\bdb\.commit\(\)', 'g.db.commit()', app_code)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(app_code)

print("Migrated globals to Flask `g`")
