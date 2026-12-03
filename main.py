from neo4j import GraphDatabase, RoutingControl, TrustCustomCAs, Result
import random
from datetime import date


URI = "neo4j+s://839797a5.databases.neo4j.io"
AUTH = ("839797a5", "GrUd8IFGAJeI2i_27WbxqVvir9GkwIjR_U7EsbQQrGU")




driver = GraphDatabase.driver(
    URI, auth=AUTH

#   "neo4j://40c34b54.databases.neo4j.io",       # (1)
#   auth=("40c34b54", "DVNLZNW8XZ6C2IUHL9mTakQQcAej90DTR1zAHIDRxJw"), # (2)
)

key = [0,1,2,3,4,5,6,7,8,9,10]
dates = [date(2023, 3, 10), date(2024, 1, 15), date(2024, 6, 3), date(2024, 11, 28), date(2025, 2, 20)]
types = ['BRASS', 'STEEL', 'COPPER', 'TIN', 'NICKEL']
nations = ['SPAIN', 'COLOMBIA', 'MEXICO', 'VENEZUELA', 'PERU']
comment = ['GOOD', 'NORMAL', 'BAD']
segments = ['BUILDING', 'AUTOMOBILE', 'MACHINERY']
regions = ['EUROPE', 'AMERICA']

def createDatabase(session):
    session.run("MATCH (n) DETACH DELETE n")
    createLineitemNodes(session)
    createPartNodes(session)
    createSupplierNodes(session)
    createPartSuppNodes(session)
    createOrderNodes(session)
    createCustomerNodes(session)
    createNationNodes(session)
    createRegionNodes(session)

def createLineitemNodes(session):
    for k in key:
        session.run("CREATE (lineitem"+str(k)+": Lineitem{key: "+str(k)+""
	    ",extended_price: "+str(round(random.uniform(0,100),2))+""
	    ",discount: "+str(random.randint(0,50))+""
	    ",quantity: "+str(random.randint(0,100))+""
	    ",tax: "+str(random.randint(0,100))+""
	    ",linestatus: 'Status fine'"
	    ",returnflag: 'Return fine'"
	    ",shipDate: date('"+str(random.choice(dates))+"')})")

def createPartNodes(session):
    for k in key:
        session.run("CREATE (part"+str(k)+": Part{partkey: "+str(k)+""
	    ",type: '"+random.choice(types)+"'"
	    ",size: "+str(random.randint(0,100))+""
	    ",mfgr: 'Status fine'})")

def createSupplierNodes(session):
    for k in key:
        session.run("CREATE (supplier"+str(k)+": Supplier{suppkey: "+str(k)+""
	    ",adress: 'Street "+str(random.randint(1,200))+"'"
	    ",phone: "+str(random.randint(600000000, 699999999))+""
	    ",acctbal: "+str(round(random.uniform(0,100),2))+""
	    ",comment: '"+random.choice(comment)+"'"
        ",name: 'Supplier:"+str(k)+"'})")


def createPartSuppNodes(session):
    for k in key:
        for s in random.sample(key, 2):
            session.run("CREATE (partsupp"+str(k)+"_"+str(s)+": PartSupplier{partkey: "+str(k)+""
	        ",suppkey: "+str(s)+""
	        ",supplycost: "+str(round(random.uniform(0,100),2))+"})")

def createOrderNodes(session):
    for k in key:
        session.run("CREATE (order"+str(k)+": Order{orderkey: "+str(k)+""
	    ",orderDate: date('"+str(random.choice(dates))+"')"
	    ",shippriority: "+str(random.randint(0,100))+"})")


def createCustomerNodes(session):
    for k in key:
        session.run("CREATE (customer"+str(k)+": Customer{custkey: "+str(k)+""
	    ",mktsegment: '"+random.choice(segments)+"'})")

def createNationNodes(session):
    for k in range(len(nations)):
        session.run("CREATE (nation"+str(k)+": Nation{nationkey: "+str(k)+""
	    ",name: '"+nations[k]+"'})")

def createRegionNodes(session):
    for k in range(len(regions)):
        session.run("CREATE (region"+str(k)+": Region{regionkey: "+str(k)+""
	    ",name: '"+regions[k]+"'})")
    
def create_indexes(session):
    # Q1: filtro por shipdate
    session.run("CREATE INDEX lineitem_shipdate_index FOR (l: LineItem) ON (l.shipdate);")
    # Q2: filtro por size (el type es un sufijo y no aprovecha bien un indice)
    session.run("CREATE INDEX part_size_index FOR (p: Part) ON (p.size);")
    # Q3: filtro por segmento
    session.run("CREATE INDEX mktsegment_index FOR (c: Customer) ON (c.mktsegment);")
    # Q3 y Q4: filtro por orderdate
    session.run("CREATE INDEX orderdate_index FOR (o: Order) ON (o.orderdate);")
    # Q4: filtro por region
    session.run("CREATE INDEX region_name_index FOR (r: Region) ON (r.name);")

def query1(session, date):
    return session.run("""
        MATCH (l: LineItem)
        USING INDEX l:LineItem(shipdate)
        WHERE l.shipdate <= $date
        WITH l ORDER BY l.returnflag, r.linestatus ASC
        RETURN l.returnflag, l.linestatus, sum(l.extendedprice) as sum_base_price, 
        sum(l.extendedprice * (1 - l.discount)) as sum_disc_price,
        sum(l.extendedprice * (1 - l.discount) * (1 + l.tax)) as sum_charge,
        avg(l.quantity) as avg_qty, avg(l.extendedprice) as avg_price,
        avg(l.discount) as avg_disc, count(*) as count_order
    """, {"date": date})

