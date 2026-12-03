from neo4j import GraphDatabase, RoutingControl


URI = "neo4j+s://839797a5.databases.neo4j.io"
AUTH = ("839797a5", "GrUd8IFGAJeI2i_27WbxqVvir9GkwIjR_U7EsbQQrGU")


def add_friend(driver, name, friend_name):
    driver.execute_query(
        "MERGE (a:Person {name: $name}) "
        "MERGE (friend:Person {name: $friend_name}) "
        "MERGE (a)-[:KNOWS]->(friend)",
        name=name, friend_name=friend_name, database_="839797a5",
    )


def print_friends(driver, name):
    records, _, _ = driver.execute_query(
        "MATCH (a:Person)-[:KNOWS]->(friend) WHERE a.name = $name "
        "RETURN friend.name ORDER BY friend.name",
        name=name, database_="839797a5", routing_=RoutingControl.READ,
    )
    for record in records:
        print(record["friend.name"])

def query1(session, date):
    return session.run("""
        MATCH (l: LineItem)
        WHERE l.shipdate <= $date
        WITH l ORDER BY l.returnflag, r.linestatus ASC
        RETURN l.returnflag, l.linestatus, sum(l.extendedprice) as sum_base_price, 
        sum(l.extendedprice * (1 - l.discount)) as sum_disc_price,
        sum(l.extendedprice * (1 - l.discount) * (1 + l.tax)) as sum_charge,
        avg(l.quantity) as avg_qty, avg(l.extendedprice) as avg_price,
        avg(l.discount) as avg_disc, count(*) as count_order
    """, {"date": date})


with GraphDatabase.driver(URI, auth=AUTH) as driver:
    session = driver.session()
    add_friend(driver, "Arthur", "Guinevere")
    add_friend(driver, "Arthur", "Lancelot")
    add_friend(driver, "Arthur", "Merlin")
    print_friends(driver, "Arthur")