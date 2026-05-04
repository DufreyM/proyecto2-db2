from neo4j import GraphDatabase

URI = "neo4j+s://b487837c.databases.neo4j.io"
USER = "b487837c"
PASSWORD = "DdigmwEPnVJOb4ze30Vf4pvemDot0tW-UnjfenJIq3E"

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

def get_session():
    return driver.session(database="b487837c")