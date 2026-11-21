from dotenv import dotenv_values
from neo4j import GraphDatabase
env=dotenv_values("/Users/dartikaanie/SMART SYSTEM/THESIS_2/project/graphrag/.env")
d=GraphDatabase.driver(env["NEO4J_URI"],auth=(env["NEO4J_USER"],env["NEO4J_PASSWORD"]))
def q(c):
    with d.session(database=env.get("NEO4J_DATABASE","neo4j"),default_access_mode="READ") as s: return [r.data() for r in s.run(c)]
print("labels",q("CALL db.labels() YIELD label CALL { WITH label CALL apoc.cypher.run('MATCH (n:`'+label+'`) RETURN count(n) AS c',{}) YIELD value RETURN value.c AS c } RETURN label, c") if False else "")
for l in [r['label'] for r in q("CALL db.labels() YIELD label RETURN label")]:
    print("NODE",l,q(f"MATCH (n:`{l}`) RETURN count(n) AS c")[0]['c'],flush=True)
for t in [r['relationshipType'] for r in q("CALL db.relationshipTypes() YIELD relationshipType RETURN relationshipType")]:
    print("EDGE",t,q(f"MATCH ()-[r:`{t}`]->() RETURN count(r) AS c")[0]['c'],flush=True)
# isolated (no relationship besides ...) now
print("Question degree0 (no outgoing HAS_*/related)",q("MATCH (q:Question) WHERE NOT (q)-[:IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM]-() RETURN count(q) AS c"),flush=True)
print("Question w/o any answer edge",q("MATCH (q:Question) WHERE NOT (q)-[:HAS_ANSWER|HAS_ACCEPTED_ANSWER]->() RETURN count(q) AS c"),flush=True)
