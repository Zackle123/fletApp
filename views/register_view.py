import flet as ft
import sqlite3, random
from hashlib import sha256

def create_user(name: str, email: str, password: str):
    with sqlite3.connect('estore.db') as conn:
        try:
            cursor = conn.cursor()
            hashed_password = sha256(password.encode('utf-8')).hexdigest()
            id = id = random.randint(10000000, 99999999)			

            cursor.execute('''
                INSERT INTO 
                    users(id, name, email, password) 
                VALUES(?, ?, ?, ?)
            ''', (id, name, email, hashed_password))

            conn.commit()
            return True
        except:
            return False

def register_screen(page:ft.Page):
    def on_submit():
        register = create_user(name_tf.value, email_tf.value, password_tf.value)

        if register:
            success_snack = ft.SnackBar(ft.Text('Registration successful now Login!'), open=True)
            page.overlay.append(success_snack)
            page.go('/')
            
        else: 
            error_snack = ft.SnackBar(
            ft.Column(
                [
                    ft.Text('Registration error', weight=ft.FontWeight.BOLD)                ]
            ),
            duration=2000,
            open=True
        )
        page.overlay.append(error_snack)

        
    email_tf = ft.TextField(
		prefix_icon=ft.icons.EMAIL,
		label='E-mail',
		autofill_hints=ft.AutofillHint.EMAIL,
		keyboard_type=ft.KeyboardType.EMAIL
	)

    name_tf = ft.TextField(
		prefix_icon=ft.icons.PERSON,
		label='Name'
	)

    password_tf = ft.TextField(
		prefix_icon=ft.icons.LOCK,
		label='Password',
		password=True,
		can_reveal_password=True,
		autofill_hints=ft.AutofillHint.NEW_PASSWORD
	)
    
    container = ft.Container(
			ft.Column(
				[
					ft.Row(
						[ft.Text('Register', theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM)],
						alignment=ft.MainAxisAlignment.CENTER,
					),
					ft.Column(
						[ email_tf, password_tf, name_tf ]
					),
					ft.Row(
						[ 
							ft.ElevatedButton(
								'Register', 
								on_click = lambda _: on_submit(),
								height=50,
								expand=True
							) 
						],
					),
					ft.Row(
						[ ft.TextButton('Have an account? Login', on_click=lambda _: page.go('/')) ]
					)
				]
			)
		)
    
    return ft.SafeArea(container)