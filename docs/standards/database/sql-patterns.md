# SQL Patterns (PostgreSQL with psycopg2)

## No ORM - Raw SQL with Safe Composition

Use `psycopg2.sql` for safe SQL construction:
```python
from psycopg2 import sql
from psycopg2.extras import RealDictCursor, Json

def create(self, table: str, data: dict) -> dict:
    columns = data.keys()
    values = [data[col] for col in columns]

    query = sql.SQL("""
        INSERT INTO {table} ({fields})
        VALUES ({placeholders})
        RETURNING *
    """).format(
        table=sql.Identifier(table),
        fields=sql.SQL(", ").join(map(sql.Identifier, columns)),
        placeholders=sql.SQL(", ").join(sql.Placeholder() * len(columns))
    )

    with self._get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, values)
            return dict(cursor.fetchone())
```

## Filter Operators

Support advanced filtering with operator suffixes:
- `__eq` — Equal (default)
- `__ne` — Not equal
- `__gt` — Greater than
- `__gte` — Greater than or equal
- `__lt` — Less than
- `__lte` — Less than or equal
- `__in` — IN clause (value must be list)

**Example:**
```python
filters = {
    "age__gte": 18,
    "status__in": ["active", "pending"],
    "created_at__lt": datetime(2025, 1, 1)
}
```

**SQL Generation:**
```python
def _build_where_clause(self, filters: dict) -> tuple:
    conditions = []
    values = []

    for key, value in filters.items():
        if "__" in key:
            field, op = key.rsplit("__", 1)
        else:
            field, op = key, "eq"

        if op == "in":
            placeholders = sql.SQL(", ").join([sql.Placeholder()] * len(value))
            conditions.append(sql.SQL("{} IN ({})").format(
                sql.Identifier(field), placeholders
            ))
            values.extend(value)
        elif op == "eq":
            conditions.append(sql.SQL("{} = %s").format(sql.Identifier(field)))
            values.append(value)
        # ... other operators

    where_clause = sql.SQL(" AND ").join(conditions)
    return where_clause, values
```

## JSON Fields

Use `psycopg2.extras.Json` for JSON columns:
```python
from psycopg2.extras import Json

data = {
    "name": "Item",
    "metadata": Json({"tags": ["a", "b"], "score": 95})
}
```

## Pagination

Always use LIMIT and OFFSET for lists:
```python
def get(self, table: str, limit: int = 20, offset: int = 0) -> tuple[list[dict], int]:
    # Get total count
    count_query = sql.SQL("SELECT COUNT(*) FROM {table}").format(
        table=sql.Identifier(table)
    )

    # Get paginated results
    query = sql.SQL("""
        SELECT * FROM {table}
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
    """).format(table=sql.Identifier(table))

    with self._get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(count_query)
            total = cursor.fetchone()["count"]

            cursor.execute(query, [limit, offset])
            items = [dict(row) for row in cursor.fetchall()]

    return items, total
```

## Connection Management

Use context managers:
```python
def _get_conn(self):
    return psycopg2.connect(self.dsn)

# Usage
with self._get_conn() as conn:
    with conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(query, params)
        result = cursor.fetchone()
```

## Type Conversion

**Pydantic → dict:**
```python
if isinstance(data, BaseModel):
    data = data.model_dump(mode="python", exclude_none=True)
```

**dict → Pydantic:**
```python
return ExampleDto(**row_dict)
```
