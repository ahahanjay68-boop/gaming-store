from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# DATABASE INIT

def init_db():

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    # ORDERS TABLE

    cursor.execute("""

        CREATE TABLE IF NOT EXISTS orders (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            game TEXT,

            product TEXT,

            uid TEXT,

            server TEXT,

            contact TEXT,

            payment TEXT,

            status TEXT DEFAULT 'Pending',

            proof TEXT

        )

    """)

    # PRODUCTS TABLE

    cursor.execute("""

        CREATE TABLE IF NOT EXISTS products(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            game TEXT,

            name TEXT,

            price TEXT,

            type TEXT

        )

    """)

    # PRODUCT SEED

    cursor.execute(

        "SELECT COUNT(*) FROM products"

    )

    count = cursor.fetchone()[0]

    if count == 0:

        cursor.executemany("""

        INSERT INTO products(

            game,

            name,

            price,

            type

        )

        VALUES (?,?,?,?)

        """,[
    ("Arknights","Monthly Card","79000","Topup"),

    ("Arknights","Originium Prime Pack","399000","Topup"),

    ("Arknights","Auto Farming","150000","Service"),

    ("Arknights","Account Build","300000","Service"),

    ("Genshin","Welkin Moon","79000","Topup"),

    ("Genshin","Genesis Crystal Pack","399000","Topup"),

    ("Genshin","Daily Login","150000","Service"),

    ("Genshin","Quest Clear","300000","Service"),

    ("Valorant","475 VP","59000","Topup"),

    ("Valorant", "Push Rank","200000","Service"),

    ("Valorant", "Coaching Session","250000","Service"),

    ("Valorant","1000 VP","109000","Topup")
])

    conn.commit()

    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/games")
def games():
    return render_template("games.html")


# NEW DYNAMIC STORE ROUTE

@app.route("/store/<game>")
def store(game):

    game = game.capitalize()

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    cursor.execute("""

        SELECT

            name,
            price,
            type

        FROM products

        WHERE game=?

    """,(game,))

    products = cursor.fetchall()

    conn.close()

    return render_template(

        "store.html",

        game=game,

        products=products

    )


@app.route("/checkout", methods=["GET","POST"])
def checkout():

    game = request.args.get("game")

    product = request.args.get("product")

    if request.method == "POST":

        uid = request.form["uid"]

        server = request.form["server"]

        contact = request.form["contact"]

        payment = request.form["payment"]

        conn = sqlite3.connect("store.db")

        cursor = conn.cursor()

        cursor.execute("""

            INSERT INTO orders (

                game,
                product,
                uid,
                server,
                contact,
                payment,
                status,
                proof

            )

            VALUES (?,?,?,?,?,?,?,?)

        """,(

            game,
            product,
            uid,
            server,
            contact,
            payment,
            "Pending",
            None

        ))

        order_id = cursor.lastrowid

        conn.commit()

        conn.close()

        return render_template(

            "success.html",

            order_id=order_id,

            uid=uid,
            server=server,
            contact=contact,
            payment=payment,
            game=game,
            product=product

        )

    return render_template(

        "checkout.html",

        game=game,
        product=product

    )


@app.route("/upload-proof/<int:order_id>", methods=["POST"])
def upload_proof(order_id):

    file = request.files["proof"]

    filename = file.filename

    save_path = os.path.join(

        app.config["UPLOAD_FOLDER"],

        filename

    )

    file.save(save_path)

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    cursor.execute(

        "UPDATE orders SET proof=? WHERE id=?",

        (filename,order_id)

    )

    conn.commit()

    conn.close()

    return redirect("/admin/orders")


@app.route("/admin/products", methods=["GET","POST"])
def admin_products():

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    if request.method == "POST":

        game = request.form["game"]

        name = request.form["name"]

        price = request.form["price"]

        type = request.form["type"]

        cursor.execute("""

            INSERT INTO products(

                game,
                name,
                price,
                type

            )

            VALUES (?,?,?,?)

        """,(

            game,
            name,
            price,
            type

        ))

        conn.commit()

    cursor.execute("""

        SELECT

            id,
            game,
            name,
            price,
            type

        FROM products

    """)

    products = cursor.fetchall()

    conn.close()

    return render_template(

        "admin_products.html",

        products=products

    )


@app.route("/update-status/<int:order_id>/<status>")
def update_status(order_id,status):

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    cursor.execute(

        "UPDATE orders SET status=? WHERE id=?",

        (status,order_id)

    )

    conn.commit()

    conn.close()

    return redirect("/admin/orders")


@app.route("/delete-order/<int:order_id>")
def delete_order(order_id):

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    cursor.execute(

        "DELETE FROM orders WHERE id=?",

        (order_id,)

    )

    conn.commit()

    conn.close()

    return redirect("/admin/orders")

@app.route("/delete-product/<int:product_id>")
def delete_product(product_id):

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    cursor.execute(

        "DELETE FROM products WHERE id=?",

        (product_id,)

    )

    conn.commit()

    conn.close()

    return redirect("/admin/products")

@app.route(

"/edit-product/<int:product_id>",

methods=["GET","POST"]

)
def edit_product(product_id):

    conn = sqlite3.connect("store.db")

    cursor = conn.cursor()

    if request.method == "POST":

        game = request.form["game"]

        name = request.form["name"]

        price = request.form["price"]

        type = request.form["type"]

        cursor.execute("""

            UPDATE products

            SET

            game=?,
            name=?,
            price=?,
            type=?

            WHERE id=?

        """,(

            game,
            name,
            price,
            type,
            product_id

        ))

        conn.commit()

        conn.close()

        return redirect("/admin/products")

    cursor.execute("""

        SELECT

        id,
        game,
        name,
        price,
        type

        FROM products

        WHERE id=?

    """,(product_id,))

    product = cursor.fetchone()

    conn.close()

    return render_template(

        "edit_product.html",

        product=product

    )

if __name__ == "__main__":
    app.run(debug=True)