def query2(session, size, type, name):
    return session.run("""
        MATCH(p: Part)
        USING INDEX p:Part(size)
        WHERE p.size = $size AND p.type ENDS WITH $type

        MATCH (p)<-[:IS_PART]-(ps: PartSupplier)-[:IS_SUPPLIED]->(s: Supplier)-[:LOCATED_IN]->(n: Nation)-[:BELONGS_TO]->(r:Region {name: $name})
        WITH p, MIN(ps.supplycost) AS minCost

        MATCH (ps: PartSupplier)-[:IS_PART]->(p)
        WHERE ps.supplycost = minCost
        MATCH (ps)-[:IS_SUPPLIED]->(s:Supplier)-[:LOCATED_IN]->(n:Nation)-[:BELONGS_TO]->(r:Region {name: $name})

        RETURN s.acctbal AS s_acctbal,
                s.name AS s_name,
                n.name AS n_name,
                p.partkey AS p_partkey,
                p.mfgr AS p_mfgr,
                s.address AS s_address,
                s.phone AS s_phone,
                s.comment AS s_comment
        ORDER BY s_acctbal DESC, n_name ASC, s_name ASC, p_partkey ASC
        """
    , {"size": size, "type": type, "name": name})

def query3(session, mktsegment, date1, date2):
    return session.run("""
        MATCH (c: Customer)-[:ORDERS]->(o: Order)-[:CONTAINS]->(l: LineItem)
        USING INDEX c:Customer(mktsegment)
        WHERE c.mktsegment = $mktsegment AND o.orderdate < $date1 AND l.shipdate > $date2
        RETURN o.orderkey AS l_orderkey,
            sum(l.extendedprice * (1 - l.discount)) AS revenue,
            o.orderdate AS o_orderdate,
            o.shippriority AS o_shippriority
        ORDER BY revenue DESC, o_orderdate ASC
    """, {"mktsegment": mktsegment, "date1": date1, "date2": date2})


def main():
    session = driver.session()
    createDatabase(session)
    create_indexes(session)

    print("What action do you want to do?\n",
          "[1] Execute query 1\n",
          "[2] Execute query 2\n",
          "[3] Execute query 3\n",
          "[4] Execute query 4\n",
          "[0] See the graph database\n",
          "[-1] Exit")

    op = input("Enter the corresponding number.\n")
    op = int(op)

    while op != -1:
        if op == 0:
            for item in session.run('MATCH (n) RETURN n'):
                print(item)

        elif op == 1:
            date_param = input("Enter a lineitem shipdate in the format YYYY-mm-dd: ")
            while not valid_date(date_param):
                date_param = input("Enter a lineitem shipdate in the format YYYY-mm-dd: ")

            q1 = query1(session,
                        str(dt.datetime.strptime(date_param, "%Y-%m-%d")))

            print("Query 1 results:")
            for row in q1:
                print(row)

        elif op == 2:
            size_param = input("Enter a part size: ")
            while not size_param.isdigit():
                size_param = input("Enter a part size: ")

            type_param = input("Enter a part type: ")

            region_param = input("Enter a region name: ")

            q2 = query2(session,
                        int(size_param),
                        str(type_param),
                        str(region_param))

            print("Query 2 results:")
            for row in q2:
                print(row)

        elif op == 3:
            mkt_segment_param = input("Enter a customer mkt_segment: ")

            date1_param = input("Enter an order orderdate in the format YYYY-mm-dd: ")
            while not valid_date(date1_param):
                date1_param = input("Enter an order orderdate in the format YYYY-mm-dd: ")

            date2_param = input("Enter a lineitem shipdate in the format YYYY-mm-dd: ")
            while not valid_date(date2_param):
                date2_param = input("Enter a lineitem shipdate in the format YYYY-mm-dd: ")

            q3 = query3(session,
                        str(mkt_segment_param),
                        str(dt.datetime.strptime(date1_param, "%Y-%m-%d")),
                        str(dt.datetime.strptime(date2_param, "%Y-%m-%d")))

            print("Query 3 results:")
            for row in q3:
                print(row)

        elif op == 4:
            date = input("Enter an order orderdate in the format YYYY-mm-dd: ")
            while not valid_date(date):
                date = input("Enter an order orderdate in the format YYYY-mm-dd: ")

            date_param = dt.datetime.strptime(date, "%Y-%m-%d")
            date2_param = date_param.replace(date_param.year + 1)

            region_param = input("Enter a region name: ")

            q4 = query4(session,
                        str(date_param),
                        str(date2_param),
                        str(region_param))

            print("Query 4 results:")
            for row in q4:
                print(row)

        elif op == -1:
            break

        print("\nWhat action do you want to do?\n",
              "[1] Execute query 1\n",
              "[2] Execute query 2\n",
              "[3] Execute query 3\n",
              "[4] Execute query 4\n",
              "[0] See the graph database\n",
              "[-1] Exit")

        op = input("Enter the corresponding number.\n")
        op = int(op)


if __name__ == "__main__":
    main()