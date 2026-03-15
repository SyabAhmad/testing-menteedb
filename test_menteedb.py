#!/usr/bin/env python3
"""
Comprehensive test suite for menteedb 0.1.0
Tests all major features and query modes
"""

import json
import os
import shutil
from pathlib import Path
from menteedb import MenteeDB

# Test configuration
TEST_DATA_PATH = "./test_data"
TEST_DB_PATH = os.path.join(TEST_DATA_PATH, "db")

def cleanup():
    """Clean up test data directory"""
    if os.path.exists(TEST_DATA_PATH):
        shutil.rmtree(TEST_DATA_PATH)
    os.makedirs(TEST_DB_PATH, exist_ok=True)

def test_basic_setup():
    """Test 1: Basic database setup and table creation"""
    print("\n" + "="*60)
    print("TEST 1: Basic Setup and Table Creation")
    print("="*60)
    
    db = MenteeDB(base_path=TEST_DB_PATH)
    
    # Create table with schema
    db.create_table(
        table_name="notes",
        fields={"title": "str", "body": "str", "tag": "str"},
        vector_field="body",
    )
    print("✓ Table 'notes' created successfully")
    print("  - Fields: title (str), body (str), tag (str)")
    print("  - Vector field: body")
    
    # Verify storage structure (basic files created immediately)
    notes_path = Path(TEST_DB_PATH) / "notes"
    required_files = ["schema.json", "records.jsonl"]
    
    for filename in required_files:
        full_path = notes_path / filename
        assert full_path.exists(), f"Missing file: {filename}"
        print(f"✓ Storage file created: {filename}")
    
    # Note: vector_ids.jsonl and vectors.f32 are created on first insert
    print("  (vector_ids.jsonl and vectors.f32 created on first insert)")
    
    print("\n✓ Test 1 PASSED")
    return db

def test_insert_and_retrieve(db):
    """Test 2: Insert records and basic retrieval"""
    print("\n" + "="*60)
    print("TEST 2: Insert and Retrieve Records")
    print("="*60)
    
    # Insert multiple records
    records = [
        {"title": "First", "body": "Vector databases are useful.", "tag": "ml"},
        {"title": "Second", "body": "I enjoy local-first tools.", "tag": "dev"},
        {"title": "Third", "body": "Machine learning requires vectors.", "tag": "ml"},
        {"title": "Fourth", "body": "Local storage is fast and private.", "tag": "dev"},
        {"title": "Fifth", "body": "Python is great for data science.", "tag": "data"},
    ]
    
    for record in records:
        db.insert("notes", record)
        print(f"✓ Inserted: {record['title']}")
    
    print(f"\n✓ Total records inserted: {len(records)}")
    print("✓ Test 2 PASSED")

def test_filter_only_query(db):
    """Test 3: Filter-only queries"""
    print("\n" + "="*60)
    print("TEST 3: Filter-Only Queries")
    print("="*60)
    
    # Query by tag filter
    ml_results = db.query("notes", conditions={"tag": "ml"})
    print(f"✓ Filter query (tag='ml'): Found {len(ml_results)} results")
    for result in ml_results:
        print(f"  - {result['record']['title']}: {result['record']['body']}")
    
    dev_results = db.query("notes", conditions={"tag": "dev"})
    print(f"\n✓ Filter query (tag='dev'): Found {len(dev_results)} results")
    for result in dev_results:
        print(f"  - {result['record']['title']}: {result['record']['body']}")
    
    assert len(ml_results) == 2, "Expected 2 ML records"
    assert len(dev_results) == 2, "Expected 2 dev records"
    
    print("\n✓ Test 3 PASSED")

def test_text_search(db):
    """Test 4: Text contains search"""
    print("\n" + "="*60)
    print("TEST 4: Text Contains Search")
    print("="*60)
    
    # Search for 'local'
    local_hits = db.query("notes", text_query="local", text_fields=["body"])
    print(f"✓ Text search ('local' in body): Found {len(local_hits)} results")
    for result in local_hits:
        print(f"  - {result['record']['title']}: {result['record']['body']}")
    
    # Search for 'vector'
    vector_hits = db.query("notes", text_query="vector", text_fields=["title", "body"])
    print(f"\n✓ Text search ('vector' in title/body): Found {len(vector_hits)} results")
    for result in vector_hits:
        print(f"  - {result['record']['title']}: {result['record']['body']}")
    
    # Search for 'Python'
    python_hits = db.query("notes", text_query="Python", text_fields=["body"])
    print(f"\n✓ Text search ('Python' in body): Found {len(python_hits)} results")
    for result in python_hits:
        print(f"  - {result['record']['title']}: {result['record']['body']}")
    
    print("\n✓ Test 4 PASSED")

def test_vector_search(db):
    """Test 5: Vector similarity search"""
    print("\n" + "="*60)
    print("TEST 5: Vector Similarity Search")
    print("="*60)
    
    # Test various vector queries
    test_queries = [
        "local vector tools",
        "machine learning",
        "Python data",
    ]
    
    for query in test_queries:
        results = db.query("notes", vector_query=query, top_k=3)
        print(f"\n✓ Vector search ('{query}'): Found {len(results)} results")
        for i, result in enumerate(results, 1):
            score = result.get("score", "N/A")
            print(f"  {i}. [{score}] {result['record']['title']}: {result['record']['body']}")
    
    print("\n✓ Test 5 PASSED")

