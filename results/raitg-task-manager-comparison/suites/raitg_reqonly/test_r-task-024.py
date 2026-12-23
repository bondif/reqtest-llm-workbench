from app import engine
from sqlalchemy import inspect
insp = inspect(engine)
assert 'tasks' in insp.get_table_names(), "tasks table not found after startup"

from app import engine
from sqlalchemy import MetaData
md = MetaData()
try:
    md.create_all(engine)
except Exception as e:
    assert isinstance(e, Exception), "Expected exception when creating schema with empty metadata"
else:
    assert False, "Expected exception but none raised"

from app import engine
from sqlalchemy import inspect
insp = inspect(engine)
columns = insp.get_columns('tasks')
expected = {
    'id': 'Integer',
    'title': 'String',
    'description': 'String',
    'status': 'String',
    'created_at': 'DateTime'
}
for col in columns:
    name = col['name']
    col_type_name = type(col['type']).__name__
    assert name in expected, f"Unexpected column {name}"
    assert col_type_name == expected[name], f"Column {name} type mismatch: expected {expected[name]}, got {col_type_name}"
