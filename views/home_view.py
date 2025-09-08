import flet as ft
import sqlite3
from utils.global_state import global_state
from components.responsive_container import ResponsiveContainer

# --- Helper za skraćivanje teksta ---
def truncate_text(text, max_len=13):
    if text is None:
        return ""
    return text if len(text) <= max_len else text[:max_len] + "..."

def get_phones(search: str = "", brand: str | None = None):
    connection = None
    try:
        connection = sqlite3.connect("estore.db")
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        query = "SELECT * FROM phones WHERE quantity > 0"
        params = []

        if search:
            query += " AND (name LIKE ? OR brand LIKE ?)"
            s = f"%{search}%"
            params.extend([s, s])

        if brand:  # single-select brand filter
            query += " AND brand = ?"
            params.append(brand)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as e:
        print("[get_phones] DB error:", e)
        return []
    finally:
        if connection:
            connection.close()

def get_brands():
    connection = None
    try:
        connection = sqlite3.connect("estore.db")
        cursor = connection.cursor()
        cursor.execute("SELECT DISTINCT brand FROM phones WHERE quantity > 0 ORDER BY brand")
        rows = cursor.fetchall()
        return [r[0] for r in rows if r and r[0]]
    except sqlite3.Error as e:
        print("[get_brands] DB error:", e)
        return []
    finally:
        if connection:
            connection.close()

def home_screen(page: ft.Page):
    page.scroll = ft.ScrollMode.AUTO

    # --- Title ---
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

    # --- Search field (centar) ---
    search_field = ft.TextField(
        hint_text="Pretraži (naziv ili brend)",
        prefix_icon=ft.icons.SEARCH,
        border_radius=999,
        height=48,
        width=320,
        dense=True,
        filled=True,
        bgcolor="#1E2127",         # SOLID (neprovidan)
        border_color="#2B2F36",
        cursor_color=ft.colors.BLUE_600,
    )

    # --- Brand dropdown (ispod search-a, centriran, SOLID) ---
    brand_dd = ft.Dropdown(
        label="brands",
        width=200,
        dense=True,
        border_radius=12,
        bgcolor="#1E2127",         # SOLID (neprovidan)
        border_color="#2B2F36",
        hint_text="All brands",
        value="",                  # "" = all
        options=[],
    )

    def render_brand_dropdown():
        brands = get_brands() or []
        current = brand_dd.value or ""
        opts = [ft.dropdown.Option("", "All brands")] + [ft.dropdown.Option(b) for b in brands]
        brand_dd.options = opts
        valid_values = {getattr(o, "key", None) if getattr(o, "key", None) is not None else getattr(o, "text", None) for o in opts}
        brand_dd.value = current if current in valid_values else ""

    # Eventi za filtriranje
    brand_dd.on_change = lambda _: (on_load(), page.update())
    search_field.on_submit = lambda _: (on_load(), page.update())
    # (ako želiš live filtriranje dok kuca)
    # search_field.on_change = lambda _: (on_load(), page.update())

    # --- KARTICA: search GORE + brands ISPOD, sve centrirano ---
    search_and_filters = ft.Column(
        controls=[
            ft.Container(content=search_field, alignment=ft.alignment.center),
            ft.Container(content=brand_dd, alignment=ft.alignment.center),
        ],
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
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

    def stock_chip(qty):
        return ft.Container(
            content=ft.Text(
                f"QTY: {qty}",
                size=11,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.GREY_200 if qty > 0 else ft.colors.GREY_400,
            ),
            padding=ft.padding.symmetric(8, 4),
            border_radius=999,
            bgcolor="#2A3B2A" if qty > 0 else "#3A3D41",
        )

    def phone_card(phone):
        price_text = f"${phone['price']}.00"
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        height=140,
                        bgcolor="#22252B",
                        border_radius=12,
                        alignment=ft.alignment.center,
                        content=ft.Image(
                            src=phone["image"],
                            height=130,
                            fit=ft.ImageFit.CONTAIN,
                        ),
                    ),
                    ft.Text(
                        truncate_text(str(phone.get("name", "")), 13),
                        weight=ft.FontWeight.W_700,
                        size=16,
                        max_lines=1,
                        overflow=ft.TextOverflow.CLIP,
                        color=ft.colors.WHITE,
                    ),
                    ft.Text(
                        truncate_text(str(phone.get("brand", "")), 13),
                        color=ft.colors.GREY_400,
                        size=12,
                        max_lines=1,
                        overflow=ft.TextOverflow.CLIP,
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(price_text, weight=ft.FontWeight.W_700, size=15, color=ft.colors.GREEN_400),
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
            shadow=ft.BoxShadow(blur_radius=8, spread_radius=0, color="#00000055"),
        )

    # --- Bottom nav sa CART BADGE-om ---
    cart_total = global_state.cart_count() if hasattr(global_state, "cart_count") else len(global_state.cart)
    cart_badge_text = ft.Text(str(cart_total), size=10, weight=ft.FontWeight.W_700, color=ft.colors.WHITE)

    cart_icon_with_badge = ft.Stack(
        controls=[
            ft.IconButton(
                ft.icons.SHOPPING_CART,
                on_click=lambda _: page.go("/cart"),
                icon_color=ft.colors.BLUE_200,
                icon_size=24,
                tooltip="Cart",
            ),
            ft.Container(
                content=cart_badge_text,
                bgcolor=ft.colors.RED_400,
                padding=ft.padding.symmetric(4, 2),
                border_radius=999,
                right=0, top=0,
                alignment=ft.alignment.center,
                visible=cart_total > 0,
            ),
        ],
        width=32, height=32,
    )

    navigation_bar = ft.Container(
        content=ft.Row(
            controls=[
                ft.IconButton(ft.icons.HOME, on_click=lambda _: page.go("/home"), icon_color=ft.colors.BLUE_200, tooltip="Home"),
                ft.IconButton(ft.icons.PERSON, on_click=lambda _: page.go("/profile"), icon_color=ft.colors.BLUE_200, tooltip="Profile"),
                cart_icon_with_badge,
            ],
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.only(left=8, right=8, top=6, bottom=10),
        bgcolor=ft.colors.TRANSPARENT,
        border=None,
        shadow=None,
    )

    # --- Data loading & events ---
    def on_load():
        render_brand_dropdown()
        selected_brand = brand_dd.value if brand_dd.value not in (None, "", "All brands") else None
        phones = get_phones(search_field.value or "", selected_brand)
        phones_grid.controls = [phone_card(phone) for phone in phones]

        new_total = global_state.cart_count() if hasattr(global_state, "cart_count") else len(global_state.cart)
        cart_badge_text.value = str(new_total)
        cart_icon_with_badge.controls[1].visible = new_total > 0

    on_load()

    return ft.Column(
        controls=[
            title,
            search_and_filters,  # 👈 search gore + brands ispod, sve centrirano, solid pozadine
            ResponsiveContainer([
                ft.ElevatedButton(
                    'Add product',
                    expand=True,
                    on_click=lambda _: page.go('/add_product')
                ) if global_state.user.get("is_admin", False) else ft.Container(),
            ],),
            phones_grid,
            navigation_bar,
        ],
        spacing=12,
        expand=True,
    )
