import flet as ft, sqlite3, random
from hashlib import sha256
from utils.global_state import global_state
from components.responsive_container import ResponsiveContainer

def handle_login(email, password):
	return login_user(email, password)['logged']

def get_user_by_email(email: str):
	with sqlite3.connect('estore.db') as conn:
		cursor = conn.cursor()
		cursor.execute('''
			SELECT users.id, users.name, users.email, users.is_admin
			FROM users
			WHERE users.email = ?
		''', (email, ))

		user = cursor.fetchone()
		
		if(user is None):
			return {
				'found': False
			}

		return {
			'found': True,
			'id': user[0],
			'name': user[1],
			'email': user[2],
			'is_admin': user[3]
		}

def login_user(email, password):
	with sqlite3.connect('estore.db') as conn:
		cursor = conn.cursor()
		hashed_password = sha256(password.encode('utf-8')).hexdigest()
		cursor.execute("SELECT id FROM users WHERE email = ? AND password = ?", (email, hashed_password,))

		res = cursor.fetchone()
  
		if(res is None):
			return {
				'logged': False
			}
		
		user = get_user_by_email(email)
		
		user['logged'] = True
		global_state.set_user(user)
		return user

def login_screen(page:ft.Page):
    def on_submit():
        logged_in = handle_login(email_tf.value, password_tf.value)

        if logged_in:
            # login is successful
            success_snack = ft.SnackBar(ft.Text('Login successful!'), duration=2000, open=True)
            page.overlay.append(success_snack)
            page.go('/home')
        else:
            error_snack = ft.SnackBar(
					ft.Column(
						[
							ft.Text('Login error', weight=ft.FontWeight.BOLD), 
							ft.Text('Wrong credentials')
						]
					),
					duration=2000,
					open=True
				)
            page.overlay.append(error_snack)
    
        page.update()

    email_tf = ft.TextField(
		label='E-mail',
		prefix_icon=ft.icons.EMAIL,
		keyboard_type=ft.KeyboardType.EMAIL,
		autofill_hints=ft.AutofillHint.EMAIL,
		value="a@gmail.com"
	)

    password_tf = ft.TextField(
		label='Password',
		password=True,
		can_reveal_password=True,
		prefix_icon=ft.icons.LOCK,
		autofill_hints=ft.AutofillHint.PASSWORD,
		value="123"
	)

    container = ft.Container(
        ft.Column(
            [
                ft.Row(
					[ft.Text("Login", theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM)],
					alignment=ft.MainAxisAlignment.CENTER,
				),
				ft.Column(
					[ email_tf, password_tf ]
				),
                ft.Row(
                    [
						ft.ElevatedButton(
							'Log in',
							expand=True,
							height=50,
							on_click = lambda _: on_submit(),
                        )
                    ]
                ),
                ft.Row(
					[ 
						ft.TextButton("No account? Register.", on_click=lambda _: page.go("/register"))
					]
				)
            ]
        )
    )
    return ft.SafeArea(container)