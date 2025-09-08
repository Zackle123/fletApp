import flet as ft, sqlite3
from utils.global_state import global_state
from components.return_container import ReturnContainer
from components.responsive_container import ResponsiveContainer
 
def buy_items():
    with sqlite3.connect('estore.db') as conn:
        cursor = conn.cursor()
        for phone_id in global_state.cart:
            cursor.execute("UPDATE phones SET quantity = quantity - 1 WHERE id = ? AND quantity > 0", (phone_id,))
        conn.commit()
        global_state.handle_empty_cart()
 
def get_all_cart_items():
    cart_items = global_state.cart
    with sqlite3.connect('estore.db') as conn:
        conn.row_factory = sqlite3.Row 
        cursor = conn.cursor()
        if cart_items:
            placeholders = ",".join("?" * len(cart_items))
            query = f"SELECT * FROM phones WHERE id IN ({placeholders})"
            cursor.execute(query, cart_items)
            rows = cursor.fetchall()
            phones = [dict(row) for row in rows]
            return phones
        return []
 
def cart_screen(page: ft.Page):
    phones_col = ft.Column(spacing=12, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    phones_container = ft.Container(content=phones_col, padding=ft.padding.symmetric(12, 8))

    buy_btn = ft.ElevatedButton('Buy', expand=True, on_click=lambda _: handle_buy(None), height=44)

    def render_empty_state():
        phones_col.controls.clear()
        phones_col.controls.append(
            ft.Container(
                content=ft.Column(
                    [
                        ft.Icon(ft.icons.SHOPPING_BAG_OUTLINED, size=44, color=ft.colors.GREY_600),
                        ft.Text("Your cart is empty", color=ft.colors.GREY_300, size=16, weight=ft.FontWeight.W_600),
                        ft.Text("Browse products and add what you like.", color=ft.colors.GREY_500, size=13),
                        ft.Container(
                            content=ft.ElevatedButton(
                                "Go to Home",
                                on_click=lambda _: page.go("/home"),
                                height=40,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                            ),
                            alignment=ft.alignment.center,
                            margin=ft.margin.only(top=10)
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8
                ),
                padding=ft.padding.symmetric(20, 24),
                bgcolor=ft.colors.with_opacity(0.02, ft.colors.WHITE),
                border=ft.border.all(1, ft.colors.with_opacity(0.06, ft.colors.WHITE)),
                border_radius=16,
            )
        )

    def render_list(cart_items):
        phones_col.controls.clear()
        for phone in cart_items:
            phones_col.controls.append(
                ft.Container(
                    ft.Row([
                        ft.Image(src=phone['image'], width=50, height=50, fit=ft.ImageFit.CONTAIN),
                        ft.Column(
                            [
                                ft.Text(phone['name'], weight=ft.FontWeight.BOLD, size=14),
                                ft.Text(phone["brand"], color=ft.colors.GREY_500, size=12),
                            ],
                            spacing=2,
                            expand=True
                        ),
                        ft.Container(
                            content=ft.Text(f"${phone['price']}.00", weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_400, size=14),
                            padding=ft.padding.symmetric(10, 6),
                            border=ft.border.all(1, ft.colors.with_opacity(0.08, ft.colors.WHITE)),
                            border_radius=999,
                            bgcolor=ft.colors.with_opacity(0.06, ft.colors.WHITE),
                        ),
                        ft.IconButton(
                            on_click=lambda _, id=phone["id"]: handle_remove_item(id),
                            icon=ft.icons.DELETE_FOREVER_ROUNDED,
                            icon_color="red",
                            icon_size=28,
                            tooltip="Delete record",
                        ),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    border=ft.border.all(1, ft.colors.with_opacity(0.06, ft.colors.WHITE)),
                    border_radius=12,
                    padding=12,
                    bgcolor=ft.colors.with_opacity(0.02, ft.colors.WHITE),
                )
            )

    def on_load():
        cart_items = get_all_cart_items()
        if not cart_items:
            render_empty_state()
            buy_btn.disabled = True
        else:
            render_list(cart_items)
            buy_btn.disabled = False
        page.update()

    def handle_remove_item(id):
        global_state.handle_cart_item(id)
        on_load()

    def handle_buy(_):
        buy_items()
        page.snack_bar = ft.SnackBar(ft.Text("Product/s bought successfully"))
        page.snack_bar.open = True
        page.update()
        page.go("/home")

    on_load()
    return ReturnContainer(page, [
        ft.Container(
            ft.Text("Phones Cart", size=24, weight=ft.FontWeight.BOLD, color=ft.colors.PRIMARY),
            alignment=ft.alignment.center,
            margin=ft.margin.only(top=40),
        ),
        phones_container, 
        ResponsiveContainer([buy_btn])
    ])
