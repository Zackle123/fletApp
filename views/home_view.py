import flet as ft
import sqlite3
from utils.global_state import global_state
from components.responsive_container import ResponsiveContainer

# --- Helper za skraćivanje teksta ---
def truncate_text(text: str, max_len: int = 13) -> str:
    if text is None:
        return ""
    return text if len(text) <= max_len else text[:max_len] + "..."

def get_phones(search: str = ''):
    try:
        connection = sqlite3.connect("estore.db")
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()
        
        query = "SELECT * FROM phones WHERE quantity > 0"
        params = []

        if search:
            query += " AND (name LIKE ? OR brand LIKE ?)"
            search = f"%{search}%"
            params.extend([search, search])

        cursor.execute(query, params)
        
        rows = cursor.fetchall()
        phones = [dict(row) for row in rows]
        
        return phones
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        if connection:
            connection.close()

def home_screen(page: ft.Page):
    page.scroll = ft.ScrollMode.AUTO
    
    def handle_search():
        on_load()
        page.update()
    
    # --- Title (bez promene logike) ---
    title = ft.Container(
        ft.Text(
            "Phones Store",
            size=26,
            weight=ft.FontWeight.W_700,
            color=ft.colors.BLUE_700,
            text_align=ft.TextAlign.CENTER,
        ),
        alignment=ft.alignment.center,
        margin=ft.margin.only(top=18, bottom=4),
        padding=ft.padding.symmetric(0, 4),
    )

    # --- Search bar (isti handler, samo stil) ---
    search_bar = ft.Container(
        content=ft.TextField(
            hint_text="Pretraži (naziv ili brend)",
            prefix_icon=ft.icons.SEARCH,
            border_radius=999,  # “pill”
            height=48,
            width=420,
            dense=True,
            filled=True,
            bgcolor=ft.colors.with_opacity(0.06, ft.colors.GREY_900),
            border_color=ft.colors.TRANSPARENT,
            cursor_color=ft.colors.BLUE_600,
            on_submit=lambda _: handle_search(),
        ),
        alignment=ft.alignment.center,
        margin=ft.margin.only(top=8, bottom=4),
        padding=ft.padding.symmetric(16, 0),
    )

    # --- Bottom nav (isti handleri/rute, samo stil) ---
    navigation_bar = ft.Container(
        content=ft.Row(
            controls=[
                ft.IconButton(ft.icons.HOME, on_click=lambda _: page.go("/home"), icon_color=ft.colors.BLUE_200),
                ft.IconButton(ft.icons.PERSON, on_click=lambda _: page.go("/profile"), icon_color=ft.colors.BLUE_200),
                ft.IconButton(ft.icons.SHOPPING_CART, on_click=lambda _: page.go("/cart"), icon_color=ft.colors.BLUE_200),
            ],
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.only(left=8, right=8, top=6, bottom=10),
        bgcolor=ft.colors.TRANSPARENT,   # 👈 potpuno providno
        border=None,                     # 👈 bez gornje linije
        shadow=None,                     # 👈 bez senke
    )

    # --- Grid ---
    phones_grid = ft.GridView(
        expand=True,
        height=400,
        max_extent=220,
        child_aspect_ratio=0.7,
        spacing=12,
        run_spacing=12,
        padding=ft.padding.symmetric(12, 8),
        controls=[],
    )

    # Helper za čip “Na stanju”
    def stock_chip(qty: int) -> ft.Control:
        return ft.Container(
            content=ft.Text(
                f"QTY: {qty}",
                size=11,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.GREY_200 if qty > 0 else ft.colors.GREY_400,  # svetlija boja
            ),
            padding=ft.padding.symmetric(8, 4),
            border_radius=999,
            bgcolor=ft.colors.with_opacity(0.15, ft.colors.GREEN_300 if qty > 0 else ft.colors.GREY_700),
        )

    # Helper za jednu karticu (ne menja logiku klika)
    def phone_card(phone: dict) -> ft.Control:
        price_text = f"${phone['price']}.00"
        return ft.Container(
            content=ft.Column(
                [
                    # Slika
                    ft.Container(
                        height=140,
                        bgcolor="#22252B",  # tamna pozadina za sliku
                        border_radius=12,
                        alignment=ft.alignment.center,
                        content=ft.Image(
                            src=(phone["image"]),
                            height=130,
                            fit=ft.ImageFit.CONTAIN,
                        ),
                    ),
                    # Naziv (truncate na 13)
                    ft.Text(
                        truncate_text(str(phone.get("name", "")), 13),
                        weight=ft.FontWeight.W_700,
                        size=16,
                        max_lines=1,
                        overflow=ft.TextOverflow.CLIP,
                        color=ft.colors.WHITE,
                    ),
                    # Brend (truncate na 13)
                    ft.Text(
                        truncate_text(str(phone.get("brand", "")), 13),
                        color=ft.colors.GREY_400,
                        size=12,
                        max_lines=1,
                        overflow=ft.TextOverflow.CLIP,
                    ),
                    # Cena + stock
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(
                                price_text,
                                weight=ft.FontWeight.W_700,
                                size=15,
                                color=ft.colors.GREEN_400,
                            ),
                            stock_chip(phone["quantity"]),
                        ],
                    ),
                ],
                spacing=10,
            ),
            on_click=lambda _, id=phone["id"]: page.go(f'/product?id={id}'),
            padding=12,
            border_radius=16,
            bgcolor="#181A1F",
            shadow=ft.BoxShadow(
                blur_radius=8,
                spread_radius=0,
                color=ft.colors.with_opacity(0.25, ft.colors.BLACK),
            ),
        )

    def on_load():
        phones = get_phones(search_bar.content.value if isinstance(search_bar.content, ft.TextField) else "")
        phones_grid.controls = [phone_card(phone) for phone in phones]

    on_load()

    return ft.Column(
        controls=[
            title,
            search_bar,
            ResponsiveContainer([
                ft.ElevatedButton(
                    'Add product',
                    expand=True,
                    on_click=lambda _: page.go('/add_product')
                ) if global_state.user["is_admin"] else ft.Container(),
            ],),
            phones_grid,
            navigation_bar,
        ],
        spacing=12,
        expand=True,
    )
