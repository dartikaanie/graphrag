# Stdlib-only deterministic check for rank 420 (agent_10). In-memory sqlite3, no network, no file writes.
import sqlite3
rows = [(1,'Item 1',0),(2,'Item 2',1),(3,'Item 3',2),(4,'Item 4',1),(5,'Item 5',2),(6,'Item 6',3),(7,'Item 7',6),(8,'Item 8',7)]
def run(q):
    c = sqlite3.connect(":memory:")
    c.execute("create table items(id integer, item_name text, parentId integer)")
    c.executemany("insert into items values(?,?,?)", rows)
    return [(r[0], r[3]) for r in c.execute(q)]
EXPECTED = [(1,'1'),(2,'1.1'),(3,'1.1.1'),(6,'1.1.1.1'),(7,'1.1.1.1.1'),(8,'1.1.1.1.1.1'),(5,'1.1.2'),(4,'1.2')]
V1 = """WITH RECURSIVE tree(id, item_name, parentId, path) AS (
  SELECT i.id, i.item_name, i.parentId,
         CAST((SELECT COUNT(*) FROM items s WHERE s.parentId = i.parentId AND s.id <= i.id) AS TEXT)
  FROM items i WHERE i.parentId = 0
  UNION ALL
  SELECT i.id, i.item_name, i.parentId,
         t.path || '.' || (SELECT COUNT(*) FROM items s WHERE s.parentId = i.parentId AND s.id <= i.id)
  FROM items i JOIN tree t ON i.parentId = t.id
)
SELECT * FROM tree ORDER BY path"""
V2 = """WITH RECURSIVE ranked AS (
  SELECT id, item_name, parentId,
         ROW_NUMBER() OVER (PARTITION BY parentId ORDER BY id) AS rn
  FROM items
), tree(id, item_name, parentId, path) AS (
  SELECT id, item_name, parentId, CAST(rn AS TEXT) FROM ranked WHERE parentId = 0
  UNION ALL
  SELECT r.id, r.item_name, r.parentId, t.path || '.' || r.rn
  FROM ranked r JOIN tree t ON r.parentId = t.id
)
SELECT * FROM tree ORDER BY path"""
V4 = V1.replace("s.id <= i.id", "s.id < i.id")
assert run(V1) == EXPECTED, run(V1)
assert run(V2) == EXPECTED, run(V2)
bad = run(V4); assert bad != EXPECTED and bad[0][1] == '0' and bad[1][1] == '0.0', bad
print("V4 output:", bad)
c = sqlite3.connect(":memory:")
assert c.execute("select '1.10' < '1.2'").fetchone()[0] == 1   # text comparison
print("sqlite", sqlite3.sqlite_version, "all checks passed")
# Reference query (accepted answer) run on the question's sample rows
REF = """WITH levels AS (SELECT *, 0 lvl FROM items UNION ALL SELECT i.*, l.lvl + 1 FROM items i INNER JOIN levels l ON l.id = i.parentId),
row_numbers AS (SELECT id, item_name, parentId, MAX(lvl) lvl, ROW_NUMBER() OVER (PARTITION BY parentId, lvl ORDER BY id) rn FROM levels GROUP BY id, item_name, parentId),
cte AS (SELECT id, item_name, parentId, lvl, rn || '' path_index FROM row_numbers UNION ALL SELECT r.id, r.item_name, r.parentId, r.lvl, c.path_index || '.' || r.rn FROM row_numbers r INNER JOIN cte c ON r.parentId = c.id)
SELECT id, item_name, parentId, path_index FROM cte GROUP BY id HAVING MAX(LENGTH(path_index)) ORDER BY path_index"""
assert run("WITH RECURSIVE " + REF[len("WITH "):]) == EXPECTED
print("reference ok")
