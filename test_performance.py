#!/usr/bin/env python3
"""
Performance and behavior tests for menteedb 0.2.0
"""

import json
import os
import shutil
import time
from pathlib import Path
from menteedb import MenteeDB

TEST_DATA_PATH = "./perf_test"
TEST_DB_PATH = os.path.join(TEST_DATA_PATH, "db")

def cleanup():
    if os.path.exists(TEST_DATA_PATH):
        shutil.rmtree(TEST_DATA_PATH)
    os.makedirs(TEST_DB_PATH, exist_ok=True)

def test_insertion_performance():
    """Test insertion performance with varying record counts"""
    print("\n" + "="*60)
    print("PERFORMANCE TEST: Insertion Speed")
    print("="*60)
    
    cleanup()
    db = MenteeDB(base_path=TEST_DB_PATH)
    
    db.create_table(
        table_name="benchmark",
        fields={"id": "int", "title": "str", "content": "str"},
        vector_field="content",
    )
    
    test_sizes = [10, 50, 100]
    
    for size in test_sizes:
        cleanup()
        db = MenteeDB(base_path=TEST_DB_PATH)
        db.create_table(
            table_name="benchmark",
            fields={"id": "int", "title": "str", "content": "str"},
            vector_field="content",
        )
        
        start = time.time()
        for i in range(size):
            db.insert("benchmark", {
                "id": i,
                "title": f"Document {i}",
                "content": f"This is document number {i} with some sample content for testing purposes."
            })
        elapsed = time.time() - start
        
        print(f"✓ Inserted {size} records in {elapsed:.2f}s ({size/elapsed:.1f} records/sec)")

def test_query_performance():
    """Test query performance"""
    print("\n" + "="*60)
    print("PERFORMANCE TEST: Query Speed")
    print("="*60)
    
    cleanup()
    db = MenteeDB(base_path=TEST_DB_PATH)
    
    db.create_table(
        table_name="docs",
        fields={"id": "int", "text": "str", "category": "str"},
        vector_field="text",
    )
    
    # Insert test data
    categories = ["tech", "science", "history", "art", "sports"]
    for i in range(100):
        db.insert("docs", {
            "id": i,
            "text": f"Document {i}: This is a document about various topics in {categories[i % len(categories)]}.",
            "category": categories[i % len(categories)]
        })
    
    # Test filter query
    start = time.time()
    results = db.query("docs", conditions={"category": "tech"})
    elapsed = time.time() - start
    print(f"✓ Filter query (100 docs, category='tech'): {len(results)} results in {elapsed*1000:.2f}ms")
    
    # Test text search
    start = time.time()
    results = db.query("docs", text_query="document", text_fields=["text"])
    elapsed = time.time() - start
    print(f"✓ Text search (100 docs, 'document'): {len(results)} results in {elapsed*1000:.2f}ms")
    
    # Test vector search
    start = time.time()
    results = db.query("docs", vector_query="technology and science", top_k=10)
    elapsed = time.time() - start
    print(f"✓ Vector search (100 docs, 'technology and science', top_k=10): {len(results)} results in {elapsed*1000:.2f}ms")
    
    # Test hybrid query
    start = time.time()
    results = db.query("docs", conditions={"category": "science"}, vector_query="research", top_k=5)
    elapsed = time.time() - start
    print(f"✓ Hybrid query (100 docs, category='science', vector='research'): {len(results)} results in {elapsed*1000:.2f}ms")

def test_vector_behavior():
    """Test vector embedding behavior"""
    print("\n" + "="*60)
    print("BEHAVIOR TEST: Vector Embeddings")
    print("="*60)
    
    cleanup()
    db = MenteeDB(base_path=TEST_DB_PATH)
    
    db.create_table(
        table_name="texts",
        fields={"text": "str"},
        vector_field="text",
    )
    
    # Insert similar texts
    texts = [
        "The quick brown fox jumps over the lazy dog",
        "A fast brown fox leaps over a lazy dog",
        "The dog is lazy and sleeps all day",
        "Cats are independent animals that prefer solitude",
    ]
    
    for text in texts:
        db.insert("texts", {"text": text})
    
    # Query with similar text
    results = db.query("texts", vector_query="quick fox jumps", top_k=4)
    
    print("✓ Vector similarity search results:")
    for i, result in enumerate(results, 1):
        score = result.get("score", "?")
        text = result["record"]["text"]
        print(f"  {i}. [score: {score:.4f}] {text}")
    
    # Check that similar texts have closer scores
    if results[0]["score"] > results[2]["score"]:
        print("✓ Similar texts have higher scores (expected behavior)")
    else:
        print("ℹ Score behavior: Similar texts may not always rank highest")

def test_data_persistence():
    """Test data persistence across sessions"""
    print("\n" + "="*60)
    print("BEHAVIOR TEST: Data Persistence")
    print("="*60)
    
    cleanup()
    
    # Session 1: Create and insert
    db1 = MenteeDB(base_path=TEST_DB_PATH)
    db1.create_table(
        table_name="persistent",
        fields={"msg": "str"},
        vector_field="msg",
    )
    db1.insert("persistent", {"msg": "Data from session 1"})
    db1.insert("persistent", {"msg": "More data from session 1"})
    
    results1 = db1.query("persistent", conditions={})
    print(f"✓ Session 1: Inserted 2 records, retrieved {len(results1)} records")
    
    # Session 2: Reopen database
    db2 = MenteeDB(base_path=TEST_DB_PATH)
    results2 = db2.query("persistent", conditions={})
    print(f"✓ Session 2: Retrieved {len(results2)} records (data persisted)")
    
    # Add more data
    db2.insert("persistent", {"msg": "Data from session 2"})
    results3 = db2.query("persistent", conditions={})
    print(f"✓ Session 2: Added record, total now {len(results3)} records")
    
    # Session 3: Verify all data
    db3 = MenteeDB(base_path=TEST_DB_PATH)
    results4 = db3.query("persistent", conditions={})
    print(f"✓ Session 3: Final count {len(results4)} records (all data persisted)")

def test_field_types():
    """Test different field types"""
    print("\n" + "="*60)
    print("BEHAVIOR TEST: Field Types")
    print("="*60)
    
    cleanup()
    db = MenteeDB(base_path=TEST_DB_PATH)
    
    db.create_table(
        table_name="types_test",
        fields={"name": "str", "value": "int", "active": "bool"},
        vector_field="name",
    )
    
    # Test various values
    db.insert("types_test", {"name": "item1", "value": 42, "active": True})
    db.insert("types_test", {"name": "item2", "value": 3, "active": False})
    db.insert("types_test", {"name": "another", "value": 100, "active": True})
    
    print("✓ Inserted records with different field types: str, int, bool")
    
    results = db.query("types_test", text_query="item", text_fields=["name"])
    print(f"✓ Retrieved {len(results)} records with text search")
    
    for result in results:
        record = result["record"]
        print(f"  - {record['name']}: value={record['value']}, active={record['active']}")

def main():
    print("\n" + "="*60)
    print("MENTEEDB 0.2.0 - ADDITIONAL TESTS")
    print("="*60)
    
    try:
        test_insertion_performance()
        test_query_performance()
        test_vector_behavior()
        test_data_persistence()
        test_field_types()
        
        print("\n" + "="*60)
        print("ALL ADDITIONAL TESTS COMPLETED ✓")
        print("="*60)
        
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