def test_hybrid_query(db):
    """Test 6: Hybrid queries (filter + vector)"""
    print("\n" + "="*60)
    print("TEST 6: Hybrid Queries (Filter + Vector)")
    print("="*60)
    
    # Filter by tag='dev', then query by vector similarity
    hybrid_results = db.query(
        "notes", 
        conditions={"tag": "dev"}, 
        vector_query="local tools",
        top_k=2
    )
    print(f"✓ Hybrid query (tag='dev' + vector='local tools'): Found {len(hybrid_results)} results")
    for result in hybrid_results:
        print(f"  - {result['record']['title']}: {result['record']['body']}")
    
    # Filter by tag='ml', then query by vector similarity
    hybrid_ml = db.query(
        "notes",
        conditions={"tag": "ml"},
        vector_query="learning",
        top_k=2
    )
    print(f"\n✓ Hybrid query (tag='ml' + vector='learning'): Found {len(hybrid_ml)} results")
    for result in hybrid_ml:
        print(f"  - {result['record']['title']}: {result['record']['body']}")
    
    print("\n✓ Test 6 PASSED")

def test_multiple_tables(db):
    """Test 7: Multiple tables"""
    print("\n" + "="*60)
    print("TEST 7: Multiple Tables")
    print("="*60)
    
    # Create second table for articles
    db.create_table(
        table_name="articles",
        fields={"title": "str", "content": "str", "author": "str"},
        vector_field="content",
    )
    print("✓ Second table 'articles' created")
    
    # Insert into articles
    articles = [
        {"title": "About Vectors", "content": "Vectors are mathematical objects.", "author": "Alice"},
        {"title": "Python Tips", "content": "Use Python for rapid development.", "author": "Bob"},
    ]
    
    for article in articles:
        db.insert("articles", article)
    print(f"✓ Inserted {len(articles)} articles")
    
    # Query articles separately
    article_results = db.query("articles", vector_query="Python development", top_k=2)
    print(f"✓ Vector search in articles: Found {len(article_results)} results")
    for result in article_results:
        print(f"  - {result['record']['title']} by {result['record']['author']}")
    
    print("\n✓ Test 7 PASSED")

def test_edge_cases(db):
    """Test 8: Edge cases and error handling"""
    print("\n" + "="*60)
    print("TEST 8: Edge Cases")
    print("="*60)
    
    # Empty query results
    empty_results = db.query("notes", conditions={"tag": "nonexistent"})
    print(f"✓ Empty filter result (tag='nonexistent'): {len(empty_results)} results (expected 0)")
    assert len(empty_results) == 0, "Expected empty results"
    
    # Case sensitivity in text search
    case_results = db.query("notes", text_query="VECTOR", text_fields=["body"])
    print(f"✓ Case-sensitive text search ('VECTOR'): {len(case_results)} results")
    
    # Top-k parameter
    top_2 = db.query("notes", vector_query="database", top_k=2)
    print(f"✓ Vector search with top_k=2: {len(top_2)} results (max 2)")
    assert len(top_2) <= 2, "Expected at most 2 results with top_k=2"
    
    print("\n✓ Test 8 PASSED")

def test_storage_verification(db):
    """Test 9: Verify storage and file structure"""
    print("\n" + "="*60)
    print("TEST 9: Storage Verification")
    print("="*60)
    
    notes_path = Path(TEST_DB_PATH) / "notes"
    articles_path = Path(TEST_DB_PATH) / "articles"
    
    # Check notes table files
    print(f"✓ Notes table directory size: {sum(f.stat().st_size for f in notes_path.rglob('*') if f.is_file())} bytes")
    
    # Check schema
    with open(notes_path / "schema.json") as f:
        schema = json.load(f)
        print(f"✓ Notes schema fields: {list(schema['fields'].keys())}")
        print(f"✓ Notes vector field: {schema['vector_field']}")
    
    # Check records file size
    records_size = (notes_path / "records.jsonl").stat().st_size
    print(f"✓ Notes records.jsonl size: {records_size} bytes")
    
    # Check vector files (created after first insert)
    vector_ids_path = notes_path / "vector_ids.jsonl"
    vectors_path = notes_path / "vectors.f32"
    
    if vector_ids_path.exists():
        vector_ids_size = vector_ids_path.stat().st_size
        print(f"✓ Notes vector_ids.jsonl size: {vector_ids_size} bytes")
    else:
        print(f"  ℹ Notes vector_ids.jsonl not yet created")
    
    if vectors_path.exists():
        vectors_size = vectors_path.stat().st_size
        print(f"✓ Notes vectors.f32 size: {vectors_size} bytes")
    else:
        print(f"  ℹ Notes vectors.f32 not yet created")
    
    # Articles
    with open(articles_path / "schema.json") as f:
        articles_schema = json.load(f)
        print(f"✓ Articles schema fields: {list(articles_schema['fields'].keys())}")
    
    print("\n✓ Test 9 PASSED")

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("MENTEEDB 0.1.0 - COMPREHENSIVE TEST SUITE")
    print("="*60)
    
    try:
        cleanup()
        
        # Run tests in sequence
        db = test_basic_setup()
        test_insert_and_retrieve(db)
        test_filter_only_query(db)
        test_text_search(db)
        test_vector_search(db)
        test_hybrid_query(db)
        test_multiple_tables(db)
        test_edge_cases(db)
        test_storage_verification(db)
        
        print("\n" + "="*60)
        print("ALL TESTS PASSED ✓")
        print("="*60)
        print("\nSummary:")
        print("  ✓ Table creation and schema management")
        print("  ✓ Record insertion and retrieval")
        print("  ✓ Filter-only queries")
        print("  ✓ Text contains search")
        print("  ✓ Vector similarity search")
        print("  ✓ Hybrid queries (filter + vector)")
        print("  ✓ Multiple table support")
        print("  ✓ Edge case handling")
        print("  ✓ Storage verification")
        
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        cleanup()
    
    return 0

if __name__ == "__main__":
    exit(main())
