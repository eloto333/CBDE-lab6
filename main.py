from neo4j import GraphDatabase, RoutingControl, TrustCustomCAs, Result
import random
from datetime import date
import datetime as dt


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
    createRelations(session)

def createLineitemNodes(session):
    for k in key:
        session.run("CREATE (lineitem"+str(k)+": LineItem{key: "+str(k)+""
	    ",extendedprice: "+str(round(random.uniform(0,100),2))+""
	    ",discount: "+str(round(random.uniform(0,0.1),2))+""
	    ",quantity: "+str(random.randint(0,100))+""
	    ",tax: "+str(round(random.uniform(0,0.08),2))+""
	    ",linestatus: 'Status fine'"
	    ",returnflag: 'Return fine'"
	    ",shipdate: date('"+str(random.choice(dates))+"')})")

def createPartNodes(session):
    for k in key:
        session.run("CREATE (part"+str(k)+": Part{partkey: "+str(k)+""
	    ",type: '"+random.choice(types)+"'"
	    ",size: "+str(random.randint(0,100))+""
	    ",mfgr: 'Status fine'})")

def createSupplierNodes(session):
    for k in key:
        session.run("CREATE (supplier"+str(k)+": Supplier{suppkey: "+str(k)+""
	    ",address: 'Street"+str(random.randint(1,200))+"'"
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
	    ",orderdate: date('"+str(random.choice(dates))+"')"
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
    # Borrar todos los indices
    result = session.run("SHOW INDEXES YIELD name")
    index_names = [record["name"] for record in result]
    for name in index_names:
        session.run(f"DROP INDEX {name}")
    print("Indices eliminados")
    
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


def createRelations(session):
    #Relación de Nation -> Region
    for n in range(len(nations)):
        session.run("MATCH (nation: Nation {nationkey:"+str(n)+"}), (region: Region{regionkey:"+str(random.randint(0, len(regions)-1))+"}) "
                    "CREATE (nation)-[:BELONGS_TO]->(region)")

    #Relación de Customer -> Nation / Supplier -> Nation

    for k in key:
        session.run("MATCH (customer: Customer {custkey: "+str(k)+"}), (nation: Nation{nationkey:"+str(random.randint(0, len(nations)-1))+"}) "
                    "CREATE (customer)-[:LOCATED_IN]->(nation)")
        session.run("MATCH (supplier: Supplier {suppkey: "+str(k)+"}), (nation: Nation{nationkey:"+str(random.randint(0, len(nations)-1))+"}) "
                    "CREATE (supplier)-[:LOCATED_IN]->(nation)")

    #Relación de Customer -> Order
    for k in key:
        session.run("MATCH (customer: Customer {custkey: "+str(random.choice(key))+"}), (order: Order{orderkey: "+str(k)+"}) "
                    "CREATE (customer)-[:ORDERS]->(order)")

    #Relación de Order -> Lineitem / PartSupplier -> Lineitem
    for k in key:
        session.run("MATCH (order: Order {orderkey: "+str(random.choice(key))+"}), (lineitem: LineItem{key: "+str(k)+"}) "
                    "CREATE (order)-[:CONTAINS]->(lineitem)")
        session.run("MATCH (ps: PartSupplier{partkey: "+str(random.choice(key))+"}), (lineitem: LineItem{key: "+str(k)+"}) "
                    "WITH ps, lineitem LIMIT 1 "
                    "CREATE (ps)-[:IN_LINEITEM]->(lineitem)")

    #Relación PartSupplier -> Part / PartSuppllier -> Supplier
    session.run("MATCH (ps: PartSupplier), (part: Part{partkey: ps.partkey}) CREATE (ps)-[:IS_PART]->(part)")
    session.run("MATCH (ps: PartSupplier), (supplier: Supplier{suppkey: ps.suppkey}) CREATE (ps)-[:IS_SUPPLIED]->(supplier)")

def query1(session, date):
    return session.run("""
        MATCH (l: LineItem)
        USING INDEX l:LineItem(shipdate)
        WHERE l.shipdate <= date($date)
        WITH l ORDER BY l.returnflag, l.linestatus ASC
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
        WHERE c.mktsegment = $mktsegment AND o.orderdate < date($date1) AND l.shipdate > date($date2)
        RETURN o.orderkey AS l_orderkey,
            sum(l.extendedprice * (1 - l.discount)) AS revenue,
            o.orderdate AS o_orderdate,
            o.shippriority AS o_shippriority
        ORDER BY revenue DESC, o_orderdate ASC
    """, {"mktsegment": mktsegment, "date1": date1, "date2": date2})



def query4(session, name, date):
    return session.run("""
        MATCH (r:Region {name: $region})<-[:BELONGS_TO]-(n: Nation)
        MATCH (n)<-[:LOCATED_IN]-(c: Customer)-[:ORDERS]->(o: Order)-[:CONTAINS]->(l: LineItem)
        WHERE o.orderdate >= date($date) AND o.orderdate < (date($date) + duration({years: 1}))
        MATCH (l)<-[:IN_LINEITEM]-(:PartSupplier)-[:IS_SUPPLIED]->(:Supplier)-[:LOCATED_IN]->(n)
        RETURN n.name AS n_name,
            sum(l.extendedprice * (1 - l.discount)) AS revenue
        ORDER BY revenue DESC
    """,{"region":name, "date":date})

# FUNCIONES AUXILIARES PARA GARANTIZAR QUE SE RETORNE UNA FILA CON CADA LLAMADA

def params_q2(session):
    # Una parte (size, type) que tenga un PartSupplier cuyo Supplier esté en una Region
    rec = session.run("""
        MATCH (p:Part)<-[:IS_PART]-(:PartSupplier)-[:IS_SUPPLIED]->(:Supplier)
              -[:LOCATED_IN]->(:Nation)-[:BELONGS_TO]->(r:Region)
        RETURN p.size AS size, p.type AS type, r.name AS region
        LIMIT 1
    """).single()
    return rec["size"], rec["type"], rec["region"]

def params_q3(session):
    # Un segmento que tenga al menos un cliente con pedido y lineitem
    rec = session.run("""
        MATCH (c:Customer)-[:ORDERS]->(:Order)-[:CONTAINS]->(:LineItem)
        RETURN c.mktsegment AS seg
        LIMIT 1
    """).single()
    return rec["seg"]

def params_q4(session):
    # Una region y un año en los que el cliente y el proveedor comparten nación
    rec = session.run("""
        MATCH (r:Region)<-[:BELONGS_TO]-(n:Nation)<-[:LOCATED_IN]-(:Customer)
              -[:ORDERS]->(o:Order)-[:CONTAINS]->(l:LineItem)
              <-[:IN_LINEITEM]-(:PartSupplier)-[:IS_SUPPLIED]->(:Supplier)-[:LOCATED_IN]->(n)
        RETURN r.name AS region, o.orderdate AS d
        LIMIT 1
    """).single()
    return rec["region"], f"{rec['d'].year}-01-01"

# Garantiza que se retorne minimo una instancia para la Q4
def createGuaranteedPath(session):
    session.run("""
        CREATE (c:Customer {custkey: 100, mktsegment: 'BUILDING'}),
               (o:Order {orderkey: 100, orderdate: date('2024-06-03'), shippriority: 1}),
               (l:LineItem {key: 100, extendedprice: 50.0, discount: 0.05, quantity: 10,
                            tax: 0.04, linestatus: 'Status fine', returnflag: 'Return fine',
                            shipdate: date('2024-11-28')}),
               (p:Part {partkey: 100, type: 'BRASS', size: 50, mfgr: 'Status fine'}),
               (s:Supplier {suppkey: 100, address: 'Street1', phone: 600000000,
                            acctbal: 50.0, comment: 'GOOD', name: 'Supplier:100'}),
               (ps:PartSupplier {partkey: 100, suppkey: 100, supplycost: 10.0}),
               (c)-[:ORDERS]->(o)-[:CONTAINS]->(l),
               (ps)-[:IN_LINEITEM]->(l),
               (ps)-[:IS_PART]->(p),
               (ps)-[:IS_SUPPLIED]->(s)
        WITH c, s
        MATCH (n:Nation {nationkey: 0})
        CREATE (c)-[:LOCATED_IN]->(n), (s)-[:LOCATED_IN]->(n)
    """)

def show(title, result):
    rows = list(result)
    print(f"\n{title} -> {len(rows)} filas")
    for row in rows:
        print(row)

def main():
    session = driver.session()
    createDatabase(session)
    create_indexes(session)

    # Query 1: fecha mayor que todas las shipdate -> entran todos los LineItem
    print(f"\nQ1 params: date = 2025-02-20")
    show("Query 1", query1(session, "2025-02-20"))

    # Query 2: (size, type, region) que existen seguro
    size, type_, region = params_q2(session)
    print(f"\nQ2 params: size={size}, type={type_}, region={region}")
    show("Query 2", query2(session, size, type_, region))

    # Query 3: segmento existente; date1 > todas las orderdate, date2 < todas las shipdate
    seg = params_q3(session)
    print(f"\nQ3 params: segment={seg}")
    show("Query 3", query3(session, seg, "2026-01-01", "2000-01-01"))

    # Query 4: region y año existentes
    region, date4 = params_q4(session)
    print(f"\nQ4 params: region={region}, date={date4}")
    show("Query 4", query4(session, region, date4))

    session.close()
    driver.close()


if __name__ == "__main__":
    main()