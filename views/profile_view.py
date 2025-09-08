import flet as ft, sqlite3
from utils.global_state import global_state
from components.return_container import ReturnContainer
from components.responsive_container import ResponsiveContainer


def handle_logout(page):
    global_state.set_init()
    page.go('/')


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


def profile_screen(page: ft.Page):
    page.title = "Profile View"
    page.scroll = ft.ScrollMode.AUTO
    page.bgcolor = "#0D0F12"

    user = global_state.get_user()
    cart_items = get_all_cart_items()

    if not user:
        return ft.Container(
            content=ft.Text("User not found!", color=ft.colors.RED, size=20, weight=ft.FontWeight.BOLD),
            alignment=ft.alignment.center,
            expand=True
        )

    # ----- Header -----
    header = ft.Container(
        content=ft.Row(
            [
                ft.Column(
                    [
                        ft.Text("Profile", size=26, weight=ft.FontWeight.W_700, color=ft.colors.WHITE),
                        ft.Text("Account & Cart overview", size=12, color=ft.colors.GREY_400),
                    ],
                    spacing=2
                ),
                ft.Container(expand=True),
                # Cart icon → vodi na /cart
                ft.Container(
                    content=ft.Row(
                        [
                            ft.IconButton(
                                icon=ft.icons.SHOPPING_CART_OUTLINED,
                                icon_color=ft.colors.GREY_300,
                                icon_size=20,
                                tooltip="Go to Cart",
                                on_click=lambda _: page.go("/cart"),
                            ),
                            ft.Text(str(len(cart_items)), color=ft.colors.GREY_200, size=14),
                        ],
                        spacing=4,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.padding.symmetric(10, 6),
                    border=ft.border.all(1, ft.colors.with_opacity(0.08, ft.colors.WHITE)),
                    border_radius=999,
                    bgcolor=ft.colors.with_opacity(0.06, ft.colors.WHITE),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.only(left=16, right=16, top=18, bottom=6),
    )

    # ----- Profile info -----
    profile_info = ft.Container(
        content=ft.Column(
            [
                ft.CircleAvatar(
                    content=ft.Text(user["name"][0].upper(), size=28, weight=ft.FontWeight.BOLD, color=ft.colors.WHITE),
                    radius=40,
                    bgcolor=ft.colors.BLUE_500,
                ),
                ft.Text(user["name"], size=20, weight=ft.FontWeight.W_600, color=ft.colors.WHITE),
                ft.Text(user["email"], size=14, color=ft.colors.GREY_400),
                # centriran Logout button
                ft.Container(
                    content=ft.ElevatedButton(
                        "Logout",
                        on_click=lambda _: handle_logout(page),
                        bgcolor=ft.colors.RED_500,
                        color=ft.colors.WHITE,
                        height=42,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                    ),
                    alignment=ft.alignment.center,
                    margin=ft.margin.only(top=12)
                )
            ],
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER
        ),
        padding=ft.padding.all(16),
        margin=ft.margin.only(left=16, right=16, top=10, bottom=12),
        bgcolor="#14171B",
        border=ft.border.all(1, ft.colors.with_opacity(0.06, ft.colors.WHITE)),
        border_radius=16,
        shadow=ft.BoxShadow(blur_radius=14, spread_radius=0, color=ft.colors.with_opacity(0.20, ft.colors.BLACK)),
    )

    # ----- Cart list / empty state -----
    if cart_items:
        phones_col = ft.Column(spacing=12)
        for phone in cart_items:
            phones_col.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Container(
                                content=ft.Image(
                                    src=phone['image'],
                                    width=60,
                                    height=60,
                                    fit=ft.ImageFit.CONTAIN
                                ),
                                width=64, height=64,
                                bgcolor=ft.colors.with_opacity(0.04, ft.colors.WHITE),
                                border_radius=12,
                                alignment=ft.alignment.center,
                            ),
                            ft.Column(
                                [
                                    ft.Text(phone["brand"], color=ft.colors.GREY_400, size=12, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                                    ft.Text(phone['name'], weight=ft.FontWeight.W_600, color=ft.colors.WHITE, size=15, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                                ],
                                spacing=4,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Text(f"${phone['price']}.00", weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_400, size=14),
                                padding=ft.padding.symmetric(10, 6),
                                border=ft.border.all(1, ft.colors.with_opacity(0.08, ft.colors.WHITE)),
                                border_radius=999,
                                bgcolor=ft.colors.with_opacity(0.06, ft.colors.WHITE),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.START,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    bgcolor="#181A1F",
                    border=ft.border.all(1, ft.colors.with_opacity(0.06, ft.colors.WHITE)),
                    border_radius=14,
                    padding=12,
                    shadow=ft.BoxShadow(blur_radius=10, spread_radius=0, color=ft.colors.with_opacity(0.18, ft.colors.BLACK)),
                )
            )

        cart_section_title = ft.Container(
            content=ft.Text("My Cart", size=16, weight=ft.FontWeight.W_600, color=ft.colors.GREY_200),
            padding=ft.padding.only(left=16, right=16, top=6, bottom=8),
        )

        cart_list = ft.Container(
            content=phones_col,
            padding=ft.padding.only(left=16, right=16, bottom=16),
        )
        cart_block = ft.Column(controls=[cart_section_title, cart_list], spacing=0)
    else:
        cart_block = ft.Container(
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
                        margin=ft.margin.only(top=8)
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8
            ),
            padding=ft.padding.symmetric(20, 24),
            margin=ft.margin.only(left=16, right=16, top=6, bottom=16),
            bgcolor="#14171B",
            border=ft.border.all(1, ft.colors.with_opacity(0.06, ft.colors.WHITE)),
            border_radius=16,
            shadow=ft.BoxShadow(blur_radius=14, spread_radius=0, color=ft.colors.with_opacity(0.20, ft.colors.BLACK)),
        )

    content = ft.Column(
        controls=[
            header,
            profile_info,
            cart_block,
        ],
        spacing=0,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    return ReturnContainer(page, [content])
