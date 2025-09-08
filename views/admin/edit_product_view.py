import flet as ft
import sqlite3, random

def get_product(product_id: int | None):
    try:
        connection = sqlite3.connect("estore.db")
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()
        
        cursor.execute("SELECT * FROM phones WHERE id = ?", (product_id, ))
        
        row = cursor.fetchone()
        return dict(row)
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return []


def edit_phone(id, name, price, image, quantity, brand, description):
    with sqlite3.connect('estore.db') as conn:
        try:
            cursor = conn.cursor()
           			

            cursor.execute('''
                UPDATE phones SET  
                    name=?, price=?, image=?, quantity=?, brand=?, description=? 
                WHERE id=?
            ''', (name, price, image, quantity, brand, description, id))

            conn.commit()
            return True
        except:
            return False

def edit_product_screen(page: ft.Page, product_id: int | None):
    def on_submit():
        created = edit_phone(product_id, name_tf.value, price_tf.value, image_tf.value, quantity_tf.value, brand_tf.value, description_tf.value) #...
 
        if created:
            success_snack = ft.SnackBar(ft.Text('Uspešna ste uneli proizvod!'), open=True)
            page.overlay.append(success_snack)
 
        else: 
            error_snack = ft.SnackBar(
            ft.Column(
                [
                    ft.Text('Greška prilikom unosenja proizvoda', weight=ft.FontWeight.BOLD)                ]
            ),
            duration=2000,
            open=True
        )
            page.overlay.append(error_snack)
        page.update()
    
    product = get_product(product_id)

    
    name_tf = ft.TextField(
        prefix_icon=ft.icons.PERSON,
        label='Naziv telefona',
        value=product['name']
    )
    
    
    price_tf = ft.TextField(
		prefix_icon=ft.icons.MONEY,
		label='Cena telefona',
        value=product['price']
	)
    
    image_tf = ft.TextField(
		prefix_icon=ft.icons.PICTURE_IN_PICTURE,
		label='URL za sliku',
        value=product['image']
	)
    
    quantity_tf = ft.TextField(
		prefix_icon=ft.icons.NUMBERS,
		label='Brojno stanje telefona',
        value=product['quantity']
	)
    
    brand_tf = ft.Dropdown(
        label='Brend telefona',
        options=[
            ft.dropdown.Option('Apple'),
            ft.dropdown.Option('Samsung'),
            ft.dropdown.Option('Huawei'),
            ft.dropdown.Option('Honor'),
            ft.dropdown.Option('Nokia'),
            ft.dropdown.Option('Xiaomi'),
        ],
        value=product['brand']
    )
    
    description_tf = ft.TextField(
        prefix_icon=ft.icons.DESCRIPTION,
        label='Opis telefona',
        multiline=True,
        min_lines=1,
        max_lines=5,
        value=product['description']
    )

    column = ft.Column(
        controls=[
            name_tf,
            price_tf,
            image_tf,
            quantity_tf,
            brand_tf,
            description_tf,
            ft.ElevatedButton('Save', on_click=lambda _: on_submit()),
            ft.ElevatedButton('Back', on_click=lambda _: page.go("/home"))
        ]
    )
    
    return column