# MenteeDB Quick Start Guide

After comprehensive testing, here's how to get started with MenteeDB 0.1.0.

## Installation

```bash
pip install menteedb==0.1.0
```

## Basic Usage

### 1. Initialize Database and Create a Table

```python
from menteedb import MenteeDB

# Create database instance
db = MenteeDB(base_path="./mydata")

# Create a table with schema
db.create_table(
    table_name="notes",
    fields={"title": "str", "body": "str", "tag": "str"},
    vector_field="body",  # Field for semantic search
)
```

### 2. Insert Records

```python
# Insert single record
db.insert("notes", {
    "title": "First Note",
    "body": "Vector databases are incredibly useful for semantic search.",
    "tag": "database"
})

# Batch insert
records = [
    {"title": "Note 2", "body": "Cloud computing is transforming infrastructure.", "tag": "cloud"},
    {"title": "Note 3", "body": "Python simplifies data science workflows.", "tag": "python"},
]

for record in records:
    db.insert("notes", record)
```

### 3. Query Your Data

#### Filter Query (exact field matching)

```python
# Find all notes with tag='database'
results = db.query("notes", conditions={"tag": "database"})
for result in results:
    print(result["record"])
```

#### Text Search (substring matching)

```python
# Find notes containing "vector"
results = db.query("notes", text_query="vector", text_fields=["title", "body"])
for result in results:
    print(result["record"]["title"])
```

#### Vector Search (semantic similarity)

```python
# Find notes semantically similar to "machine learning concepts"
results = db.query("notes", vector_query="machine learning concepts", top_k=3)
for result in results:
    print(f"Relevance: {result['score']}")
    print(f"Content: {result['record']['body']}\n")
```

#### Hybrid Query (filter + vector search)

```python
# Find python-related notes that are similar to "programming"
results = db.query(
    "notes",
    conditions={"tag": "python"},
    vector_query="programming",
    top_k=2
)
```

## Data Storage

Your data is stored locally in these files:

```
./mydata/
  notes/
    ├── schema.json      # Table structure definition
    ├── records.jsonl    # Your actual data (line-delimited JSON)
    ├── vector_ids.jsonl # Vector index mapping
    └── vectors.f32      # Vector embeddings (binary)
```

## Security Notes

- ✅ **Local-first**: All data stays on your machine
- ✅ **Private by default**: `secure_permissions=True` (default) applies restrictive file permissions
- ⚠️ **Windows Note**: Real privacy controlled by NTFS ACLs; chmod behavior is limited

```python
# Disable permission locking (not recommended)
db = MenteeDB(base_path="./data", secure_permissions=False)
```

## Performance Tips

1. **Batch operations**: Insert multiple records in a loop rather than individually
2. **Vector field selection**: Choose one text field per table for best performance
3. **Filter before vector search**: Use `conditions` to narrow results before expensive vector operations
4. **Monitor file sizes**: `vectors.f32` grows with record count (~7.6KB per 100 records in testing)

## Limitations (v0.1.0)

- ⚠️ One vector field per table (by design)
- ⚠️ Vector embeddings use local deterministic hashing (no external models needed, but may have limited semantic depth)
- ⚠️ No built-in ACID transactions
- ⚠️ Designed for single-process access (not production DB)

## Example: Building a Vector-Powered Note App

```python
from menteedb import MenteeDB

# Initialize
db = MenteeDB(base_path="./notes")
db.create_table(
    table_name="notes",
    fields={"title": "str", "content": "str", "category": "str"},
    vector_field="content"
)

# Add notes
db.insert("notes", {
    "title": "AI Trends",
    "content": "Large language models are revolutionizing AI.",
    "category": "technology"
})

# Search semantically
results = db.query("notes", vector_query="machine learning advances", top_k=5)
print(f"Found {len(results)} relevant notes")

# Advanced: Filter by category, then search
ai_notes = db.query(
    "notes",
    conditions={"category": "technology"},
    vector_query="AI breakthroughs"
)
```

## When to Use MenteeDB

✅ **Good For:**

- Local-first applications
- Semantic search on small/medium datasets
- Simple record management with vector similarity
- Development and prototyping
- Offline functionality

❌ **Not Ideal For:**

- Large-scale production databases
- Complex SQL queries
- Multi-user concurrent access
- Advanced semantic requirements (use dedicated vector DB)

## Testing

Run the comprehensive test suite:

```bash
# Install with dev dependencies
pip install menteedb[dev]==0.1.0

# Run tests
pytest -q
```

## Support & Resources

- PyPI: https://pypi.org/project/menteedb/
- Documentation in package source
- Test files available in the distribution

---

**Happy data managing with MenteeDB!** 🚀
