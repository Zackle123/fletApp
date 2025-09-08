import flet as ft
import sqlite3, random

def create_phone(name, price, image, quantity, brand, description):
    with sqlite3.connect('estore.db') as conn:
        try:
            cursor = conn.cursor()
           
            id = id = random.randint(10000000, 99999999)			

            cursor.execute('''
                INSERT INTO 
                    phones(id, name, price, image, quantity, brand, description) 
                VALUES(?, ?, ?, ?, ?, ?, ?)
            ''', (id, name, price, image, quantity, brand, description))

            conn.commit()
            return True
        except:
            return False

def add_product_screen(page: ft.Page):
    def on_submit():
        created = create_phone(name_tf.value, price_tf.value, image_tf.value, quantity_tf.value, brand_tf.value, description_tf.value) #...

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
    
    name_tf = ft.TextField(
		prefix_icon=ft.icons.PERSON,
		label='Naziv telefona'
	)
    
    price_tf = ft.TextField(
		prefix_icon=ft.icons.MONEY,
		label='Cena telefona'
	)
    
    image_tf = ft.TextField(
		prefix_icon=ft.icons.PICTURE_IN_PICTURE,
		label='URL za sliku'
	)
    
    quantity_tf = ft.TextField(
		prefix_icon=ft.icons.NUMBERS,
		label='Brojno stanje telefona'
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
        ]
    )
    
    description_tf = ft.TextField(
        prefix_icon=ft.icons.DESCRIPTION,
        label='Opis telefona',
        multiline=True,
        min_lines=1,
        max_lines=5
    )

    column = ft.Column(
        controls=[
            name_tf,
            price_tf,
            image_tf,
            quantity_tf,
            brand_tf,
            description_tf,
            ft.ElevatedButton('Dodaj', on_click=lambda _: on_submit()),
            ft.ElevatedButton('Nazad', on_click=lambda _: page.go("/home"))
        ]
    )
    
    return column